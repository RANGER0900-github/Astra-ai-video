from timing import *
import scipy.signal as ss
from scipy.io.wavfile import read, write

hz = 48000


def load(f):
    return read(f + ".wav")[1].astype("f") / 32768


def save(f, a):
    write(f + ".wav", hz, (np.clip(a, -0.995, 0.995) * 32767).astype("i2"))


def norm(a):
    return a / max(0.001, abs(a).max())


song = load("song")
fx = load("fx")
N = hz * 67
time = np.arange(N) / hz
out = np.zeros((N, 2), "f")


def piece(start, offset, duration, fade, tail):
    w = song[round(offset * hz) : round(offset * hz) + round(duration * hz)]
    t = np.arange(len(w)) / hz
    w = w * 0.135 / w.std()
    out[round(start * hz) : round(start * hz) + len(w)] += (
        w * np.minimum(1, np.minimum(t / fade, (duration - t) / tail))[:, None]
    )


piece(0, 0.04, 24, 0.4, 1.25)
piece(22.75, 145.55, 44.25, 1.25, 2.4)
save("bed", out)
out *= 0


def add(t, w, g):
    i = round(hz * nt(t))
    w = norm(w.copy())
    l = min(len(w), len(out) - i)
    w = w[:l]
    w *= np.minimum(1, np.minimum(np.arange(l) / 350, np.arange(l)[::-1] / 3400))[
        :, None
    ]
    out[i : i + l] += w * g


def cue(t, start, end, g, speed=1):
    w = fx[round(start * hz) : round(end * hz)]
    add(t, w[(np.arange(0, len(w) - 1, speed)).astype(int)], g)


for t in [1.55, 26.05, 49.25, 78.9]:
    cue(t, 0.13, 3.85, 0.128, 0.87)
for t in [0, 34.22, 68.18, 76.86]:
    cue(t, 4.01, 7.85, 0.093, 0.72)
cue(62.42, 11.07, 13.31, 0.24, 0.83)
cue(62.44, 0.21, 2.5, 0.077, 0.53)
cue(76.54, 14.0, 18, 0.31, 0.91)
cue(31.04, 14.09, 18, 0.155, 0.81)
cue(58.56, 15.26, 18, 0.28)
r = np.random.default_rng(92)
for t, sec, v in [
    (44, 1.57, 0.04),
    (57.37, 0.58, 0.24),
    (54, 0.9, 0.056),
    (68.28, 1.06, 0.13),
]:
    n = np.arange(round(sec * hz))
    waveform = r.normal(0, 1, len(n))
    f = np.convolve(waveform, np.ones(25), "same") * np.sin(np.pi * n / len(n)) ** 2
    add(t, np.stack([f, np.roll(f, 700)], 1), v)
save("sounds", out)
