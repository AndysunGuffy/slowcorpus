from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from corpus.config import Settings
from corpus.schema import (
    BilingualArticle,
    DailyInboxPayload,
    RunnerUpCandidate,
    TRACK_META,
    normalize_url,
    slugify,
)
from corpus.storage import CorpusStore


OBSIDIAN_APP_JSON = {
    "alwaysUpdateLinks": True,
    "newFileLocation": "folder",
    "newFileFolderPath": "01_Inbox_每日投递与待审",
    "attachmentFolderPath": "99_模板与PDF归档/PDF",
    "showFrontmatter": True,
    "propertiesInDocument": "visible",
    "readableLineLength": True,
}

OBSIDIAN_APPEARANCE_JSON = {
    "accentColor": "#2c5f8a",
    "baseFontSize": 16,
    "showViewHeader": True,
}

OBSIDIAN_CORE_PLUGINS = {
    "file-explorer": True,
    "global-search": True,
    "switcher": True,
    "graph": True,
    "backlink": True,
    "outgoing-link": True,
    "tag-pane": True,
    "properties": True,
    "page-preview": True,
    "templates": True,
    "command-palette": True,
    "bookmarks": True,
    "outline": True,
}

OBSIDIAN_TEMPLATES_JSON = {
    "folder": "99_模板与PDF归档/模板",
    "dateFormat": "YYYY-MM-DD",
}

MANUAL_INBOX_TEMPLATE = """---
type: inbox_card
status: inbox
edition_date: "{{date}}"
track: ai
title_orig: ""
source_platform: "Blog / X"
author_name: ""
author_handle: ""
original_url: ""
canonical_url: ""
published_at: ""
source_lang: en
why_selected_zh: ""
needs_fulltext_fetch: true
---

# 手动投递长文卡片

> 在上方 YAML 属性中填写 `canonical_url`（以及 `track: ai` 或 `cogsci`），保存至 `01_Inbox_每日投递与待审/` 后运行 `corpus ingest` 即可自动抓取全文、精译、生成双版 PDF 与知乎专栏稿并排入 rM2 同步队列。
"""

DEFAULT_SITE_PROFILE_MD = """---
type: site_profile
brand_title: "Andy Sun · SlowCorpus"
author_name: "Andy Sun"
hero_eyebrow: "Research Index"
hero_domain: "Slowcorpus.com"
hero_headline_en: "Independent Research &"
hero_headline_italic: "Slow-Thinking"
hero_headline_tail: "Lab"
hero_subtitle_zh: "独立研究与慢思考实验室"
research_pillars:
  - title: "AI Agents & Engineering"
    summary: "长程自主智能体、工具编排与工程化可靠性"
  - title: "Cognition & Learning Science"
    summary: "知识表征、慢思考媒介与高信噪比学习系统"
  - title: "Human-AI Synergy & Interaction"
    summary: "专注新技术、新体验、新交互的人机协同"
colophon_steps:
  - "Cloud Agent 09:00"
  - "Obsidian Vault"
  - "Typst Dual PDF"
  - "reMarkable 2 XOVI Sync"
links:
  - label: "GitHub @AndysunGuffy"
    url: "https://github.com/AndysunGuffy"
  - label: "Zhihu Column"
    url: "https://www.zhihu.com"
---

I run SlowCorpus, an independent research studio exploring how people think, learn, and create alongside machines—spanning autonomous agent engineering, cognitive and learning sciences, and new interaction paradigms for human-AI synergy.

我关注人与机器如何共同思考与创造。SlowCorpus 是一个独立研究与慢思考实验室，持续沉淀高质量双语精读、探索 AI 智能体与认知科学，并专注新技术、新体验、新交互下的人机协同。
"""

LAB_PROJECT_TEMPLATE = """---
type: lab_project
status: draft
slug: "my-experiment"
title: "Experiment Title"
subtitle_zh: "实验副标题"
summary: "一句话说明这个实验想验证的核心问题。"
date: "{{date}}"
featured: false
tags: []
demo_path: ""
repo_url: ""
---

## 01 / Motivation

在这里写下实验动机、架构取舍与验证记录。当准备公开时，将上方 `status` 从 `draft` 改为 `published` 即可自动上线 `/lab/` 与对应 `/demos/<slug>/` 沙盒。
"""

ORIGINAL_NOTE_TEMPLATE = """---
type: note
status: draft
slug: "my-note"
title: "Note Title"
summary: "一句话概括这篇思考手记的核心论点。"
date: "{{date}}"
tags: []
---

## 笔记正文

在这里记录原创研发手记或阅读反思。当准备公开时，将上方 `status` 改为 `published` 即可自动上线 `/notes/`。
"""

USER_NOTES_HEADER = "## 我的精读批注"
DEFAULT_USER_NOTES = f"""{USER_NOTES_HEADER}

> 在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。
"""


def init_obsidian_vault(settings: Settings) -> Path:
    """Create the standalone corpus_vault Obsidian workspace."""
    vault = settings.vault_dir
    for d in (
        vault / ".obsidian",
        settings.moc_dir,
        settings.inbox_dir,
        settings.curated_dir,
        settings.zhihu_dir,
        settings.glossary_dir,
        settings.lab_dir,
        settings.notes_dir,
        settings.demos_dir,
        settings.archive_dir / "模板",
        settings.vault_pdf_dir,
    ):
        d.mkdir(parents=True, exist_ok=True)

    obs = vault / ".obsidian"
    files = {
        obs / "app.json": json.dumps(OBSIDIAN_APP_JSON, ensure_ascii=False, indent=2),
        obs / "appearance.json": json.dumps(OBSIDIAN_APPEARANCE_JSON, ensure_ascii=False, indent=2),
        obs / "core-plugins.json": json.dumps(OBSIDIAN_CORE_PLUGINS, ensure_ascii=False, indent=2),
        obs / "templates.json": json.dumps(OBSIDIAN_TEMPLATES_JSON, ensure_ascii=False, indent=2),
    }
    for path, content in files.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    tpl_path = settings.archive_dir / "模板" / "手动投递文章卡片模板.md"
    if not tpl_path.exists():
        tpl_path.write_text(MANUAL_INBOX_TEMPLATE, encoding="utf-8")

    lab_tpl = settings.archive_dir / "模板" / "新建Lab实验项目模板.md"
    if not lab_tpl.exists():
        lab_tpl.write_text(LAB_PROJECT_TEMPLATE, encoding="utf-8")

    note_tpl = settings.archive_dir / "模板" / "新建原创手记模板.md"
    if not note_tpl.exists():
        note_tpl.write_text(ORIGINAL_NOTE_TEMPLATE, encoding="utf-8")

    if not settings.site_profile_path.exists():
        settings.site_profile_path.write_text(DEFAULT_SITE_PROFILE_MD, encoding="utf-8")

    gitkeep = settings.demos_dir / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text(
            "# Static sandbox slot directory (/demos/<slug>/).\n",
            encoding="utf-8",
        )

    return vault


def _split_frontmatter(md_text: str) -> tuple[dict[str, Any], str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", md_text, flags=re.DOTALL)
    if not m:
        return {}, md_text
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    return (meta if isinstance(meta, dict) else {}), m.group(2)


def _dump_frontmatter(meta: dict[str, Any]) -> str:
    dumped = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).strip()
    return f"---\n{dumped}\n---\n"


def curated_note_stem(article: BilingualArticle) -> str:
    return f"{article.edition_date}_{article.track_short}_{slugify(article.title_orig, 36)}"


def write_inbox_card(
    settings: Settings,
    article: BilingualArticle,
    *,
    status: str = "ingested",
    curated_stem: str | None = None,
) -> Path:
    day_dir = settings.inbox_dir / article.edition_date
    day_dir.mkdir(parents=True, exist_ok=True)
    card_path = day_dir / f"{article.edition_date}_{article.track_short}_Inbox_{slugify(article.title_orig, 30)}.md"

    fm = {
        "type": "inbox_card",
        "status": status,
        "edition_date": article.edition_date,
        "track": article.track,
        "article_id": article.article_id,
        "title_orig": article.title_orig,
        "title_zh": article.title_zh,
        "source_platform": article.source_platform,
        "author_name": article.author_name,
        "author_handle": article.author_handle or "",
        "original_url": article.original_url,
        "canonical_url": article.canonical_url,
        "published_at": article.published_at,
        "source_lang": article.source_lang,
        "why_selected_zh": article.why_selected_zh,
        "tags": ["inbox", TRACK_META[article.track]["tag"]],
    }
    link_line = f"- **双语精读完稿**：[[{curated_stem}]]" if curated_stem else "- **状态**：等待入库处理"
    body = (
        f"\n# {article.title_zh or article.title_orig}\n\n"
        f"> **原文标题**：{article.title_orig}\n"
        f"> **来源**：{article.source_platform} ｜ **作者**：{article.author_name}"
        f"{f' ({article.author_handle})' if article.author_handle else ''}\n"
        f"> **发布时间**：{article.published_at or '未知'} ｜ **原文链接**：[打开原文]({article.canonical_url})\n\n"
        f"## 今日入选理由\n\n{article.why_selected_zh or '待补充'}\n\n"
        f"## 流转追踪\n\n{link_line}\n"
    )
    card_path.write_text(_dump_frontmatter(fm) + body, encoding="utf-8")
    return card_path


def write_runner_ups_note(
    settings: Settings,
    edition_date: str,
    candidates: list[RunnerUpCandidate],
    store: CorpusStore | None = None,
) -> Path | None:
    if not candidates:
        return None
    day_dir = settings.inbox_dir / edition_date
    day_dir.mkdir(parents=True, exist_ok=True)
    path = day_dir / f"{edition_date}_今日候选备查池_RunnerUps.md"

    lines = [
        _dump_frontmatter(
            {
                "type": "runner_ups",
                "edition_date": edition_date,
                "tags": ["inbox/runner-ups"],
            }
        ).rstrip(),
        "",
        f"# {edition_date} · 今日落选高分候选备查池 (Runner-ups)",
        "",
        "> 每天每领域默认仅推送 **Top 1** 至 reMarkable 2。如在下列候选池中看到想精读的文章，只需在 Obsidian 中将其前方 `[ ]` 勾选为 `[x]`，然后运行 `corpus ingest`，系统将自动补抓全文、生成双语笔记与 PDF 并排入 rM2 队列。",
        "",
    ]

    for track_key in ("ai", "cogsci"):
        group = [c for c in candidates if c.track == track_key]
        if not group:
            continue
        lines.append(f"## {TRACK_META[track_key]['label']}")
        lines.append("")
        for c in group:
            ingested_stem = None
            if c.ingested_article_id and store:
                art = store.load_article(c.ingested_article_id)
                if art:
                    ingested_stem = curated_note_stem(art)
            if c.ingested_article_id:
                suffix = f" ✅ 已入库 [[{ingested_stem}]]" if ingested_stem else f" ✅ 已入库 ({c.ingested_article_id})"
                checkbox = "[x]"
            else:
                suffix = ""
                checkbox = "[ ]"
            handle = f" ({c.author_handle})" if c.author_handle else ""
            meta_comment = (
                f"<!-- runner_up_url: {normalize_url(c.canonical_url)} | track: {c.track} "
                f"| title: {c.title.replace('-->', '')} | author: {c.author_name.replace('-->', '')} "
                f"| source: {c.source_platform.replace('-->', '')} -->"
            )
            lines.append(
                f"- {checkbox} **[{TRACK_META[c.track]['short']}]** [{c.title}]({c.canonical_url}) "
                f"— {c.author_name}{handle} · *{c.source_platform}*：{c.reason_short_zh}{suffix} {meta_comment}"
            )
        lines.append("")

    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def scan_obsidian_inbox(settings: Settings, inbox_override: Path | None = None) -> dict[str, Any]:
    """Scan inbox directory for JSON daily payloads, manual Obsidian inbox cards, and checked runner-ups."""
    base = inbox_override or settings.inbox_dir
    base.mkdir(parents=True, exist_ok=True)

    json_payloads: list[tuple[Path, DailyInboxPayload]] = []
    manual_cards: list[tuple[Path, dict[str, Any]]] = []
    checked_runner_ups: list[tuple[Path, dict[str, Any]]] = []

    for jp in sorted(base.rglob("*.json")):
        try:
            raw = json.loads(jp.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(raw, dict) and ("winners" in raw or "runner_ups" in raw):
            edition_date = raw.get("edition_date") or datetime.now().strftime("%Y-%m-%d")
            raw.setdefault("edition_date", edition_date)
            for ru in raw.get("runner_ups", []):
                ru.setdefault("edition_date", edition_date)
            payload = DailyInboxPayload.model_validate(raw)
            json_payloads.append((jp, payload))
        elif isinstance(raw, dict) and ("canonical_url" in raw or "original_url" in raw):
            edition_date = raw.get("edition_date") or datetime.now().strftime("%Y-%m-%d")
            payload = DailyInboxPayload(edition_date=edition_date, winners=[raw], runner_ups=[])
            json_payloads.append((jp, payload))

    runner_re = re.compile(
        r"^\s*-\s*\[[xX]\]\s+.*?<!--\s*runner_up_url:\s*([^|]+?)\s*\|\s*track:\s*(ai|cogsci)"
        r"(?:\s*\|\s*title:\s*([^|]*?))?(?:\s*\|\s*author:\s*([^|]*?))?(?:\s*\|\s*source:\s*([^-]*?))?\s*-->",
    )

    for mp in sorted(base.rglob("*.md")):
        text = mp.read_text(encoding="utf-8")
        fm, _body = _split_frontmatter(text)
        card_type = str(fm.get("type", "")).strip().lower()
        status = str(fm.get("status", "")).strip().lower()

        if card_type == "inbox_card" and status in ("inbox", "approved"):
            url = (fm.get("canonical_url") or fm.get("original_url") or "").strip()
            if url:
                manual_cards.append((mp, fm))
        elif card_type == "runner_ups" or mp.name.endswith("_RunnerUps.md"):
            edition_date = str(fm.get("edition_date") or datetime.now().strftime("%Y-%m-%d"))
            for line in text.splitlines():
                if "✅ 已入库" in line:
                    continue
                m = runner_re.match(line)
                if m:
                    checked_runner_ups.append(
                        (
                            mp,
                            {
                                "edition_date": edition_date,
                                "canonical_url": normalize_url(m.group(1).strip()),
                                "original_url": normalize_url(m.group(1).strip()),
                                "track": m.group(2).strip(),
                                "title_orig": (m.group(3) or "").strip() or "Promoted Runner-up",
                                "author_name": (m.group(4) or "").strip() or "Unknown",
                                "source_platform": (m.group(5) or "").strip() or "X / Web",
                                "needs_fulltext_fetch": True,
                            },
                        )
                    )

    return {
        "json_payloads": json_payloads,
        "manual_cards": manual_cards,
        "checked_runner_ups": checked_runner_ups,
    }


def mark_inbox_card_status(card_path: Path, status: str, article_id: str, curated_stem: str) -> None:
    if not card_path.exists():
        return
    text = card_path.read_text(encoding="utf-8")
    fm, body = _split_frontmatter(text)
    fm["status"] = status
    fm["article_id"] = article_id
    if f"[[{curated_stem}]]" not in body:
        body = body.rstrip() + f"\n\n- ✅ 已入库：[[{curated_stem}]]\n"
    card_path.write_text(_dump_frontmatter(fm) + body, encoding="utf-8")


def _extract_user_notes(existing_md: str) -> str:
    idx = existing_md.find(USER_NOTES_HEADER)
    if idx == -1:
        return DEFAULT_USER_NOTES
    rest = existing_md[idx:]
    next_h2 = re.search(r"\n##\s+", rest[len(USER_NOTES_HEADER) :])
    if next_h2:
        return rest[: len(USER_NOTES_HEADER) + next_h2.start()].strip() + "\n"
    return rest.strip() + "\n"


def write_curated_bilingual_note(
    settings: Settings,
    article: BilingualArticle,
    *,
    pdf_rm2_name: str | None = None,
    pdf_a4_name: str | None = None,
    zhihu_note_stem: str | None = None,
) -> Path:
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
    out_dir = settings.curated_dir / yyyy_mm
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = curated_note_stem(article)
    md_path = out_dir / f"{stem}.md"

    preserved_notes = DEFAULT_USER_NOTES
    if md_path.exists():
        preserved_notes = _extract_user_notes(md_path.read_text(encoding="utf-8"))

    fm = {
        "type": "bilingual_article",
        "article_id": article.article_id,
        "edition_date": article.edition_date,
        "track": article.track,
        "title": article.title_zh or article.title_orig,
        "title_orig": article.title_orig,
        "source_platform": article.source_platform,
        "author": article.author_name,
        "author_handle": article.author_handle or "",
        "original_url": article.original_url,
        "canonical_url": article.canonical_url,
        "published_at": article.published_at,
        "source_lang": article.source_lang,
        "word_count": article.word_count,
        "reading_minutes": article.reading_minutes,
        "tags": ["bilingual-corpus", TRACK_META[article.track]["tag"], f"lang/{article.source_lang}"],
        "up": "[[00_语料库总入口_MOC]]",
    }

    links: list[str] = []
    if zhihu_note_stem:
        links.append(f"📝 知乎专栏稿：[[{zhihu_note_stem}]]")
    if pdf_rm2_name:
        links.append(f"📱 rM2 墨水屏 PDF：[[{pdf_rm2_name}]]")
    if pdf_a4_name:
        links.append(f"🖨️ A4 双栏 PDF：[[{pdf_a4_name}]]")

    parts = [
        _dump_frontmatter(fm).rstrip(),
        "",
        f"# {article.title_zh or article.title_orig}",
        f"#### {article.title_orig}",
        "",
        "> [!info] 语料元数据",
        f"> - **赛道领域**：{article.track_label}",
        f"> - **来源平台**：{article.source_platform} ｜ **作者**：{article.author_name}{f' ({article.author_handle})' if article.author_handle else ''}",
        f"> - **发布时间**：{article.published_at or '未知'} ｜ **语种**：`{article.source_lang}` ↔ `zh-CN` ｜ **字数**：~{article.word_count} 词（约 {article.reading_minutes} 分钟）",
        f"> - **原文链接**：[阅读原文]({article.canonical_url})"
        + (f" ｜ [X 原帖]({article.original_url})" if article.original_url != article.canonical_url else ""),
    ]
    if links:
        parts.append(f"> - **联动产物**：{' ｜ '.join(links)}")

    parts.extend(
        [
            "",
            "## 今日入选理由",
            "",
            article.why_selected_zh or "今日赛道精选高密度长文。",
            "",
            "## 核心洞察 (TL;DR)",
            "",
        ]
    )
    for item in article.tldr_zh:
        parts.append(f"- {item}")

    parts.extend(["", preserved_notes.rstrip(), "", "## 中英双语段落对照", ""])
    parts.append(
        "> [!tip] Obsidian 双向编辑提示：你可以直接修改下方任意 `<!-- block:... -->` 下的中文译文（`> ` 引用行）或顶部 `title`，保存后运行 `corpus rebuild "
        + article.article_id
        + "` 即可同步刷新 Web 站点、知乎专栏稿与双版 PDF。"
    )
    parts.append("")

    for b in article.blocks:
        parts.append(f"<!-- block:{b.id} type:{b.type} -->")
        if b.type == "image":
            if b.image_asset:
                parts.append(f"![[{article.article_id}_{b.image_asset}]]")
            if b.orig:
                parts.append(f"*{b.orig}*")
            if b.zh:
                parts.append(f"> {b.zh}")
        elif b.type == "heading":
            lvl = max(2, min(4, (b.level or 2) + 1))
            hashes = "#" * lvl
            parts.append(f"{hashes} {b.orig}")
            if b.zh:
                parts.append(f"> {b.zh}")
        elif b.type == "code":
            lang = b.code_lang or ""
            parts.append(f"```{lang}\n{b.orig}\n```")
            if b.zh:
                parts.append(f"> {b.zh}")
        elif b.type == "quote":
            parts.append(f"*{b.orig}*")
            if b.zh:
                parts.append(f"> {b.zh}")
        elif b.type == "list_item":
            parts.append(f"- {b.orig}")
            if b.zh:
                parts.append(f"> {b.zh}")
        else:
            parts.append(b.orig)
            if b.zh:
                parts.append(f"> {b.zh}")
        parts.append("")

    if article.key_terms:
        parts.extend(["## 核心术语与高价值英文表达", ""])
        for kt in article.key_terms:
            ex = f" — *\"{kt.example_orig}\"*" if kt.example_orig else ""
            parts.append(f"- **{kt.term_orig}**（{kt.term_zh}）：{kt.explanation_zh}{ex}")
        parts.append("")

    md_path.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
    return md_path


def parse_curated_note_edits(md_path: Path, article: BilingualArticle) -> BilingualArticle:
    """Parse user edits to title and Chinese block translations from the Obsidian curated note."""
    text = md_path.read_text(encoding="utf-8")
    fm, body = _split_frontmatter(text)

    updated = article.model_copy(deep=True)
    if fm.get("title"):
        updated.title_zh = str(fm["title"]).strip()

    marker_re = re.compile(r"<!--\s*block:([^\s]+)\s+type:([^\s]+)\s*-->")
    matches = list(marker_re.finditer(body))
    edits: dict[str, str] = {}
    for i, m in enumerate(matches):
        block_id = m.group(1).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        chunk = body[start:end]
        # Stop before next H2 section (like ## 核心术语)
        h2_cut = re.search(r"\n##\s+", chunk)
        if h2_cut:
            chunk = chunk[: h2_cut.start()]
        zh_lines = [line[2:] if line.startswith("> ") else line[1:] for line in chunk.splitlines() if line.startswith(">")]
        if zh_lines:
            edits[block_id] = "\n".join(zh_lines).strip()

    for b in updated.blocks:
        if b.id in edits and edits[b.id]:
            b.zh = edits[b.id]

    return updated


def write_zhihu_note(settings: Settings, article: BilingualArticle) -> Path:
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
    out_dir = settings.zhihu_dir / yyyy_mm
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{curated_note_stem(article)}_知乎稿"
    path = out_dir / f"{stem}.md"

    fm = {
        "type": "zhihu_draft",
        "article_id": article.article_id,
        "edition_date": article.edition_date,
        "track": article.track,
        "status": "draft",
        "source_note": f"[[{curated_note_stem(article)}]]",
        "tags": ["zhihu-draft", TRACK_META[article.track]["tag"]],
    }
    md_body = article.zhihu_draft.markdown if article.zhihu_draft else ""
    path.write_text(_dump_frontmatter(fm) + "\n" + md_body.strip() + "\n", encoding="utf-8")
    return path


def refresh_glossary_and_moc(settings: Settings, store: CorpusStore) -> tuple[Path, Path]:
    """Regenerate Obsidian Glossary index and main MOC dashboard."""
    init_obsidian_vault(settings)
    rows = store.list_articles()
    runner_ups = store.list_runner_ups()

    # 1. Glossary index
    glossary_path = settings.glossary_dir / "00_术语总索引.md"
    g_lines = [
        _dump_frontmatter({"type": "glossary_moc", "tags": ["moc", "glossary"]}).rstrip(),
        "",
        "# 00 · 核心术语与高价值英文表达总索引",
        "",
        "> 自动汇总所有已精读海外长文中的关键技术/认知术语与地道表达，点击右侧来源链接可直达原文上下文。",
        "",
        "| 英文术语 / 表达 | 中文精译 | 核心解释 | 来源文章 |",
        "| :--- | :--- | :--- | :--- |",
    ]
    term_count = 0
    for row in rows:
        art = store.load_article(row["article_id"])
        if not art:
            continue
        stem = curated_note_stem(art)
        for kt in art.key_terms:
            term_count += 1
            t_orig = kt.term_orig.replace("|", "\\|")
            t_zh = kt.term_zh.replace("|", "\\|")
            exp = kt.explanation_zh.replace("|", "\\|")
            g_lines.append(f"| **{t_orig}** | {t_zh} | {exp} | [[{stem}]] |")
    if term_count == 0:
        g_lines.append("| *(暂无条目)* | - | 运行 `corpus ingest` 入库后自动汇总 | - |")
    glossary_path.write_text("\n".join(g_lines) + "\n", encoding="utf-8")

    # 2. Main MOC dashboard
    moc_path = settings.moc_dir / "00_语料库总入口_MOC.md"
    synced_count = sum(1 for r in rows if r["rm2_status"] == "synced")
    pending_count = sum(1 for r in rows if r["rm2_status"] != "synced")
    ai_count = sum(1 for r in rows if r["track"] == "ai")
    cog_count = sum(1 for r in rows if r["track"] == "cogsci")

    m_lines = [
        _dump_frontmatter({"type": "moc", "title": "00_语料库总入口_MOC", "tags": ["moc", "bilingual-corpus"]}).rstrip(),
        "",
        "# 00 · InkCorpus 海外高质量双语语料库总控台 (MOC)",
        "",
        "> [!summary] 语料库实时状态",
        f"> - **已入库精读长文**：**{len(rows)}** 篇（AI / Agent 工程 `{ai_count}` 篇 ｜ 认知 / 教育 / 硬件交互 `{cog_count}` 篇）",
        f"> - **reMarkable 2 同步**：已同步 `{synced_count}` 篇 ｜ 待推队列 `{pending_count}` 篇",
        f"> - **沉淀术语与地道表达**：**{term_count}** 条 → [[00_术语总索引]]",
        f"> - **落选高分候选池**：共 `{len(runner_ups)}` 篇（可在 `01_Inbox_每日投递与待审/` 中勾选 `[x]` 一键补抓）",
        "",
        "## 常用本地命令",
        "",
        "```bash",
        "corpus ingest          # 扫描 Obsidian Inbox（含 Grok Bot 投递与 [x] 勾选候选）并全链路构建",
        "corpus sync-rm2        # 自动探测 Wi-Fi / USB 将待推 PDF 安全同步至 reMarkable 2",
        "corpus serve           # 启动本地双语阅读 Web 站 (http://127.0.0.1:8765)",
        "corpus build-site      # 导出纯静态站点到 site_dist/（用于 Cloudflare Pages / GitHub Pages）",
        "```",
        "",
        "## 精选双语语料总览",
        "",
        "| 日期 | 赛道 | 双语精读笔记 | 知乎专栏稿 | rM2 PDF | rM2 状态 |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for row in rows:
        art = store.load_article(row["article_id"])
        if not art:
            continue
        stem = curated_note_stem(art)
        zhihu_stem = f"{stem}_知乎稿"
        pdf_name = Path(row["pdf_rm2_path"]).name if row.get("pdf_rm2_path") else ""
        pdf_link = f"[[{pdf_name}]]" if pdf_name else "-"
        status_badge = "✅ 已同步" if row["rm2_status"] == "synced" else "⏳ 待同步"
        m_lines.append(
            f"| {art.edition_date} | {art.track_short} | [[{stem}]] | [[{zhihu_stem}]] | {pdf_link} | {status_badge} |"
        )
    if not rows:
        m_lines.append("| - | - | *(尚无入库文章)* | - | - | - |")

    moc_path.write_text("\n".join(m_lines) + "\n", encoding="utf-8")
    return moc_path, glossary_path
