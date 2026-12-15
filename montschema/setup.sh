#!/usr/bin/env bash
# MontSchema studio. Safe to re-run. Studio: $MONTSCHEMA_HOME, else ~/MontSchemaStudio.
set -e
SK="$(cd "$(dirname "$0")" && pwd)"
if [ -n "$MONTSCHEMA_HOME" ]; then S="$MONTSCHEMA_HOME"; else S="$HOME/MontSchemaStudio"; fi
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing: brew install ffmpeg"; exit 1; }
command -v node >/dev/null || { echo "Node.js is missing: install it from nodejs.org"; exit 1; }
mkdir -p "$S/src/episodes" "$S/public" "$S/tools"
for f in package.json package-lock.json tsconfig.json remotion.config.ts src/index.ts; do [ -f "$S/$f" ] || cp "$SK/template/$f" "$S/$f"; done
# the engine and fonts always come from the skill (the skill is the source of truth; tools/sync.sh copies studio fixes back)
rsync -a "$SK/template/src/engine/" "$S/src/engine/"; rsync -a "$SK/template/public/fonts/" "$S/public/fonts/"
rsync -a "$SK/tools/" "$S/tools/"
[ -f "$S/src/Root.tsx" ] || printf "import React from 'react';\nimport { Composition } from 'remotion';\nimport { loadFonts } from './engine/fonts';\n\nloadFonts();\n\nexport const Root: React.FC = () => (\n  <>\n  </>\n);\n" > "$S/src/Root.tsx"
cd "$S"; [ -d node_modules/remotion ] || npm ci
command -v uv >/dev/null || { echo "uv is missing: curl -LsSf https://astral.sh/uv/install.sh | sh"; exit 1; }
[ -d .venv ] || uv venv --python 3.12 .venv -q
uv pip install --python .venv/bin/python -q numpy scipy pillow requests faster-whisper
command -v mlx_whisper >/dev/null || echo "(word timing: install mlx-whisper with 'uv tool install mlx-whisper', or pip install faster-whisper)"
echo "ready: $S"
