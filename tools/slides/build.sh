#!/usr/bin/env bash
# Build a lesson's PowerPoint deck into slides/.
#   tools/slides/build.sh L22
# Needs: Node (npm install in tools/slides once), the repo .venv, Google Chrome (figure rendering).
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
lesson="${1:?usage: build.sh L22}"
cd "$root"
[ -d tools/slides/node_modules ] || (cd tools/slides && npm install --silent)
.venv/bin/python tools/slides/prepare_assets.py "$lesson"
deck="$(node tools/slides/build.js "$lesson")"
.venv/bin/python tools/slides/postprocess.py "$deck" slides/assets/theme.json
echo "built $deck"
