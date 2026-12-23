#!/usr/bin/env bash
# Local Mac companion daemon (invoked by launchd every 10 minutes).
# 1. Quietly pulls any new daily articles pushed by Grok Bot Cloud VM to origin/main
#    (automatically updating local Obsidian corpus_vault/).
# 2. Probes reMarkable 2 (Wi-Fi 192.168.31.234 or USB 10.11.99.1) and pushes pending PDFs.
set -euo pipefail

export PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# 1. Pull new Cloud VM commits from origin/main if available
if git remote get-url origin >/dev/null 2>&1; then
    if git fetch origin main --quiet 2>/dev/null; then
        LOCAL_REV="$(git rev-parse HEAD)"
        REMOTE_REV="$(git rev-parse origin/main)"
        if [ "$LOCAL_REV" != "$REMOTE_REV" ]; then
            echo "[$(date '+%Y-%m-%d %H:%M:%S')] Pulling new daily corpus from origin/main..."
            git pull --rebase --autostash origin main --quiet || true
        fi
    fi
fi

# 2. Sync any pending PDFs (including newly pulled Cloud VM PDFs) to reMarkable 2
"$ROOT/.venv/bin/corpus" sync-rm2 --quiet
