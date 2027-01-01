from captions import *
from film import frame
import os, subprocess, time

os.makedirs("parts", exist_ok=True)
start = time.time()
with open("list.txt", "w") as out:
    for a in range(0, 2010, 150):
        target = "parts/%04d.mp4" % a
        print("file " + target, file=out)
        if os.path.isfile(target):
            continue
        p = subprocess.Popen(
            "ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 2 -preset veryfast -crf 16 -an parts/temp.mp4".split(),
            stdin=subprocess.PIPE,
        )
        for j in range(a, min(2010, a + 150)):
            t = j / 30
            u = np.interp(t, new, old)
            im = post.post(frame(u)[:, :, ::-1].copy(), u, t)
            p.stdin.write(im.tobytes())
            if j % 30 == 0:
                print(j, round(time.time() - start, 2), flush=True)
            if j % 15 == 0:
                cv2.imwrite(
                    "parts/%04d.jpg" % j,
                    cv2.resize(im, (180, 320), interpolation=cv2.INTER_AREA),
                )
        p.stdin.close()
        if p.wait():
            raise RuntimeError("encoder")
        os.replace("parts/temp.mp4", target)
