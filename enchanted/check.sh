set -e
p=$1
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames,r_frame_rate -of compact "$p"
ffmpeg -v error -xerror -i "$p" -map 0:v -map 0:a -f null -
for f in "$p" "${2:-study.mp4}";do
 ffmpeg -loglevel error -i "$f" -map 0:a -c copy -f hash -
done
md5sum "$p"
