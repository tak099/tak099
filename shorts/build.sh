#!/usr/bin/env bash
# Builds one finished Short: animation + voice + music, in one MP4.
# Usage: ./build.sh <short folder name> [theme: dark|light|pop] [mood: lofi|electro|piano|marimba] [voice]
# Example: ./build.sh short1 dark lofi af_heart
set -euo pipefail
cd "$(dirname "$0")"
NAME=${1:?Give a folder name from videos/, for example short1}
THEME=${2:-dark}; MOOD=${3:-lofi}; VOICE=${4:-af_heart}
SCENE=videos/$NAME/scene.html
TMP=$(mktemp -d)
mkdir -p output

node engine/render.js "$SCENE" "$THEME" "$TMP/video.mp4"
SECS=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$TMP/video.mp4")
python3 engine/voice.py "$SCENE" "$TMP/voice.wav" "$SECS" "$VOICE"
SEED=$(printf '%s' "$NAME" | cksum | cut -d' ' -f1)
python3 engine/music.py "$TMP/voice.wav" "$TMP/mix.wav" "$SECS" "$MOOD" "$SEED"

OUT=output/$NAME-$THEME-$MOOD.mp4
ffmpeg -v error -y -i "$TMP/video.mp4" -i "$TMP/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
rm -rf "$TMP"
echo "Done: $OUT"
