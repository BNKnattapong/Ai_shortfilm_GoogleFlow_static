#!/usr/bin/env bash
# Join rendered chunks (in order) and add the audio track of the reference cut.
# usage: scripts/finish.sh reference_with_audio.mp4 out.mp4 chunk1.mp4 chunk2.mp4 ...
# Writes to /tmp first: ffmpeg's faststart pass can fail on some external drives.
set -euo pipefail
ref="$1"; out="$2"; shift 2
list=$(mktemp)
for c in "$@"; do echo "file '$(cd "$(dirname "$c")" && pwd)/$(basename "$c")'" >> "$list"; done
ffmpeg -v error -y -f concat -safe 0 -i "$list" -i "$ref" -map 0:v -map 1:a -c:v copy -c:a copy \
  -shortest -movflags +faststart /tmp/_final.mp4
cp /tmp/_final.mp4 "$out"
ffmpeg -v error -y -i "$out" -vf scale=540:960 -c:v libx264 -preset veryfast -crf 26 -c:a aac -b:a 128k \
  -movflags +faststart /tmp/_preview.mp4
cp /tmp/_preview.mp4 "${out%.mp4}_preview.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$out"
