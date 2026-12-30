#!/usr/bin/env bash
# Desenha um video do projeto, aplica marca e tela final. Uso: ci/render.sh <nome-do-clip>
set -euo pipefail
CLIP="$1"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
cat > settings.json <<JSON
{"voice": {"provider": "kokoro"}, "blender": "$ROOT/ci/blender", "render_jobs": 1}
JSON
if [ "$CLIP" = "demo" ]; then
  python3 make_video.py demo
else
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "bounce/clips/$CLIP/audio/vo_raw.mp3")
  [ -f "bounce/clips/$CLIP/audio/music.wav" ] || ffmpeg -v error -y -stream_loop -1 -i marca/musica.mp3 -t "$DUR" -ar 48000 -ac 2 "bounce/clips/$CLIP/audio/music.wav"
  python3 make_video.py voice "$CLIP" --target "$DUR"
  python3 make_video.py check "$CLIP"
  python3 make_video.py final "$CLIP"
fi
python3 marca/finalizar.py "bounce/clips/$CLIP/out.mp4"
