from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import uvicorn

from corpus.config import load_settings
from corpus.obsidian_cms import init_obsidian_vault, refresh_glossary_and_moc
from corpus.pipeline import (
    backfill_diagrams_for_existing_articles,
    ingest_url,
    rebuild_article_from_obsidian,
    run_daily_ingest,
)
from corpus.rm2_sync import sync_pending_to_rm2
from corpus.server import create_app
from corpus.site_builder import build_static_site
from corpus.storage import CorpusStore
from corpus.x_scout import run_x_scout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="corpus",
        description="InkCorpus — Overseas Bilingual Long-Form Corpus, Obsidian CMS, Web Reader, Zhihu & rM2 Sync",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-vault", help="Initialize standalone Obsidian vault (corpus_vault/) and MOC")

    p_ingest = sub.add_parser("ingest", help="Scan Obsidian Inbox (JSON, manual cards, [x] runner-ups) and process")
    p_ingest.add_argument("--inbox-dir", type=Path, default=None, help="Override inbox directory")
    p_ingest.add_argument("--no-sync-rm2", action="store_true", help="Skip immediate reMarkable 2 sync probe")

    p_add = sub.add_parser("add", help="Manually fetch, translate, render PDFs, and archive a URL")
    p_add.add_argument("url", help="Article canonical URL")
    p_add.add_argument("--track", choices=["ai", "cogsci"], default="ai", help="Topic track")
    p_add.add_argument("--why", default="", help="Curator selection reason (Chinese)")
    p_add.add_argument("--no-sync-rm2", action="store_true", help="Skip immediate rM2 sync probe")

    p_rebuild = sub.add_parser("rebuild", help="Rebuild article JSON/PDFs/Zhihu/Web from edited Obsidian note")
    p_rebuild.add_argument("article_id", help="Article ID to rebuild")

    p_sync = sub.add_parser("sync-rm2", help="Probe Wi-Fi/USB and sync pending rM2 PDFs via XOVI-safe SSH")
    p_sync.add_argument("--force", action="store_true", help="Force re-upload even if PDF already exists on rM2")
    p_sync.add_argument("--quiet", action="store_true", help="Minimal output (for launchd background polling)")

    p_build = sub.add_parser("build-site", help="Export static site_dist/ for Cloudflare Pages or GitHub Pages")
    p_build.add_argument("--out", type=Path, default=None, help="Output directory (default: site_dist)")
    p_build.add_argument("--include-drafts", action="store_true", help="Include draft Lab projects and Notes in output")

    p_serve = sub.add_parser("serve", help="Run local live Web Reader station")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8765)

    p_scout = sub.add_parser("scout-x", help="Run native grok-4.7 x_search to discover today's Top 1 per track")
    p_scout.add_argument("--date", default=None, help="Edition date YYYY-MM-DD (default: today)")
    p_scout.add_argument("--ingest", action="store_true", help="Immediately run ingest after scouting")
    p_scout.add_argument("--no-sync-rm2", action="store_true", help="Skip rM2 sync when --ingest is set")

    p_bf = sub.add_parser("backfill-diagrams", help="Extract & embed missing diagrams/Vega-Lite charts for existing articles")
    p_bf.add_argument("--force-sync-rm2", action="store_true", help="Force re-upload updated PDFs to reMarkable 2")

    args = parser.parse_args(argv)
    settings = load_settings()
    store = CorpusStore(settings)

    if args.command == "init-vault":
        vault = init_obsidian_vault(settings)
        moc, glossary = refresh_glossary_and_moc(settings, store)
        print(f"Obsidian vault ready: {vault}")
        print(f"MOC: {moc}")
        print(f"Glossary: {glossary}")
        return 0

    if args.command == "ingest":
        res = run_daily_ingest(
            settings,
            store,
            inbox_override=args.inbox_dir,
            sync_rm2=not args.no_sync_rm2,
        )
        rep = res.get("rm2_report")
        print(f"Ingested ({len(res['ingested_ids'])}): {res['ingested_ids']}")
        if res["skipped_urls"]:
            print(f"Skipped already-seen URLs ({len(res['skipped_urls'])})")
        if rep:
            print(
                f"rM2 sync: online={rep.online} host={rep.host} synced={len(rep.synced_ids)} "
                f"pending={len(rep.pending_ids)} status={rep.reload_status}"
            )
        return 0

    if args.command == "add":
        art, rep = ingest_url(
            args.url,
            args.track,
            settings,
            store,
            why_selected_zh=args.why,
            sync_rm2=not args.no_sync_rm2,
        )
        print(f"Added: {art.article_id} — {art.title_zh} ({art.word_count} words)")
        if rep:
            print(f"rM2 sync: online={rep.online} status={rep.reload_status}")
        return 0

    if args.command == "rebuild":
        art = rebuild_article_from_obsidian(args.article_id, settings, store)
        print(f"Rebuilt from Obsidian note: {art.article_id} — {art.title_zh}")
        return 0

    if args.command == "sync-rm2":
        rep = sync_pending_to_rm2(settings, store, force=args.force)
        if rep.synced_ids or rep.skipped_existing_ids:
            refresh_glossary_and_moc(settings, store)
            build_static_site(settings, store)
        if not args.quiet or rep.synced_ids or rep.failed:
            print(
                json.dumps(
                    {
                        "online": rep.online,
                        "host": rep.host,
                        "synced_ids": rep.synced_ids,
                        "skipped_existing_ids": rep.skipped_existing_ids,
                        "pending_ids": rep.pending_ids,
                        "failed": rep.failed,
                        "reload_status": rep.reload_status,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        return 0

    if args.command == "build-site":
        out = build_static_site(settings, store, out_dir=args.out, include_drafts=args.include_drafts)
        print(f"Static site built at: {out}")
        return 0

    if args.command == "serve":
        app = create_app(settings)
        print(f"Serving SlowCorpus Web Reader at http://{args.host}:{args.port}")
        uvicorn.run(app, host=args.host, port=args.port, log_level="info")
        return 0

    if args.command == "scout-x":
        out_path = run_x_scout(settings, edition_date=args.date)
        print(f"X scout selection saved to: {out_path}")
        if args.ingest:
            res = run_daily_ingest(settings, store, sync_rm2=not args.no_sync_rm2)
            print(f"Ingested ({len(res['ingested_ids'])}): {res['ingested_ids']}")
        return 0

    if args.command == "backfill-diagrams":
        res = backfill_diagrams_for_existing_articles(settings, store, force_sync_rm2=args.force_sync_rm2)
        print(f"Backfilled diagrams: {json.dumps(res['updated_counts'], ensure_ascii=False)}")
        rep = res.get("rm2_report")
        if rep:
            print(f"rM2 sync: online={rep.online} synced={len(rep.synced_ids)} reload={rep.reload_status}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
