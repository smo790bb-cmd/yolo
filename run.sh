#!/bin/bash
# يبني الفيديو كامل: المشاهد -> الصوت -> الدمج
set -e
mkdir -p out
[ -f fonts/cairo700.ttf ] || { npm i @fontsource/cairo; python3 build_fonts.py; }
python3 make_video.py timeline
for i in $(seq 0 10); do python3 make_video.py scene $i; echo "scene $i done"; done
python3 make_srt.py
python3 make_intro.py out/intro.mp4
cd out
(echo "file 'intro.mp4'"; for i in $(seq 0 10); do printf "file 's%02d.mp4'\n" $i; done) > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy v.mp4
python3 ../make_music.py $(ffprobe -v error -show_entries format=duration -of csv=p=0 v.mp4)
ffmpeg -y -loglevel error -i v.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest "YOLO drones explainer.mp4"
echo "Done: out/YOLO drones explainer.mp4"
