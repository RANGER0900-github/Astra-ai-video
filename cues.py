from scipy.io.wavfile import read
import numpy as np, sys

h, x = read(sys.argv[1])
w = h // 100
x = x[: len(x) // w * w].reshape(-1, w)
a = np.max(abs(x.astype(float)), 1) > 330
print(
    " ".join(
        "%.2f-%.2f" % (i / 100, j / 100)
        for i, j in zip(*[iter(np.where(np.diff(np.r_[1, a, 1]))[0])] * 2)
        if j - i > 18
    )
)
