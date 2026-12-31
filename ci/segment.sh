#!/usr/bin/env bash
# Desenha UM trecho (segmento) de um video, em 1080x1920 final. Uso: ci/segment.sh <clip> <numero-do-trecho>
set -euo pipefail
CLIP="$1"
SEG="$2"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
cat > settings.json <<JSON
{"voice": {"provider": "kokoro"}, "blender": "$ROOT/ci/blender", "render_jobs": 1}
JSON
CLIPDIR="$ROOT/bounce/clips/$CLIP"
# o plano pode pedir menos amostras (cenas noturnas pesadas)
SAMPLES=$(python3 -c "import json,sys;print(int(json.load(open(sys.argv[1])).get('samples',24)))" "$CLIPDIR/plan.json")
SEG="$SEG" python3 bounce/run.py "$CLIPDIR/story.py" --fps 24 --res 1080x1920 --samples "$SAMPLES" \
  --quality final --sheet-only --out "$CLIPDIR/segs/$SEG"
ls "$CLIPDIR/segs/$SEG/frames" | wc -l
