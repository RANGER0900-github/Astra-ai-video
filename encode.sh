set -eo pipefail
python post.py | ffmpeg -y -v error -f rawvideo -s 720x1280 -r 24 -pix_fmt bgr24 -i - -vf 'scale=out_color_matrix=bt709,format=yuv420p' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 2 -c:v libx264 -preset veryfast -crf 16 picture.mp4
