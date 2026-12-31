set -eo pipefail
ffmpeg -loglevel error -y -i picture.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags faststart -metadata title="The Bell of North Tower" build/North-Tower.mp4
ffprobe -loglevel error -show_entries stream=duration,codec_name,nb_frames,width,height build/North-Tower.mp4
md5sum build/North-Tower.mp4
