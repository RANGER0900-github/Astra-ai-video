"""Sample every decoded frame of any local video. No source frames are exported."""

import csv, sys, subprocess as sp
import numpy as np
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit("python tools/analyze.py input.mp4 output.csv")
out = Path(sys.argv[2])
if out.exists():
    sys.exit("Choose a new CSV path")
p = sp.Popen(
    [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-i",
        sys.argv[1],
        "-map",
        "0:v:0",
        "-vf",
        "scale=90:160:flags=area",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ],
    stdout=sp.PIPE,
)
values = []
prev = None
while data := p.stdout.read(90 * 160 * 3):
    rgb = np.frombuffer(data, np.uint8).reshape(160, 90, 3).astype(np.int16)
    d = 0 if prev is None else np.abs(rgb - prev).mean()
    y = rgb.mean((0, 1)) @ [0.2126, 0.7152, 0.0722]
    values.append((d, y))
    prev = rgb
if p.wait() or not values:
    sys.exit("Decode failed")
delta = np.array(values)[:, 0]
cuts = [0] + [
    i for i, d in enumerate(delta) if d > 23 and d == delta[max(0, i - 4) : i + 5].max()
]
with out.open("x") as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(
        ["zero_based_frame", "mean_abs_RGB_delta", "luma", "candidate_start", "segment"]
    )
    for i, (d, y) in enumerate(values):
        w.writerow(
            [
                i,
                round(d, 4),
                round(y, 4),
                int(i in cuts),
                np.searchsorted(cuts, i, side="right"),
            ]
        )
print(len(values), "frames,", len(cuts), "candidate segments")
