from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from corpus.config import load_settings
from corpus.obsidian_cms import init_obsidian_vault
from corpus.pipeline import process_and_persist_article
from corpus.schema import BilingualArticle, BilingualBlock, KeyTermItem
from corpus.server import create_app
from corpus.site_builder import build_static_site
from corpus.storage import CorpusStore


def _make_sample_article() -> BilingualArticle:
    return BilingualArticle(
        article_id="20261225-ai-synergy-essay-123456",
        edition_date="2026-12-25",
        track="ai",
        title_orig="Human-AI Synergy in Long-Horizon Systems",
        title_zh="长程系统中的人机协同",
        source_platform="Research Blog",
        author_name="Alice Researcher",
        original_url="https://example.org/synergy",
        canonical_url="https://example.org/synergy",
        published_at="2026-12-25",
        word_count=2100,
        reading_minutes=10,
        why_selected_zh="系统探讨了新技术与新交互范式下的人机分工边界。",
        tldr_zh=["任务拆解与可验证反馈是核心", "交互界面决定人机协同上限"],
        blocks=[
            BilingualBlock(
                id="p000",
                type="paragraph",
                orig="Lead context before the first section heading.",
                zh="第一节标题之前的导言段落。",
            ),
            BilingualBlock(
                id="h001",
                type="heading",
                level=2,
                orig="Designing Interaction Boundaries",
                zh="设计交互边界",
            ),
            BilingualBlock(
                id="p002",
                type="paragraph",
                orig="Great tools amplify human judgment instead of hiding state.",
                zh="好的工具放大人的判断力，而不是隐藏系统状态。",
                is_highlight=True,
            ),
            BilingualBlock(
                id="q003",
                type="quote",
                orig="Clarity beats magic in everyday research workflows.",
                zh="在日常研究工作流中，清晰胜于魔法。",
            ),
            BilingualBlock(
                id="l004",
                type="list_item",
                orig="Keep source and translation aligned paragraph by paragraph.",
                zh="保持原文与译文逐段对齐。",
            ),
            BilingualBlock(
                id="c005",
                type="code",
                code_lang="python",
                orig="print('</script> safe')",
                zh="验证 script 闭合标签转义安全",
            ),
        ],
        key_terms=[
            KeyTermItem(
                term_orig="Human-AI Synergy",
                term_zh="人机协同",
                explanation_zh="结合人类判断力与智能体执行力的协作范式。",
                example_orig="New interaction paradigms unlock deeper human-AI synergy.",
            )
        ],
    )


def test_strategy_3a_empty_prod_draft_isolation_and_progressive_growth(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)
    init_obsidian_vault(settings)

    # Confirm default site_profile uses updated Pillar 03
    profile_text = settings.site_profile_path.read_text(encoding="utf-8")
    assert "Human-AI Synergy & Interaction" in profile_text
    assert "专注新技术、新体验、新交互的人机协同" in profile_text
    assert "E-Ink & Paper Interfaces" not in profile_text

    # Add a draft Lab project + un-published sandbox demo + draft Note
    lab_file = settings.lab_dir / "exp-one.md"
    lab_file.write_text(
        """---
type: lab_project
status: draft
slug: "exp-one"
title: "Interactive Sandbox One"
subtitle_zh: "未公开实验草稿"
summary: "仅在本地预览可见的实验。"
date: "2026-12-25"
featured: true
demo_path: "/demos/exp-one/"
---

## Architecture

Draft lab notes for local review.
""",
        encoding="utf-8",
    )
    demo_dir = settings.demos_dir / "exp-one"
    demo_dir.mkdir(parents=True, exist_ok=True)
    (demo_dir / "index.html").write_text("<h1>SECRET_DRAFT_DEMO</h1>", encoding="utf-8")

    note_file = settings.notes_dir / "note-one.md"
    note_file.write_text(
        """---
type: note
status: draft
slug: "note-one"
title: "Draft Reflection"
summary: "草稿随笔"
date: "2026-12-25"
---

## Thought

Draft reflection body.
""",
        encoding="utf-8",
    )

    art = _make_sample_article()
    process_and_persist_article(art, settings, store, skip_translate=True, skip_pdf=True)

    # 1. Production build (include_drafts=False): Strategy 3A hides Lab, Notes, and draft demos completely
    prod_dist = build_static_site(settings, store, include_drafts=False)
    assert not (prod_dist / "lab").exists()
    assert not (prod_dist / "notes").exists()
    assert not (prod_dist / "demos").exists()

    assert (prod_dist / "favicon.svg").exists()
    assert (prod_dist / "favicon.ico").exists()
    assert (prod_dist / "apple-touch-icon.png").exists()

    home_html = (prod_dist / "index.html").read_text(encoding="utf-8")
    assert 'href="./favicon.svg?v=' in home_html
    assert "Andy Sun" in home_html and "SlowCorpus" in home_html
    assert "Human-AI Synergy &amp; Interaction" in home_html
    assert "专注新技术、新体验、新交互的人机协同" in home_html
    assert 'href="./lab/"' not in home_html
    assert 'href="./notes/"' not in home_html
    assert 'href="./corpus/"' in home_html
    assert 'href="./about/"' in home_html

    # Clean URL multi-path article reader & legacy hash compatibility
    reader_file = prod_dist / "corpus" / art.article_id / "index.html"
    assert reader_file.exists()
    reader_html = reader_file.read_text(encoding="utf-8")
    assert f"<title>{art.title_orig}" in reader_html
    assert 'property="og:title"' in reader_html
    assert "Human-AI Synergy" in reader_html
    assert "</script> safe" not in reader_html.split('id="zhihuData"')[1]
    assert "#article/" in (prod_dist / "app.js").read_text(encoding="utf-8")

    # 2. Local Live Dev Server (include_drafts=True into isolated .site_dev_dist/)
    app = create_app(settings)
    client = TestClient(app)
    assert client.get("/").status_code == 200
    assert client.get("/corpus/").status_code == 200
    assert client.get(f"/corpus/{art.article_id}/").status_code == 200
    assert client.get("/about/").status_code == 200
    r_lab = client.get("/lab/exp-one/")
    assert r_lab.status_code == 200
    assert "DRAFT" in r_lab.text
    r_demo = client.get("/demos/exp-one/index.html")
    assert r_demo.status_code == 200
    assert "SECRET_DRAFT_DEMO" in r_demo.text
    assert client.get("/notes/note-one/").status_code == 200
    # Ensure dev server did NOT pollute production site_dist/
    assert not (prod_dist / "lab").exists()
    assert not (prod_dist / "demos").exists()

    # 3. Publish Lab project & Note -> Strategy 3A automatically grows routes & copies allowed demo
    lab_file.write_text(lab_file.read_text(encoding="utf-8").replace("status: draft", "status: published"), encoding="utf-8")
    note_file.write_text(note_file.read_text(encoding="utf-8").replace("status: draft", "status: published"), encoding="utf-8")

    prod_grown = build_static_site(settings, store, include_drafts=False)
    assert (prod_grown / "lab" / "index.html").exists()
    assert (prod_grown / "lab" / "exp-one" / "index.html").exists()
    assert (prod_grown / "demos" / "exp-one" / "index.html").exists()
    assert (prod_grown / "notes" / "index.html").exists()
    assert (prod_grown / "notes" / "note-one" / "index.html").exists()
    grown_home = (prod_grown / "index.html").read_text(encoding="utf-8")
    assert 'href="./lab/"' in grown_home
    assert 'href="./notes/"' in grown_home

    # 4. Revert Lab back to draft -> stale lab/ and demos/ directories cleanly purged on rebuild
    lab_file.write_text(lab_file.read_text(encoding="utf-8").replace("status: published", "status: draft"), encoding="utf-8")
    prod_reverted = build_static_site(settings, store, include_drafts=False)
    assert not (prod_reverted / "lab").exists()
    assert not (prod_reverted / "demos").exists()
    assert (prod_reverted / "notes" / "index.html").exists()


def test_bilingual_markdown_table_rendering_and_pdf_zhihu(tmp_path: Path):
    from bs4 import BeautifulSoup
    from corpus.pdf_renderer import render_bilingual_pdfs
    from corpus.tables import html_table_to_markdown, is_markdown_table, parse_markdown_table

    # Verify empty leading header cell preserved & ASCII timeline NOT misclassified as table
    md_en = (
        "|  | vLLM | SGLang |\n"
        "|---|---|---|\n"
        "| Memory | `PagedAttention`, 16-token blocks | paged pool |\n"
        "| Target passes | 100 | 36 |"
    )
    md_zh = (
        "|  | vLLM | SGLang |\n"
        "|---|---|---|\n"
        "| 内存 | `PagedAttention`，16-token 块 | 分页池 |\n"
        "| 目标模型传播次数 | 100 | 36 |"
    )
    parsed = parse_markdown_table(md_en)
    assert parsed is not None
    assert parsed.headers == ["", "vLLM", "SGLang"]
    assert len(parsed.rows) == 2
    assert not is_markdown_table("target only: |T|T|T|T|  400 ms\nspeculative: |d|d|V|  264 ms")

    soup = BeautifulSoup(
        "<table><tr><th>Phase</th><th>Queries</th></tr><tr><td>Prefill</td><td>all tokens</td></tr></table>",
        "lxml",
    )
    conv = html_table_to_markdown(soup.find("table"))
    assert conv is not None and "| Phase | Queries |" in conv

    settings = load_settings(root_override=tmp_path)
    store = CorpusStore(settings)
    art = BilingualArticle(
        article_id="20261229-ai-table-check-abcdef",
        edition_date="2026-12-29",
        track="ai",
        title_orig="KV Cache Table Check",
        title_zh="KV 缓存表格渲染测试",
        source_platform="Blog",
        author_name="Author",
        original_url="https://example.org/kv",
        canonical_url="https://example.org/kv",
        blocks=[
            BilingualBlock(id="h001", type="heading", level=2, orig="Comparison", zh="对比"),
            BilingualBlock(id="c002", type="code", orig=md_en, zh=md_zh),
            BilingualBlock(
                id="c003",
                type="code",
                orig="target only: |T|T|T|T|\nspeculative: |d|d|V|",
                zh="target only: |T|T|T|T|\nspeculative: |d|d|V|",
            ),
        ],
    )
    done = process_and_persist_article(art, settings, store, skip_translate=True, skip_pdf=True)
    assert done.zhihu_draft is not None
    assert "<table" not in done.zhihu_draft.rich_html.lower()
    assert "分页池" in done.zhihu_draft.rich_html

    # Compile both Typst PDFs with native #table(...)
    rm2_pdf, a4_pdf = render_bilingual_pdfs(done, settings, store.article_dir(done), copy_to_vault=False)
    assert rm2_pdf.exists() and rm2_pdf.stat().st_size > 5000
    assert a4_pdf.exists() and a4_pdf.stat().st_size > 5000

    # Static HTML site renders editorial table & leaves ASCII timeline as code block
    dist = build_static_site(settings, store, include_drafts=False)
    reader_html = (dist / "corpus" / done.article_id / "index.html").read_text(encoding="utf-8")
    assert reader_html.count('<table class="editorial-table">') == 1
    assert "<code>PagedAttention</code>" in reader_html
    assert '<span class="cell-en has-zh">Memory</span>' in reader_html
    assert '<span class="cell-zh" lang="zh">内存</span>' in reader_html
    # Identical numeric cell "100" must NOT be duplicated with a Chinese clone
    assert '<span class="cell-en ">100</span>' in reader_html
    assert "target only: |T|T|T|T|" in reader_html
    assert "<pre><code>|  | vLLM" not in reader_html

