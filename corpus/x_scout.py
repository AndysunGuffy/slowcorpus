from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx

from corpus.config import Settings
from corpus.schema import DailyInboxPayload
from corpus.translator import _strip_json_fences


SCOUT_PROMPT_TEMPLATE = """You are the daily curator for SlowCorpus. Today is {edition_date}.
Use x_search (and web_search if needed to verify external article URLs) to find today's highest-value long-form reading across TWO tracks:

1. track = "ai": AI, LLMs, Agent architectures, Context Engineering, Software Engineering deep dives.
2. track = "cogsci": Cognitive Science, Learning Science, EdTech, E-ink / Hardware & Interaction Design, Tools for Thought.

STRICT SELECTION FUNNEL:
- Search X posts from the past 24 hours (expand up to 7 days if a track has no qualifying long-form essay >= 1,000 words).
- EXCLUDE any URL already in this seen list:
{seen_urls}
- REJECT short news, product announcements, listicles ("10 AI tools..."), and hype threads (< 1,000 words).
- PRIORITIZE high bookmark-to-like ratio, first-hand technical/research depth, and 1-month reread half-life.
- Prefer X posts that link to substantial external long-form essays (Substack, independent engineering blogs, Anthropic/OpenAI engineering, Ink & Switch, personal essays) OR substantial X Articles / deep threads.
- Pick STRICTLY 1 winner per track (2 winners total) + 2 runner-ups per track (4 runner-ups total).

Return ONLY valid JSON matching this exact schema (no markdown commentary outside JSON):
{{
  "edition_date": "{edition_date}",
  "winners": [
    {{
      "track": "ai",
      "title_orig": "Original English Title",
      "source_platform": "Blog / Substack / X Article (via X)",
      "author_name": "Author Name",
      "author_handle": "@handle",
      "original_url": "https://x.com/...",
      "canonical_url": "https://... (external essay URL if linked, otherwise X URL)",
      "published_at": "YYYY-MM-DD",
      "source_lang": "en",
      "engagement": {{"likes": 0, "bookmarks": 0, "reposts": 0}},
      "why_selected_zh": "100字以内说明为什么这篇值得作为今日唯一 Top 1",
      "needs_fulltext_fetch": true,
      "blocks": []
    }}
  ],
  "runner_ups": [
    {{
      "edition_date": "{edition_date}",
      "track": "ai",
      "title": "Runner-up Title",
      "source_platform": "Blog (via X)",
      "author_name": "Author",
      "author_handle": "@handle",
      "original_url": "https://x.com/...",
      "canonical_url": "https://...",
      "published_at": "YYYY-MM-DD",
      "reason_short_zh": "一句话看点"
    }}
  ]
}}"""


def _extract_response_text(resp_json: dict[str, Any]) -> str:
    if isinstance(resp_json.get("output_text"), str) and resp_json["output_text"].strip():
        return resp_json["output_text"]
    chunks: list[str] = []
    for item in resp_json.get("output", []):
        if item.get("type") == "message":
            for part in item.get("content", []):
                if part.get("type") in ("output_text", "text") and part.get("text"):
                    chunks.append(part["text"])
    return "\n".join(chunks).strip()


def run_x_scout(settings: Settings, *, edition_date: str | None = None) -> Path:
    """Use xAI grok-4.7 native x_search + web_search to discover today's Top 1 per track."""
    if not settings.llm_api_key:
        raise RuntimeError("LLM_API_KEY is missing in .env")

    today = edition_date or datetime.now().strftime("%Y-%m-%d")
    seen_lines: list[str] = []
    if settings.seen_urls_path.exists():
        seen_lines = [l.strip() for l in settings.seen_urls_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    seen_block = "\n".join(f"- {u}" for u in seen_lines[:150]) if seen_lines else "(none yet)"

    prompt = SCOUT_PROMPT_TEMPLATE.format(edition_date=today, seen_urls=seen_block)
    endpoint = settings.llm_api_base.rstrip("/") + "/responses"
    headers = {"Authorization": f"Bearer {settings.llm_api_key}", "Content-Type": "application/json"}

    client_kwargs: dict[str, Any] = {"timeout": 180.0}
    if settings.effective_proxy:
        client_kwargs["proxy"] = settings.effective_proxy

    with httpx.Client(**client_kwargs) as client:
        resp = client.post(
            endpoint,
            headers=headers,
            json={
                "model": settings.llm_model,
                "input": prompt,
                "tools": [{"type": "x_search"}, {"type": "web_search"}],
            },
        )
        resp.raise_for_status()
        text = _extract_response_text(resp.json())

    parsed = json.loads(_strip_json_fences(text))
    parsed.setdefault("edition_date", today)
    for ru in parsed.get("runner_ups", []):
        ru.setdefault("edition_date", today)
    payload = DailyInboxPayload.model_validate(parsed)

    out_dir = settings.inbox_dir / today
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "daily_selection.json"
    out_path.write_text(json.dumps(payload.model_dump(mode="json"), ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path
