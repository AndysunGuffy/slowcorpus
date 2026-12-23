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


PALETTE_FALLBACK = ["#111827", "#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2"]


def _matrix_to_vegalite_spec(data: dict[str, Any]) -> dict[str, Any] | None:
    """Convert an OpenAI-style BubbleMatrix / shareOnly table payload into a crisp Vega-Lite Heatmap."""
    columns = data.get("columns") or []
    rows = data.get("rows") or []
    if not isinstance(columns, list) or not isinstance(rows, list) or not columns or not rows:
        return None

    records: list[dict[str, Any]] = []
    row_order: list[str] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        r_label = str(r.get("label") or "").strip()
        vals = r.get("values") or []
        if not r_label or not isinstance(vals, list):
            continue
        row_order.append(r_label)
        for idx, col_name in enumerate(columns):
            if idx >= len(vals):
                continue
            cell = vals[idx]
            share = cell.get("share") if isinstance(cell, dict) else cell
            try:
                num = float(share)
            except (TypeError, ValueError):
                continue
            records.append(
                {
                    "row": r_label,
                    "column": str(col_name),
                    "share": num,
                    "label": f"{int(round(num))}%",
                }
            )
    if not records:
        return None

    title = str(data.get("title") or "Matrix Heatmap").strip()
    row_title = str(data.get("rowHeaderLabel") or "Department").strip()
    col_title = str(data.get("columnHeaderLabel") or "Category").strip()
    return {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": title,
        "background": "#ffffff",
        "width": 520,
        "height": max(210, 44 * len(row_order)),
        "data": {"values": records},
        "encoding": {
            "x": {
                "field": "column",
                "type": "nominal",
                "sort": [str(c) for c in columns],
                "axis": {"title": col_title, "orient": "top", "labelAngle": -18, "labelLimit": 130},
            },
            "y": {
                "field": "row",
                "type": "nominal",
                "sort": row_order,
                "axis": {"title": row_title, "labelLimit": 160},
            },
        },
        "layer": [
            {
                "mark": {"type": "rect", "stroke": "#ffffff", "strokeWidth": 2},
                "encoding": {
                    "color": {
                        "field": "share",
                        "type": "quantitative",
                        "scale": {"scheme": "blues", "domain": [0, 80]},
                        "legend": {"orient": "bottom", "title": "Share of output tokens (%)"},
                    }
                },
            },
            {
                "mark": {"type": "text", "fontWeight": "bold", "fontSize": 12},
                "encoding": {
                    "text": {"field": "label", "type": "nominal"},
                    "color": {
                        "condition": {"test": "datum.share >= 42", "value": "#ffffff"},
                        "value": "#111827",
                    },
                },
            },
        ],
    }


def extract_nextjs_vegalite_specs(html: str) -> dict[str, dict[str, Any]]:
    """Extract Vega-Lite specs and matrix heatmap payloads embedded in Next.js __next_f RSC flight payloads."""
    if not html or ("vegaLiteSpec" not in html and "rowHeaderLabel" not in html):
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

    specs: dict[str, dict[str, Any]] = {}
    decoder = json.JSONDecoder()
    for m in re.finditer(r'\{"id":"([A-Za-z0-9_-]{8,40})","data":\{', full):
        chart_id = m.group(1)
        try:
            obj, _end = decoder.raw_decode(full, m.start())
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        data = obj.get("data")
        if not isinstance(data, dict):
            continue
        if isinstance(data.get("vegaLiteSpec"), dict):
            specs[chart_id] = data["vegaLiteSpec"]
        elif isinstance(data.get("columns"), list) and isinstance(data.get("rows"), list):
            mat_spec = _matrix_to_vegalite_spec(data)
            if mat_spec:
                specs[chart_id] = mat_spec
                title_key = str(data.get("title") or "").strip().lower()
                if title_key:
                    specs[f"title:{title_key}"] = mat_spec
    return specs


def _is_valid_css_color(s: str) -> bool:
    t = s.strip().lower()
    if t.startswith("#") and len(t) in (4, 7, 9):
        return True
    if t.startswith(("rgb(", "rgba(", "hsl(", "hsla(")):
        return True
    return t in {"black", "white", "red", "blue", "green", "gray", "grey", "orange", "purple", "teal", "navy"}


def _replace_theme_tokens(obj: Any) -> Any:
    if isinstance(obj, str):
        return THEME_COLOR_MAP.get(obj, obj)
    if isinstance(obj, list):
        return [_replace_theme_tokens(x) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k == "range" and isinstance(v, list) and v and all(isinstance(x, str) for x in v):
                fixed = []
                for idx, tok in enumerate(v):
                    mapped = THEME_COLOR_MAP.get(tok, tok)
                    if not _is_valid_css_color(mapped):
                        mapped = PALETTE_FALLBACK[idx % len(PALETTE_FALLBACK)]
                    fixed.append(mapped)
                out[k] = fixed
            else:
                out[k] = _replace_theme_tokens(v)
        return out
    return obj


def _fix_legend_positions(vl: dict[str, Any]) -> None:
    """Move color legends to top (unless explicitly bottom/null) so they never overlap right-edge endpoint labels."""
    def _walk_enc(enc: Any) -> None:
        if not isinstance(enc, dict):
            return
        color = enc.get("color")
        if isinstance(color, dict) and "legend" in color:
            leg = color["legend"]
            if isinstance(leg, dict) and leg.get("orient") != "bottom":
                leg["orient"] = "top"
                leg["title"] = None
        elif isinstance(color, dict) and "field" in color and "legend" not in color:
            color["legend"] = {"orient": "top", "title": None}

    _walk_enc(vl.get("encoding"))
    for layer in vl.get("layer") or []:
        if isinstance(layer, dict):
            _walk_enc(layer.get("encoding"))


def render_vegalite_to_png_bytes(spec: dict[str, Any]) -> bytes:
    """Compile a Vega-Lite specification into a crisp 2x white-background PNG via vl-convert."""
    import vl_convert as vlc

    vl = _replace_theme_tokens(copy.deepcopy(spec))
    _fix_legend_positions(vl)
    vl["background"] = "#ffffff"
    has_composite = any(k in vl for k in ("hconcat", "vconcat", "concat", "facet", "repeat"))
    if not has_composite:
        vl.setdefault("width", 560)
        vl.setdefault("height", 280)
    vl.setdefault("padding", {"left": 10, "top": 12, "right": 18, "bottom": 10})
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
    *,
    overwrite: bool = False,
) -> BilingualArticle:
    """Download/render all image/diagram blocks into art_dir/images/ and vault archive; prune invalid icons."""
    img_dir = art_dir / "images"
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
    vault_img_dir = settings.vault_pdf_dir / yyyy_mm / "images"

    if overwrite and img_dir.exists():
        shutil.rmtree(img_dir, ignore_errors=True)

    cleaned_blocks: list[BilingualBlock] = []
    fig_idx = 0

    for b in article.blocks:
        if b.type != "image":
            cleaned_blocks.append(b)
            continue

        # Reuse already materialized asset if present and not overwriting
        if (
            not overwrite
            and b.image_asset
            and (img_dir / b.image_asset).exists()
            and (img_dir / b.image_asset).stat().st_size > 0
        ):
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
