from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from corpus.config import load_settings
from corpus.pipeline import process_and_persist_article
from corpus.schema import BilingualArticle, BilingualBlock, KeyTermItem
from corpus.server import create_app
from corpus.site_builder import build_static_site
from corpus.storage import CorpusStore


def test_zhihu_composer_static_site_and_fastapi(tmp_path: Path):
    settings = load_settings(root_override=tmp_path)
    settings.custom_domain = "inkcorpus.com"
    store = CorpusStore(settings)

    art = BilingualArticle(
        article_id="20261223-ai-zhihu-site-abcdef",
        edition_date="2026-12-23",
        track="ai",
        title_orig="Context Engineering in Production",
        title_zh="生产环境中的上下文工程",
        source_platform="Blog (via X)",
        author_name="Jane Doe",
        author_handle="@janedoe",
        original_url="https://x.com/janedoe/status/999",
        canonical_url="https://janedoe.dev/context-engineering",
        published_at="2026-12-22",
        why_selected_zh="极具实操深度的上下文管理长文。",
        tldr_zh=["上下文是稀缺注意力预算", "按需检索优于一次性塞满", "评估基准驱动迭代"],
        blocks=[
            BilingualBlock(id="h001", type="heading", level=2, orig="Attention Budget", zh="注意力预算"),
            BilingualBlock(
                id="p002",
                type="paragraph",
                orig="Context should be treated as a finite, precious resource.",
                zh="上下文应当被视作有限且宝贵的稀缺资源。",
                is_highlight=True,
            ),
        ],
        key_terms=[
            KeyTermItem(
                term_orig="Context Rot",
                term_zh="上下文腐化",
                explanation_zh="随着上下文变长，模型召回精度下降的现象。",
            )
        ],
    )

    done = process_and_persist_article(art, settings, store, skip_translate=True, skip_pdf=True)
    assert done.zhihu_draft is not None
    assert "<table" not in done.zhihu_draft.rich_html.lower()
    assert "原文金句" in done.zhihu_draft.rich_html
    assert "Context Rot" in done.zhihu_draft.rich_html
    assert "https://janedoe.dev/context-engineering" in done.zhihu_draft.rich_html

    dist = build_static_site(settings, store)
    assert (dist / ".nojekyll").exists()
    assert (dist / "_headers").exists()
    assert (dist / "CNAME").read_text(encoding="utf-8").strip() == "inkcorpus.com"
    idx_html = (dist / "index.html").read_text(encoding="utf-8")
    assert "./app.js?v=" in idx_html and "./styles.css?v=" in idx_html

    from corpus.extractor import clean_trailing_boilerplate_blocks
    cleaned = clean_trailing_boilerplate_blocks(
        [
            BilingualBlock(id="h1", type="heading", level=2, orig="Author", zh="作者"),
            BilingualBlock(id="h2", type="heading", level=2, orig="Footnotes", zh="脚注"),
            BilingualBlock(id="h3", type="heading", level=2, orig="Citation", zh="引用"),
            BilingualBlock(
                id="c4",
                type="code",
                orig='@techreport{test2026,\n author = {Alice},\n title = {Agentic {AI}},\n year = {2026},\n institution = {OpenAI}\n}',
            ),
        ]
    )
    assert [b.orig for b in cleaned if b.type == "heading"] == ["Citation"]
    assert cleaned[-1].type == "quote" and "Agentic AI" in cleaned[-1].orig

    catalog = json.loads((dist / "data" / "catalog.json").read_text(encoding="utf-8"))
    assert catalog["stats"]["total"] == 1
    assert catalog["articles"][0]["detail_url"].startswith("./data/articles/")

    app = create_app(settings)
    client = TestClient(app)
    r_status = client.get("/api/status")
    assert r_status.status_code == 200
    assert r_status.json()["mode"] == "local_live"

    r_cat = client.get("/data/catalog.json")
    assert r_cat.status_code == 200
    assert r_cat.json()["stats"]["total"] == 1
