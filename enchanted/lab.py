"""Generate contact sheets at actual playback times. Keep every revision."""

import argparse
from pathlib import Path
import film
from captions import post, cv2, np, new, old

p = argparse.ArgumentParser()
p.add_argument("output", type=Path)
p.add_argument("times", nargs="*", type=float)
p.add_argument("--compare", action="store_true")
p.add_argument("--clean", action="store_true")
a = p.parse_args()
if a.output.exists():
    p.error("Choose another revision name.")
ts = a.times or [2.76, 3.45, 4.08, 4.53, 5.18]
if not all(0 <= t < 67 for t in ts):
    p.error("Playback times must be in [0,67).")
rows = []
for lens in [38, 50, 62] if a.compare else [film.CROWN_FOV]:
    film.CROWN_FOV = lens
    cells = []
    for t in ts:
        u = np.interp(t, new, old)
        im = post.post(film.frame(u)[:, :, ::-1].copy(), u, -1 if a.clean else t)
        cell = cv2.resize(im, (216, 384), interpolation=cv2.INTER_AREA)
        cell = cv2.copyMakeBorder(
            cell, 0, 32, 0, 0, cv2.BORDER_CONSTANT, value=(35, 24, 16)
        )
        cv2.putText(
            cell,
            f"{t:.2f}s" + (f"   FOV {lens}" if a.compare else ""),
            (9, 405),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (224, 234, 252),
            1,
            cv2.LINE_AA,
        )
        cells.append(cell)
    rows.append(np.hstack(cells))
assert cv2.imwrite(str(a.output), np.vstack(rows))
