from bed import *
import subprocess
from scipy.ndimage import maximum_filter1d, gaussian_filter1d

voice = load("take0")
track = np.zeros(N, "f")
w = load("read7")
picks = {
    i + 7: (w, a, b)
    for i, (a, b) in enumerate(
        [
            (0.54, 2.37),
            (2.79, 5.35),
            (5.79, 7.59),
            (8.01, 8.7),
            (9.21, 10.18),
            (10.7, 11.6),
            (12.01, 15.01),
            (15.5, 16.48),
            (16.87, 19.37),
            (19.7, 21.70),
            (21.86, 24.79),
            (25.01, 26.3),
            (26.59, 27.9),
            (28.37, 30.95),
        ]
    )
}

for i in range(21):
    source, a, b = picks[i] if i in picks else (voice, take[i], end[i])
    w = source[round((a - 0.104) * 24000) : round((b + 0.079) * 24000)]
    w = ss.resample_poly(w, 2, 1)
    speed = max(1, (b - a) / (new[i + 1] - onset(i) - 0.27)) if i in picks else 1
    if 0.94 < speed < 1.06:
        speed = 1
    if speed != 1:
        w = np.frombuffer(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-f",
                    "f32le",
                    "-ar",
                    "48000",
                    "-ac",
                    "1",
                    "-i",
                    "-",
                    "-af",
                    "atempo=%.4f" % speed,
                    "-f",
                    "f32le",
                    "-",
                ],
                input=w.astype("f").tobytes(),
            ),
            dtype="f",
        ).copy()
    w = ss.sosfilt(ss.butter(2, 75, fs=hz, btype="highpass", output="sos"), w)
    w *= (
        min(12, 0.131 / w.std())
        * ([1.22 if i == 10 else 0.91 if i in [6, 12, 19] else 1][0])
    )
    w *= np.clip(
        np.minimum(np.arange(len(w)) / 1800, np.arange(len(w))[::-1] / 2600), 0, 1
    )
    start = round((onset(i) - 0.104 / speed) * hz)
    track[start : start + len(w)] += w
track = np.tanh(track * 1.18)
lvl = np.sqrt((track.reshape(-1, 480) ** 2).mean(1))
env = np.repeat(
    gaussian_filter1d(np.clip(maximum_filter1d(lvl, 27) / 0.064, 0, 1), 9), 480
)
music = load("bed")
music -= 0.36 * ss.sosfilt(
    ss.butter(2, [400, 4200], fs=hz, btype="bandpass", output="sos"), music, axis=0
)
music *= (
    (0.57 - 0.33 * env)
    * np.interp(
        time,
        [0, 31, 35, 36.35, 39, 45, 54, 59, 63, 65, 67],
        [1, 1, 0.74, 0.67, 1, 1, 1, 1.13, 0.96, 1.21, 1],
    )
)[:, None]
if np.any(music):
    print(
        "voice to music dB",
        20 * np.log10(track[env > 0.7].std() / music[env > 0.7].std()),
    )
mix = track[:, None] + music + 0.72 * load("sounds")
save("charonMix", np.tanh(mix * 1.25) * 0.966)
