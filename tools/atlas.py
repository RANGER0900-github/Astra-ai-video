"""Extract review images from the delivered film. Run at repository root."""

import sys, ast, csv, json
from pathlib import Path

sys.path.insert(0, ".")
from timing import *
import cv2
from PIL import Image, ImageDraw, ImageFont


def assigned(f, key):
    for e in ast.parse(Path(f).read_text()).body:
        if isinstance(e, ast.Assign) and getattr(e.targets[0], "id", "") == key:
            return e.value


starts = ast.literal_eval(assigned("film.py", "starts"))
pairs = ast.literal_eval(assigned("master.py", "picks").generators[0].iter.args[0])
titles = Path("docs/beats.txt").read_text().splitlines()
assert len(titles) == len(starts) - 1 == 40
lines = json.loads(Path("lines.json").read_text())
with open("docs/voice.csv", "w") as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(
        [
            "line",
            "script",
            "old_s",
            "cut_s",
            "target_voice_s",
            "take",
            "in_s",
            "out_s",
            "atempo",
            "slot_s",
        ]
    )
    for i, l in enumerate(lines):
        a, b = (take[i], end[i]) if i < 7 else pairs[i - 7]
        speed = 1 if i < 7 else max(1, (b - a) / (new[i + 1] - onset(i) - 0.27))
        w.writerow(
            [
                i + 1,
                l["text"],
                old[i],
                new[i],
                round(onset(i), 3),
                "take0" if i < 7 else "read7",
                a,
                b,
                round(speed, 4) if speed >= 1.06 else 1,
                round(new[i + 1] - new[i], 3),
            ]
        )
grid = np.arange(2010) / 30
indices = np.minimum(1943, np.rint(np.interp(grid, new, old) * 24)).astype(int)
ids = np.searchsorted(starts, indices / 24, side="right") - 1
with open("docs/conform.csv", "w") as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(["output_frame", "seconds", "source_frame", "shot"])
    for j, k in enumerate(indices):
        w.writerow([j, round(j / 30, 5), k, ids[j] + 1])
print("unique", len(set(indices)))
pics = {}
md = [
    "| Shot | Camera clock | Final clock | Frames | Direction |",
    "|---:|---:|---:|---:|---|",
]
for i, title in enumerate(titles):
    x = np.where(ids == i)[0]
    pics[x[len(x) // 2]] = i
    md.append(
        f"| {i + 1:02d} | {starts[i]:.2f}–{starts[i + 1]:.2f} | {x[0] / 30:.2f}–{(x[-1] + 1) / 30:.2f} | {x[0]}–{x[-1]} | {title} |"
    )
Path("docs/shots.md").write_text("\n".join(md) + "\n")
c = cv2.VideoCapture("films/North-Tower-Charon.mp4")
canvas = Image.new("RGB", (1000, 8 * 368), "#0d1221")
pen = ImageDraw.Draw(canvas)
font = ImageFont.truetype("Fredoka.ttf", 18)
for j in range(2010):
    assert c.grab()
    if j not in pics:
        continue
    i = pics[j]
    im = Image.fromarray(c.retrieve()[1][:, :, ::-1])
    x = i % 5 * 200 + 8
    y = i // 5 * 368 + 7
    canvas.paste(im.resize((184, 327), Image.Resampling.LANCZOS), (x, y))
    pen.text(
        (x, y + 329), f"{i + 1:02d}    /    {j / 30:05.2f} s", font=font, fill="#f7d592"
    )
canvas.save("docs/atlas.jpg", quality=91)
banner = Image.new("RGB", (920, 327))
for j, i in enumerate([1, 6, 16, 20, 34]):
    x = i % 5 * 200 + 8
    y = i // 5 * 368 + 7
    banner.paste(canvas.crop((x, y, x + 184, y + 327)), (184 * j, 0))
banner.save("docs/cover.jpg", quality=94)
