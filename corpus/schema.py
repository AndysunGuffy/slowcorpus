from __future__ import annotations

import hashlib
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Literal
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from pydantic import BaseModel, Field

TrackType = Literal["ai", "cogsci"]

TRACK_META: dict[str, dict[str, str]] = {
    "ai": {
        "label": "AI · 大模型 · Agent 与软件工程",
        "short": "AI",
        "tag": "track/ai",
        "en_label": "AI, Agents & Software Engineering",
    },
    "cogsci": {
        "label": "认知科学 · 教育科技 · 硬件交互",
        "short": "认知",
        "tag": "track/cogsci",
        "en_label": "Cognitive Science, EdTech & HCI",
    },
}


def normalize_url(url: str) -> str:
    """Normalize URL by removing UTM tracking params and fragments."""
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    if not parsed.scheme:
        return raw
    filtered_qs = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if not k.lower().startswith("utm_")
    ]
    clean_path = parsed.path.rstrip("/") or "/"
    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            clean_path,
            parsed.params,
            urlencode(filtered_qs),
            "",
        )
    )


def slugify(text: str, max_len: int = 42) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").lower()).strip("-")
    if not cleaned:
        cleaned = "article"
    return cleaned[:max_len].strip("-") or "article"


def make_article_id(edition_date: str, track: str, title_orig: str, canonical_url: str) -> str:
    date_part = re.sub(r"[^0-9]", "", edition_date)[:8] or datetime.now().strftime("%Y%m%d")
    url_hash = hashlib.sha1(normalize_url(canonical_url).encode("utf-8")).hexdigest()[:6]
    return f"{date_part}-{track}-{slugify(title_orig, 32)}-{url_hash}"


def make_rm2_uuid(canonical_url: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, normalize_url(canonical_url)))


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


class BilingualBlock(BaseModel):
    id: str
    type: Literal["heading", "paragraph", "quote", "code", "list_item", "image", "table"] = "paragraph"
    level: int | None = None
    code_lang: str | None = None
    orig: str
    zh: str = ""
    is_highlight: bool = False
    image_url: str | None = None
    image_asset: str | None = None
    image_tall: bool = False
    vega_spec: dict[str, Any] | None = None


class KeyTermItem(BaseModel):
    term_orig: str
    term_zh: str
    explanation_zh: str
    example_orig: str = ""


class ZhihuDraft(BaseModel):
    title_candidates: list[str] = Field(default_factory=list)
    lead_in_zh: str = ""
    markdown: str = ""
    rich_html: str = ""


class RunnerUpCandidate(BaseModel):
    edition_date: str
    track: TrackType
    title: str
    source_platform: str = "X / Web"
    author_name: str = "Unknown"
    author_handle: str | None = None
    original_url: str
    canonical_url: str
    published_at: str | None = None
    reason_short_zh: str = ""
    engagement: dict[str, int] = Field(default_factory=dict)
    ingested_article_id: str | None = None


class BilingualArticle(BaseModel):
    article_id: str
    edition_date: str
    track: TrackType
    title_orig: str
    title_zh: str = ""
    source_platform: str = "X / Web"
    author_name: str = "Unknown"
    author_handle: str | None = None
    original_url: str
    canonical_url: str
    published_at: str = ""
    collected_at: str = Field(default_factory=utc_now_iso)
    source_lang: str = "en"
    target_lang: str = "zh-CN"
    word_count: int = 0
    reading_minutes: int = 10
    engagement: dict[str, int] = Field(default_factory=dict)
    why_selected_zh: str = ""
    tldr_zh: list[str] = Field(default_factory=list)
    blocks: list[BilingualBlock] = Field(default_factory=list)
    key_terms: list[KeyTermItem] = Field(default_factory=list)
    zhihu_draft: ZhihuDraft | None = None
    needs_fulltext_fetch: bool = False

    @property
    def track_label(self) -> str:
        return TRACK_META[self.track]["label"]

    @property
    def track_short(self) -> str:
        return TRACK_META[self.track]["short"]

    @property
    def rm2_uuid(self) -> str:
        return make_rm2_uuid(self.canonical_url)

    @property
    def rm2_visible_name(self) -> str:
        mm_dd = self.edition_date[5:10] if len(self.edition_date) >= 10 else self.edition_date
        title = (self.title_zh or self.title_orig).strip()
        if len(title) > 46:
            title = title[:45].rstrip() + "…"
        return f"[{mm_dd} · {self.track_short}] {title}"


class DailyInboxPayload(BaseModel):
    edition_date: str
    winners: list[dict[str, Any]] = Field(default_factory=list)
    runner_ups: list[RunnerUpCandidate] = Field(default_factory=list)
