from world import *

CROWN_FOV = 50
story = json.load(open("lines.json"))
starts = [
    0,
    2.75,
    5.5,
    7.75,
    10,
    13.7,
    16.1,
    19,
    21.6,
    23.5,
    26.1,
    28,
    30.1,
    32.5,
    33.65,
    35,
    37,
    38.5,
    40.5,
    42,
    43.75,
    45.35,
    46.5,
    49,
    51.4,
    53.85,
    55.35,
    56.5,
    57.55,
    59,
    61,
    62.5,
    64,
    66.3,
    68.5,
    70.5,
    72,
    75,
    76.7,
    79,
    81,
]


def sat(f):
    return max(0, min(1, f))


def smooth(f):
    f = sat(f)
    return f * f * (3 - 2 * f)


def frame(t):
    k = max(i for i, b in enumerate(starts) if b <= t)
    u = (t - starts[k]) / (starts[k + 1] - starts[k])
    v = smooth(u)
    j = u - 0.5
    warm = t < 10 or t >= 32.5
    sky, base = ("523878", "f8905a") if warm else ("112765", "a8bdcb")
    if 5.5 <= t < 10 or t >= 61:
        sky, base = "226599", "ffcc97"
    castle(t, warm)
    if 32.5 <= t < 38.5:
        sky, base = "862443", "ff763f"
        for j in range(36):
            v0 = (t * 0.52 + j * 0.381) % 1
            x = sin(j * 15.3) * 10 - 3 * v0
            y = 11.4 - 10 * v0
            z = -6 - 0.88 * (j % 6)
            line(I, "ff712a", (x, y, z), (x + 0.42, y + 1.4, z), 0.023, 2)
            ob(I, "o", "ffe68a", x, y, z, 0.042, 0.082, 0.04, 2)

    # shot cameras, subject heights
    def cam(x, y, z, h, f=46, X=0, Z=0):
        return (x, y, z), (X, h, Z), f

    def hero(P=I, tilt=0, yaw=0, hand=0, aim=-1, wing=0):
        human(P, "guard", t, tilt, yaw, hand, aim, blink, 0, wing)

    blink = max(0, 1 - abs((t + 0.35) % 3.79 - 1.9) * 12)
    if k == 0:
        hit = smooth((u - 0.61) / 0.37)
        P = T(
            0.7 - 1.4 * u,
            4.19 - 0.69 * u - hit * 1.82,
            -4 + 4 * u,
            a=hit * 0.42,
            c=-hit * 1.02,
            s=1.17,
        )
        dragon(P, t)
        if u > 0.31:
            a = smooth((u - 0.31) / 0.31)
            q = (-3.18 * (1 - a), -1.31 * (1 - a), 0.62 + 3.59 * (1 - a))
            line(P, white, q, (q[0] - 0.54, q[1] - 0.23, q[2] + 0.61), 0.028, 2)
            for z in range(16):
                ob(
                    P,
                    "o",
                    "ffb444",
                    sin(z * 9) * hit * 1.41,
                    0.11 + hit * cos(z * 9) * 1.32,
                    0.77 + hit * sin(z),
                    0.032,
                    0.064,
                    0.032,
                    2,
                    r=z,
                )
        C = cam(0.1, 0.28, 6, 4.1, 62)
    elif k == 1:
        # Crown lifted from the king, shared grip, then drawn toward the guard
        lift = smooth(u / 0.18)
        offer = smooth((u - 0.115) / 0.43)
        accept = smooth((u - 0.31) / 0.23)
        release = smooth((u - 0.59) / 0.27)
        settle = smooth((u - 0.63) / 0.35)
        x = -1.02 + 1.02 * offer + 0.37 * settle
        y = 2.865 + 0.26 * lift - 1.29 * offer - 0.31 * settle
        z = 0.27 * offer
        R = T(x, y, z, a=0.068 * offer, b=0.28 * offer)
        crown(R)
        hands = {}
        receive = {}
        for i in [-1, 1]:
            hands[i] = (
                np.array([x - 0.22 * offer, y - 0.056, z - i * (0.54 - 0.076 * offer)])
                * (1 - release)
                + np.array([-0.73, 1.05, 0.13 - i * 0.51]) * release
            )
            receive[i] = (
                np.array([0.74, 1.03, 0.135 + i * 0.51]) * (1 - accept)
                + np.array([x + 0.241, y - 0.067, z + i * 0.459]) * accept
            )
        human(
            T(-1.02, 0, 0, b=1.25),
            "king",
            t,
            0.09 * offer,
            0.12,
            blink=blink,
            grip=hands,
            nocrown=True,
        )
        human(
            T(1.02, 0, 0, b=-1.19),
            "guard",
            t,
            0.33 * accept,
            -0.15,
            blink=blink,
            grip=receive,
        )
        C = cam(0.02 + 0.25 * u, 2.54, 7.5 - 0.4 * u, 2.29 - 0.46 * offer, CROWN_FOV)
    elif k == 3:
        hero(tilt=0.22 - 0.18 * u)
        crown(T(0, 2.93 + 0.014 * sin(t * 3), 0))
        C = (
            cam(1.25 - u, 1.9, 3.6 - u * 0.14, 2.34, 38)
            if k == 1
            else cam(0.29 - 0.5 * u, 2.3, 2.47 - 0.3 * u, 2.19, 34)
        )
    elif k == 2:
        hero(T(b=pi))
        crown(T(0, 2.91, 0))
        C = cam(3 - 2 * u, 6.2 - u, 6, 1, 62)
    elif k in range(4, 13):
        h = smooth((t - 23.6) / 1.75)
        X = 1.04 + max(0, 19 - t) * 0.173
        A = T(-0.95, 0, 0, b=1.04)
        B = T(
            X, 0.045 * abs(sin(t * 6)) * (t < 19), 0, b=-1.14 + 0.04 * sin(6 * t), s=0.9
        )
        reach = smooth((t - 25.88) / 1.45)
        back = smooth((t - 27.4) / 1.7)
        guardgrip = {
            i: (
                -0.565 + 0.59 * reach - 0.31 * back,
                1.09 + 0.29 * reach - 0.13 * back,
                0.16 - i * 0.46 + 0.24 * i * reach,
            )
            for i in [-1, 1]
        }
        human(
            A,
            "guard",
            t,
            0.09 + 0.17 * reach + 0.12 * sin(t * 3) * back,
            -0.02 + 0.14 * sin(1.4 * t),
            blink=blink,
            smile=0.66 * smooth((t - 28) / 2),
            grip=guardgrip if t >= 23.5 else None,
        )
        human(
            B,
            "girl",
            t,
            -0.115 + 0.08 * cos(t * 2),
            0.12 * sin(t),
            h * (1 - back),
            -1,
            max(0, 1 - abs(t % 3.44 - 1.47) * 10),
            0.53 + 0.35 * sin(2 * t),
        )
        if t >= 23.5:
            q = B @ T(0, 0.76 + 0.695 * h, 0.39 + 0.61 * h)
            pos = q[:3, 3] * (1 - back) + np.array([-0.265, 1.256, 0.202]) * back
            bell(T(*pos, c=0.21 * sin(t * 4), s=1.09))
        C = [
            cam(1 + u, 1.32, 6 - u, 1.55, 44, X),
            cam(-0.2, 2.5, 7.9 - 0.6 * u, 1.42, 54, 0.32),
            cam(0.03, 1.88, 3.84 - 0.23 * u, 1.92, 34, X),
            cam(1, 1.8, 2.5, 2.1, 42, -0.95),
            cam(-0.29, 1.77, 6.47 - 0.3 * u, 1.7, 56),
            cam(-0.44, 1.34, 2.85 - 0.3 * u, 1.44, 42, 0.62),
            cam(-0.12, 1.45, 3.02, 1.41, 41, 0.105 - 0.31 * v, 0.31),
            cam(-0.25, 1.85, 2.51, 1.9, 39, 1.05),
            cam(0.58, 2.28, 1.88, 2.1, 37, -0.95),
        ][k - 4]
        if 16.50 <= t < 18.99:
            C = cam(X - 1.81, 0.183, 1.25, 0.33, 44, X, 0.12)
            for l in range(69):
                ob(
                    I,
                    "e",
                    "e5eafa",
                    0.55 + (l * 0.489) % 1.8,
                    0.003,
                    -0.62 + (l * 0.257) % 1.48,
                    0.236,
                    0.037,
                    0.183,
                )
            for l in range(25):
                x0 = X - 0.42 + 0.53 * ((l * 0.469 + t * 0.91) % 1)
                ob(
                    I,
                    "o",
                    "fffafa",
                    x0,
                    0.13 * abs(sin(11 * t + l * 3)),
                    0.17 + 0.21 * sin(l),
                    0.014,
                    0.018,
                    0.015,
                )
    elif k in (13, 14, 15, 16):
        if k == 13:
            hero(tilt=-0.52 * v)
            C = cam(0.25, 1.33, 2.85, 2.13, 42)
        else:
            P = T(
                2.2 - 0.53 * (t - 33),
                4.29 + 0.28 * sin(3 * t),
                -7 + (t - 33) * 1.31,
                b=-0.12,
                c=0.19 * cos(t),
                s=1.22,
            )
            dragon(P, t)
            C = (
                cam(-0.75, 0.5, 4.2, 4.22, 64, 0.5, -3)
                if k == 14
                else cam(1.6 - u, 2.3, 5.2, 4.54, 55, 0.4, -1)
                if k == 15
                else cam(-0.83, 4.32, 5.54 + u, 5, 42, -0.36, 1.43)
            )
    elif k in (17, 18, 19):
        human(I, "king", t, 0.02, -0.29 + 0.32 * v, 0.58 if k == 19 else 0, blink=blink)
        C = [
            cam(-1.45 + u, 0.51, 4.62 - u, 1.78, 53),
            cam(0.68, 2.21, 3.14, 2.46, 37),
            cam(-0.25, 1.9, 2.48 - 0.2 * v, 2.21, 33),
        ][k - 17]
    elif k in (20, 21, 22, 24, 25, 26, 27):
        ang = 2.98 * smooth((t - 54) / 1.75)
        shock = smooth((t - 51.4) / 0.61) * (1 - smooth((t - 53) / 1.25))
        human(
            T(b=ang),
            "guard",
            t,
            -0.13 + 0.18 * smooth((t - 53) / 1.9) + 0.15 * shock,
            -0.14 + 0.21 * sin(t),
            aim=smooth((t - 43.75) / 1.83) * (1 - 0.82 * smooth((t - 57.16) / 0.3)),
            blink=blink,
            smile=0.75 * shock,
        )
        C = {
            20: cam(2.93, 1.48, 2.09, 1.47, 55, 0, 0.5),
            21: cam(-1.19, 2, 3.43, 1.77, 41),
            22: cam(-0.23, 2.35, 2.41 - 0.24 * u, 2.23, 33),
            24: cam(-0.415, 2.31, 2.65 + 0.32 * u, 2.19, 34),
            25: cam(2.1 * sin(ang * 0.45), 2.01, 4.53, 1.66, 46),
            26: cam(2.7, 2, -0.63, 1.57, 56, 0, -0.55),
            27: cam(1.23, 1.68, -3.74, 1.68, 42, 0, -0.44),
        }[k]
    elif k == 23:
        dragon(T(y=2 + 0.04 * sin(t * 3)), t)
        C = cam(0.34 - 0.68 * u, 1.64, 2.94 - 0.44 * u, 1.63, 39, 0, 0.8)
    elif k in (28, 29):
        human(
            T(0, 0, -2),
            "king",
            t,
            0.32 * smooth((t - 58.7) / 1.5),
            0,
            0.42 * smooth((t - 59) / 1.2),
            blink=blink,
        )
        for dx in [-1, 1]:
            line(I, "151120", (0, 0.026, -0.65), (dx * 0.61, 0.026, 0.34), 0.117)
            for n in range(4):
                ang = 0.82 * n + dx * 0.45
                d = smooth((t - 58.67) / 1.4)
                if d > 0.01:
                    line(
                        I,
                        "ffb64a",
                        (0, 0.04, 0.61),
                        (dx * d * sin(ang) * 0.71, 0.04, 0.61 + d * cos(ang) * 0.81),
                        0.013,
                        2,
                    )
        f = smooth((t - 57.55) / 1.3)
        z = 5.8 - 5.19 * f
        y = 2.1 - 2.07 * f
        ob(I, "o", "171020", 0, 0.017, 0.11, 0.47, 0.012, 1.08)
        ob(I, "e", "171020", 0, 0.018, 1.18, 0.51, 0.012, 0.424)
        for n in range(-2, 3):
            tri(
                I,
                "171020",
                (0.2 * n - 0.13, 0.026, 1.48),
                (0.2 * n + 0.13, 0.026, 1.48),
                (0.235 * n, 0.026, 1.87 - 0.07 * abs(n)),
            )
        for i in [-1, 1]:
            line(I, "171020", (0.15 * i, 0.026, -1.95), (0.23 * i, 0.026, -0.5), 0.087)
        line(I, white, (0, y, z), (0, y + 0.62, z + 1.36), 0.026, 1)
        ob(I, "cone", gold, 0, y, z, 0.074, 0.16, 0.074, 1, a=-2.71)
        C = (
            cam(1.68, 0.69, 5.6 - 2 * u, 1.03, 61, 0, -0.6)
            if k == 28
            else cam(0.55 + u, 0.53, 2.87, 0.42, 48, 0, 0.67)
        )
    elif k in (30, 31):
        h = 2.85 * (1 - u * u) if k == 30 else 0.24 * abs(sin(10 * u)) * (1 - u)
        crown(T(0, 0.12 + h, 0, a=0.08 * h, b=t * 2, c=0.095 * h))
        C = (
            cam(0.87, 0.31, 3.55, 0.22 + h * 0.91, 47)
            if k == 30
            else cam(0.49, 0.34, 2.18 - 0.27 * u, 0.24, 43)
        )
    elif k in (32, 33, 34, 35):
        for i in [-1, 0, 1]:
            p = 1.44 * i
            f = smooth((t - 67.83 - 0.45 * abs(i)) / 0.99)
            B = T(
                p * (1 + f),
                max(t - 69, 0) ** 2 * 0.57 + 0.1 * f,
                abs(i) * -1.67,
                b=-0.17 * i,
                s=0.91,
            )
            human(
                B,
                "girl" if not i else "guard",
                t,
                -0.32 * f,
                0.07 * sin(t),
                0.23,
                blink=blink,
                smile=0.77,
                wing=f,
            )
        C = [
            cam(-1 + 2 * u, 1.47, 7.96, 1.22, 59),
            cam(0.5 - u, 2.04, 3.71 - 0.48 * u, 1.98, 36),
            cam(0.52, 1.02, 6.57 + u * 1.12, 2.02, 65),
            cam(0.57, 1.13, 7.77, 3.28 + u * 3, 68),
        ][k - 32]
    else:
        f = smooth((t - 76.64) / 1.54)
        human(
            I,
            "guard",
            t,
            0.45 - 0.71 * smooth((t - 75.9) / 1.48),
            wing=f,
            blink=blink,
            smile=smooth((t - 79.15) / 1.27),
        )
        if t >= 75:
            burst = smooth((t - 75.12) / 1.45)
            for side in [-1, 1]:
                pts = [
                    (0.41, 1.68),
                    (0.32, 1.60),
                    (0.36, 1.54),
                    (0.201, 1.43),
                    (0.267, 1.371),
                    (0.118, 1.263),
                    (0.19, 1.20),
                    (0.049, 1.08),
                ]
                for idx, ((x, y), (xx, yy)) in enumerate(zip(pts, pts[1:])):
                    d = sat(burst * 7 - idx)
                    if d > 0:
                        a = (side * x, y, 0.329)
                        b = (side * (x + d * (xx - x)), y + d * (yy - y), 0.329)
                        line(I, "201421", a, b, 0.018)
                        if t < 77.85:
                            line(
                                I,
                                "ffbd53",
                                (a[0], a[1], 0.348),
                                (b[0], b[1], 0.348),
                                0.009,
                                2,
                            )
                for j in range(18):
                    h = t - 76.04 - j * 0.046
                    if 0 < h < 1.43:
                        ob(
                            I,
                            "e",
                            gold if j % 3 else iron,
                            side * (0.32 + h * (0.3 + 1.4 * abs(sin(j)))),
                            1.56 + h * (1.25 + sin(17 * j)) - 1.65 * h * h,
                            0.43 + 0.46 * h,
                            0.026,
                            0.059,
                            0.022,
                            1,
                            a=h * 5,
                            r=j + h * 8,
                        )
        C = [
            cam(1.12 - u, 2.84, 3.21, 2.09, 43),
            cam(0.19, 1.12, 2.04, 1.46, 41),
            cam(-0.48 + u, 1, 4.7 + 3.17 * v, 1.64, 59),
            cam(0.32, 1.86, 2.55, 2.23, 34),
        ][k - 36]
    return render(*C, sky, base)


if __name__ == "__main__":
    for i, t in enumerate(starts[:-1]):
        im = frame((t + starts[i + 1]) * 0.5)
        cv2.imwrite("p%02d.jpg" % i, cv2.resize(im, (138, 245))[:, :, ::-1])
