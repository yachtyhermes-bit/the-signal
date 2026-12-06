#!/bin/bash
# One-command deploy: build → sync → push to Vercel
# Source of truth is _backup_dist/ for CSS/JS

set -e
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_DIR"

echo "🔨 Building from _backup_dist/..."
node build.js

echo "📦 Syncing dist/ → /tmp/vercel-deploy/..."
rm -rf /tmp/vercel-deploy
cp -r dist /tmp/vercel-deploy

# Copy Vercel project config so it deploys to correct project (the-signal)
if [ -d ".vercel" ] && [ -f ".vercel/project.json" ]; then
  cp -r .vercel /tmp/vercel-deploy/.vercel
  echo "  ✅ .vercel/ project config copied"
fi
if [ -f "vercel.json" ]; then
  cp vercel.json /tmp/vercel-deploy/vercel.json
  echo "  ✅ vercel.json copied"
fi

echo "🚀 Deploying to Vercel (production)..."
cd /tmp/vercel-deploy
# `vercel` is not on PATH for cron shells; prefer the project-local binary.
if command -v vercel >/dev/null 2>&1; then
  VERCEL_BIN="$(command -v vercel)"
else
  VERCEL_BIN="/home/chino/thesignal/node_modules/.bin/vercel"
fi
"$VERCEL_BIN" --prod --yes --archive=tgz

echo "✅ Deployed to https://readthesignal.net"

# Free-tier deployment storage is 10 GB; each deploy is ~80 MB, so keep the tail short.
cd "$REPO_DIR"
echo "🧹 Pruning old deployments (keeping 3)..."
/home/chino/video-venv/bin/python3 scripts/vercel_prune.py --keep 3 || echo "  ⚠️  prune skipped (non-fatal)"
