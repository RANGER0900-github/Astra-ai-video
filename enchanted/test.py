from film import *
import post

a = []
for t in map(float, sys.argv[1:]):
    im = post.post(frame(t)[:, :, ::-1], t, -1)
    a.append(cv2.resize(im, (135, 240), interpolation=cv2.INTER_AREA))
cv2.imwrite(
    "test.jpg", np.vstack([np.hstack(a[i : i + 8]) for i in range(0, len(a), 8)])
)
