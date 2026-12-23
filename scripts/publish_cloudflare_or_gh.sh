#!/usr/bin/env bash
# Build static site_dist/ and publish it to the `gh-pages` branch (for GitHub Pages)
# OR deploy directly via Cloudflare Wrangler Pages if `npx wrangler` is authenticated.
# NOTE: Requires you to first add your GitHub remote (`git remote add origin <url>`).
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Building static site into site_dist/..."
"$ROOT/.venv/bin/corpus" build-site

if [[ "${1:-}" == "--cloudflare" ]]; then
    echo "==> Deploying site_dist/ to Cloudflare Pages via wrangler..."
    npx wrangler pages deploy "$ROOT/site_dist" --project-name=slowcorpus
    exit 0
fi

if ! git remote get-url origin >/dev/null 2>&1; then
    echo "No git remote 'origin' configured yet."
    echo "Create a GitHub repository first, then run:"
    echo "  git remote add origin git@github.com:<your-user>/<your-repo>.git"
    echo "  ./scripts/publish_cloudflare_or_gh.sh"
    exit 1
fi

TMP_WT="$(mktemp -d)"
trap 'git worktree remove --force "$TMP_WT" 2>/dev/null || rm -rf "$TMP_WT"' EXIT

git fetch origin gh-pages --quiet 2>/dev/null || true
if git show-ref --verify --quiet refs/remotes/origin/gh-pages; then
    git branch -f gh-pages origin/gh-pages
    git worktree add "$TMP_WT" gh-pages
elif git show-ref --verify --quiet refs/heads/gh-pages; then
    git worktree add "$TMP_WT" gh-pages
else
    git worktree add --detach "$TMP_WT"
    (cd "$TMP_WT" && git checkout --orphan gh-pages && git rm -rf . >/dev/null 2>&1 || true)
fi

rm -rf "$TMP_WT"/*
cp -R "$ROOT/site_dist"/. "$TMP_WT"/

cd "$TMP_WT"
git add -A
if git diff --cached --quiet; then
    echo "No static site changes to publish."
    exit 0
fi
git commit -m "publish: update InkCorpus static site ($(date +%Y-%m-%d\ %H:%M))"
git push origin gh-pages
echo "==> Published to origin/gh-pages!"
