from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from corpus.config import Settings
from corpus.schema import BilingualArticle, make_rm2_uuid
from corpus.storage import CorpusStore


XOCHITL_REMOTE_DIR = "/home/root/.local/share/remarkable/xochitl"
SSH_BASE_OPTS = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=3", "-o", "StrictHostKeyChecking=accept-new"]


@dataclass
class RM2SyncReport:
    online: bool
    host: str | None = None
    synced_ids: list[str] = field(default_factory=list)
    skipped_existing_ids: list[str] = field(default_factory=list)
    pending_ids: list[str] = field(default_factory=list)
    failed: dict[str, str] = field(default_factory=dict)
    reload_status: str = "not_needed"


def root_folder_uuid() -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, "bilingual-corpus.rm2.root"))


def month_folder_uuid(yyyy_mm: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"bilingual-corpus.rm2.month.{yyyy_mm}"))


def _now_epoch_ms() -> str:
    return str(int(time.time() * 1000))


def _collection_metadata(visible_name: str, parent: str = "") -> dict[str, Any]:
    return {
        "deleted": False,
        "lastModified": _now_epoch_ms(),
        "lastOpened": "",
        "lastOpenedPage": 0,
        "metadatamodified": False,
        "modified": False,
        "parent": parent,
        "pinned": False,
        "synced": False,
        "type": "CollectionType",
        "version": 0,
        "visibleName": visible_name,
    }


def _document_metadata(visible_name: str, parent: str) -> dict[str, Any]:
    return {
        "deleted": False,
        "lastModified": _now_epoch_ms(),
        "lastOpened": "",
        "lastOpenedPage": 0,
        "metadatamodified": False,
        "modified": False,
        "parent": parent,
        "pinned": False,
        "synced": False,
        "type": "DocumentType",
        "version": 0,
        "visibleName": visible_name,
    }


def _pdf_content_json() -> dict[str, Any]:
    return {
        "coverPageNumber": 0,
        "documentMetadata": {},
        "extraMetadata": {},
        "fileType": "pdf",
        "fontName": "",
        "formatVersion": 1,
        "lineHeight": -1,
        "margins": 125,
        "orientation": "portrait",
        "pageCount": 0,
        "pages": [],
        "textAlignment": "justify",
        "textScale": 1,
    }


def build_xochitl_bundle(
    article: BilingualArticle,
    pdf_path: Path,
    dest_dir: Path,
    *,
    root_folder_name: str = "海外精读 · Bilingual",
    force: bool = False,
) -> dict[str, Any]:
    """Build deterministic xochitl folder + PDF document metadata files in dest_dir.

    Preserves any existing <doc_uuid>/ handwriting (.rm) layers and skips overwriting
    existing <doc_uuid>.pdf unless force=True.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"

    root_id = root_folder_uuid()
    month_id = month_folder_uuid(yyyy_mm)
    doc_id = make_rm2_uuid(article.canonical_url)

    written_files: list[Path] = []

    # 1. Root folder collection
    root_meta = dest_dir / f"{root_id}.metadata"
    root_content = dest_dir / f"{root_id}.content"
    if not root_meta.exists():
        root_meta.write_text(json.dumps(_collection_metadata(root_folder_name, ""), ensure_ascii=False, indent=2), encoding="utf-8")
        root_content.write_text("{}", encoding="utf-8")
        written_files.extend([root_meta, root_content])

    # 2. Month subfolder collection
    month_meta = dest_dir / f"{month_id}.metadata"
    month_content = dest_dir / f"{month_id}.content"
    if not month_meta.exists():
        month_meta.write_text(json.dumps(_collection_metadata(yyyy_mm, root_id), ensure_ascii=False, indent=2), encoding="utf-8")
        month_content.write_text("{}", encoding="utf-8")
        written_files.extend([month_meta, month_content])

    # 3. Document files (idempotent; never touch <doc_id>/ .rm ink directory)
    doc_pdf = dest_dir / f"{doc_id}.pdf"
    doc_meta = dest_dir / f"{doc_id}.metadata"
    doc_content = dest_dir / f"{doc_id}.content"
    doc_pagedata = dest_dir / f"{doc_id}.pagedata"

    if doc_pdf.exists() and not force:
        return {
            "root_uuid": root_id,
            "month_uuid": month_id,
            "doc_uuid": doc_id,
            "skipped_existing": True,
            "files": written_files,
        }

    shutil.copy2(pdf_path, doc_pdf)
    doc_meta.write_text(
        json.dumps(_document_metadata(article.rm2_visible_name, month_id), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    doc_content.write_text(json.dumps(_pdf_content_json(), ensure_ascii=False, indent=2), encoding="utf-8")
    doc_pagedata.write_text("", encoding="utf-8")
    written_files.extend([doc_pdf, doc_meta, doc_content, doc_pagedata])

    return {
        "root_uuid": root_id,
        "month_uuid": month_id,
        "doc_uuid": doc_id,
        "skipped_existing": False,
        "files": written_files,
    }


def probe_rm2_host(settings: Settings) -> str | None:
    """Probe configured Wi-Fi and USB SSH targets for an online reMarkable 2."""
    candidates = [h.strip() for h in (settings.rm2_wifi_host, settings.rm2_usb_host) if h and h.strip()]
    for host in candidates:
        try:
            proc = subprocess.run(
                ["ssh", *SSH_BASE_OPTS, host, "cat /sys/devices/soc0/machine 2>/dev/null || echo unknown"],
                capture_output=True,
                text=True,
                timeout=6,
            )
            if proc.returncode == 0 and "reMarkable 2" in proc.stdout:
                return host
        except Exception:
            continue
    return None


def _remote_file_size(host: str, remote_path: str) -> int | None:
    proc = subprocess.run(
        ["ssh", *SSH_BASE_OPTS, host, f"stat -c%s '{remote_path}' 2>/dev/null || echo -1"],
        capture_output=True,
        text=True,
        timeout=6,
    )
    if proc.returncode != 0:
        return None
    try:
        val = int(proc.stdout.strip())
        return val if val >= 0 else None
    except ValueError:
        return None


def _ensure_remote_cjk_ui_font(host: str) -> None:
    """Link existing LXGW WenKai font on /home into ~/.local/share/fonts so xochitl displays Chinese names cleanly."""
    cmd = (
        "if [ -f /home/root/xovi/exthome/appload/riddle/cjk.ttf ] && "
        "[ ! -e /home/root/.local/share/fonts/LXGWWenKai.ttf ]; then "
        "mkdir -p /home/root/.local/share/fonts && "
        "ln -sf /home/root/xovi/exthome/appload/riddle/cjk.ttf /home/root/.local/share/fonts/LXGWWenKai.ttf && "
        "fc-cache -f /home/root/.local/share/fonts >/dev/null 2>&1 || true; fi"
    )
    subprocess.run(["ssh", *SSH_BASE_OPTS, host, cmd], capture_output=True, text=True, timeout=15)


def _xovi_safe_reload(host: str) -> str:
    """Safely reload xochitl without disrupting active AppLoad apps or unhooking XOVI."""
    cmd = (
        "if pidof riddle paper-tutor >/dev/null 2>&1; then "
        "echo DEFERRED_APPLOAD_ACTIVE; "
        "elif [ -S /tmp/qtfb.sock ] && [ -x /home/root/xovi/start ]; then "
        "/home/root/xovi/start >/dev/null 2>&1 && echo RELOADED_VIA_XOVI; "
        "else systemctl restart xochitl && echo RELOADED_STOCK; fi"
    )
    proc = subprocess.run(
        ["ssh", *SSH_BASE_OPTS, host, cmd],
        capture_output=True,
        text=True,
        timeout=25,
    )
    return (proc.stdout or proc.stderr or "reload_unknown").strip()


def sync_pending_to_rm2(
    settings: Settings,
    store: CorpusStore,
    *,
    force: bool = False,
) -> RM2SyncReport:
    """Upload all pending rM2 PDFs via Dropbear-compatible scp -O directly to /home/root/.../xochitl."""
    pending_rows = store.list_pending_rm2() if not force else store.list_articles()
    pending_rows = [r for r in pending_rows if r.get("pdf_rm2_path") and Path(r["pdf_rm2_path"]).exists()]

    if not pending_rows:
        return RM2SyncReport(online=False, reload_status="nothing_pending")

    host = probe_rm2_host(settings)
    if not host:
        return RM2SyncReport(
            online=False,
            pending_ids=[r["article_id"] for r in pending_rows],
            reload_status="device_offline_queued",
        )

    report = RM2SyncReport(online=True, host=host)
    _ensure_remote_cjk_ui_font(host)
    uploaded_any = False

    with tempfile.TemporaryDirectory(prefix="rm2_stage_") as tmp:
        stage_dir = Path(tmp)
        for row in pending_rows:
            art = store.load_article(row["article_id"])
            if not art:
                continue
            pdf_path = Path(row["pdf_rm2_path"])
            doc_id = make_rm2_uuid(art.canonical_url)

            local_size = pdf_path.stat().st_size
            remote_size = None if force else _remote_file_size(host, f"{XOCHITL_REMOTE_DIR}/{doc_id}.pdf")
            if not force and remote_size == local_size:
                store.update_rm2_status(art.article_id, "synced")
                report.skipped_existing_ids.append(art.article_id)
                continue

            bundle = build_xochitl_bundle(
                art,
                pdf_path,
                stage_dir,
                root_folder_name=settings.rm2_root_folder,
                force=True,
            )
            files_to_push = [str(f) for f in bundle["files"]]
            try:
                proc = subprocess.run(
                    ["scp", "-O", *SSH_BASE_OPTS, *files_to_push, f"{host}:{XOCHITL_REMOTE_DIR}/"],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                if proc.returncode != 0:
                    err = (proc.stderr or proc.stdout or f"scp exited {proc.returncode}").strip()
                    store.update_rm2_status(art.article_id, "failed", error=err)
                    report.failed[art.article_id] = err
                else:
                    store.update_rm2_status(art.article_id, "synced")
                    report.synced_ids.append(art.article_id)
                    uploaded_any = True
            except Exception as exc:
                store.update_rm2_status(art.article_id, "failed", error=str(exc))
                report.failed[art.article_id] = str(exc)

    if uploaded_any:
        report.reload_status = _xovi_safe_reload(host)
    return report
