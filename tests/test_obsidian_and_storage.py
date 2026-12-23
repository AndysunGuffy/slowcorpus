from __future__ import annotations

import json
from pathlib import Path

from corpus.config import load_settings
from corpus.obsidian_cms import (
    curated_note_stem,
    init_obsidian_vault,
    parse_curated_note_edits,
    refresh_glossary_and_moc,
    scan_obsidian_inbox,
    write_curated_bilingual_note,
    write_runner_ups_note,
)
from corpus.pipeline import process_and_persist_article, rebuild_article_from_obsidian, run_daily_ingest
from corpus.schema import BilingualArticle, BilingualBlock, KeyTermItem, RunnerUpCandidate
from corpus.storage import CorpusStore


def _sample_article() -> BilingualArticle:
    return BilingualArticle(
        article_id="20261223-ai-building-effective-agents-abc123",
        edition_date="2026-12-23",
        track="ai",
        title_orig="Building effective agents",
        title_zh="构建高效的智能体系统",
        source_platform="Anthropic Engineering (via X)",
        author_name="Erik Schluntz & Barry Zhang",
        author_handle="@AnthropicAI",
        original_url="https://x.com/AnthropicAI/status/123456",
        canonical_url="https://www.anthropic.com/engineering/building-effective-agents?utm_source=x",
        published_at="2026-12-20",
        source_lang="en",
        word_count=1500,
        reading_minutes=7,
        why_selected_zh="一线 Agent 架构师的系统工程复盘，强调简单可组合模式而非过度封装框架。",
        tldr_zh=["优先采用简单可组合的工作流", "清晰区分 Workflow 与自主 Agent", "工具接口设计决定系统上限"],
        blocks=[
            BilingualBlock(id="h001", type="heading", level=2, orig="Core Principles", zh="核心原则"),
            BilingualBlock(
                id="p002",
                type="paragraph",
                orig="The most successful implementations were not using complex frameworks.",
                zh="最成功的落地实践往往并没有依赖复杂的编排框架。",
                is_highlight=True,
            ),
            BilingualBlock(id="c003", type="code", code_lang="python", orig="def run_step(x): return x", zh="单步执行示例"),
        ],
        key_terms=[
            KeyTermItem(
                term_orig="Agent-Computer Interface (ACI)",
                term_zh="智能体-计算机接口",
                explanation_zh="专为大模型设计的工具与文档交互界面。",
                example_orig="Invest as much effort in ACI as in HCI.",
            )
        ],
    )


def test_obsidian_inbox_and_rebuild_preserves_user_notes(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)
    init_obsidian_vault(settings)

    assert (settings.vault_dir / ".obsidian" / "app.json").exists()
    assert (settings.archive_dir / "模板" / "手动投递文章卡片模板.md").exists()

    art = _sample_article()
    done = process_and_persist_article(art, settings, store, skip_translate=True, skip_pdf=True)

    # URL normalization & deduplication
    assert store.has_url("https://www.anthropic.com/engineering/building-effective-agents")
    assert settings.seen_urls_path.exists()
    assert "anthropic.com/engineering/building-effective-agents" in settings.seen_urls_path.read_text(encoding="utf-8")

    # User edits Chinese translation and adds personal notes inside Obsidian
    row = store.get_article_row(done.article_id)
    assert row is not None
    md_path = Path(row["md_path"])
    assert md_path.exists()

    original_md = md_path.read_text(encoding="utf-8")
    edited_md = original_md.replace(
        "最成功的落地实践往往并没有依赖复杂的编排框架。",
        "最成功的工程落地通常克制地避开了沉重框架。",
    ).replace(
        "在这里写下你的思考、延伸问题或批注；执行 `corpus rebuild` 时本区块内容会被完整保留。",
        "我的亲身批注：rM2 和 Agent 工具设计都要极简。",
    )
    md_path.write_text(edited_md, encoding="utf-8")

    rebuilt = rebuild_article_from_obsidian(done.article_id, settings, store, skip_pdf=True)
    assert rebuilt.blocks[1].zh == "最成功的工程落地通常克制地避开了沉重框架。"
    # Personal notes preserved after rebuild
    assert "我的亲身批注：rM2 和 Agent 工具设计都要极简。" in md_path.read_text(encoding="utf-8")

    moc, glossary = refresh_glossary_and_moc(settings, store)
    assert curated_note_stem(rebuilt) in moc.read_text(encoding="utf-8")
    assert "Agent-Computer Interface" in glossary.read_text(encoding="utf-8")


def test_runner_up_checkbox_promotion_in_obsidian(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)
    init_obsidian_vault(settings)

    ru = RunnerUpCandidate(
        edition_date="2026-12-23",
        track="cogsci",
        title="Evergreen Notes",
        source_platform="Andy Matuschak",
        author_name="Andy Matuschak",
        original_url="https://notes.andymatuschak.org/Evergreen_notes",
        canonical_url="https://notes.andymatuschak.org/Evergreen_notes",
        reason_short_zh="常青笔记方法论经典原文",
    )
    store.save_runner_ups([ru])
    note_path = write_runner_ups_note(settings, "2026-12-23", [ru], store=store)
    assert note_path is not None

    # Unchecked initially
    scanned_before = scan_obsidian_inbox(settings)
    assert len(scanned_before["checked_runner_ups"]) == 0

    # User checks [x] in Obsidian
    note_path.write_text(note_path.read_text(encoding="utf-8").replace("- [ ]", "- [x]"), encoding="utf-8")
    scanned_after = scan_obsidian_inbox(settings)
    assert len(scanned_after["checked_runner_ups"]) == 1
    assert scanned_after["checked_runner_ups"][0][1]["canonical_url"] == "https://notes.andymatuschak.org/Evergreen_notes"
    assert scanned_after["checked_runner_ups"][0][1]["track"] == "cogsci"


def test_daily_json_inbox_ingest_and_dedup(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)
    init_obsidian_vault(settings)

    day_dir = settings.inbox_dir / "2026-12-23"
    day_dir.mkdir(parents=True, exist_ok=True)
    art = _sample_article()
    payload = {
        "edition_date": "2026-12-23",
        "winners": [art.model_dump(mode="json")],
        "runner_ups": [],
    }
    (day_dir / "daily_selection.json").write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    res1 = run_daily_ingest(settings, store, sync_rm2=False, skip_translate=True, skip_pdf=True)
    assert len(res1["ingested_ids"]) == 1

    res2 = run_daily_ingest(settings, store, sync_rm2=False, skip_translate=True, skip_pdf=True)
    assert len(res2["ingested_ids"]) == 0
    assert len(res2["skipped_urls"]) == 1


def test_stateless_cloud_vm_to_mac_disk_sync(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    store1 = CorpusStore(settings)
    init_obsidian_vault(settings)

    art = _sample_article()
    done = process_and_persist_article(art, settings, store1, skip_translate=True, skip_pdf=True)
    ru = RunnerUpCandidate(
        edition_date="2026-12-23",
        track="cogsci",
        title="Tools for Thought",
        source_platform="Numinous",
        author_name="Andy Matuschak",
        original_url="https://numinous.productions/ttft/",
        canonical_url="https://numinous.productions/ttft/",
        reason_short_zh="经典思维工具长文",
    )
    store1.save_runner_ups([ru])
    assert store1.runner_ups_ledger_path.exists()

    # Delete local SQLite DB to simulate a fresh Cloud VM git clone or a fresh Mac git pull
    settings.db_path.unlink()
    store2 = CorpusStore(settings)
    rows = store2.list_articles()
    assert len(rows) == 1
    assert rows[0]["article_id"] == done.article_id
    assert rows[0]["rm2_status"] == "pending"
    assert len(store2.list_runner_ups()) == 1
