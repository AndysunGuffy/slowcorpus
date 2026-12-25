from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import markdown
import yaml
from pydantic import BaseModel, Field

from corpus.config import Settings
from corpus.schema import slugify


class ResearchPillar(BaseModel):
    title: str
    summary: str = ""


class ExternalLink(BaseModel):
    label: str
    url: str


class TocItem(BaseModel):
    id: str
    title: str
    level: int = 2


class SiteProfile(BaseModel):
    brand_title: str = "Andy Sun · SlowCorpus"
    author_name: str = "Andy Sun"
    hero_eyebrow: str = "Research Index"
    hero_domain: str = "Slowcorpus.com"
    hero_headline_en: str = "Independent Research &"
    hero_headline_italic: str = "Slow-Thinking"
    hero_headline_tail: str = "Lab"
    hero_subtitle_zh: str = "独立研究与慢思考实验室"
    research_pillars: list[ResearchPillar] = Field(
        default_factory=lambda: [
            ResearchPillar(
                title="AI Agents & Engineering",
                summary="长程自主智能体、工具编排与工程化可靠性",
            ),
            ResearchPillar(
                title="Cognition & Learning Science",
                summary="知识表征、慢思考媒介与高信噪比学习系统",
            ),
            ResearchPillar(
                title="Human-AI Synergy & Interaction",
                summary="专注新技术、新体验、新交互的人机协同",
            ),
        ]
    )
    colophon_steps: list[str] = Field(
        default_factory=lambda: [
            "Cloud Agent 09:00",
            "Obsidian Vault",
            "Typst Dual PDF",
            "reMarkable 2 XOVI Sync",
        ]
    )
    links: list[ExternalLink] = Field(
        default_factory=lambda: [
            ExternalLink(label="GitHub @AndysunGuffy", url="https://github.com/AndysunGuffy"),
            ExternalLink(label="Zhihu Column", url="https://www.zhihu.com"),
        ]
    )
    about_html: str = (
        "<p>I run SlowCorpus, an independent research studio exploring how people think, learn, "
        "and create alongside machines—spanning autonomous agent engineering, cognitive and learning "
        "sciences, and new interaction paradigms for human-AI synergy.</p>"
        '<p lang="zh">我关注人与机器如何共同思考与创造。SlowCorpus 是一个独立研究与慢思考实验室，'
        "持续沉淀高质量双语精读、探索 AI 智能体与认知科学，并专注新技术、新体验、新交互下的人机协同。</p>"
    )


class LabProject(BaseModel):
    slug: str
    title: str
    subtitle_zh: str = ""
    summary: str = ""
    date: str = ""
    status: str = "draft"
    is_draft: bool = True
    featured: bool = False
    tags: list[str] = Field(default_factory=list)
    demo_path: str = ""
    demo_slug: str = ""
    repo_url: str = ""
    body_html: str = ""
    toc: list[TocItem] = Field(default_factory=list)


class NoteEntry(BaseModel):
    slug: str
    title: str
    summary: str = ""
    date: str = ""
    status: str = "draft"
    is_draft: bool = True
    tags: list[str] = Field(default_factory=list)
    body_html: str = ""
    toc: list[TocItem] = Field(default_factory=list)


class SiteContentBundle(BaseModel):
    profile: SiteProfile
    projects: list[LabProject] = Field(default_factory=list)
    notes: list[NoteEntry] = Field(default_factory=list)
    has_lab: bool = False
    has_notes: bool = False
    allowed_demo_slugs: set[str] = Field(default_factory=set)
    include_drafts: bool = False


_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def _split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    try:
        meta = yaml.safe_load(parts[1]) or {}
        if not isinstance(meta, dict):
            meta = {}
    except Exception:
        meta = {}
    return meta, parts[2].lstrip("\r\n")


def _extract_toc_tokens(tokens: list[dict[str, Any]], out: list[TocItem]) -> None:
    for tok in tokens:
        lvl = int(tok.get("level") or 2)
        if lvl in (2, 3):
            out.append(TocItem(id=str(tok.get("id") or ""), title=str(tok.get("name") or ""), level=lvl))
        children = tok.get("children") or []
        if children:
            _extract_toc_tokens(children, out)


def render_markdown_with_toc(md_text: str) -> tuple[str, list[TocItem]]:
    """Render Obsidian Markdown to clean semantic HTML and extract H2/H3 TOC items."""
    md = markdown.Markdown(
        extensions=["fenced_code", "tables", "toc", "attr_list", "sane_lists"],
        extension_configs={"toc": {"permalink": False}},
    )
    html = md.convert(md_text or "")
    # Tag CJK paragraphs with lang="zh" for editorial typography clarity
    html = re.sub(
        r"<p>(.*?)</p>",
        lambda m: f'<p lang="zh">{m.group(1)}</p>' if _CJK_RE.search(m.group(1)) else m.group(0),
        html,
        flags=re.DOTALL,
    )
    toc: list[TocItem] = []
    _extract_toc_tokens(getattr(md, "toc_tokens", []) or [], toc)
    return html, toc


def _extract_demo_slug(demo_path: str) -> str:
    cleaned = (demo_path or "").strip().strip("/")
    if not cleaned:
        return ""
    parts = [p for p in cleaned.split("/") if p and p not in (".", "..")]
    if not parts:
        return ""
    if parts[0] == "demos" and len(parts) >= 2:
        return parts[1]
    return parts[0]


def _load_profile(settings: Settings) -> SiteProfile:
    path = settings.site_profile_path
    if not path.exists():
        return SiteProfile()
    fm, body = _split_frontmatter(path.read_text(encoding="utf-8"))
    about_html, _ = render_markdown_with_toc(body)

    pillars_raw = fm.get("research_pillars")
    pillars = (
        [
            ResearchPillar(title=str(p.get("title", "")).strip(), summary=str(p.get("summary", "")).strip())
            for p in pillars_raw
            if isinstance(p, dict) and p.get("title")
        ]
        if isinstance(pillars_raw, list) and pillars_raw
        else SiteProfile().research_pillars
    )

    links_raw = fm.get("links")
    links = (
        [
            ExternalLink(label=str(lk.get("label", "")).strip(), url=str(lk.get("url", "")).strip())
            for lk in links_raw
            if isinstance(lk, dict) and lk.get("label") and lk.get("url")
        ]
        if isinstance(links_raw, list) and links_raw
        else SiteProfile().links
    )

    steps_raw = fm.get("colophon_steps")
    colophon = (
        [str(s).strip() for s in steps_raw if str(s).strip()]
        if isinstance(steps_raw, list) and steps_raw
        else SiteProfile().colophon_steps
    )

    defaults = SiteProfile()
    return SiteProfile(
        brand_title=str(fm.get("brand_title") or defaults.brand_title).strip(),
        author_name=str(fm.get("author_name") or defaults.author_name).strip(),
        hero_eyebrow=str(fm.get("hero_eyebrow") or defaults.hero_eyebrow).strip(),
        hero_domain=str(fm.get("hero_domain") or defaults.hero_domain).strip(),
        hero_headline_en=str(fm.get("hero_headline_en") or defaults.hero_headline_en).strip(),
        hero_headline_italic=str(fm.get("hero_headline_italic") or defaults.hero_headline_italic).strip(),
        hero_headline_tail=str(fm.get("hero_headline_tail") or defaults.hero_headline_tail).strip(),
        hero_subtitle_zh=str(fm.get("hero_subtitle_zh") or defaults.hero_subtitle_zh).strip(),
        research_pillars=pillars,
        colophon_steps=colophon,
        links=links,
        about_html=about_html or defaults.about_html,
    )


def _iter_markdown_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(
        p
        for p in directory.glob("*.md")
        if p.is_file() and not p.name.startswith((".", "_"))
    )


def load_site_content(settings: Settings, *, include_drafts: bool = False) -> SiteContentBundle:
    """Load personal studio profile, Lab projects, and Notes with strict Strategy 3A draft filtering."""
    profile = _load_profile(settings)
    projects: list[LabProject] = []
    notes: list[NoteEntry] = []
    allowed_demo_slugs: set[str] = set()

    for md_file in _iter_markdown_files(settings.lab_dir):
        fm, body = _split_frontmatter(md_file.read_text(encoding="utf-8"))
        status = str(fm.get("status") or "draft").strip().lower()
        if status == "archived":
            continue
        if not include_drafts and status != "published":
            continue
        slug = slugify(str(fm.get("slug") or md_file.stem), max_len=64)
        demo_path = str(fm.get("demo_path") or "").strip()
        demo_slug = _extract_demo_slug(demo_path)
        if demo_slug:
            allowed_demo_slugs.add(demo_slug)
        body_html, toc = render_markdown_with_toc(body)
        tags_raw = fm.get("tags") or []
        tags = [str(t).strip() for t in tags_raw if str(t).strip()] if isinstance(tags_raw, list) else []
        projects.append(
            LabProject(
                slug=slug,
                title=str(fm.get("title") or md_file.stem).strip(),
                subtitle_zh=str(fm.get("subtitle_zh") or "").strip(),
                summary=str(fm.get("summary") or "").strip(),
                date=str(fm.get("date") or "").strip(),
                status=status,
                is_draft=(status != "published"),
                featured=bool(fm.get("featured", False)),
                tags=tags,
                demo_path=demo_path,
                demo_slug=demo_slug,
                repo_url=str(fm.get("repo_url") or "").strip(),
                body_html=body_html,
                toc=toc,
            )
        )

    for md_file in _iter_markdown_files(settings.notes_dir):
        fm, body = _split_frontmatter(md_file.read_text(encoding="utf-8"))
        status = str(fm.get("status") or "draft").strip().lower()
        if status == "archived":
            continue
        if not include_drafts and status != "published":
            continue
        slug = slugify(str(fm.get("slug") or md_file.stem), max_len=64)
        body_html, toc = render_markdown_with_toc(body)
        tags_raw = fm.get("tags") or []
        tags = [str(t).strip() for t in tags_raw if str(t).strip()] if isinstance(tags_raw, list) else []
        notes.append(
            NoteEntry(
                slug=slug,
                title=str(fm.get("title") or md_file.stem).strip(),
                summary=str(fm.get("summary") or "").strip(),
                date=str(fm.get("date") or "").strip(),
                status=status,
                is_draft=(status != "published"),
                tags=tags,
                body_html=body_html,
                toc=toc,
            )
        )

    projects.sort(key=lambda p: (p.featured, p.date, p.slug), reverse=True)
    notes.sort(key=lambda n: (n.date, n.slug), reverse=True)

    return SiteContentBundle(
        profile=profile,
        projects=projects,
        notes=notes,
        has_lab=len(projects) > 0,
        has_notes=len(notes) > 0,
        allowed_demo_slugs=allowed_demo_slugs,
        include_drafts=include_drafts,
    )
