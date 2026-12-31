"""Check finished media and optionally exercise every shot using EGL."""

import argparse, sys, subprocess as sp, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timing import *
import cv2

p = argparse.ArgumentParser()
p.add_argument("--file", default="films/North-Tower-Charon.mp4")
p.add_argument("--render", action="store_true")
args = p.parse_args()


def check(condition, label):
    if not condition:
        raise ValueError(label)


check(
    len(old) == len(new) == 22
    and np.all(np.diff(new) > 0)
    and np.all(np.diff(old) > 0),
    "invalid clocks",
)
check(
    len(json.load(open("lines.json"))) == len(take) == len(end) == len(delay) == 21,
    "inconsistent narration",
)
info = json.loads(
    sp.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", args.file]
    )
)
v, a = info["streams"]
check(
    (
        v["width"],
        v["height"],
        v["codec_name"],
        v["pix_fmt"],
        v["avg_frame_rate"],
        int(v["nb_frames"]),
    )
    == (720, 1280, "h264", "yuv420p", "30/1", 2010),
    "picture format",
)
check(
    a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and a["channels"] == 2,
    "audio format",
)
check(all(abs(float(x["duration"]) - 67) < 0.04 for x in (v, a)), "duration")
if args.render:
    from film import starts, frame

    check(len(starts) == 41 and starts[-1] == 81, "shot count")
    for j, (x, y) in enumerate(zip(starts, starts[1:])):
        im = frame((x + y) / 2)
        check(im.shape == (1280, 720, 3) and im.std() > 8, "blank shot " + str(j))
    print("Rendered 40 nonblank midpoint frames.")
else:
    sp.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", args.file, "-f", "null", "-"],
        check=True,
    )
print("Verified", args.file)
