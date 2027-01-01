#!/bin/bash
set -eu
export LP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python cut.py
ffmpeg -loglevel error -y -f concat -safe 0 -i list.txt -i "${1:-study.mp4}" -map 0:v -map 1:a -c copy -movflags +faststart -metadata title="The Bell of North Tower | Enchanted Edition" "${2:-out.mp4}"
