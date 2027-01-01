"""Render a full quality silent action test with the exact segment encoder."""

import sys, subprocess as sp
from pathlib import Path
from captions import np, post, old, new
from film import frame

a, b = map(float, sys.argv[1:3])
output = Path(sys.argv[3])
if not 0 <= a < b <= 67 or output.exists() or output.suffix != ".mp4":
    raise ValueError("Need start end fresh.mp4")
p = sp.Popen(
    "ffmpeg -v error -n -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset veryfast -crf 16 -an".split()
    + [str(output)],
    stdin=sp.PIPE,
)
try:
    for j in range(round(a * 30), round(b * 30)):
        t = j / 30
        u = np.interp(t, new, old)
        p.stdin.write(post.post(frame(u)[:, :, ::-1].copy(), u, t).tobytes())
finally:
    p.stdin.close()
    if p.wait():
        raise RuntimeError("encode failed")
