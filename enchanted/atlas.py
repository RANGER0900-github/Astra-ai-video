"""Produce a visual index from the actual decoded picture and camera clock."""

import csv, sys, cv2
from pathlib import Path
from timing import *
from film import starts

out = Path("guide")
notes = (out / "directions.txt").read_text().splitlines()
assert len(notes) == len(starts) - 1
v = cv2.VideoCapture(sys.argv[1])
assert v.get(cv2.CAP_PROP_FPS) == 30
rows = []
for j in range(2010):
    t = j / 30
    u = np.interp(t, new, old)
    k = int(np.searchsorted(starts, u, side="right"))
    rows.append(
        [
            j,
            round(t, 5),
            round(u, 5),
            k,
            int(np.searchsorted(new, t, side="right")),
            j // 150 * 150,
        ]
    )
with open(out / "timeline.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("frame final_s scene_s shot line chunk".split())
    w.writerows(rows)
sheet = []
with open(out / "ATLAS.md", "w") as f:
    print(
        "# The 40 camera setups\n\nLeft to right, 12%, 50% and 88% through each setup. Times are playback seconds. Frame numbers start at zero. The foot insert is inside setup 07. The spoken line can span several cameras.\n",
        file=f,
    )
    for k, note in enumerate(notes, 1):
        ids = [r[0] for r in rows if r[3] == k]
        a, b = ids[0], ids[-1]
        samples = [round(a + (b - a) * p) for p in (0.12, 0.5, 0.88)]
        frames = []
        for j in ids:
            assert v.grab()
            if j in samples:
                ok, im = v.retrieve()
                assert ok
                frames.append(cv2.resize(im, (216, 384), interpolation=cv2.INTER_AREA))
        fn = f"shot{k:02}.jpg"
        cv2.imwrite(str(out / fn), np.hstack(frames))
        if k in (2, 5, 16, 30, 39):
            sheet.append(frames[1])
        print(
            f"## {k:02} · {a / 30:.2f}–{(b + 1) / 30:.2f} s · frames {a}–{b}\n\n{note.strip()}\n\n![Frames {samples}]({fn})\n",
            file=f,
        )
assert not v.grab()
cv2.imwrite(str(out / "cover.jpg"), np.hstack(sheet))
