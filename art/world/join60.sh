#!/bin/sh
# join60.sh FOLDER: the finished 60 a second film from FOLDER-all/.
cd "$(dirname "$0")/out"; ffmpeg -v error -y -framerate 60 -i "$1-all/%04d.png" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -movflags +faststart blender-flight-60.mp4
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -show_entries format=size -of csv=p=0 blender-flight-60.mp4
