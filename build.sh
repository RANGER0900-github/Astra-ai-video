#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export LP_NUM_THREADS=${LP_NUM_THREADS:-2}
mkdir -p build
case "${1:-final}" in
  smoke) python tools/verify.py --render; exit ;;
  original) python draw.py; bash encode.sh; python mix.py; bash deliver.sh; exit ;;
  remix)
    [[ -f "${2:-}" ]] || { echo 'Pass the original slow MP3 as the second argument'; exit 2; }
    ffmpeg -v error -y -i "$2" -ar 48000 -ac 2 -c:a pcm_s16le song.wav
    python master.py
    audio=(-i charonMix.wav -af 'aresample=192000,alimiter=limit=0.77:level=0:latency=1,aresample=48000,volume=-2.5dB' -c:a aac -b:a 224k)
    ;;
  final) audio=(-i films/North-Tower-Charon.mp4 -c:a copy) ;;
  *) echo 'Use smoke, original, final, or remix'; exit 2 ;;
esac
python draw.py
bash recut.sh
ffmpeg -v error -y -i recut.mp4 "${audio[@]}" -map 0:v:0 -map 1:a:0 -c:v copy -movflags +faststart build/North-Tower-Charon.mp4
python tools/verify.py --file build/North-Tower-Charon.mp4
