from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

import qrcode
import typst

from corpus.config import Settings
from corpus.schema import BilingualArticle
from corpus.tables import parse_markdown_table


TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


def _write_qr_png(url: str, out_path: Path) -> bool:
    if not url:
        return False
    qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=5, border=1)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(out_path)
    return True


def _font_paths(settings: Settings) -> list[str]:
    candidates = [
        settings.font_path.parent,
        Path("/System/Library/Fonts"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
    ]
    return [str(p) for p in candidates if p.exists()]


def _pack_typst_block(b: Any, available_images: set[str]) -> dict[str, Any]:
    t_en = parse_markdown_table(b.orig) if (b.type == "table" or b.type in ("code", "paragraph")) else None
    is_table = t_en is not None
    table_cols = 0
    table_headers: list[dict[str, str]] = []
    table_rows: list[list[dict[str, str]]] = []
    if t_en is not None:
        t_zh = parse_markdown_table(b.zh or "") if (b.zh or "").strip() else None
        paired = (
            t_zh is not None
            and len(t_zh.headers) == len(t_en.headers)
            and len(t_zh.rows) == len(t_en.rows)
        )
        table_cols = len(t_en.headers)
        for idx, en_h in enumerate(t_en.headers):
            zh_h = t_zh.headers[idx] if paired and t_zh is not None else ""
            table_headers.append({"en": en_h, "zh": zh_h if zh_h != en_h else ""})
        for r_idx, en_r in enumerate(t_en.rows):
            zh_r = t_zh.rows[r_idx] if paired and t_zh is not None else [""] * table_cols
            row_items = []
            for c_idx, en_c in enumerate(en_r):
                zh_c = zh_r[c_idx]
                row_items.append({"en": en_c, "zh": zh_c if zh_c != en_c else ""})
            table_rows.append(row_items)

    return {
        "id": b.id,
        "type": "table" if is_table else b.type,
        "is_table": is_table,
        "table_cols": table_cols,
        "table_headers": table_headers,
        "table_rows": table_rows,
        "orig": b.orig,
        "zh": b.zh or "",
        "image_rel": (
            f"images/{b.image_asset}"
            if (b.type == "image" and b.image_asset and b.image_asset in available_images)
            else ""
        ),
        "image_tall": bool(b.image_tall),
    }


def _build_typst_payload(article: BilingualArticle, has_qr: bool, available_images: set[str]) -> dict[str, Any]:
    handle = f" ({article.author_handle})" if article.author_handle else ""
    return {
        "article_id": article.article_id,
        "edition_date": article.edition_date,
        "track": article.track,
        "track_label": article.track_label,
        "track_short": article.track_short,
        "title_orig": article.title_orig,
        "title_zh": article.title_zh or article.title_orig,
        "source_platform": article.source_platform,
        "author_display": f"{article.author_name}{handle}",
        "published_at": article.published_at or "见原文",
        "source_lang_upper": (article.source_lang or "en").upper(),
        "lang_pair": f"{(article.source_lang or 'en').upper()} ↔ 中文",
        "word_count": article.word_count,
        "reading_minutes": article.reading_minutes,
        "canonical_url": article.canonical_url or article.original_url,
        "why_selected_zh": article.why_selected_zh or "今日赛道严选高密度深度长文。",
        "tldr_zh": list(article.tldr_zh or []),
        "has_qr": has_qr,
        "blocks": [_pack_typst_block(b, available_images) for b in article.blocks],
        "key_terms": [
            {
                "term_orig": kt.term_orig,
                "term_zh": kt.term_zh,
                "explanation_zh": kt.explanation_zh,
                "example_orig": kt.example_orig or "",
            }
            for kt in article.key_terms
        ],
    }


def _stage_typst_dir(
    article: BilingualArticle,
    tmp_dir: Path,
    template_name: str,
    images_src_dir: Path | None = None,
) -> Path:
    qr_ok = _write_qr_png(article.canonical_url or article.original_url, tmp_dir / "qr.png")
    available_images: set[str] = set()
    if images_src_dir and images_src_dir.exists():
        dst_img_dir = tmp_dir / "images"
        dst_img_dir.mkdir(parents=True, exist_ok=True)
        for img_file in images_src_dir.iterdir():
            if img_file.is_file() and img_file.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg"):
                shutil.copy2(img_file, dst_img_dir / img_file.name)
                available_images.add(img_file.name)
    payload = _build_typst_payload(article, has_qr=qr_ok, available_images=available_images)
    (tmp_dir / "article.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    typ_dst = tmp_dir / template_name
    shutil.copy2(TEMPLATES_DIR / template_name, typ_dst)
    return typ_dst


def render_bilingual_pdfs(
    article: BilingualArticle,
    settings: Settings,
    out_dir: Path,
    *,
    copy_to_vault: bool = True,
) -> tuple[Path, Path]:
    """Render both rM2 10.3-inch E-Ink PDF (157x209mm) and Desktop A4 Dual-Column PDF via Typst."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rm2_pdf = out_dir / f"{article.article_id}-rm2.pdf"
    a4_pdf = out_dir / f"{article.article_id}-a4.pdf"
    fonts = _font_paths(settings)
    images_src = out_dir / "images"
    if not images_src.exists():
        yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
        alt_src = settings.articles_dir / yyyy_mm / article.article_id / "images"
        if alt_src.exists():
            images_src = alt_src

    with tempfile.TemporaryDirectory(prefix="corpus_typst_") as tmp:
        tmp_dir = Path(tmp)
        rm2_typ = _stage_typst_dir(article, tmp_dir, "pdf_rm2.typ", images_src_dir=images_src)
        typst.compile(input=str(rm2_typ), output=str(rm2_pdf), font_paths=fonts)

        a4_typ = _stage_typst_dir(article, tmp_dir, "pdf_a4.typ", images_src_dir=images_src)
        typst.compile(input=str(a4_typ), output=str(a4_pdf), font_paths=fonts)

    if copy_to_vault:
        yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
        vault_pdf_month = settings.vault_pdf_dir / yyyy_mm
        vault_pdf_month.mkdir(parents=True, exist_ok=True)
        shutil.copy2(rm2_pdf, vault_pdf_month / rm2_pdf.name)
        shutil.copy2(a4_pdf, vault_pdf_month / a4_pdf.name)

    return rm2_pdf, a4_pdf


def render_rm2_preview_png(
    article: BilingualArticle,
    settings: Settings,
    out_png: Path,
    *,
    ppi: float = 144.0,
) -> Path:
    """Render page 1 of the rM2 157x209mm E-Ink PDF as a crisp PNG preview."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fonts = _font_paths(settings)
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
    images_src = settings.articles_dir / yyyy_mm / article.article_id / "images"
    with tempfile.TemporaryDirectory(prefix="corpus_typst_png_") as tmp:
        tmp_dir = Path(tmp)
        rm2_typ = _stage_typst_dir(article, tmp_dir, "pdf_rm2.typ", images_src_dir=images_src)
        pages = typst.compile(input=str(rm2_typ), format="png", ppi=ppi, font_paths=fonts)
        if isinstance(pages, list) and pages:
            out_png.write_bytes(pages[0])
        elif isinstance(pages, (bytes, bytearray)):
            out_png.write_bytes(bytes(pages))
        else:
            raise RuntimeError("Typst PNG preview returned empty output")
    return out_png
