#!/usr/bin/env bash
# Turnkey publisher designed to run inside Grok Bot's Linux Cloud VM (Box).
# After Grok Bot writes daily_selection.json into corpus_vault/01_Inbox_每日投递与待审/<YYYY-MM-DD>/,
# this script sets up Python + Typst + LXGW WenKai CJK font, builds Obsidian notes/PDFs/Web,
# commits & pushes `main`, and publishes `gh-pages` so https://slowcorpus.com updates in ~30s.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> [SlowCorpus Cloud VM] Preparing Python environment..."
if [ ! -x "$ROOT/.venv/bin/corpus" ]; then
    python3 -m venv "$ROOT/.venv"
    "$ROOT/.venv/bin/pip" install --upgrade pip -q
    "$ROOT/.venv/bin/pip" install -e "$ROOT" -q
elif ! "$ROOT/.venv/bin/python" -c "import markdown, jinja2" 2>/dev/null; then
    "$ROOT/.venv/bin/pip" install -e "$ROOT" -q
fi

# Ensure LXGW WenKai CJK font is available on Linux VM so Typst renders Chinese razor-sharp
FONT_FILE="$ROOT/assets/fonts/LXGWWenKai.ttf"
mkdir -p "$ROOT/assets/fonts"
if [ -L "$FONT_FILE" ] && [ ! -e "$FONT_FILE" ]; then
    rm -f "$FONT_FILE"
fi
if [ ! -s "$FONT_FILE" ]; then
    echo "==> Downloading open-source LXGW WenKai CJK font for Linux Typst rendering..."
    curl -fsSL "https://github.com/lxgw/LxgwWenKai/releases/latest/download/LXGWWenKai-Regular.ttf" -o "$FONT_FILE" || true
fi

# Ensure CUSTOM_DOMAIN is set even without local .env in the Cloud VM
export CUSTOM_DOMAIN="${CUSTOM_DOMAIN:-slowcorpus.com}"
export SITE_TITLE="${SITE_TITLE:-SlowCorpus · 海外慢思考双语精读库}"
export SITE_SUBTITLE="${SITE_SUBTITLE:-每日双赛道严选唯一 Top 1 · AI/Agent 工程 × 认知科学/教育/硬件交互}"

echo "==> Running corpus ingest (Cloud VM mode, skipping local LAN rM2 probe)..."
"$ROOT/.venv/bin/corpus" ingest --no-sync-rm2

# Configure git identity if unset inside Cloud VM
if [ -z "$(git config user.name || true)" ]; then
    git config user.name "SlowCorpus GrokBot VM"
fi
if [ -z "$(git config user.email || true)" ]; then
    git config user.email "bot@slowcorpus.com"
fi

echo "==> Committing new corpus articles & Obsidian vault to main..."
git add \
    "corpus_vault/00_工作台总控/00_语料库总入口_MOC.md" \
    "corpus_vault/01_Inbox_每日投递与待审" \
    "corpus_vault/02_精选双语语料库" \
    "corpus_vault/03_知乎专栏草稿" \
    "corpus_vault/04_核心术语与表达库" \
    "corpus_vault/99_模板与PDF归档" \
    data/articles/ data/seen_urls.txt data/runner_ups_ledger.json
if ! git diff --cached --quiet; then
    git commit -m "chore(daily): Grok Bot Cloud VM daily corpus update ($(date +%Y-%m-%d))"
    git push origin main
else
    echo "No new changes to commit on main."
fi

echo "==> Publishing static site to gh-pages (Cloudflare Pages -> https://slowcorpus.com)..."
"$ROOT/scripts/publish_cloudflare_or_gh.sh"
echo "==> [SlowCorpus Cloud VM] All done! https://slowcorpus.com will refresh in ~30s."
