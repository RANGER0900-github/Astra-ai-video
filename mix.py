import numpy as np, wave

hz = 48000


def read(name):
    with wave.open(name + ".wav") as f:
        return (
            np.frombuffer(f.readframes(f.getnframes()), "<i2")
            .reshape(-1, 2)
            .astype("f")
            / 32768
        )


narr = read("speech")
music = read("score")
fx = read("fx")


def norm(a):
    return a / max(0.01, np.abs(a).max())


time = np.arange(len(narr)) / hz
out = (
    narr * 0.96
    + music
    * np.interp(
        time,
        [0, 0.25, 8, 10, 28, 32, 35, 41, 42, 45, 54, 60, 64, 68, 71.4, 72, 79, 81],
        [
            0.73,
            0.43,
            0.39,
            0.59,
            0.5,
            0.43,
            0.5,
            0.25,
            0.21,
            0.44,
            0.34,
            0.55,
            0.37,
            0.47,
            0.62,
            0.3,
            0.5,
            0,
        ],
    )[:, None]
)
for delay, vol in [(0.074, 0.068), (0.129, 0.043), (0.237, 0.028)]:
    d = int(hz * delay)
    out[d:] += vol * narr[:-d]


def add(t, w, g):
    i = round(hz * t)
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
with wave.open("mix.wav", "wb") as f:
    f.setparams((2, 2, hz, 0, "NONE", "NONE"))
    f.writeframes((np.tanh(out * 1.17) * 32000).astype("<i2").tobytes())
