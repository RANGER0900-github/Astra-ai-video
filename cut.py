from timing import *
import post, cv2, sys

post.texts.clear()
for i, l in enumerate(post.lines):
    ws = l["text"].split()
    lengths = np.array([len(w.strip(".,")) ** 0.69 + 0.45 for w in ws])
    times = np.r_[0, np.cumsum(lengths) / sum(lengths) * dur(i)]
    if i == 0:
        times = [
            0,
            0.14,
            0.54,
            0.71,
            1.04,
            1.2,
            1.59,
            2.76,
            2.91,
            3.29,
            3.55,
            3.69,
            3.89,
            4.35,
        ]
    if i == 6:
        times = [0, 0.22, 0.59, 0.74, 1.42, 1.51, 1.67, 1.94, 2.15, 2.32]
    if i == 13:
        times = [0, 0.11, 0.44, 0.85, 1.81, 2.12, 2.34, 2.47, 2.84]
    for w, a, b in zip(ws, times, times[1:]):
        post.texts.append((onset(i) + a, onset(i) + b, w))
    post.texts[-1] = (post.texts[-1][0], onset(i) + dur(i) + 0.22, ws[-1])
for j in range(2010):
    t = j / 30
    u = np.interp(t, new, old)
    i = min(1943, round(u * 24))
    im = cv2.imread("raw/%04d.jpg" % i)
    im = post.post(im, u, t)
    sys.stdout.buffer.write(im.tobytes())
