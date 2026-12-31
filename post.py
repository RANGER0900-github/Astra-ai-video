import cv2, numpy as np, sys, json, random, math, os, time
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

cv2.setNumThreads(1)
W, H = 720, 1280
R = random.Random(14)
particles = [
    (R.random() * W, R.random() * H, R.random(), R.random() * 6) for _ in range(180)
]
y, x = np.ogrid[-1:1:1280j, -1:1:720j]
v = np.maximum(0, (x * x + y * y - 0.38) / 1.62)
vig = np.uint8(255 * (1 - 0.34 * v**1.6))
vig = cv2.merge([vig] * 3)
lines = json.load(open("lines.json"))
texts = []
for l in lines:
    words = l["text"].split()
    lengths = np.array([len(w) ** 0.56 + 0.6 for w in words])
    b = l["start"]
    L = l["end"] - b
    for w, q in zip(words, lengths / sum(lengths)):
        texts.append((b, b + q * L + 0.08, w))
        b += q * L


@lru_cache(None)
def caption(w, step):
    s = [58, 66, 63, 61][step]
    ft = ImageFont.truetype("Fredoka.ttf", s)
    ft.set_variation_by_axes([690, 100])
    a = Image.new("RGBA", (680, 130))
    d = ImageDraw.Draw(a)
    key = w.lower().strip(".,")
    c = (
        "#ff535d"
        if key
        in ("shoot", "dragon", "fire", "shadow", "killed", "tear", "red", "order")
        else "#ffcc46"
        if key
        in (
            "king",
            "crown",
            "bell",
            "golden",
            "arrow",
            "wings",
            "armour",
            "bow",
            "sunrise",
            "girl",
            "me",
        )
        else "#fffbef"
    )
    for h, b in [(6, "#100a19"), (0, c)]:
        d.text(
            (340, 63 + h),
            w,
            font=ft,
            fill=b,
            anchor="mm",
            stroke_width=6,
            stroke_fill="#150d1b",
        )
    return cv2.cvtColor(np.array(a), cv2.COLOR_RGBA2BGRA)


def blend(im, overlay, x, y):
    h, w = overlay.shape[:2]
    reg = im[y : y + h, x : x + w]
    alpha = overlay[:, :, 3, None].astype("f") / 255
    reg[:] = reg + (overlay[:, :, :3].astype("f") - reg) * alpha


def post(im, t, clock=None):
    if clock is None:
        clock = t
    warm = 32.5 <= t < 61
    tiny = cv2.resize(im, (120, 214), interpolation=cv2.INTER_AREA)
    bloom = cv2.GaussianBlur(cv2.subtract(tiny, (158, 158, 158, 0)), (13, 13), 3)
    im = cv2.addWeighted(im, 0.92, cv2.resize(bloom, (720, 1280)), 0.36, 1)
    if warm:
        im = cv2.add(im, (5, 0, 6, 0))
    elif 10 <= t < 32.5:
        im = cv2.add(im, (12, 4, 0, 0))
    for i, (x, y, z, r) in enumerate(particles):
        if i > 54 and not (10 <= t < 32.5 or warm):
            break
        px = int((x + 24 * math.sin(r + t * (z + 0.3)) + t * 18) % 740) - 10
        py = int((y + (1 if 10 <= t < 32.5 else -1) * (35 + 154 * z) * t) % 1300) - 10
        col = (
            (47, 145 + int(80 * z), 255)
            if warm
            else (255, 249, 230)
            if t < 32.5
            else (114, 215, 255)
        )
        if 185 < px < 535 and 280 < py < 820 and i % 3:
            continue
        cv2.ellipse(
            im,
            (px, py),
            (1 + int(2 * z**3), 1 + int((6 if warm else 2) * z**3)),
            15,
            0,
            360,
            col,
            -1,
            cv2.LINE_AA,
        )
    im = cv2.multiply(im, vig, scale=1 / 255)
    for a, b, w in texts:
        if a <= clock < b:
            blend(im, caption(w, min(3, int((clock - a) * 24))), 20, 860)
            break
    fl = max(
        [
            max(0, 1 - abs(t - s) / 0.29) * amp
            for s, amp in [
                (10, 0.87),
                (32.5, 0.64),
                (57.55, 0.8),
                (61, 0.81),
                (68.5, 0.82),
                (77.16, 0.6),
            ]
        ]
    )
    if fl > 0:
        im = cv2.addWeighted(im, 1 - fl, im, 0, fl * 246)
    if t > 80:
        im = cv2.convertScaleAbs(im, alpha=max(0, 81 - t))
    return im


if __name__ == "__main__":
    for i in range(1944):
        f = "raw/%04d.jpg" % i
        if not os.path.exists(f):
            raise FileNotFoundError(f)
        im = cv2.imread(f)
        if im is None:
            time.sleep(0.3)
            im = cv2.imread(f)
        sys.stdout.buffer.write(post(im, i / 24).tobytes())
