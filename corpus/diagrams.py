from __future__ import annotations

import base64
import copy
import io
import json
import re
import shutil
from pathlib import Path
from typing import Any

import httpx
from PIL import Image

from corpus.config import Settings
from corpus.schema import BilingualArticle, BilingualBlock


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

THEME_COLOR_MAP: dict[str, str] = {
    "theme1": "#111827",
    "theme2": "#2563eb",
    "theme3": "#64748b",
    "theme4": "#059669",
    "theme5": "#d97706",
    "theme6": "#dc2626",
    "theme7": "#7c3aed",
    "primary": "#111827",
    "secondary": "#4b5563",
    "muted": "#9ca3af",
}


def extract_nextjs_vegalite_specs(html: str) -> dict[str, dict[str, Any]]:
    """Extract self-contained Vega-Lite specs embedded in Next.js __next_f RSC flight payloads."""
    if not html or "vegaLiteSpec" not in html:
        return {}
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"((?:\\.|[^"\\])*)"\]\)', html)
    if not chunks:
        return {}
    parts: list[str] = []
    for c in chunks:
        try:
            parts.append(json.loads(f'"{c}"'))
        except Exception:
            continue
    full = "".join(parts)
    if "vegaLiteSpec" not in full:
        return {}

    specs: dict[str, dict[str, Any]] = {}
    decoder = json.JSONDecoder()
    for m in re.finditer(r'\{"id":"([A-Za-z0-9_-]{8,40})","data":\{', full):
        chart_id = m.group(1)
        try:
            obj, _end = decoder.raw_decode(full, m.start())
        except Exception:
            continue
        if isinstance(obj, dict):
            data = obj.get("data")
            if isinstance(data, dict) and isinstance(data.get("vegaLiteSpec"), dict):
                specs[chart_id] = data["vegaLiteSpec"]
    return specs


def _replace_theme_tokens(obj: Any) -> Any:
    if isinstance(obj, str):
        return THEME_COLOR_MAP.get(obj, obj)
    if isinstance(obj, list):
        return [_replace_theme_tokens(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _replace_theme_tokens(v) for k, v in obj.items()}
    return obj


def render_vegalite_to_png_bytes(spec: dict[str, Any]) -> bytes:
    """Compile a Vega-Lite specification into a crisp 2x white-background PNG via vl-convert."""
    import vl_convert as vlc

    vl = _replace_theme_tokens(copy.deepcopy(spec))
    vl["background"] = "#ffffff"
    has_composite = any(k in vl for k in ("hconcat", "vconcat", "concat", "facet", "repeat"))
    if not has_composite:
        vl.setdefault("width", 560)
        vl.setdefault("height", 280)
    vl.setdefault("padding", 12)
    return vlc.vegalite_to_png(vl, scale=2.0)


def render_svg_to_png_bytes(svg_text: str) -> bytes:
    import vl_convert as vlc

    return vlc.svg_to_png(svg_text, scale=2.0)


def normalize_image_bytes_to_png(raw_bytes: bytes) -> tuple[bytes, int, int] | None:
    """Validate dimensions, flatten alpha onto pure white for E-Ink, cap width at 1600px, output PNG."""
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img.load()
    except Exception:
        return None

    w, h = img.size
    if w < 90 or h < 50:
        return None

    # Composite transparent PNGs/WebPs onto pure white so dark line-art diagrams stay crisp on e-ink & dark themes
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba).convert("RGB")
    elif img.mode != "RGB":
        img = img.convert("RGB")

    if w > 1600:
        ratio = 1600.0 / float(w)
        new_h = max(1, int(round(h * ratio)))
        img = img.resize((1600, new_h), Image.Resampling.LANCZOS)
        w, h = img.size

    out = io.BytesIO()
    img.save(out, format="PNG", optimize=True)
    return out.getvalue(), w, h


def _download_image_bytes(url: str, settings: Settings) -> tuple[bytes, str] | None:
    if url.startswith("data:image/svg+xml;base64,"):
        b64 = url.split(",", 1)[1]
        return base64.b64decode(b64), "image/svg+xml"
    if url.startswith("data:image/"):
        b64 = url.split(",", 1)[1]
        return base64.b64decode(b64), "image/png"

    kwargs: dict[str, Any] = {
        "follow_redirects": True,
        "timeout": 30.0,
        "headers": {"User-Agent": USER_AGENT, "Accept": "image/png,image/jpeg,image/webp,image/svg+xml,*/*"},
    }
    if settings.effective_proxy:
        kwargs["proxy"] = settings.effective_proxy
    try:
        with httpx.Client(**kwargs) as client:
            resp = client.get(url)
            if resp.status_code < 400 and resp.content:
                ctype = (resp.headers.get("content-type") or "").lower()
                return resp.content, ctype
    except Exception:
        return None
    return None


def materialize_article_diagrams(
    article: BilingualArticle,
    art_dir: Path,
    settings: Settings,
) -> BilingualArticle:
    """Download/render all image/diagram blocks into art_dir/images/ and vault archive; prune invalid icons."""
    img_dir = art_dir / "images"
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
    vault_img_dir = settings.vault_pdf_dir / yyyy_mm / "images"

    cleaned_blocks: list[BilingualBlock] = []
    fig_idx = 0

    for b in article.blocks:
        if b.type != "image":
            cleaned_blocks.append(b)
            continue

        # Reuse already materialized asset if present
        if b.image_asset and (img_dir / b.image_asset).exists() and (img_dir / b.image_asset).stat().st_size > 0:
            fig_idx += 1
            vault_img_dir.mkdir(parents=True, exist_ok=True)
            vault_copy = vault_img_dir / f"{article.article_id}_{b.image_asset}"
            if not vault_copy.exists():
                shutil.copy2(img_dir / b.image_asset, vault_copy)
            b.vega_spec = None
            cleaned_blocks.append(b)
            continue

        raw_png: bytes | None = None
        try:
            if b.vega_spec:
                raw_png = render_vegalite_to_png_bytes(b.vega_spec)
            elif b.image_url:
                dl = _download_image_bytes(b.image_url, settings)
                if dl:
                    content, ctype = dl
                    if "svg" in ctype or b.image_url.lower().endswith(".svg") or content.lstrip().startswith(b"<svg"):
                        raw_png = render_svg_to_png_bytes(content.decode("utf-8", errors="ignore"))
                    else:
                        raw_png = content
        except Exception:
            raw_png = None

        if not raw_png:
            continue

        norm = normalize_image_bytes_to_png(raw_png)
        if not norm:
            continue

        png_bytes, w, h = norm
        fig_idx += 1
        fname = f"fig_{fig_idx:03d}.png"
        img_dir.mkdir(parents=True, exist_ok=True)
        vault_img_dir.mkdir(parents=True, exist_ok=True)

        out_path = img_dir / fname
        out_path.write_bytes(png_bytes)
        shutil.copy2(out_path, vault_img_dir / f"{article.article_id}_{fname}")

        b.image_asset = fname
        b.image_tall = (h / max(w, 1)) > 1.15
        b.vega_spec = None
        cleaned_blocks.append(b)

    article.blocks = cleaned_blocks
    return article
