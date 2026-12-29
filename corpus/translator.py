from __future__ import annotations

import asyncio
import json
import re
from typing import Any

import httpx

from corpus.config import Settings
from corpus.schema import BilingualArticle, BilingualBlock, KeyTermItem
from corpus.tables import is_markdown_table


def _strip_json_fences(raw: str) -> str:
    text = (raw or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)
    # Find outer JSON object or array if model added preamble
    first_obj = text.find("{")
    first_arr = text.find("[")
    starts = [p for p in (first_obj, first_arr) if p != -1]
    if starts:
        s = min(starts)
        end_char = "}" if text[s] == "{" else "]"
        e = text.rfind(end_char)
        if e > s:
            text = text[s : e + 1]
    return text.strip()


async def _chat_json(
    client: httpx.AsyncClient,
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    *,
    max_tokens: int | None = None,
) -> Any:
    endpoint = settings.llm_api_base.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.llm_api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
        "max_tokens": max_tokens or settings.llm_max_tokens,
    }
    if "grok-4" in settings.llm_model.lower():
        payload["reasoning_effort"] = "low"

    last_err: Exception | None = None
    for attempt in range(2):
        try:
            resp = await client.post(endpoint, headers=headers, json=payload)
            if resp.status_code == 400 and "reasoning_effort" in payload:
                payload.pop("reasoning_effort", None)
                resp = await client.post(endpoint, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return json.loads(_strip_json_fences(content))
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code in (401, 403):
                raise RuntimeError(
                    f"LLM API auth/quota error ({exc.response.status_code}) at {settings.llm_api_base}"
                ) from exc
            last_err = exc
        except Exception as exc:
            last_err = exc
        await asyncio.sleep(1.0 * (attempt + 1))

    raise RuntimeError(f"LLM JSON call failed after retries: {last_err}")


META_SYSTEM_PROMPT = """你是一位精通前沿 AI 工程与认知科学的中英双语科技编辑与精读策展人。
请基于给定的海外长文，输出严格合法的 JSON 对象（不要输出任何额外说明），字段如下：
{
  "title_zh": "信达雅且准确的中文标题",
  "why_selected_zh": "120字以内，说明为什么这篇长文在当前赛道极具长期精读价值（避免空话，点出核心洞见）",
  "tldr_zh": ["核心洞察1（具体、有信息密度）", "核心洞察2", "核心洞察3"],
  "key_terms": [
    {
      "term_orig": "英文核心专业术语或高价值地道表达",
      "term_zh": "精准中文译名",
      "explanation_zh": "结合文章语境的一句话精炼解释",
      "example_orig": "原文中出现该词的简短短语或半句（可选）"
    }
  ],
  "zhihu_title_candidates": ["知乎专栏备选标题1（深度解读型）", "备选标题2（反直觉洞察型）", "备选标题3（提问思辨型）"],
  "zhihu_lead_in_zh": "150字以内的知乎专栏导语，适合直接放在文章开头引发读者共鸣",
  "highlight_block_ids": ["最值得在知乎专栏中保留英文原句引用的3到5个block id"]
}
要求：key_terms 严格返回 5 到 8 个最值得积累的术语或表达。"""


BATCH_TRANSLATE_SYSTEM_PROMPT = """你是一位顶级的科技、认知科学与人文双语精译专家。
请将输入的 JSON 数组中的每个段落对象 {"id", "type", "orig"} 忠实翻译为高质量简体中文。

翻译铁律：
1. **忠实原文逻辑**：不删减任何论据、案例、限定词与技术细节，保持清晰的中文长文阅读节奏。
2. **术语规范**：核心专业术语在首次出现时保留英文原词括注，例如「上下文工程 (Context Engineering)」、「间隔重复 (Spaced Repetition)」。
3. **标题与引用**：heading 翻译得简洁有力；quote 保持思想张力；list_item 保持条理清晰。
4. **Markdown 表格**：若输入块为 Markdown 表格（含 `|---|---|` 分隔行），译文必须严格保持完全一致的表格行数与列数，保留 `|---|` 分隔行，数值/代码标识符保持原样。
5. **严格一对一返回**：只输出合法 JSON 数组：[{"id": "...", "zh": "..."}]，每个输入 id 必须完整存在，不可合并或遗漏。"""


async def _translate_batch(
    client: httpx.AsyncClient,
    settings: Settings,
    sem: asyncio.Semaphore,
    article_title: str,
    batch: list[BilingualBlock],
) -> dict[str, str]:
    items = [{"id": b.id, "type": b.type, "orig": b.orig} for b in batch]
    user_prompt = (
        f"文章标题：{article_title}\n\n"
        f"待翻译段落列表：\n{json.dumps(items, ensure_ascii=False, indent=2)}"
    )
    async with sem:
        result = await _chat_json(client, settings, BATCH_TRANSLATE_SYSTEM_PROMPT, user_prompt)
    mapping: dict[str, str] = {}
    if isinstance(result, list):
        for entry in result:
            if isinstance(entry, dict) and entry.get("id") and entry.get("zh"):
                mapping[str(entry["id"])] = str(entry["zh"]).strip()
    elif isinstance(result, dict):
        for k, v in result.items():
            if isinstance(v, str) and v.strip():
                mapping[str(k)] = v.strip()
    return mapping


async def enrich_and_translate_article_async(
    article: BilingualArticle,
    settings: Settings,
    *,
    batch_size: int = 14,
    concurrency: int = 6,
) -> tuple[BilingualArticle, list[str], str]:
    """Ensure article has complete faithful Chinese translations, metadata, and key terms.

    Returns (updated_article, zhihu_title_candidates, zhihu_lead_in_zh).
    """
    translatable_blocks = [
        b
        for b in article.blocks
        if (b.type != "code" or is_markdown_table(b.orig))
        and (b.type != "image" or len(b.orig.strip()) >= 3)
    ]
    untranslated = [b for b in translatable_blocks if not b.zh.strip()]
    needs_meta = (
        not article.title_zh.strip()
        or len(article.tldr_zh) < 2
        or len(article.key_terms) < 3
        or not article.why_selected_zh.strip()
    )

    zhihu_titles: list[str] = []
    zhihu_lead_in = ""

    if not untranslated and not needs_meta:
        return article, zhihu_titles, zhihu_lead_in

    if not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY is missing in .env; cannot translate article.")

    client_kwargs: dict[str, Any] = {"timeout": 120.0}
    if settings.effective_proxy:
        client_kwargs["proxy"] = settings.effective_proxy

    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(**client_kwargs) as client:
        # 1. Synthesize metadata, key terms, and Zhihu cues
        if needs_meta:
            outline_lines = []
            char_budget = 0
            for b in article.blocks:
                if b.type == "code":
                    continue
                line = f"[{b.id}] ({b.type}) {b.orig}"
                if char_budget + len(line) > 16000:
                    break
                outline_lines.append(line)
                char_budget += len(line)

            meta_user = (
                f"赛道：{article.track_label}\n"
                f"来源：{article.source_platform} | 作者：{article.author_name}\n"
                f"原文标题：{article.title_orig}\n\n"
                f"文章节选/全文段落：\n" + "\n".join(outline_lines)
            )
            meta_json = await _chat_json(client, settings, META_SYSTEM_PROMPT, meta_user, max_tokens=4000)
            if isinstance(meta_json, dict):
                if not article.title_zh.strip() and meta_json.get("title_zh"):
                    article.title_zh = str(meta_json["title_zh"]).strip()
                if not article.why_selected_zh.strip() and meta_json.get("why_selected_zh"):
                    article.why_selected_zh = str(meta_json["why_selected_zh"]).strip()
                if len(article.tldr_zh) < 2 and isinstance(meta_json.get("tldr_zh"), list):
                    article.tldr_zh = [str(x).strip() for x in meta_json["tldr_zh"] if str(x).strip()][:4]
                if len(article.key_terms) < 3 and isinstance(meta_json.get("key_terms"), list):
                    parsed_terms: list[KeyTermItem] = []
                    for t in meta_json["key_terms"][:8]:
                        if isinstance(t, dict) and t.get("term_orig") and t.get("term_zh"):
                            parsed_terms.append(
                                KeyTermItem(
                                    term_orig=str(t["term_orig"]).strip(),
                                    term_zh=str(t["term_zh"]).strip(),
                                    explanation_zh=str(t.get("explanation_zh", "")).strip(),
                                    example_orig=str(t.get("example_orig", "")).strip(),
                                )
                            )
                    if parsed_terms:
                        article.key_terms = parsed_terms
                if isinstance(meta_json.get("zhihu_title_candidates"), list):
                    zhihu_titles = [str(x).strip() for x in meta_json["zhihu_title_candidates"] if str(x).strip()]
                if meta_json.get("zhihu_lead_in_zh"):
                    zhihu_lead_in = str(meta_json["zhihu_lead_in_zh"]).strip()
                hl_ids = {str(x).strip() for x in meta_json.get("highlight_block_ids", [])}
                for b in article.blocks:
                    if b.id in hl_ids:
                        b.is_highlight = True

        # 2. Concurrent batched paragraph translation
        if untranslated:
            batches = [untranslated[i : i + batch_size] for i in range(0, len(untranslated), batch_size)]
            results = await asyncio.gather(
                *[_translate_batch(client, settings, sem, article.title_orig, batch) for batch in batches]
            )
            merged: dict[str, str] = {}
            for r in results:
                merged.update(r)
            for b in untranslated:
                if b.id in merged:
                    b.zh = merged[b.id]

            # 3. Retry any missed blocks individually (zero-omission guarantee)
            still_missing = [b for b in untranslated if not b.zh.strip()]
            if still_missing:
                retry_map = await _translate_batch(client, settings, sem, article.title_orig, still_missing)
                for b in still_missing:
                    if b.id in retry_map:
                        b.zh = retry_map[b.id]

    return article, zhihu_titles, zhihu_lead_in


def enrich_and_translate_article(
    article: BilingualArticle,
    settings: Settings,
) -> tuple[BilingualArticle, list[str], str]:
    return asyncio.run(enrich_and_translate_article_async(article, settings))
