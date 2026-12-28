#!/bin/bash
# junta as duas metades com o som: bash monta.sh saida.mp4
set -e
printf "file v0.mp4\nfile v1.mp4\n" > l.txt
ffmpeg -y -v error -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af highpass=f=60,loudnorm=I=-15:TP=-1.5 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart "$1"
ffprobe -v error -show_entries stream=codec_type,width,height,duration:format=size -of compact "$1"
