#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> [InkCorpus] Running daily Obsidian Inbox ingest..."
"$ROOT/.venv/bin/corpus" ingest
echo "==> [InkCorpus] Done! Open corpus_vault in Obsidian or visit http://127.0.0.1:8765"
