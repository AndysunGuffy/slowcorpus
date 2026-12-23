from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

import httpx
import trafilatura
from bs4 import BeautifulSoup

from corpus.config import Settings
from corpus.schema import BilingualBlock


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


@dataclass
class ExtractedArticle:
    title: str = ""
    author: str = ""
    published_at: str = ""
    source_platform: str = ""
    source_lang: str = "en"
    word_count: int = 0
    reading_minutes: int = 10
    blocks: list[BilingualBlock] = field(default_factory=list)


def _count_words(blocks: list[BilingualBlock]) -> int:
    total = 0
    for b in blocks:
        if b.type == "code":
            continue
        total += len(re.findall(r"\b\w+\b", b.orig))
    return total


def _clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def _parse_trafilatura_xml(xml_str: str) -> list[BilingualBlock]:
    blocks: list[BilingualBlock] = []
    if not xml_str:
        return blocks
    try:
        root = ET.fromstring(xml_str)
    except ET.ParseError:
        return blocks

    main = root.find(".//main")
    container = main if main is not None else root
    idx = 0

    def next_id(prefix: str = "b") -> str:
        nonlocal idx
        idx += 1
        return f"{prefix}{idx:03d}"

    for elem in container.iter():
        tag = elem.tag.lower()
        if tag == "head":
            txt = _clean_text("".join(elem.itertext()))
            if txt and len(txt) > 1:
                rend = elem.attrib.get("rend", "h2")
                lvl = int(rend[1]) if len(rend) == 2 and rend[1].isdigit() else 2
                blocks.append(BilingualBlock(id=next_id("h"), type="heading", level=lvl, orig=txt))
        elif tag == "p":
            txt = _clean_text("".join(elem.itertext()))
            if txt and len(txt) >= 12:
                blocks.append(BilingualBlock(id=next_id("p"), type="paragraph", orig=txt))
        elif tag == "quote":
            txt = _clean_text("".join(elem.itertext()))
            if txt and len(txt) >= 10:
                blocks.append(BilingualBlock(id=next_id("q"), type="quote", orig=txt))
        elif tag == "code":
            txt = "".join(elem.itertext()).strip()
            if txt and len(txt) >= 8:
                blocks.append(BilingualBlock(id=next_id("c"), type="code", orig=txt))
        elif tag == "item":
            txt = _clean_text("".join(elem.itertext()))
            if txt and len(txt) >= 8:
                blocks.append(BilingualBlock(id=next_id("l"), type="list_item", orig=txt))

    return blocks


def _parse_html_semantic_fallback(html: str) -> list[BilingualBlock]:
    soup = BeautifulSoup(html, "lxml")
    for junk in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "svg", "form"]):
        junk.decompose()

    root = soup.find("article") or soup.find("main") or soup.body or soup
    blocks: list[BilingualBlock] = []
    idx = 0

    def next_id(prefix: str = "b") -> str:
        nonlocal idx
        idx += 1
        return f"{prefix}{idx:03d}"

    for el in root.find_all(["h1", "h2", "h3", "h4", "p", "blockquote", "pre", "li"]):
        if el.find_parent(["blockquote", "pre"]):
            continue
        name = el.name.lower()
        if name in ("h1", "h2", "h3", "h4"):
            txt = _clean_text(el.get_text(" ", strip=True))
            if txt and len(txt) > 1:
                blocks.append(BilingualBlock(id=next_id("h"), type="heading", level=int(name[1]), orig=txt))
        elif name == "pre":
            txt = el.get_text("\n").strip()
            if txt and len(txt) >= 6:
                blocks.append(BilingualBlock(id=next_id("c"), type="code", orig=txt))
        elif name == "blockquote":
            txt = _clean_text(el.get_text(" ", strip=True))
            if txt and len(txt) >= 10:
                blocks.append(BilingualBlock(id=next_id("q"), type="quote", orig=txt))
        elif name == "li":
            txt = _clean_text(el.get_text(" ", strip=True))
            if txt and len(txt) >= 12:
                blocks.append(BilingualBlock(id=next_id("l"), type="list_item", orig=txt))
        elif name == "p":
            txt = _clean_text(el.get_text(" ", strip=True))
            if txt and len(txt) >= 20:
                blocks.append(BilingualBlock(id=next_id("p"), type="paragraph", orig=txt))

    return blocks


def _fetch_html_http(url: str, proxy: str | None) -> str | None:
    kwargs: dict[str, Any] = {
        "follow_redirects": True,
        "timeout": 30.0,
        "headers": {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"},
    }
    if proxy:
        kwargs["proxy"] = proxy
    try:
        with httpx.Client(**kwargs) as client:
            resp = client.get(url)
            if resp.status_code < 400 and resp.text:
                return resp.text
    except Exception:
        return None
    return None


def _fetch_html_chrome(url: str, settings: Settings) -> str | None:
    chrome = Path(settings.chrome_executable)
    if not chrome.exists():
        return None
    import subprocess
    import tempfile

    try:
        with tempfile.TemporaryDirectory(prefix="corpus_dom_") as tmp:
            cmd = [
                str(chrome),
                "--headless=new",
                "--disable-gpu",
                "--no-first-run",
                "--no-default-browser-check",
                f"--user-data-dir={tmp}",
                "--dump-dom",
            ]
            if settings.effective_proxy:
                cmd.append(f"--proxy-server={settings.effective_proxy}")
            cmd.append(url)
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
            if proc.returncode == 0 and proc.stdout and len(proc.stdout) > 200:
                return proc.stdout
    except Exception:
        return None
    return None


def extract_blocks_from_html(html: str, url: str = "") -> ExtractedArticle:
    meta = trafilatura.extract_metadata(html, default_url=url or None)
    xml_out = trafilatura.extract(
        html,
        url=url or None,
        output_format="xml",
        include_formatting=True,
        include_links=False,
        include_tables=False,
        favor_precision=False,
    )
    blocks = _parse_trafilatura_xml(xml_out or "")
    if _count_words(blocks) < 250:
        fallback_blocks = _parse_html_semantic_fallback(html)
        if _count_words(fallback_blocks) > _count_words(blocks):
            blocks = fallback_blocks

    # Deduplicate consecutive identical blocks
    deduped: list[BilingualBlock] = []
    for b in blocks:
        if deduped and deduped[-1].orig == b.orig:
            continue
        deduped.append(b)
    # Re-index IDs cleanly
    for idx, b in enumerate(deduped, 1):
        prefix = b.type[0]
        b.id = f"{prefix}{idx:03d}"

    wc = _count_words(deduped)
    domain = urlparse(url).netloc.replace("www.", "") if url else ""
    title = (meta.title if meta and meta.title else "").strip()
    if not title:
        soup = BeautifulSoup(html, "lxml")
        if soup.title and soup.title.string:
            title = _clean_text(soup.title.string)

    author = (meta.author if meta and meta.author else "").strip()
    published = (meta.date if meta and meta.date else "").strip()
    sitename = (meta.sitename if meta and meta.sitename else domain).strip()

    return ExtractedArticle(
        title=title,
        author=author,
        published_at=published,
        source_platform=sitename or "Web",
        source_lang="en",
        word_count=wc,
        reading_minutes=max(3, round(wc / 220)) if wc else 5,
        blocks=deduped,
    )


def extract_article_from_url(url: str, settings: Settings) -> ExtractedArticle:
    """Fetch and parse a long-form web article with HTTP + Chrome Headless fallback."""
    html = _fetch_html_http(url, settings.effective_proxy)
    extracted = extract_blocks_from_html(html, url) if html else ExtractedArticle()

    if extracted.word_count < 350:
        chrome_html = _fetch_html_chrome(url, settings)
        if chrome_html:
            chrome_ext = extract_blocks_from_html(chrome_html, url)
            if chrome_ext.word_count > extracted.word_count:
                extracted = chrome_ext

    if not extracted.blocks:
        raise RuntimeError(f"Failed to extract readable article blocks from {url}")
    return extracted
