from __future__ import annotations

from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from corpus.config import Settings, load_settings
from corpus.pipeline import ingest_url, run_daily_ingest
from corpus.rm2_sync import sync_pending_to_rm2
from corpus.site_builder import build_static_site
from corpus.storage import CorpusStore


class AddUrlRequest(BaseModel):
    url: str
    track: Literal["ai", "cogsci"] = "ai"
    why_selected_zh: str = ""
    source_platform: str = "Web"
    author_name: str = "Unknown"
    sync_rm2: bool = True


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or load_settings()
    store = CorpusStore(cfg)
    # Build dev preview with drafts visible into isolated .site_dev_dist/ (never pollutes prod site_dist/)
    dist_dir = build_static_site(cfg, store, out_dir=cfg.site_dev_dist_dir, include_drafts=True)

    app = FastAPI(title=cfg.site_title, version="0.2.0")

    @app.get("/api/status")
    def api_status() -> dict:
        rows = store.list_articles()
        return {
            "mode": "local_live",
            "site_title": cfg.site_title,
            "total_articles": len(rows),
            "pending_rm2": sum(1 for r in rows if r["rm2_status"] != "synced"),
            "vault_path": str(cfg.vault_dir),
            "include_drafts": True,
        }

    @app.post("/api/add")
    def api_add(req: AddUrlRequest) -> dict:
        if not req.url.strip().startswith(("http://", "https://")):
            raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
        try:
            art, report = ingest_url(
                req.url.strip(),
                req.track,
                cfg,
                store,
                why_selected_zh=req.why_selected_zh,
                source_platform=req.source_platform,
                author_name=req.author_name,
                sync_rm2=req.sync_rm2,
            )
            build_static_site(cfg, store, out_dir=cfg.site_dev_dist_dir, include_drafts=True)
            return {
                "ok": True,
                "article_id": art.article_id,
                "title_zh": art.title_zh,
                "rm2_online": report.online if report else False,
                "rm2_status": (store.get_article_row(art.article_id) or {}).get("rm2_status", "pending"),
            }
        except Exception as exc:
            raise HTTPException(status_code=500, detail=str(exc))

    @app.post("/api/sync-rm2")
    def api_sync_rm2(force: bool = False) -> dict:
        report = sync_pending_to_rm2(cfg, store, force=force)
        build_static_site(cfg, store, out_dir=cfg.site_dev_dist_dir, include_drafts=True)
        return {
            "ok": True,
            "online": report.online,
            "host": report.host,
            "synced_ids": report.synced_ids,
            "skipped_existing_ids": report.skipped_existing_ids,
            "pending_ids": report.pending_ids,
            "failed": report.failed,
            "reload_status": report.reload_status,
        }

    @app.post("/api/ingest")
    def api_ingest() -> dict:
        res = run_daily_ingest(cfg, store, sync_rm2=True)
        build_static_site(cfg, store, out_dir=cfg.site_dev_dist_dir, include_drafts=True)
        rep = res.get("rm2_report")
        return {
            "ok": True,
            "ingested_ids": res["ingested_ids"],
            "skipped_urls": res["skipped_urls"],
            "rm2_online": rep.online if rep else False,
        }

    app.mount("/", StaticFiles(directory=str(dist_dir), html=True), name="static")
    return app
