from __future__ import annotations

import base64
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urljoin, urlparse
from xml.etree import ElementTree as ET

import httpx
import trafilatura
from bs4 import BeautifulSoup, Tag

from corpus.config import Settings
from corpus.diagrams import extract_nextjs_vegalite_specs
from corpus.schema import BilingualBlock
from corpus.tables import html_table_to_markdown, is_markdown_table


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

RELATED_HEADING_RE = re.compile(
    r"^\s*(related|keep reading|more from|more articles|further reading|recommended|up next|latest news)\b",
    re.IGNORECASE,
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
        if b.type in ("code", "image"):
            continue
        total += len(re.findall(r"\b\w+\b", b.orig))
    return total


def _clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def _anchor_norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()[:72]


def _resolve_img_url(raw_src: str, base_url: str) -> str:
    src = (raw_src or "").strip()
    if not src or src.startswith("data:image/gif"):
        return ""
    if src.startswith("data:image/"):
        return src
    if "/_next/image" in src:
        qs = parse_qs(urlparse(src).query)
        inner = qs.get("url", [""])[0]
        if inner:
            src = unquote(inner)
    return urljoin(base_url, src) if base_url else src


def _is_tiny_or_junk_img(img: Tag, resolved_url: str) -> bool:
    if not resolved_url:
        return True
    low = resolved_url.lower()
    if any(tok in low for tok in ("avatar", "favicon", "sprite", "emoji", "pixel", "tracking", "/icon")):
        return True
    for attr in ("width", "height"):
        val = str(img.get(attr) or "").strip().rstrip("px")
        if val.isdigit() and int(val) < 80:
            return True
    alt_low = (img.get("alt") or "").lower()
    if " | card" in alt_low or "— cover" in alt_low:
        return True
    return False


def _extract_figures_in_order(html: str, base_url: str) -> list[tuple[str, BilingualBlock]]:
    """Extract in-article figures (<img>, inline <svg>, Next.js Vega-Lite charts) paired with preceding text anchor."""
    if not html:
        return []
    chart_specs = extract_nextjs_vegalite_specs(html)
    soup = BeautifulSoup(html, "lxml")
    for junk in soup(["script", "style", "nav", "footer", "header", "aside", "noscript", "form"]):
        junk.decompose()

    root = soup.find("article") or soup.find("main") or soup.body or soup

    # Prune trailing "Related articles / Keep reading" recommendation sections
    for heading in list(root.find_all(["h2", "h3", "h4"])):
        if RELATED_HEADING_RE.match(_clean_text(heading.get_text(" ", strip=True))):
            sec = heading.find_parent("section")
            if sec is not None and sec is not root:
                sec.decompose()
            else:
                for sib in list(heading.find_next_siblings()):
                    sib.decompose()
                heading.decompose()

    figures: list[tuple[str, BilingualBlock]] = []
    seen_urls: set[str] = set()
    last_anchor = ""
    fig_seq = 0

    for el in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote", "figure", "img", "div", "table"]):
        name = el.name.lower()
        if name in ("h1", "h2", "h3", "h4", "p", "li", "blockquote"):
            if el.find_parent(["figure", "table"]):
                continue
            txt = _clean_text(el.get_text(" ", strip=True))
            if len(txt) >= 12:
                last_anchor = _anchor_norm(txt)
            continue

        if name == "table":
            if el.find_parent(["figure", "table"]):
                continue
            md_tbl = html_table_to_markdown(el)
            if md_tbl and f"table://{md_tbl}" not in seen_urls:
                seen_urls.add(f"table://{md_tbl}")
                fig_seq += 1
                figures.append(
                    (
                        last_anchor,
                        BilingualBlock(id=f"t{fig_seq:03d}", type="table", orig=md_tbl),
                    )
                )
            continue

        if name == "div":
            div_id = str(el.get("id") or "")
            if div_id.startswith("chart-"):
                cid = div_id[len("chart-") :]
                if cid in chart_specs and f"vegalite://{cid}" not in seen_urls:
                    spec = chart_specs[cid]
                    seen_urls.add(f"vegalite://{cid}")
                    fig_seq += 1
                    title = str(spec.get("title") or spec.get("description") or "").strip()
                    figures.append(
                        (
                            last_anchor,
                            BilingualBlock(
                                id=f"i{fig_seq:03d}",
                                type="image",
                                orig=title,
                                image_url=f"vegalite://{cid}",
                                vega_spec=spec,
                            ),
                        )
                    )
            continue

        if name == "figure":
            # Check for embedded chart div first
            chart_div = el.find("div", id=re.compile(r"^chart-"))
            if chart_div:
                cid = str(chart_div.get("id"))[len("chart-") :]
                if cid in chart_specs and f"vegalite://{cid}" not in seen_urls:
                    spec = chart_specs[cid]
                    seen_urls.add(f"vegalite://{cid}")
                    fig_seq += 1
                    cap_el = el.find("figcaption")
                    cap = _clean_text(cap_el.get_text(" ", strip=True)) if cap_el else ""
                    title = cap or str(spec.get("title") or spec.get("description") or "").strip()
                    figures.append(
                        (
                            last_anchor,
                            BilingualBlock(
                                id=f"i{fig_seq:03d}",
                                type="image",
                                orig=title,
                                image_url=f"vegalite://{cid}",
                                vega_spec=spec,
                            ),
                        )
                    )
                continue

            im = el.find("img")
            if im:
                src = _resolve_img_url(str(im.get("src") or im.get("data-src") or ""), base_url)
                if not _is_tiny_or_junk_img(im, src) and src not in seen_urls:
                    seen_urls.add(src)
                    fig_seq += 1
                    cap_el = el.find("figcaption")
                    cap = _clean_text(cap_el.get_text(" ", strip=True)) if cap_el else _clean_text(str(im.get("alt") or ""))
                    figures.append(
                        (
                            last_anchor,
                            BilingualBlock(id=f"i{fig_seq:03d}", type="image", orig=cap, image_url=src),
                        )
                    )
                continue

            svg = el.find("svg")
            if svg and len(str(svg)) > 300:
                svg_str = str(svg)
                b64 = base64.b64encode(svg_str.encode("utf-8")).decode("ascii")
                data_uri = f"data:image/svg+xml;base64,{b64}"
                if data_uri not in seen_urls:
                    seen_urls.add(data_uri)
                    fig_seq += 1
                    cap_el = el.find("figcaption")
                    cap = _clean_text(cap_el.get_text(" ", strip=True)) if cap_el else ""
                    figures.append(
                        (
                            last_anchor,
                            BilingualBlock(id=f"i{fig_seq:03d}", type="image", orig=cap, image_url=data_uri),
                        )
                    )
                continue

            # Check for custom matrix / heatmap component matched by figure heading title
            fig_heading = el.find(["h2", "h3", "h4", "figcaption"])
            if fig_heading:
                htitle = _clean_text(fig_heading.get_text(" ", strip=True)).lower()
                tkey = f"title:{htitle}"
                if tkey in chart_specs and f"vegalite://{tkey}" not in seen_urls:
                    spec = chart_specs[tkey]
                    seen_urls.add(f"vegalite://{tkey}")
                    fig_seq += 1
                    figures.append(
                        (
                            last_anchor,
                            BilingualBlock(
                                id=f"i{fig_seq:03d}",
                                type="image",
                                orig=str(spec.get("title") or htitle),
                                image_url=f"vegalite://{tkey}",
                                vega_spec=spec,
                            ),
                        )
                    )
            continue

        if name == "img":
            if el.find_parent("figure"):
                continue
            # Skip images wrapped in anchor cards (typically "Related posts" thumbnails)
            parent_a = el.find_parent("a")
            if parent_a and len(_clean_text(parent_a.get_text(" ", strip=True))) > 15:
                continue
            src = _resolve_img_url(str(el.get("src") or el.get("data-src") or ""), base_url)
            if not _is_tiny_or_junk_img(el, src) and src not in seen_urls:
                seen_urls.add(src)
                fig_seq += 1
                cap = _clean_text(str(el.get("alt") or ""))
                figures.append(
                    (
                        last_anchor,
                        BilingualBlock(id=f"i{fig_seq:03d}", type="image", orig=cap, image_url=src),
                    )
                )

    return figures


def merge_figures_into_blocks(
    blocks: list[BilingualBlock],
    figures: list[tuple[str, BilingualBlock]],
) -> list[BilingualBlock]:
    """Insert figure blocks right after their matching preceding prose block anchor."""
    if not figures:
        return blocks

    norm_blocks = [_anchor_norm(b.orig) for b in blocks]
    insertions: dict[int, list[BilingualBlock]] = {}
    cursor = 0

    for anchor, fig_block in figures:
        pos = -1
        if anchor:
            key = anchor[:44]
            for idx in range(cursor, len(norm_blocks)):
                if key and (key in norm_blocks[idx] or norm_blocks[idx][:44] in anchor):
                    pos = idx
                    cursor = idx
                    break
            if pos == -1:
                for idx in range(0, len(norm_blocks)):
                    if key and (key in norm_blocks[idx] or norm_blocks[idx][:44] in anchor):
                        pos = idx
                        break
        if pos == -1:
            pos = max(-1, cursor)
        insertions.setdefault(pos, []).append(fig_block)

    merged: list[BilingualBlock] = []
    if -1 in insertions:
        merged.extend(insertions[-1])
    for idx, b in enumerate(blocks):
        merged.append(b)
        if idx in insertions:
            merged.extend(insertions[idx])

    # Ensure unique IDs across all blocks
    used_ids: set[str] = set()
    for seq, b in enumerate(merged, 1):
        if not b.id or b.id in used_ids:
            b.id = f"{b.type[0]}{seq:03d}"
        used_ids.add(b.id)
    return merged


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
        if el.find_parent(["blockquote", "pre", "figure"]):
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


def fetch_html_with_final_url(url: str, proxy: str | None) -> tuple[str | None, str]:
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
                return resp.text, str(resp.url)
    except Exception:
        return None, url
    return None, url


def _fetch_html_http(url: str, proxy: str | None) -> str | None:
    html, _final = fetch_html_with_final_url(url, proxy)
    return html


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


ORPHAN_META_HEADINGS = {
    "author",
    "authors",
    "footnotes",
    "footnote",
    "notes",
    "references",
    "citation",
    "citations",
    "acknowledgments",
    "acknowledgements",
    "share",
    "subscribe",
}


def _format_bibtex_block(raw: str) -> tuple[str, str] | None:
    if not re.match(r"^\s*@(?:techreport|article|misc|inproceedings|book)\s*\{", raw, flags=re.IGNORECASE):
        return None

    def _field(name: str) -> str:
        m = re.search(rf"\b{name}\s*=\s*\{{([^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*)\}}", raw, flags=re.IGNORECASE)
        if not m:
            return ""
        return re.sub(r"[{}]", "", m.group(1)).strip()

    author = _field("author")
    title = _field("title")
    year = _field("year") or _field("date")[:4]
    inst = _field("institution") or _field("journal") or _field("publisher")
    url = _field("url")
    if not title:
        return None
    orig = f'Paper Citation: {author} ({year}), "{title}"'
    if inst:
        orig += f", {inst}"
    if url:
        orig += f". {url}"
    zh = f"论文引用出处：{author} ({year})，《{title}》"
    if inst:
        zh += f"，{inst}"
    if url:
        zh += f"。原文 PDF：{url}"
    return orig, zh


def clean_trailing_boilerplate_blocks(blocks: list[BilingualBlock]) -> list[BilingualBlock]:
    """Convert raw BibTeX dumps to clean academic reference quotes, upgrade Markdown tables, and strip empty orphan metadata headings."""
    transformed: list[BilingualBlock] = []
    for b in blocks:
        if b.type in ("code", "paragraph"):
            if is_markdown_table(b.orig):
                transformed.append(b.model_copy(update={"type": "table"}))
                continue
            bib = _format_bibtex_block(b.orig)
            if bib:
                orig_q, zh_q = bib
                transformed.append(
                    BilingualBlock(
                        id=b.id,
                        type="quote",
                        orig=orig_q,
                        zh=zh_q,
                    )
                )
                continue
        transformed.append(b)

    # Remove empty orphan metadata headings (followed immediately by another heading or end-of-doc)
    cleaned: list[BilingualBlock] = []
    n = len(transformed)
    for i, b in enumerate(transformed):
        if b.type == "heading" and b.orig.strip().lower() in ORPHAN_META_HEADINGS:
            next_b = transformed[i + 1] if i + 1 < n else None
            if next_b is None or next_b.type == "heading":
                continue
        cleaned.append(b)
    return cleaned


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

    # Deduplicate consecutive identical prose blocks
    deduped: list[BilingualBlock] = []
    for b in blocks:
        if deduped and deduped[-1].orig == b.orig:
            continue
        deduped.append(b)
    for idx, b in enumerate(deduped, 1):
        b.id = f"{b.type[0]}{idx:03d}"

    # Interleave in-article diagrams / figures / Vega-Lite charts at their exact anchors
    figures = _extract_figures_in_order(html, url)
    merged = clean_trailing_boilerplate_blocks(merge_figures_into_blocks(deduped, figures))

    wc = _count_words(merged)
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
        blocks=merged,
    )


def extract_article_from_url(url: str, settings: Settings) -> ExtractedArticle:
    """Fetch and parse a long-form web article with HTTP + Chrome Headless fallback."""
    html, final_url = fetch_html_with_final_url(url, settings.effective_proxy)
    extracted = extract_blocks_from_html(html, final_url) if html else ExtractedArticle()

    if extracted.word_count < 350:
        chrome_html = _fetch_html_chrome(url, settings)
        if chrome_html:
            chrome_ext = extract_blocks_from_html(chrome_html, final_url)
            if chrome_ext.word_count > extracted.word_count:
                extracted = chrome_ext

    if not extracted.blocks:
        raise RuntimeError(f"Failed to extract readable article blocks from {url}")
    return extracted
