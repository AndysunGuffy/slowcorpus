from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from corpus.config import Settings
from corpus.schema import BilingualArticle, RunnerUpCandidate, make_rm2_uuid, normalize_url, slugify, utc_now_iso


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS articles (
    article_id TEXT PRIMARY KEY,
    canonical_url TEXT UNIQUE NOT NULL,
    original_url TEXT NOT NULL,
    rm2_uuid TEXT NOT NULL,
    edition_date TEXT NOT NULL,
    track TEXT NOT NULL,
    title_orig TEXT NOT NULL,
    title_zh TEXT NOT NULL,
    source_platform TEXT NOT NULL,
    author_name TEXT NOT NULL,
    author_handle TEXT,
    published_at TEXT,
    collected_at TEXT NOT NULL,
    source_lang TEXT NOT NULL,
    word_count INTEGER DEFAULT 0,
    reading_minutes INTEGER DEFAULT 10,
    why_selected_zh TEXT DEFAULT '',
    json_path TEXT NOT NULL,
    md_path TEXT DEFAULT '',
    zhihu_md_path TEXT DEFAULT '',
    pdf_rm2_path TEXT DEFAULT '',
    pdf_a4_path TEXT DEFAULT '',
    rm2_status TEXT DEFAULT 'pending',
    rm2_synced_at TEXT,
    rm2_last_error TEXT
);

CREATE TABLE IF NOT EXISTS runner_ups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    edition_date TEXT NOT NULL,
    track TEXT NOT NULL,
    canonical_url TEXT UNIQUE NOT NULL,
    payload_json TEXT NOT NULL,
    ingested_article_id TEXT
);

CREATE INDEX IF NOT EXISTS idx_articles_edition ON articles(edition_date DESC);
CREATE INDEX IF NOT EXISTS idx_articles_track ON articles(track);
CREATE INDEX IF NOT EXISTS idx_articles_rm2_status ON articles(rm2_status);
"""


class CorpusStore:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.settings.data_dir.mkdir(parents=True, exist_ok=True)
        self.settings.articles_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = settings.db_path
        self.runner_ups_ledger_path = self.settings.data_dir / "runner_ups_ledger.json"
        self._init_db()
        self.sync_index_from_disk()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)

    def sync_index_from_disk(self) -> int:
        """Reconstruct/reconcile local SQLite index from Git-tracked data/articles/ and runner_ups_ledger.json.

        Enables stateless Cloud VM clones to preserve full history AND lets local Mac `git pull`
        automatically discover newly pulled Cloud VM articles as `pending` for reMarkable 2 sync.
        """
        added = 0
        if self.settings.articles_dir.exists():
            for jp in sorted(self.settings.articles_dir.glob("*/*/article.json")):
                try:
                    art = BilingualArticle.model_validate(json.loads(jp.read_text(encoding="utf-8")))
                except Exception:
                    continue
                art_dir = jp.parent
                rm2_pdf = art_dir / f"{art.article_id}-rm2.pdf"
                a4_pdf = art_dir / f"{art.article_id}-a4.pdf"
                yyyy_mm = art.edition_date[:7] if len(art.edition_date) >= 7 else "archive"
                stem = f"{art.edition_date}_{art.track_short}_{slugify(art.title_orig, 36)}"
                md_path = self.settings.curated_dir / yyyy_mm / f"{stem}.md"
                zhihu_path = self.settings.zhihu_dir / yyyy_mm / f"{stem}_知乎稿.md"

                existing = self.get_article_row(art.article_id)
                if not existing:
                    added += 1
                    self.save_article(
                        art,
                        md_path=md_path if md_path.exists() else None,
                        zhihu_md_path=zhihu_path if zhihu_path.exists() else None,
                        pdf_rm2_path=rm2_pdf if rm2_pdf.exists() else None,
                        pdf_a4_path=a4_pdf if a4_pdf.exists() else None,
                        preserve_rm2_status=False,
                    )
                else:
                    # Reconcile local paths if repo moved across machines while strictly preserving rm2_status
                    updates: dict[str, str] = {}
                    if existing["json_path"] != str(jp):
                        updates["json_path"] = str(jp)
                    if rm2_pdf.exists() and existing["pdf_rm2_path"] != str(rm2_pdf):
                        updates["pdf_rm2_path"] = str(rm2_pdf)
                    if a4_pdf.exists() and existing["pdf_a4_path"] != str(a4_pdf):
                        updates["pdf_a4_path"] = str(a4_pdf)
                    if md_path.exists() and existing["md_path"] != str(md_path):
                        updates["md_path"] = str(md_path)
                    if zhihu_path.exists() and existing["zhihu_md_path"] != str(zhihu_path):
                        updates["zhihu_md_path"] = str(zhihu_path)
                    if updates:
                        sets = ", ".join(f"{k} = ?" for k in updates)
                        with self._connect() as conn:
                            conn.execute(
                                f"UPDATE articles SET {sets} WHERE article_id = ?",
                                (*updates.values(), art.article_id),
                            )

        if self.runner_ups_ledger_path.exists():
            try:
                raw_list = json.loads(self.runner_ups_ledger_path.read_text(encoding="utf-8"))
                if isinstance(raw_list, list) and raw_list:
                    candidates = [RunnerUpCandidate.model_validate(item) for item in raw_list]
                    self.save_runner_ups(candidates, export_ledger=False)
            except Exception:
                pass
        return added

    def has_url(self, url: str) -> bool:
        norm = normalize_url(url)
        if not norm:
            return False
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM articles WHERE canonical_url = ? OR original_url = ? LIMIT 1",
                (norm, norm),
            ).fetchone()
            return row is not None

    def get_article_by_url(self, url: str) -> dict[str, Any] | None:
        norm = normalize_url(url)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM articles WHERE canonical_url = ? OR original_url = ? LIMIT 1",
                (norm, norm),
            ).fetchone()
            return dict(row) if row else None

    def get_article_row(self, article_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM articles WHERE article_id = ?", (article_id,)).fetchone()
            return dict(row) if row else None

    def article_dir(self, article: BilingualArticle) -> Path:
        yyyy_mm = article.edition_date[:7] if len(article.edition_date) >= 7 else "archive"
        d = self.settings.articles_dir / yyyy_mm / article.article_id
        d.mkdir(parents=True, exist_ok=True)
        return d

    def save_article(
        self,
        article: BilingualArticle,
        *,
        md_path: Path | None = None,
        zhihu_md_path: Path | None = None,
        pdf_rm2_path: Path | None = None,
        pdf_a4_path: Path | None = None,
        preserve_rm2_status: bool = True,
    ) -> Path:
        article.canonical_url = normalize_url(article.canonical_url)
        article.original_url = normalize_url(article.original_url or article.canonical_url)

        art_dir = self.article_dir(article)
        json_path = art_dir / "article.json"
        json_path.write_text(
            json.dumps(article.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        existing = self.get_article_row(article.article_id)
        rm2_status = existing["rm2_status"] if (existing and preserve_rm2_status) else "pending"
        rm2_synced_at = existing["rm2_synced_at"] if (existing and preserve_rm2_status) else None
        rm2_last_error = existing["rm2_last_error"] if (existing and preserve_rm2_status) else None

        md_str = str(md_path) if md_path else (existing["md_path"] if existing else "")
        zhihu_str = str(zhihu_md_path) if zhihu_md_path else (existing["zhihu_md_path"] if existing else "")
        rm2_pdf_str = str(pdf_rm2_path) if pdf_rm2_path else (existing["pdf_rm2_path"] if existing else "")
        a4_pdf_str = str(pdf_a4_path) if pdf_a4_path else (existing["pdf_a4_path"] if existing else "")

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO articles (
                    article_id, canonical_url, original_url, rm2_uuid, edition_date, track,
                    title_orig, title_zh, source_platform, author_name, author_handle,
                    published_at, collected_at, source_lang, word_count, reading_minutes,
                    why_selected_zh, json_path, md_path, zhihu_md_path, pdf_rm2_path, pdf_a4_path,
                    rm2_status, rm2_synced_at, rm2_last_error
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(article_id) DO UPDATE SET
                    canonical_url=excluded.canonical_url,
                    original_url=excluded.original_url,
                    rm2_uuid=excluded.rm2_uuid,
                    edition_date=excluded.edition_date,
                    track=excluded.track,
                    title_orig=excluded.title_orig,
                    title_zh=excluded.title_zh,
                    source_platform=excluded.source_platform,
                    author_name=excluded.author_name,
                    author_handle=excluded.author_handle,
                    published_at=excluded.published_at,
                    collected_at=excluded.collected_at,
                    source_lang=excluded.source_lang,
                    word_count=excluded.word_count,
                    reading_minutes=excluded.reading_minutes,
                    why_selected_zh=excluded.why_selected_zh,
                    json_path=excluded.json_path,
                    md_path=excluded.md_path,
                    zhihu_md_path=excluded.zhihu_md_path,
                    pdf_rm2_path=excluded.pdf_rm2_path,
                    pdf_a4_path=excluded.pdf_a4_path,
                    rm2_status=excluded.rm2_status,
                    rm2_synced_at=excluded.rm2_synced_at,
                    rm2_last_error=excluded.rm2_last_error
                """,
                (
                    article.article_id,
                    article.canonical_url,
                    article.original_url,
                    make_rm2_uuid(article.canonical_url),
                    article.edition_date,
                    article.track,
                    article.title_orig,
                    article.title_zh,
                    article.source_platform,
                    article.author_name,
                    article.author_handle,
                    article.published_at,
                    article.collected_at,
                    article.source_lang,
                    article.word_count,
                    article.reading_minutes,
                    article.why_selected_zh,
                    str(json_path),
                    md_str,
                    zhihu_str,
                    rm2_pdf_str,
                    a4_pdf_str,
                    rm2_status,
                    rm2_synced_at,
                    rm2_last_error,
                ),
            )
        self.export_seen_urls()
        return json_path

    def load_article(self, article_id: str) -> BilingualArticle | None:
        row = self.get_article_row(article_id)
        if not row:
            return None
        jp = Path(row["json_path"])
        if not jp.exists():
            return None
        return BilingualArticle.model_validate(json.loads(jp.read_text(encoding="utf-8")))

    def list_articles(self, track: str | None = None, search: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if track:
            clauses.append("track = ?")
            params.append(track)
        if search:
            clauses.append("(title_orig LIKE ? OR title_zh LIKE ? OR author_name LIKE ? OR why_selected_zh LIKE ?)")
            q = f"%{search}%"
            params.extend([q, q, q, q])
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM articles {where} ORDER BY edition_date DESC, collected_at DESC"
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(sql, params).fetchall()]

    def list_pending_rm2(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM articles WHERE rm2_status != 'synced' AND pdf_rm2_path != '' ORDER BY edition_date ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def update_rm2_status(
        self,
        article_id: str,
        status: str,
        *,
        error: str | None = None,
    ) -> None:
        synced_at = utc_now_iso() if status == "synced" else None
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE articles
                SET rm2_status = ?, rm2_synced_at = COALESCE(?, rm2_synced_at), rm2_last_error = ?
                WHERE article_id = ?
                """,
                (status, synced_at, error, article_id),
            )

    def save_runner_ups(self, candidates: list[RunnerUpCandidate], *, export_ledger: bool = True) -> None:
        if not candidates:
            return
        with self._connect() as conn:
            for c in candidates:
                c.canonical_url = normalize_url(c.canonical_url)
                c.original_url = normalize_url(c.original_url or c.canonical_url)
                existing_art = self.get_article_by_url(c.canonical_url)
                if existing_art and not c.ingested_article_id:
                    c.ingested_article_id = existing_art["article_id"]
                conn.execute(
                    """
                    INSERT INTO runner_ups (edition_date, track, canonical_url, payload_json, ingested_article_id)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(canonical_url) DO UPDATE SET
                        edition_date=excluded.edition_date,
                        track=excluded.track,
                        payload_json=excluded.payload_json,
                        ingested_article_id=COALESCE(runner_ups.ingested_article_id, excluded.ingested_article_id)
                    """,
                    (
                        c.edition_date,
                        c.track,
                        c.canonical_url,
                        json.dumps(c.model_dump(mode="json"), ensure_ascii=False),
                        c.ingested_article_id,
                    ),
                )
        if export_ledger:
            self.export_runner_ups_ledger()

    def export_runner_ups_ledger(self) -> Path:
        all_rus = [r.model_dump(mode="json") for r in self.list_runner_ups()]
        self.runner_ups_ledger_path.write_text(
            json.dumps(all_rus, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return self.runner_ups_ledger_path

    def list_runner_ups(self, edition_date: str | None = None) -> list[RunnerUpCandidate]:
        with self._connect() as conn:
            if edition_date:
                rows = conn.execute(
                    "SELECT payload_json, ingested_article_id FROM runner_ups WHERE edition_date = ? ORDER BY id ASC",
                    (edition_date,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT payload_json, ingested_article_id FROM runner_ups ORDER BY edition_date DESC, id ASC"
                ).fetchall()
        result: list[RunnerUpCandidate] = []
        for r in rows:
            item = RunnerUpCandidate.model_validate(json.loads(r["payload_json"]))
            if r["ingested_article_id"]:
                item.ingested_article_id = r["ingested_article_id"]
            result.append(item)
        return result

    def mark_runner_up_ingested(self, canonical_url: str, article_id: str) -> None:
        norm = normalize_url(canonical_url)
        with self._connect() as conn:
            conn.execute(
                "UPDATE runner_ups SET ingested_article_id = ? WHERE canonical_url = ?",
                (article_id, norm),
            )
        self.export_runner_ups_ledger()

    def export_seen_urls(self) -> Path:
        with self._connect() as conn:
            rows = conn.execute("SELECT canonical_url, original_url FROM articles ORDER BY collected_at DESC").fetchall()
        urls: list[str] = []
        seen: set[str] = set()
        for r in rows:
            for u in (r["canonical_url"], r["original_url"]):
                if u and u not in seen:
                    seen.add(u)
                    urls.append(u)
        self.settings.seen_urls_path.write_text("\n".join(urls) + ("\n" if urls else ""), encoding="utf-8")
        return self.settings.seen_urls_path
