#!/usr/bin/env bash
# 01SCALE-V1-E0-58: records the 60-second intro video from a local build of the site (npm run video).
#
# Writes video-out/intro-light.mp4, video-out/intro-dark.mp4 and a poster for each theme
# (public/intro/poster-<theme>.jpg). video-out/ is not committed; the MP4s go to Vercel Blob
# (scripts/video/upload.mjs). Needs: node with playwright and chromium, python3 with kokoro-onnx
# and soundfile, and ffmpeg. The voice model (about 350 MB) is downloaded once into $VIDEO_MODELS.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
export VIDEO_WORK="${VIDEO_WORK:-$ROOT/video-out}"
VIDEO_MODELS="${VIDEO_MODELS:-$HOME/.cache/01scale-video}"
PORT="${VIDEO_PORT:-3100}"
export VIDEO_BASE="http://localhost:$PORT"
export VIDEO_PAD=0.2
MODEL_URL="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"

mkdir -p "$VIDEO_WORK" "$VIDEO_MODELS" "$ROOT/public/intro"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$VIDEO_MODELS/$f" ] || curl -sSfL -o "$VIDEO_MODELS/$f" "$MODEL_URL/$f"
done

echo "1/5 Voice"
python3 "$ROOT/scripts/video/tts.py" "$VIDEO_WORK" "$VIDEO_MODELS"
inputs=(); filter=""; labels=""
for i in $(seq 1 9); do
  inputs+=(-i "$VIDEO_WORK/audio/$i.wav")
  filter+="[$((i - 1)):a]apad=pad_dur=$VIDEO_PAD[a$i];"
  labels+="[a$i]"
done
ffmpeg -y -v error "${inputs[@]}" \
  -filter_complex "${filter}${labels}concat=n=9:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]" \
  -map "[out]" -ar 48000 "$VIDEO_WORK/voice.wav"

echo "2/5 Site"
cd "$ROOT"
[ -d .next ] || npm run build
npx next start -p "$PORT" >"$VIDEO_WORK/server.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT
for _ in $(seq 1 60); do curl -sf -o /dev/null "$VIDEO_BASE/" && break; sleep 1; done

echo "3/5 Screens (light and dark together)"
node scripts/video/render.js light &
LIGHT=$!
node scripts/video/render.js dark
wait $LIGHT

echo "4/5 Encode"
# Mostly still screens of text: CRF 27 with a long keyframe interval keeps each file near 5.5 MB at 1080p.
# AC3 caps each file at 6 MB, so a recording over it is encoded again one step smaller (up to CRF 31).
MAX_BYTES=6000000
for theme in light dark; do
  for crf in 27 28 29 30 31; do
    ffmpeg -y -v error -f concat -safe 0 -i "$VIDEO_WORK/frames-$theme.txt" -i "$VIDEO_WORK/voice.wav" \
      -vf "fps=30,format=yuv420p" -c:v libx264 -preset slow -crf "$crf" -tune stillimage -g 300 \
      -c:a aac -b:a 96k -shortest -movflags +faststart "$VIDEO_WORK/intro-$theme.mp4"
    size=$(stat -c %s "$VIDEO_WORK/intro-$theme.mp4")
    echo "  $theme: CRF $crf, $size bytes"
    [ "$size" -le "$MAX_BYTES" ] && break
  done
  if [ "$size" -gt "$MAX_BYTES" ]; then echo "intro-$theme.mp4 is over 6 MB even at CRF 31" >&2; exit 1; fi
done

echo "5/5 Posters (the end card)"
for theme in light dark; do
  ffmpeg -y -v error -i "$VIDEO_WORK/poster-$theme.jpg" -vf scale=960:-1 -q:v 4 "$ROOT/public/intro/poster-$theme.jpg"
done

ls -l "$VIDEO_WORK"/intro-*.mp4 "$ROOT"/public/intro/poster-*.jpg
