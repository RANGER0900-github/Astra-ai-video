from post import *
import glob

a = []
for i in [int(float(x) * 24) for x in sys.argv[1:]]:
    im = post(cv2.imread("raw/%04d.jpg" % i), i / 24)
    a.append(cv2.resize(im, (180, 320)))
cv2.imwrite("check.jpg", np.hstack(a))
