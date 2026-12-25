#!/bin/bash
# finish.sh OUT.mp4 [video bitrate, default 3900k] : sound mix + join full/seg*.mp4
set -e
python3 audio.py
ffmpeg -v error -y -i voice.wav -af loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000 v2.wav
ffmpeg -v error -y -i v2.wav -i fx.wav -filter_complex "amix=2:normalize=0,alimiter=limit=0.84:level=0" mix.wav
ls full/seg*.mp4 | sed "s/^/file /" > list.txt
ffmpeg -v error -y -f concat -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v ${2:-3900k} -maxrate 8M -bufsize 14M -x264-params aq-mode=3 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$1"
ffprobe -v error -show_entries format=duration,size -of compact "$1"
