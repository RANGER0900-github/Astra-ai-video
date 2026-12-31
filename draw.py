from film import *
import os

os.makedirs("raw", exist_ok=True)
for i in range(81 * 24):
    if i % 120 == 0:
        print(i, flush=True)
    fn = "raw/%04d.jpg" % i
    if os.path.exists(fn):
        with open(fn, "rb") as source:
            if os.path.getsize(fn) > 2:
                source.seek(-2, 2)
                if source.read() == bytes.fromhex("ffd9"):
                    continue
    tmp = fn + ".tmp.jpg"
    if not cv2.imwrite(tmp, frame(i / 24)[:, :, ::-1], [1, 97]):
        raise IOError(fn)
    os.replace(tmp, fn)
