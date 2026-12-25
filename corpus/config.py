from __future__ import annotations

import os
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(DEFAULT_PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    corpus_root: Path = Field(default=DEFAULT_PROJECT_ROOT, alias="CORPUS_ROOT")

    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_api_base: str = Field(default="https://api.x.ai/v1", alias="LLM_API_BASE")
    llm_model: str = Field(default="grok-4.7", alias="LLM_MODEL")
    llm_max_tokens: int = Field(default=6000, alias="LLM_MAX_TOKENS")

    http_proxy: str = Field(default="", alias="HTTP_PROXY")

    rm2_wifi_host: str = Field(default="root@192.168.31.234", alias="RM2_WIFI_HOST")
    rm2_usb_host: str = Field(default="root@10.11.99.1", alias="RM2_USB_HOST")
    rm2_root_folder: str = Field(default="SlowCorpus · 海外精读", alias="RM2_ROOT_FOLDER")

    chrome_executable: str = Field(
        default="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        alias="CHROME_EXECUTABLE",
    )

    custom_domain: str = Field(default="slowcorpus.com", alias="CUSTOM_DOMAIN")
    site_title: str = Field(default="SlowCorpus · 海外慢思考双语精读库", alias="SITE_TITLE")
    site_subtitle: str = Field(
        default="每日双赛道严选唯一 Top 1 · AI/Agent 工程 × 认知科学/教育/硬件交互",
        alias="SITE_SUBTITLE",
    )

    @property
    def root_dir(self) -> Path:
        return Path(self.corpus_root).resolve()

    @property
    def data_dir(self) -> Path:
        return self.root_dir / "data"

    @property
    def articles_dir(self) -> Path:
        return self.data_dir / "articles"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "corpus.db"

    @property
    def seen_urls_path(self) -> Path:
        return self.data_dir / "seen_urls.txt"

    @property
    def vault_dir(self) -> Path:
        return self.root_dir / "corpus_vault"

    @property
    def moc_dir(self) -> Path:
        return self.vault_dir / "00_工作台总控"

    @property
    def inbox_dir(self) -> Path:
        return self.vault_dir / "01_Inbox_每日投递与待审"

    @property
    def curated_dir(self) -> Path:
        return self.vault_dir / "02_精选双语语料库"

    @property
    def zhihu_dir(self) -> Path:
        return self.vault_dir / "03_知乎专栏草稿"

    @property
    def glossary_dir(self) -> Path:
        return self.vault_dir / "04_核心术语与表达库"

    @property
    def lab_dir(self) -> Path:
        return self.vault_dir / "05_项目实验室_Lab"

    @property
    def notes_dir(self) -> Path:
        return self.vault_dir / "06_原创手记_Notes"

    @property
    def site_profile_path(self) -> Path:
        return self.moc_dir / "site_profile.md"

    @property
    def demos_dir(self) -> Path:
        return self.root_dir / "demos"

    @property
    def archive_dir(self) -> Path:
        return self.vault_dir / "99_模板与PDF归档"

    @property
    def vault_pdf_dir(self) -> Path:
        return self.archive_dir / "PDF"

    @property
    def site_dist_dir(self) -> Path:
        return self.root_dir / "site_dist"

    @property
    def site_dev_dist_dir(self) -> Path:
        return self.root_dir / ".site_dev_dist"

    @property
    def font_path(self) -> Path:
        return self.root_dir / "assets" / "fonts" / "LXGWWenKai.ttf"

    @property
    def effective_proxy(self) -> str | None:
        p = (self.http_proxy or os.environ.get("HTTPS_PROXY") or os.environ.get("HTTP_PROXY") or "").strip()
        return p or None


def load_settings(root_override: Path | None = None) -> Settings:
    if root_override is not None:
        env_path = root_override / ".env"
        return Settings(CORPUS_ROOT=root_override, _env_file=str(env_path) if env_path.exists() else None)
    return Settings()
