#!/usr/bin/env bash
# Install or uninstall a lightweight macOS launchd agent that runs every 10 minutes:
# 1. Pulls new daily articles published by Grok Bot Cloud VM from GitHub origin/main into local Obsidian vault.
# 2. Probes Wi-Fi / USB for an online reMarkable 2 and silently pushes pending bilingual PDFs.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/com.mac.bilingual-corpus.rm2sync.plist"

if [[ "${1:-}" == "--uninstall" ]]; then
    launchctl unload "$PLIST" 2>/dev/null || true
    rm -f "$PLIST"
    echo "Uninstalled $PLIST"
    exit 0
fi

mkdir -p "$HOME/Library/LaunchAgents" "$ROOT/data/logs"
chmod +x "$ROOT/scripts/mac_pull_and_sync_rm2.sh"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.mac.bilingual-corpus.rm2sync</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>${ROOT}/scripts/mac_pull_and_sync_rm2.sh</string>
  </array>
  <key>WorkingDirectory</key>
  <string>${ROOT}</string>
  <key>StartInterval</key>
  <integer>600</integer>
  <key>StandardOutPath</key>
  <string>${ROOT}/data/logs/rm2-sync.log</string>
  <key>StandardErrorPath</key>
  <string>${ROOT}/data/logs/rm2-sync.err</string>
  <key>RunAtLoad</key>
  <true/>
</dict>
</plist>
EOF

launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed & loaded launchd agent: $PLIST (every 600s: git pull + rM2 silent sync)"
