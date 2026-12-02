#!/bin/bash
# usage: render.sh file.py Scene [poster_time_seconds]
set -e
PY=/tmp/claude-0/-home-user-STMProject/6c508e38-9d27-5c2a-bddc-742e893398c2/scratchpad/venv/bin/python
D=$(cd "$(dirname "$0")" && pwd)
cd "$D"
$PY -m manim -r 1920,1080 --fps 30 --media_dir /tmp/claude-0/-home-user-STMProject/6c508e38-9d27-5c2a-bddc-742e893398c2/scratchpad/mmedia -v WARNING --progress_bar none --disable_caching "$1" "$2" >/dev/null
f=$(find /tmp/claude-0/-home-user-STMProject/6c508e38-9d27-5c2a-bddc-742e893398c2/scratchpad/mmedia/videos -name "$2.mp4" | head -1)
OUT=$D/../media
mkdir -p $OUT
ffmpeg -y -loglevel error -i "$f" -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -movflags +faststart -an $OUT/$2.mp4
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/$2.mp4)
t=${3:-$(python3 -c "print(max(0,$dur-0.5))")}
ffmpeg -y -loglevel error -ss $t -i $OUT/$2.mp4 -frames:v 1 $OUT/$2.png
echo "$2 dur=$dur size=$(du -h $OUT/$2.mp4 | cut -f1)"
