from __future__ import annotations

import json
import math
import shutil
import time
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from corpus.config import Settings
from corpus.content_loader import SiteContentBundle, load_site_content
from corpus.schema import BilingualArticle, TRACK_META, utc_now_iso
from corpus.storage import CorpusStore
from corpus.tables import build_bilingual_table_view, is_markdown_table


SITE_THEME_DIR = Path(__file__).resolve().parent / "site_theme"
TEMPLATES_DIR = SITE_THEME_DIR / "templates"
ASSETS_DIR = SITE_THEME_DIR / "assets"

CLOUDFLARE_HEADERS = """/*
  X-Frame-Options: SAMEORIGIN
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin

/index.html
  Cache-Control: public, max-age=0, must-revalidate

/styles.css
  Cache-Control: public, max-age=0, must-revalidate

/app.js
  Cache-Control: public, max-age=0, must-revalidate

/favicon.svg
  Cache-Control: public, max-age=3600

/favicon.ico
  Cache-Control: public, max-age=3600

/apple-touch-icon.png
  Cache-Control: public, max-age=3600

/corpus/*
  Cache-Control: public, max-age=0, must-revalidate

/lab/*
  Cache-Control: public, max-age=0, must-revalidate

/notes/*
  Cache-Control: public, max-age=0, must-revalidate

/about/*
  Cache-Control: public, max-age=0, must-revalidate

/data/*
  Cache-Control: public, max-age=60

/pdfs/*
  Cache-Control: public, max-age=86400

/images/*
  Cache-Control: public, max-age=86400
"""

TRACK_EDITORIAL = {
    "ai": "AI & Systems",
    "cogsci": "Cognition & Interfaces",
}


def _build_contour_svg() -> str:
    """Deterministic 43-curve mathematical fine-line topographic contour SVG."""
    paths: list[str] = []
    for j in range(43):
        y = j / 42.0
        pts: list[str] = []
        for i in range(101):
            x = i / 100.0
            z = (
                82.0 * math.exp(-13.0 * ((x - 0.58) ** 2 + (y - 0.38) ** 2))
                + 36.0 * math.exp(-26.0 * ((x - 0.25) ** 2 + (y - 0.70) ** 2))
            )
            px = 3.0 + x * 181.0 + y * 52.0
            py = 107.0 + y * 62.0 - x * 28.0 - z
            pts.append(f"{'L' if i else 'M'}{px:.1f} {py:.1f}")
        paths.append(f'<path d="{"".join(pts)}" />')
    return (
        '<svg class="plot" viewBox="0 0 240 176" fill="none" stroke="currentColor" '
        'stroke-width="0.8" aria-hidden="true">'
        + "".join(paths)
        + "</svg>"
    )


def _format_meta_line(art: BilingualArticle, fig_count: int) -> str:
    parts = [f"{art.word_count:,} words", f"{art.reading_minutes} min"]
    if fig_count > 0:
        parts.append(f"{fig_count} Figure{'s' if fig_count > 1 else ''}")
    parts.append(f"{(art.source_lang or 'en').upper()} ↔ ZH")
    return " · ".join(parts)


def _group_article_sections(art: BilingualArticle, copied_imgs: set[str]) -> list[dict[str, Any]]:
    """Group BilingualArticle blocks into semantic editorial sections with sequential figure indices."""
    has_h2 = any(b.type == "heading" and (b.level or 2) <= 2 for b in art.blocks)
    sections: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    fig_counter = 0

    for blk in art.blocks:
        is_split_heading = blk.type == "heading" and (
            ((blk.level or 2) <= 2) if has_h2 else True
        )
        if is_split_heading:
            current = {
                "is_lead": False,
                "heading": blk,
                "toc_label": (blk.orig or blk.zh or "Section").strip(),
                "blocks": [],
            }
            sections.append(current)
            continue

        if current is None:
            current = {
                "is_lead": True,
                "heading": None,
                "toc_label": "Introduction",
                "blocks": [],
            }
            sections.append(current)

        item = blk.model_dump(mode="json")
        if blk.type == "table" or (blk.type in ("code", "paragraph") and is_markdown_table(blk.orig)):
            tbl_view = build_bilingual_table_view(blk.orig, blk.zh)
            if tbl_view is not None:
                item["type"] = "table"
                item["table_view"] = tbl_view
        if blk.type == "image":
            fig_counter += 1
            item["fig_num"] = fig_counter
            if blk.image_asset and blk.image_asset in copied_imgs:
                item["image_web_url"] = f"../../images/{art.article_id}/{blk.image_asset}"
            else:
                item["image_web_url"] = ""
        current["blocks"].append(item)

    if not sections:
        sections.append(
            {
                "is_lead": True,
                "heading": None,
                "toc_label": "Essay",
                "blocks": [],
            }
        )
    return sections


def _group_catalog_by_date(catalog_articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = {}
    for a in catalog_articles:
        key = a.get("edition_date") or "Archive"
        buckets.setdefault(key, []).append(a)
    groups: list[dict[str, Any]] = []
    for date_key, items in buckets.items():
        groups.append(
            {
                "date": date_key,
                "date_display": date_key.replace("-", "."),
                "articles": items,
            }
        )
    return groups


def _make_jinja_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml", "j2"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _canonical_url(custom_domain: str, route: str) -> str:
    dom = (custom_domain or "").strip().rstrip("/")
    if not dom:
        return ""
    if not dom.startswith(("http://", "https://")):
        dom = f"https://{dom}"
    clean_route = route.lstrip("/")
    return f"{dom}/{clean_route}" if clean_route else f"{dom}/"


def build_static_site(
    settings: Settings,
    store: CorpusStore,
    out_dir: Path | None = None,
    *,
    include_drafts: bool = False,
) -> Path:
    """Build multi-path Swiss editorial static site with Strategy 3A progressive growth."""
    target = out_dir or settings.site_dist_dir
    data_out = target / "data"
    articles_out = data_out / "articles"
    pdfs_out = target / "pdfs"
    images_out = target / "images"

    target.mkdir(parents=True, exist_ok=True)
    # Clean stale generated route folders so unpublished items/demos never linger
    for stale in ("corpus", "lab", "notes", "about", "demos"):
        stale_path = target / stale
        if stale_path.exists():
            shutil.rmtree(stale_path)

    articles_out.mkdir(parents=True, exist_ok=True)
    pdfs_out.mkdir(parents=True, exist_ok=True)
    images_out.mkdir(parents=True, exist_ok=True)

    build_ver = str(int(time.time()))
    for asset_name in ("styles.css", "app.js", "favicon.svg", "favicon.ico", "apple-touch-icon.png"):
        src = ASSETS_DIR / asset_name
        if src.exists():
            shutil.copy2(src, target / asset_name)

    (target / ".nojekyll").write_text("", encoding="utf-8")
    (target / "_headers").write_text(CLOUDFLARE_HEADERS, encoding="utf-8")
    if settings.custom_domain.strip():
        (target / "CNAME").write_text(settings.custom_domain.strip() + "\n", encoding="utf-8")

    content: SiteContentBundle = load_site_content(settings, include_drafts=include_drafts)
    env = _make_jinja_env()
    contour_svg = _build_contour_svg()

    rows = store.list_articles()
    catalog_articles: list[dict[str, Any]] = []
    article_render_jobs: list[tuple[BilingualArticle, set[str], str, str]] = []

    for row in rows:
        art = store.load_article(row["article_id"])
        if not art:
            continue

        rm2_pdf_name = ""
        rm2_pdf_rel = ""
        if row.get("pdf_rm2_path") and Path(row["pdf_rm2_path"]).exists():
            src_pdf = Path(row["pdf_rm2_path"])
            shutil.copy2(src_pdf, pdfs_out / src_pdf.name)
            rm2_pdf_name = src_pdf.name
            rm2_pdf_rel = f"./pdfs/{src_pdf.name}"

        a4_pdf_name = ""
        a4_pdf_rel = ""
        if row.get("pdf_a4_path") and Path(row["pdf_a4_path"]).exists():
            src_pdf = Path(row["pdf_a4_path"])
            shutil.copy2(src_pdf, pdfs_out / src_pdf.name)
            a4_pdf_name = src_pdf.name
            a4_pdf_rel = f"./pdfs/{src_pdf.name}"

        art_img_src = store.article_dir(art) / "images"
        copied_imgs: set[str] = set()
        if art_img_src.exists():
            art_img_dst = images_out / art.article_id
            art_img_dst.mkdir(parents=True, exist_ok=True)
            for img_f in art_img_src.iterdir():
                if img_f.is_file() and img_f.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".webp"):
                    shutil.copy2(img_f, art_img_dst / img_f.name)
                    copied_imgs.add(img_f.name)

        detail_payload = art.model_dump(mode="json")
        fig_count = 0
        for blk in detail_payload.get("blocks") or []:
            if blk.get("type") == "image":
                fig_count += 1
                if blk.get("image_asset") in copied_imgs:
                    blk["image_web_url"] = f"./images/{art.article_id}/{blk['image_asset']}"
        detail_payload["track_label"] = TRACK_META[art.track]["label"]
        detail_payload["track_short"] = TRACK_META[art.track]["short"]
        detail_payload["rm2_status"] = row["rm2_status"]
        detail_payload["pdf_rm2_url"] = rm2_pdf_rel
        detail_payload["pdf_a4_url"] = a4_pdf_rel

        (articles_out / f"{art.article_id}.json").write_text(
            json.dumps(detail_payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        track_editorial = TRACK_EDITORIAL.get(art.track, TRACK_META[art.track]["short"])
        meta_line = _format_meta_line(art, fig_count)
        search_blob = " ".join(
            [
                art.title_orig,
                art.title_zh,
                art.author_name,
                art.source_platform,
                art.why_selected_zh,
                track_editorial,
            ]
        )

        catalog_articles.append(
            {
                "article_id": art.article_id,
                "edition_date": art.edition_date,
                "track": art.track,
                "track_label": TRACK_META[art.track]["label"],
                "track_short": TRACK_META[art.track]["short"],
                "track_editorial": track_editorial,
                "title_orig": art.title_orig,
                "title_zh": art.title_zh or art.title_orig,
                "source_platform": art.source_platform,
                "author_name": art.author_name,
                "author_handle": art.author_handle,
                "original_url": art.original_url,
                "canonical_url": art.canonical_url,
                "published_at": art.published_at,
                "source_lang": art.source_lang,
                "word_count": art.word_count,
                "reading_minutes": art.reading_minutes,
                "fig_count": fig_count,
                "meta_line": meta_line,
                "search_blob": search_blob,
                "engagement": art.engagement,
                "why_selected_zh": art.why_selected_zh,
                "tldr_zh": art.tldr_zh,
                "key_terms_count": len(art.key_terms),
                "rm2_status": row["rm2_status"],
                "pdf_rm2_url": rm2_pdf_rel,
                "pdf_a4_url": a4_pdf_rel,
                "detail_url": f"./data/articles/{art.article_id}.json",
                "reader_url": f"./corpus/{art.article_id}/",
            }
        )
        article_render_jobs.append((art, copied_imgs, rm2_pdf_name, a4_pdf_name))

    runner_ups = [r.model_dump(mode="json") for r in store.list_runner_ups()]
    stats = {
        "total": len(catalog_articles),
        "ai": sum(1 for a in catalog_articles if a["track"] == "ai"),
        "cogsci": sum(1 for a in catalog_articles if a["track"] == "cogsci"),
        "rm2_synced": sum(1 for a in catalog_articles if a["rm2_status"] == "synced"),
        "rm2_pending": sum(1 for a in catalog_articles if a["rm2_status"] != "synced"),
    }

    catalog = {
        "site_title": content.profile.brand_title,
        "site_subtitle": content.profile.hero_subtitle_zh,
        "custom_domain": settings.custom_domain,
        "generated_at": utc_now_iso(),
        "stats": stats,
        "articles": catalog_articles,
        "runner_ups": runner_ups,
        "sections": {
            "has_lab": content.has_lab,
            "has_notes": content.has_notes,
        },
    }
    (data_out / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    all_groups = _group_catalog_by_date(catalog_articles)
    home_groups = all_groups[:3]

    common_ctx = {
        "content": content,
        "build_ver": build_ver,
        "stats": stats,
        "hide_masthead": False,
        "hide_footer": False,
    }

    # 1. Home (/)
    home_html = env.get_template("home.html.j2").render(
        **common_ctx,
        base_prefix=".",
        nav_active="home",
        page_title=content.profile.brand_title,
        page_description=f"{content.profile.hero_subtitle_zh} · AI Agents · Cognition & Learning · Human-AI Synergy",
        canonical_page_url=_canonical_url(settings.custom_domain, ""),
        contour_svg=contour_svg,
        home_groups=home_groups,
    )
    (target / "index.html").write_text(home_html, encoding="utf-8")

    # 2. Corpus Archive (/corpus/)
    corpus_dir = target / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)
    corpus_index_html = env.get_template("corpus_index.html.j2").render(
        **common_ctx,
        base_prefix="..",
        nav_active="corpus",
        page_title=f"Corpus · {content.profile.brand_title}",
        page_description="每日海外慢思考双语精读归档 · AI & Systems × Cognition & Interfaces",
        canonical_page_url=_canonical_url(settings.custom_domain, "corpus/"),
        all_groups=all_groups,
        runner_ups=runner_ups,
    )
    (corpus_dir / "index.html").write_text(corpus_index_html, encoding="utf-8")

    # 3. Individual Pre-rendered Bilingual Essays (/corpus/<article_id>/)
    article_tpl = env.get_template("corpus_article.html.j2")
    for art, copied_imgs, rm2_pdf_name, a4_pdf_name in article_render_jobs:
        art_out_dir = corpus_dir / art.article_id
        art_out_dir.mkdir(parents=True, exist_ok=True)
        sections = _group_article_sections(art, copied_imgs)
        track_editorial = TRACK_EDITORIAL.get(art.track, TRACK_META[art.track]["short"])

        zhihu_titles = (
            list(art.zhihu_draft.title_candidates)
            if art.zhihu_draft and art.zhihu_draft.title_candidates
            else [art.title_zh or art.title_orig]
        )
        zhihu_default_title = zhihu_titles[0]
        zhihu_payload = {
            "article_id": art.article_id,
            "default_title": zhihu_default_title,
            "rich_html": art.zhihu_draft.rich_html if art.zhihu_draft else "",
            "markdown": art.zhihu_draft.markdown if art.zhihu_draft else "",
        }
        # Prevent embedded </script> inside rich_html from terminating the JSON script tag
        zhihu_json = json.dumps(zhihu_payload, ensure_ascii=False).replace("</", "<\\/")

        art_html = article_tpl.render(
            **{**common_ctx, "hide_masthead": True},
            base_prefix="../..",
            nav_active="corpus",
            og_type="article",
            page_title=f"{art.title_orig} · {content.profile.brand_title}",
            page_description=art.why_selected_zh or art.title_zh or art.title_orig,
            canonical_page_url=_canonical_url(settings.custom_domain, f"corpus/{art.article_id}/"),
            article=art,
            track_editorial=track_editorial,
            sections=sections,
            pdf_rm2_href=f"../../pdfs/{rm2_pdf_name}" if rm2_pdf_name else "",
            pdf_a4_href=f"../../pdfs/{a4_pdf_name}" if a4_pdf_name else "",
            zhihu_titles=zhihu_titles,
            zhihu_default_title=zhihu_default_title,
            zhihu_json=zhihu_json,
        )
        (art_out_dir / "index.html").write_text(art_html, encoding="utf-8")

    # 4. About (/about/)
    about_dir = target / "about"
    about_dir.mkdir(parents=True, exist_ok=True)
    about_html = env.get_template("about.html.j2").render(
        **common_ctx,
        base_prefix="..",
        nav_active="about",
        page_title=f"About · {content.profile.brand_title}",
        page_description=f"About {content.profile.author_name} and SlowCorpus independent research studio.",
        canonical_page_url=_canonical_url(settings.custom_domain, "about/"),
    )
    (about_dir / "index.html").write_text(about_html, encoding="utf-8")

    # 5. Conditional Lab (/lab/ & /lab/<slug>/ & allowed /demos/<slug>/) — Strategy 3A
    if content.has_lab:
        lab_dir = target / "lab"
        lab_dir.mkdir(parents=True, exist_ok=True)
        lab_index_html = env.get_template("lab_index.html.j2").render(
            **common_ctx,
            base_prefix="..",
            nav_active="lab",
            page_title=f"Lab · {content.profile.brand_title}",
            page_description="Independent research prototypes and interactive experiments.",
            canonical_page_url=_canonical_url(settings.custom_domain, "lab/"),
        )
        (lab_dir / "index.html").write_text(lab_index_html, encoding="utf-8")

        lab_detail_tpl = env.get_template("lab_detail.html.j2")
        for proj in content.projects:
            p_dir = lab_dir / proj.slug
            p_dir.mkdir(parents=True, exist_ok=True)
            p_html = lab_detail_tpl.render(
                **common_ctx,
                base_prefix="../..",
                nav_active="lab",
                og_type="article",
                page_title=f"{proj.title} · Lab · {content.profile.brand_title}",
                page_description=proj.summary or proj.subtitle_zh or proj.title,
                canonical_page_url=_canonical_url(settings.custom_domain, f"lab/{proj.slug}/"),
                project=proj,
            )
            (p_dir / "index.html").write_text(p_html, encoding="utf-8")

        # Copy ONLY demos explicitly linked by loaded Lab projects (zero draft demo leakage)
        if content.allowed_demo_slugs and settings.demos_dir.exists():
            demos_out = target / "demos"
            for slug in sorted(content.allowed_demo_slugs):
                src_demo = settings.demos_dir / slug
                if src_demo.is_dir():
                    shutil.copytree(src_demo, demos_out / slug, dirs_exist_ok=True)

    # 6. Conditional Notes (/notes/ & /notes/<slug>/) — Strategy 3A
    if content.has_notes:
        notes_dir = target / "notes"
        notes_dir.mkdir(parents=True, exist_ok=True)
        notes_index_html = env.get_template("notes_index.html.j2").render(
            **common_ctx,
            base_prefix="..",
            nav_active="notes",
            page_title=f"Notes · {content.profile.brand_title}",
            page_description="Original research notes and reflections.",
            canonical_page_url=_canonical_url(settings.custom_domain, "notes/"),
        )
        (notes_dir / "index.html").write_text(notes_index_html, encoding="utf-8")

        note_detail_tpl = env.get_template("note_detail.html.j2")
        for note in content.notes:
            n_dir = notes_dir / note.slug
            n_dir.mkdir(parents=True, exist_ok=True)
            n_html = note_detail_tpl.render(
                **common_ctx,
                base_prefix="../..",
                nav_active="notes",
                og_type="article",
                page_title=f"{note.title} · Notes · {content.profile.brand_title}",
                page_description=note.summary or note.title,
                canonical_page_url=_canonical_url(settings.custom_domain, f"notes/{note.slug}/"),
                note=note,
            )
            (n_dir / "index.html").write_text(n_html, encoding="utf-8")

    return target
