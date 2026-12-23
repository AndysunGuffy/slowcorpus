from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from corpus.config import Settings
from corpus.diagrams import materialize_article_diagrams
from corpus.extractor import (
    _extract_figures_in_order,
    clean_trailing_boilerplate_blocks,
    extract_article_from_url,
    fetch_html_with_final_url,
    merge_figures_into_blocks,
)
from corpus.obsidian_cms import (
    curated_note_stem,
    init_obsidian_vault,
    mark_inbox_card_status,
    parse_curated_note_edits,
    refresh_glossary_and_moc,
    scan_obsidian_inbox,
    write_curated_bilingual_note,
    write_inbox_card,
    write_runner_ups_note,
    write_zhihu_note,
)
from corpus.pdf_renderer import render_bilingual_pdfs
from corpus.rm2_sync import RM2SyncReport, sync_pending_to_rm2
from corpus.schema import (
    BilingualArticle,
    BilingualBlock,
    KeyTermItem,
    TrackType,
    make_article_id,
    normalize_url,
    utc_now_iso,
)
from corpus.site_builder import build_static_site
from corpus.storage import CorpusStore
from corpus.translator import enrich_and_translate_article
from corpus.zhihu import compose_zhihu_draft


def _coerce_article_from_raw(raw: dict[str, Any], default_date: str) -> BilingualArticle:
    edition_date = str(raw.get("edition_date") or default_date)
    track: TrackType = "cogsci" if str(raw.get("track", "ai")).lower() in ("cogsci", "hci", "edtech", "认知") else "ai"
    canonical_url = normalize_url(str(raw.get("canonical_url") or raw.get("original_url") or ""))
    original_url = normalize_url(str(raw.get("original_url") or canonical_url))
    title_orig = str(raw.get("title_orig") or raw.get("title") or "Untitled Essay").strip()
    article_id = str(raw.get("article_id") or make_article_id(edition_date, track, title_orig, canonical_url))

    blocks_raw = raw.get("blocks") or []
    blocks = [
        b if isinstance(b, BilingualBlock) else BilingualBlock.model_validate(b)
        for b in blocks_raw
    ]
    terms_raw = raw.get("key_terms") or []
    terms = [
        t if isinstance(t, KeyTermItem) else KeyTermItem.model_validate(t)
        for t in terms_raw
    ]

    return BilingualArticle(
        article_id=article_id,
        edition_date=edition_date,
        track=track,
        title_orig=title_orig,
        title_zh=str(raw.get("title_zh") or "").strip(),
        source_platform=str(raw.get("source_platform") or "X / Web").strip(),
        author_name=str(raw.get("author_name") or raw.get("author") or "Unknown").strip(),
        author_handle=(str(raw.get("author_handle")).strip() if raw.get("author_handle") else None),
        original_url=original_url,
        canonical_url=canonical_url,
        published_at=str(raw.get("published_at") or "").strip(),
        collected_at=str(raw.get("collected_at") or utc_now_iso()),
        source_lang=str(raw.get("source_lang") or "en").strip(),
        target_lang=str(raw.get("target_lang") or "zh-CN").strip(),
        word_count=int(raw.get("word_count") or 0),
        reading_minutes=int(raw.get("reading_minutes") or 10),
        engagement=dict(raw.get("engagement") or {}),
        why_selected_zh=str(raw.get("why_selected_zh") or "").strip(),
        tldr_zh=[str(x).strip() for x in (raw.get("tldr_zh") or []) if str(x).strip()],
        blocks=blocks,
        key_terms=terms,
        needs_fulltext_fetch=bool(raw.get("needs_fulltext_fetch", False)) or (len(blocks) == 0),
    )


def process_and_persist_article(
    article: BilingualArticle,
    settings: Settings,
    store: CorpusStore,
    *,
    skip_translate: bool = False,
    skip_pdf: bool = False,
) -> BilingualArticle:
    """Run full-text fallback fetch -> translation -> Zhihu draft -> PDFs -> Obsidian vault -> SQLite."""
    init_obsidian_vault(settings)

    if article.needs_fulltext_fetch or not article.blocks:
        extracted = extract_article_from_url(article.canonical_url, settings)
        if not article.title_orig or article.title_orig in ("Untitled Essay", "Promoted Runner-up"):
            article.title_orig = extracted.title or article.title_orig
            article.article_id = make_article_id(
                article.edition_date, article.track, article.title_orig, article.canonical_url
            )
        if not article.author_name or article.author_name == "Unknown":
            article.author_name = extracted.author or "Unknown"
        if not article.published_at and extracted.published_at:
            article.published_at = extracted.published_at
        if not article.source_platform or article.source_platform in ("X / Web", "Blog / X"):
            article.source_platform = extracted.source_platform
        article.blocks = extracted.blocks
        article.word_count = extracted.word_count
        article.reading_minutes = extracted.reading_minutes
        article.needs_fulltext_fetch = False

    if article.word_count == 0 and article.blocks:
        article.word_count = sum(len(b.orig.split()) for b in article.blocks if b.type not in ("code", "image"))
        article.reading_minutes = max(3, round(article.word_count / 220))

    art_dir = store.article_dir(article)
    article = materialize_article_diagrams(article, art_dir, settings)

    zhihu_titles: list[str] = []
    zhihu_lead = ""
    if not skip_translate:
        article, zhihu_titles, zhihu_lead = enrich_and_translate_article(article, settings)

    article.zhihu_draft = compose_zhihu_draft(
        article,
        title_candidates=zhihu_titles or (article.zhihu_draft.title_candidates if article.zhihu_draft else None),
        lead_in_zh=zhihu_lead or (article.zhihu_draft.lead_in_zh if article.zhihu_draft else None),
    )

    pdf_rm2_path: Path | None = None
    pdf_a4_path: Path | None = None
    if not skip_pdf:
        pdf_rm2_path, pdf_a4_path = render_bilingual_pdfs(article, settings, art_dir, copy_to_vault=True)

    zhihu_md_path = write_zhihu_note(settings, article)
    curated_md_path = write_curated_bilingual_note(
        settings,
        article,
        pdf_rm2_name=pdf_rm2_path.name if pdf_rm2_path else None,
        pdf_a4_name=pdf_a4_path.name if pdf_a4_path else None,
        zhihu_note_stem=zhihu_md_path.stem,
    )
    write_inbox_card(settings, article, status="ingested", curated_stem=curated_md_path.stem)

    store.save_article(
        article,
        md_path=curated_md_path,
        zhihu_md_path=zhihu_md_path,
        pdf_rm2_path=pdf_rm2_path,
        pdf_a4_path=pdf_a4_path,
    )
    store.mark_runner_up_ingested(article.canonical_url, article.article_id)
    return article


def ingest_url(
    url: str,
    track: TrackType,
    settings: Settings,
    store: CorpusStore,
    *,
    why_selected_zh: str = "",
    edition_date: str | None = None,
    source_platform: str = "Web",
    author_name: str = "Unknown",
    sync_rm2: bool = True,
) -> tuple[BilingualArticle, RM2SyncReport | None]:
    norm = normalize_url(url)
    existing = store.get_article_by_url(norm)
    if existing:
        art = store.load_article(existing["article_id"])
        if art:
            return art, None

    today = edition_date or datetime.now().strftime("%Y-%m-%d")
    raw = {
        "edition_date": today,
        "track": track,
        "title_orig": "Untitled Essay",
        "source_platform": source_platform,
        "author_name": author_name,
        "original_url": norm,
        "canonical_url": norm,
        "why_selected_zh": why_selected_zh,
        "needs_fulltext_fetch": True,
    }
    article = _coerce_article_from_raw(raw, today)
    article = process_and_persist_article(article, settings, store)
    refresh_glossary_and_moc(settings, store)
    build_static_site(settings, store)
    report = sync_pending_to_rm2(settings, store) if sync_rm2 else None
    if report:
        refresh_glossary_and_moc(settings, store)
        build_static_site(settings, store)
    return article, report


def run_daily_ingest(
    settings: Settings,
    store: CorpusStore,
    *,
    inbox_override: Path | None = None,
    sync_rm2: bool = True,
    skip_translate: bool = False,
    skip_pdf: bool = False,
) -> dict[str, Any]:
    """Scan Obsidian Inbox (JSON payloads, manual inbox cards, checked [x] runner-ups) and process all new articles."""
    init_obsidian_vault(settings)
    scanned = scan_obsidian_inbox(settings, inbox_override=inbox_override)

    ingested_ids: list[str] = []
    skipped_urls: list[str] = []
    touched_dates: set[str] = set()

    # 1. Process JSON payloads (Grok Bot daily_selection.json)
    for _jp, payload in scanned["json_payloads"]:
        touched_dates.add(payload.edition_date)
        if payload.runner_ups:
            store.save_runner_ups(payload.runner_ups)

        for raw in payload.winners:
            art = _coerce_article_from_raw(raw, payload.edition_date)
            if not art.canonical_url:
                continue
            if store.has_url(art.canonical_url):
                skipped_urls.append(art.canonical_url)
                continue
            done = process_and_persist_article(
                art, settings, store, skip_translate=skip_translate, skip_pdf=skip_pdf
            )
            ingested_ids.append(done.article_id)

    # 2. Process manual Obsidian inbox cards
    for card_path, fm in scanned["manual_cards"]:
        today = str(fm.get("edition_date") or datetime.now().strftime("%Y-%m-%d"))
        art = _coerce_article_from_raw(fm, today)
        if not art.canonical_url:
            continue
        existing = store.get_article_by_url(art.canonical_url)
        if existing:
            loaded = store.load_article(existing["article_id"])
            if loaded:
                mark_inbox_card_status(card_path, "ingested", loaded.article_id, curated_note_stem(loaded))
            skipped_urls.append(art.canonical_url)
            continue
        done = process_and_persist_article(
            art, settings, store, skip_translate=skip_translate, skip_pdf=skip_pdf
        )
        mark_inbox_card_status(card_path, "ingested", done.article_id, curated_note_stem(done))
        ingested_ids.append(done.article_id)

    # 3. Process checked [x] Runner-up items from Obsidian RunnerUps notes
    for _ru_path, raw in scanned["checked_runner_ups"]:
        touched_dates.add(str(raw.get("edition_date") or datetime.now().strftime("%Y-%m-%d")))
        art = _coerce_article_from_raw(raw, str(raw.get("edition_date") or datetime.now().strftime("%Y-%m-%d")))
        if store.has_url(art.canonical_url):
            existing = store.get_article_by_url(art.canonical_url)
            if existing:
                store.mark_runner_up_ingested(art.canonical_url, existing["article_id"])
            skipped_urls.append(art.canonical_url)
            continue
        done = process_and_persist_article(
            art, settings, store, skip_translate=skip_translate, skip_pdf=skip_pdf
        )
        ingested_ids.append(done.article_id)

    # 4. Refresh Runner-up Obsidian notes for all touched dates
    for dt in sorted(touched_dates):
        day_rus = store.list_runner_ups(edition_date=dt)
        if day_rus:
            write_runner_ups_note(settings, dt, day_rus, store=store)

    refresh_glossary_and_moc(settings, store)
    build_static_site(settings, store)

    rm2_report = sync_pending_to_rm2(settings, store) if sync_rm2 else None
    if rm2_report and (rm2_report.synced_ids or rm2_report.skipped_existing_ids):
        refresh_glossary_and_moc(settings, store)
        build_static_site(settings, store)

    return {
        "ingested_ids": ingested_ids,
        "skipped_urls": skipped_urls,
        "rm2_report": rm2_report,
    }


def rebuild_article_from_obsidian(
    article_id: str,
    settings: Settings,
    store: CorpusStore,
    *,
    skip_pdf: bool = False,
) -> BilingualArticle:
    """Parse user edits from Obsidian curated note back into JSON, regenerate Zhihu/PDFs/Web."""
    row = store.get_article_row(article_id)
    if not row:
        raise ValueError(f"Article not found: {article_id}")
    article = store.load_article(article_id)
    if not article:
        raise ValueError(f"Article JSON missing for: {article_id}")
    md_path = Path(row["md_path"])
    if not md_path.exists():
        raise ValueError(f"Obsidian note not found: {md_path}")

    updated = parse_curated_note_edits(md_path, article)
    updated.zhihu_draft = compose_zhihu_draft(
        updated,
        title_candidates=updated.zhihu_draft.title_candidates if updated.zhihu_draft else None,
        lead_in_zh=updated.zhihu_draft.lead_in_zh if updated.zhihu_draft else None,
    )

    art_dir = store.article_dir(updated)
    pdf_rm2_path: Path | None = None
    pdf_a4_path: Path | None = None
    if not skip_pdf:
        pdf_rm2_path, pdf_a4_path = render_bilingual_pdfs(updated, settings, art_dir, copy_to_vault=True)

    zhihu_md_path = write_zhihu_note(settings, updated)
    curated_md_path = write_curated_bilingual_note(
        settings,
        updated,
        pdf_rm2_name=pdf_rm2_path.name if pdf_rm2_path else None,
        pdf_a4_name=pdf_a4_path.name if pdf_a4_path else None,
        zhihu_note_stem=zhihu_md_path.stem,
    )
    store.save_article(
        updated,
        md_path=curated_md_path,
        zhihu_md_path=zhihu_md_path,
        pdf_rm2_path=pdf_rm2_path,
        pdf_a4_path=pdf_a4_path,
        preserve_rm2_status=False,  # Mark pending so edited PDF re-syncs to rM2
    )
    refresh_glossary_and_moc(settings, store)
    build_static_site(settings, store)
    return updated


def backfill_diagrams_for_existing_articles(
    settings: Settings,
    store: CorpusStore,
    *,
    force_sync_rm2: bool = False,
) -> dict[str, Any]:
    """Re-fetch source HTML for existing articles, inject diagrams/Vega-Lite charts in place,
    preserve existing prose translations, translate only new figure captions, and rebuild PDFs/Obsidian/Web."""
    updated_counts: dict[str, int] = {}
    for row in store.list_articles():
        art = store.load_article(row["article_id"])
        if not art or not art.canonical_url:
            continue
        html, final_url = fetch_html_with_final_url(art.canonical_url, settings.effective_proxy)
        if not html:
            continue
        figures = _extract_figures_in_order(html, final_url)
        if not figures:
            continue

        prose_only = clean_trailing_boilerplate_blocks([b for b in art.blocks if b.type != "image"])
        art.blocks = merge_figures_into_blocks(prose_only, figures)
        art_dir = store.article_dir(art)
        art = materialize_article_diagrams(art, art_dir, settings, overwrite=True)
        img_count = sum(1 for b in art.blocks if b.type == "image" and b.image_asset)
        if img_count == 0:
            continue

        # Translate only newly inserted non-empty captions
        if settings.llm_api_key:
            art, _, _ = enrich_and_translate_article(art, settings)

        art.zhihu_draft = compose_zhihu_draft(
            art,
            title_candidates=art.zhihu_draft.title_candidates if art.zhihu_draft else None,
            lead_in_zh=art.zhihu_draft.lead_in_zh if art.zhihu_draft else None,
        )
        pdf_rm2_path, pdf_a4_path = render_bilingual_pdfs(art, settings, art_dir, copy_to_vault=True)
        zhihu_md_path = write_zhihu_note(settings, art)
        curated_md_path = write_curated_bilingual_note(
            settings,
            art,
            pdf_rm2_name=pdf_rm2_path.name,
            pdf_a4_name=pdf_a4_path.name,
            zhihu_note_stem=zhihu_md_path.stem,
        )
        store.save_article(
            art,
            md_path=curated_md_path,
            zhihu_md_path=zhihu_md_path,
            pdf_rm2_path=pdf_rm2_path,
            pdf_a4_path=pdf_a4_path,
            preserve_rm2_status=False,
        )
        updated_counts[art.article_id] = img_count

    refresh_glossary_and_moc(settings, store)
    build_static_site(settings, store)
    rm2_report = sync_pending_to_rm2(settings, store, force=True) if (force_sync_rm2 and updated_counts) else None
    if rm2_report and (rm2_report.synced_ids or rm2_report.skipped_existing_ids):
        refresh_glossary_and_moc(settings, store)
        build_static_site(settings, store)
    return {"updated_counts": updated_counts, "rm2_report": rm2_report}
