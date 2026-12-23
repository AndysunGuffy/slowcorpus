from __future__ import annotations

import json
from pathlib import Path

from corpus.config import load_settings
from corpus.rm2_sync import build_xochitl_bundle, sync_pending_to_rm2
from corpus.schema import BilingualArticle, BilingualBlock
from corpus.storage import CorpusStore


def test_xochitl_bundle_idempotency_and_ink_preservation(tmp_path: Path):
    art = BilingualArticle(
        article_id="20261223-ai-test-999999",
        edition_date="2026-12-23",
        track="ai",
        title_orig="Effective Agents",
        title_zh="构建高效智能体",
        original_url="https://example.com/effective-agents",
        canonical_url="https://example.com/effective-agents",
        blocks=[BilingualBlock(id="p001", type="paragraph", orig="Hello", zh="你好")],
    )
    fake_pdf = tmp_path / "sample.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4\n%fake\n")

    xochitl_dir = tmp_path / "xochitl"
    b1 = build_xochitl_bundle(art, fake_pdf, xochitl_dir, root_folder_name="海外精读 · Bilingual")
    assert not b1["skipped_existing"]

    root_meta = json.loads((xochitl_dir / f"{b1['root_uuid']}.metadata").read_text(encoding="utf-8"))
    month_meta = json.loads((xochitl_dir / f"{b1['month_uuid']}.metadata").read_text(encoding="utf-8"))
    doc_meta = json.loads((xochitl_dir / f"{b1['doc_uuid']}.metadata").read_text(encoding="utf-8"))

    assert root_meta["visibleName"] == "海外精读 · Bilingual"
    assert root_meta["type"] == "CollectionType"
    assert month_meta["visibleName"] == "2026-12"
    assert month_meta["parent"] == b1["root_uuid"]
    assert doc_meta["visibleName"] == "[12-23 · AI] 构建高效智能体"
    assert doc_meta["parent"] == b1["month_uuid"]

    # Simulate user handwriting .rm layer on reMarkable 2
    ink_dir = xochitl_dir / b1["doc_uuid"]
    ink_dir.mkdir(parents=True, exist_ok=True)
    ink_file = ink_dir / "page0.rm"
    ink_file.write_bytes(b"REMARKABLE_INK_STROKES")

    # Second run must skip overwrite and preserve user's .rm layer
    b2 = build_xochitl_bundle(art, fake_pdf, xochitl_dir, root_folder_name="海外精读 · Bilingual")
    assert b2["skipped_existing"] is True
    assert ink_file.read_bytes() == b"REMARKABLE_INK_STROKES"


def test_offline_rm2_keeps_pending_queue(tmp_path: Path, monkeypatch):
    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)

    art = BilingualArticle(
        article_id="20261223-ai-offline-123456",
        edition_date="2026-12-23",
        track="ai",
        title_orig="Offline Queue Test",
        title_zh="离线队列测试",
        original_url="https://example.com/offline",
        canonical_url="https://example.com/offline",
        blocks=[BilingualBlock(id="p001", type="paragraph", orig="Hello", zh="你好")],
    )
    fake_pdf = tmp_path / "offline-rm2.pdf"
    fake_pdf.write_bytes(b"%PDF-1.4\n")
    store.save_article(art, pdf_rm2_path=fake_pdf)

    monkeypatch.setattr("corpus.rm2_sync.probe_rm2_host", lambda _cfg: None)
    report = sync_pending_to_rm2(settings, store)
    assert report.online is False
    assert art.article_id in report.pending_ids
    assert store.get_article_row(art.article_id)["rm2_status"] == "pending"
