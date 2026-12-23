from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any

from corpus.config import Settings
from corpus.schema import TRACK_META, utc_now_iso
from corpus.storage import CorpusStore


WEB_ASSETS_DIR = Path(__file__).resolve().parent / "web_assets"

CLOUDFLARE_HEADERS = """/*
  X-Frame-Options: SAMEORIGIN
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin

/index.html
  Cache-Control: public, max-age=0, must-revalidate

/app.js
  Cache-Control: public, max-age=0, must-revalidate

/styles.css
  Cache-Control: public, max-age=0, must-revalidate

/data/*
  Cache-Control: public, max-age=60

/pdfs/*
  Cache-Control: public, max-age=86400

/images/*
  Cache-Control: public, max-age=86400
"""


def build_static_site(
    settings: Settings,
    store: CorpusStore,
    out_dir: Path | None = None,
) -> Path:
    """Export pure static Web Reader site (strictly relative paths for Cloudflare Pages & GitHub Pages)."""
    target = out_dir or settings.site_dist_dir
    data_out = target / "data"
    articles_out = data_out / "articles"
    pdfs_out = target / "pdfs"
    images_out = target / "images"

    target.mkdir(parents=True, exist_ok=True)
    articles_out.mkdir(parents=True, exist_ok=True)
    pdfs_out.mkdir(parents=True, exist_ok=True)
    images_out.mkdir(parents=True, exist_ok=True)

    # Copy static frontend assets and stamp cache-busting build version on CSS/JS
    build_ver = str(int(time.time()))
    if WEB_ASSETS_DIR.exists():
        for src in WEB_ASSETS_DIR.iterdir():
            if src.is_file():
                dst = target / src.name
                shutil.copy2(src, dst)
                if src.name == "index.html":
                    html_txt = dst.read_text(encoding="utf-8")
                    html_txt = html_txt.replace('./styles.css"', f'./styles.css?v={build_ver}"')
                    html_txt = html_txt.replace('./app.js"', f'./app.js?v={build_ver}"')
                    dst.write_text(html_txt, encoding="utf-8")

    # Deployment metadata files for GitHub Pages & Cloudflare Pages
    (target / ".nojekyll").write_text("", encoding="utf-8")
    (target / "_headers").write_text(CLOUDFLARE_HEADERS, encoding="utf-8")
    if settings.custom_domain.strip():
        (target / "CNAME").write_text(settings.custom_domain.strip() + "\n", encoding="utf-8")

    rows = store.list_articles()
    catalog_articles: list[dict[str, Any]] = []

    for row in rows:
        art = store.load_article(row["article_id"])
        if not art:
            continue

        rm2_pdf_rel = ""
        if row.get("pdf_rm2_path") and Path(row["pdf_rm2_path"]).exists():
            src_pdf = Path(row["pdf_rm2_path"])
            shutil.copy2(src_pdf, pdfs_out / src_pdf.name)
            rm2_pdf_rel = f"./pdfs/{src_pdf.name}"

        a4_pdf_rel = ""
        if row.get("pdf_a4_path") and Path(row["pdf_a4_path"]).exists():
            src_pdf = Path(row["pdf_a4_path"])
            shutil.copy2(src_pdf, pdfs_out / src_pdf.name)
            a4_pdf_rel = f"./pdfs/{src_pdf.name}"

        # Copy article diagram images into site_dist/images/<article_id>/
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
        for blk in detail_payload.get("blocks") or []:
            if blk.get("type") == "image" and blk.get("image_asset") in copied_imgs:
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

        catalog_articles.append(
            {
                "article_id": art.article_id,
                "edition_date": art.edition_date,
                "track": art.track,
                "track_label": TRACK_META[art.track]["label"],
                "track_short": TRACK_META[art.track]["short"],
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
                "engagement": art.engagement,
                "why_selected_zh": art.why_selected_zh,
                "tldr_zh": art.tldr_zh,
                "key_terms_count": len(art.key_terms),
                "rm2_status": row["rm2_status"],
                "pdf_rm2_url": rm2_pdf_rel,
                "pdf_a4_url": a4_pdf_rel,
                "detail_url": f"./data/articles/{art.article_id}.json",
            }
        )

    runner_ups = [r.model_dump(mode="json") for r in store.list_runner_ups()]

    catalog = {
        "site_title": settings.site_title,
        "site_subtitle": settings.site_subtitle,
        "custom_domain": settings.custom_domain,
        "generated_at": utc_now_iso(),
        "stats": {
            "total": len(catalog_articles),
            "ai": sum(1 for a in catalog_articles if a["track"] == "ai"),
            "cogsci": sum(1 for a in catalog_articles if a["track"] == "cogsci"),
            "rm2_synced": sum(1 for a in catalog_articles if a["rm2_status"] == "synced"),
            "rm2_pending": sum(1 for a in catalog_articles if a["rm2_status"] != "synced"),
        },
        "articles": catalog_articles,
        "runner_ups": runner_ups,
    }
    (data_out / "catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return target
