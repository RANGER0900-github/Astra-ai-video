import numpy as np, moderngl as gl, cv2, sys, math, random, json, subprocess
from math import *
from pyrr import Matrix44 as M
from PIL import Image, ImageFont, ImageDraw

cv2.setNumThreads(1)
ctx = gl.create_standalone_context(backend="egl")
W, H = 1080, 1920
fb = ctx.simple_framebuffer((W, H))
dep = ctx.depth_texture((1024, 1024))
shadow = ctx.framebuffer(depth_attachment=dep)
dep.repeat_x = dep.repeat_y = False
vs = """#version 330
in vec3 pos,nor; in mat4 m; in vec4 tint; uniform mat4 VP,light; out vec3 p,n,local;out vec4 col,sc;
void main(){local=pos;p=(m*vec4(pos,1)).xyz;n=normalize(transpose(inverse(mat3(m)))*nor);sc=light*vec4(p,1);col=tint;gl_Position=VP*vec4(p,1);}"""
prog = ctx.program(vertex_shader=vs, fragment_shader=open("material.glsl").read())
textures = []
for idx, (name, fn) in enumerate(
    [
        ("panorama", "sky0.jpg"),
        ("stone", "cobblestone_floor_08.jpg"),
        ("moss", "mossy_rock.jpg"),
    ],
    1,
):
    img = cv2.imread(fn)[:, :, ::-1]
    tex = ctx.texture((img.shape[1], img.shape[0]), 3, img.tobytes())
    tex.build_mipmaps()
    tex.use(idx)
    prog[name] = idx
    textures.append(tex)
sp = ctx.program(
    vertex_shader="""#version 330
in vec3 pos; in mat4 m; uniform mat4 light; void main(){gl_Position=light*m*vec4(pos,1);}""",
    fragment_shader="""#version 330
void main(){}""",
)
meshes = {}


def mesh(k, data):
    b = ctx.buffer(np.array(data, "f").tobytes())
    ins = ctx.buffer(reserve=5000 * 80)
    meshes[k] = (
        ins,
        ctx.vertex_array(
            prog, [(b, "3f 3f", "pos", "nor"), (ins, "16f 4f /i", "m", "tint")]
        ),
        ctx.vertex_array(sp, [(b, "3f 12x", "pos"), (ins, "16f 16x /i", "m")]),
        [],
    )


def unit(a):
    return a / max(1e-8, np.linalg.norm(a))


for name, r in [("b", 0.12), ("e", 0.32), ("c", 0.01)]:
    data = []
    for axis in range(3):
        for side in [-1, 1]:

            def vertex(u, v):
                p = np.roll([side, u, v], axis)
                q = np.clip(p, -1 + r, 1 - r)
                n = unit(p - q)
                return [*(q + r * n), *n]

            a = [-1, -1 + r, 1 - r, 1]
            for u, v in zip(a, a[1:]):
                for i, j in zip(a, a[1:]):
                    q = [vertex(u, i), vertex(u, j), vertex(v, j), vertex(v, i)]
                    data.extend(q[l] for l in (0, 1, 2, 2, 3, 0))
    mesh(name, data)
for name in ["o", "cone", "cyl", "ring"]:
    data = []
    L = 16
    K = 10 if name == "o" else 6 if name == "ring" else 1

    def point(i, j):
        t = 2 * pi * i / L
        h = j / K
        a = (h - 0.5) * pi
        if name == "o":
            x = cos(a)
            y = sin(a)
            n = [cos(t) * x, y, sin(t) * x]
        elif name == "ring":
            x = 0.88 + 0.12 * cos(2 * tau * h / 2)
            y = 0.12 * sin(tau * h)
            n = [cos(t) * cos(tau * h), sin(tau * h), sin(t) * cos(tau * h)]
        else:
            x = 1 - h if name == "cone" else 1
            y = h * 2 - 1
            n = [cos(t), 0.5 if name == "cone" else 0, sin(t)]
        return [x * cos(t), y, x * sin(t), *n]

    for i in range(L):
        for j in range(K):
            q = [point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1)]
            data.extend(q[l] for l in (0, 1, 2, 2, 3, 0))
        if K == 1:
            for j in (0, 1):
                data.extend(
                    [[0, j * 2 - 1, 0, 0, j * 2 - 1, 0], point(i, j), point(i + 1, j)]
                )
    mesh(name, data)
mesh("tri", [[0, 0, 0, 0, 0, 1], [1, 0, 0, 0, 0, 1], [0, 1, 0, 0, 0, 1]])
I = np.eye(4)


def T(x=0, y=0, z=0, a=0, b=0, c=0, s=1):
    A, B, C = cos(a), cos(b), cos(c)
    u, v, w = sin(a), sin(b), sin(c)
    return np.array(
        [
            [s * B * C, s * (v * u * C - A * w), s * (A * v * C + u * w), x],
            [s * w * B, s * (u * v * w + A * C), s * (w * v * A - u * C), y],
            [-s * v, s * B * u, s * A * B, z],
            [0, 0, 0, 1],
        ]
    )


from functools import lru_cache


@lru_cache(None)
def color(k):
    return [int(k[i : i + 2], 16) / 255 for i in (0, 2, 4)]


def draw(k, m, c, l=0):
    meshes[k][3].append([*m.T.flat, *color(c), l])


def ob(P, k, c, x, y, z, X, Y, Z, l=0, a=0, b=0, r=0):
    m = P @ T(x, y, z, a, b, r)
    m[:3, :3] *= (X, Y, Z)
    draw(k, m, c, l)


def line(P, c, p, q, w, l=0, k="cyl"):
    x, y, z = np.subtract(q, p)
    ob(
        P,
        k,
        c,
        *((np.array(p) + q) * 0.5),
        w,
        sqrt(x * x + y * y + z * z) * 0.5,
        w,
        l,
        atan2(hypot(x, z), y),
        atan2(x, z),
    )


def tri(P, c, p, q, r):
    m = I.copy()
    m[:3, 3] = p
    m[:3, 0] = np.subtract(q, p)
    m[:3, 1] = np.subtract(r, p)
    m[:3, 2] = np.cross(m[:3, 0], m[:3, 1])
    draw("tri", P @ m, c)


def render(eye, focus, fov, sky, base):
    def cam(e, f):
        return M.look_at(e, f, (0, 1, 0), dtype="f")

    sun = unit(np.array([-4.0, 6.0, 4.0]))
    F = np.array(focus)
    light = cam(F + sun * 15, F) @ M.orthogonal_projection(
        -5, 5, -5, 5, 0.1, 40, dtype="f"
    )
    prog["VP"].write(
        (cam(eye, focus) @ M.perspective_projection(fov, W / H, 0.045, 130, dtype="f"))
        .astype("f")
        .tobytes()
    )
    for p in [sp, prog]:
        p["light"].write(light.astype("f").tobytes())
    for k, c in [
        ("sky", color(sky)),
        ("base", color(base)),
        ("sun", sun),
        ("eye", eye),
    ]:
        prog[k].value = tuple(c)
    ctx.enable(gl.DEPTH_TEST)
    shadow.use()
    shadow.clear()
    for k, (buf, vao, sv, ls) in meshes.items():
        if ls:
            buf.write(np.array(ls, "f").tobytes())
            sv.render(instances=len(ls))
    fb.use()
    fb.clear(*color(base))
    dep.use(0)
    for buf, vao, sv, ls in meshes.values():
        if ls:
            vao.render(instances=len(ls))
            ls.clear()
    return np.frombuffer(fb.read(), np.uint8).reshape(H, W, 3)[::-1].copy()


gold = "ffb944"
iron = "7186a5"
dark = "141831"
red = "bc183b"
white = "ffeac4"
black = "100f22"


def crown(P):
    for y in [-0.082, 0.085]:
        ob(P, "ring", "ffe086", 0, y, 0, 0.59, 0.2, 0.59, 1)
    for i in range(20):
        A = P @ T(b=i * pi / 10)
        ob(A, "o", white, 0, 0, 0.54, 0.022, 0.022, 0.022, 0.72)
        if i % 2 == 0:
            ob(A, "o", gold, 0, 0.39 if i % 4 else 0.48, 0.45, 0.031, 0.041, 0.031, 1)

    ob(P, "cyl", gold, 0, 0, 0, 0.53, 0.075, 0.53, 1)
    for i in range(10):
        A = P @ T(b=i * pi / 5)
        ob(A, "cone", gold, 0, 0.15, 0.45, 0.133, 0.21 if i % 2 else 0.3, 0.13, 1)
        ob(A, "e", red, 0, 0.015, 0.525, 0.053, 0.067, 0.027, 0.7, r=0.78)


def bell(P):
    ob(P, "o", gold, 0, 0, 0, 0.138, 0.17, 0.138, 1)
    ob(P, "cone", gold, 0, -0.015, 0, 0.215, 0.22, 0.215, 1)
    ob(P, "ring", white, 0, -0.22, 0, 0.217, 0.19, 0.217, 1)
    ob(P, "o", "ff9829", 0, -0.238, 0, 0.065, 0.069, 0.065, 1)
    ob(P, "ring", gold, 0, 0.19, 0, 0.066, 0.09, 0.066, 1, a=pi / 2)
    ob(P, "b", white, 0, -0.11, 0.158, 0.036, 0.036, 0.012, 2, r=0.78)


def bow(P, d, flight=False):
    for i in [-1, 1]:
        p = (0, 0, 0)
        for j in range(1, 7):
            q = (0, i * j * 0.162, -0.009 * j * j)
            line(P, gold if j in (1, 6) else "7f442a", p, q, 0.031, 1)
            p = q
        line(P, white, p, (0, 0, -0.47 - d * 0.62), 0.005)
    if flight:
        return
    line(P, "dbb07a", (0, 0, -0.47 - d * 0.62), (0, 0, 1.14 - d * 0.62), 0.014)
    ob(P, "cone", iron, 0, 0, 1.14 - d * 0.62, 0.055, 0.12, 0.055, 1, a=pi / 2)


def human(
    P,
    who,
    t,
    tilt=0,
    yaw=0,
    hand=0,
    aim=-1,
    blink=0,
    smile=0,
    wing=0,
    grip=None,
    nocrown=False,
):
    g = who == "girl"
    king = who == "king"
    cloth = red if g else "521552" if king else "19316a"
    hair = "e67a38" if g else "ccd3da" if king else "311f2a"
    skin = "ffca9d" if g else "da9065"
    for i in [-1, 1]:
        walk = 0.29 * i * sin(t * 6) if g and 10 <= t < 19 else 0
        L = P @ T(y=0.8, a=walk) @ T(y=-0.8)
        ob(L, "b", skin if g else "30233a", i * 0.192, 0.445, 0, 0.178, 0.415, 0.19)
        ob(
            L,
            "e",
            skin if g else "21192a",
            i * 0.192,
            0.13 if g else 0.176,
            0.084,
            0.19,
            0.115 if g else 0.17,
            0.256,
        )
        if not g:
            ob(L, "b", gold, i * 0.192, 0.34, 0, 0.188, 0.027, 0.198, 0.8)
    P = P @ T(y=0.014 * sin(t * 3))
    ob(
        P,
        "b",
        cloth,
        0,
        1.02,
        -0.29,
        0.57,
        0.92,
        0.085,
        -0.26,
        a=0.18 * sin(t * 2) * 0.3 + 0.14,
    )
    ob(
        P,
        "b",
        cloth if g or king else iron,
        0,
        1.27,
        0,
        0.42,
        0.48,
        0.261,
        -0.21 if g or king else 0.58,
    )
    ob(P, "b", "35223a", 0, 0.95, 0, 0.44, 0.078, 0.28)
    ob(P, "b", gold, 0, 0.95, 0.292, 0.093, 0.095, 0.018, 0.9, r=pi / 4)
    if g:
        ob(P, "cone", red, 0, 0.91, 0, 0.645, 0.572, 0.6, -0.25)
        for h in [0.355, 0.41, 0.63]:
            ob(P, "ring", gold, 0, h, 0, 0.834 - 0.59 * h, 0.083, 0.79 - 0.55 * h, 0.83)
    for i in [-1, 1]:
        for j in range(5):
            ob(
                P,
                "o",
                gold,
                i * (0.091 + 0.058 * j),
                1.37 + 0.047 * j,
                0.305,
                0.018,
                0.018,
                0.014,
                1,
            )
        for j in range(3):
            line(
                P,
                gold,
                (i * 0.36, 1.26 - 0.084 * j, 0.265),
                (i * 0.10, 1.125 - 0.056 * j, 0.269),
                0.011,
                0.88,
            )
        ob(
            P,
            "b",
            cloth,
            i * 0.433,
            0.725,
            0.223,
            0.112,
            0.286,
            0.051,
            -0.25,
            r=i * 0.145,
        )
        ob(P, "b", gold, i * 0.472, 0.495, 0.278, 0.104, 0.021, 0.024, 1, r=i * 0.145)
        for j in range(5):
            ob(
                P,
                "b",
                cloth,
                i * (0.08 + j * 0.127),
                0.93,
                -0.438 - 0.056 * sin(j * 2.7 + t * 2),
                0.096,
                0.78 + 0.062 * cos(j),
                0.065,
                -0.26,
                a=0.12 + 0.078 * sin(t * 3 + j),
            )
        ob(
            P, "cyl", gold, i * 0.192, 0.56, 0, 0.197, 0.022, 0.211, 0.69
        ) if not g else None
    ob(P, "cyl", cloth, 0, 1.737, 0, 0.51, 0.079, 0.415, -0.23)
    ob(P, "b", gold, 0, 1.461, 0.298, 0.111, 0.111, 0.029, 1, r=0.78)

    for i in [-1, 1]:
        line(P, gold, (i * 0.4, 1.65, 0.27), (0, 1.31, 0.27), 0.026, 1)
        for jj in range(4):
            ob(
                P,
                "o",
                "ffe2ad",
                i * 0.4,
                1.02 + jj * 0.073,
                0.274,
                0.012,
                0.012,
                0.013,
                0.82,
            )
        ob(
            P,
            "e",
            red if g else gold if king else iron,
            i * 0.48,
            1.56,
            0,
            0.284,
            0.23,
            0.337,
            0.65 if not g else 0,
            r=-i * 0.15,
        )
        ob(P, "b", gold, i * 0.51, 1.46, 0, 0.265, 0.036, 0.33, 1, r=-i * 0.15)
        u = (i * 0.56, 1.5, 0)
        v = (i * 0.63, 1.06, 0.17 + hand * 0.27)
        w = (i * (0.57 - 0.43 * hand), 0.718 + 0.69 * hand, 0.22 + 0.62 * hand)
        if grip is not None:
            w = tuple((np.linalg.inv(P) @ np.r_[grip[i], 1])[:3])
            v = (i * 0.61, 1.14 + (w[1] - 1.23) * 0.64, 0.27 + w[2] * 0.34)
        if aim >= 0:
            w = (0.22 if i == 1 else 0.125, 1.64, 1.08 if i == 1 else 0.61 - 0.62 * aim)
            v = (0.44 if i == 1 else -0.59, 1.53, 0.59 if i == 1 else 0.36 - 0.58 * aim)
        line(P, cloth, u, v, 0.164, 0, "b")
        line(P, cloth if g else iron, v, w, 0.155, 0.45, "b")
        line(
            P,
            gold,
            np.add(np.multiply(v, 0.29), np.multiply(w, 0.71)),
            np.add(np.multiply(v, 0.2), np.multiply(w, 0.8)),
            0.16,
            0.8,
            "b",
        )
        glove = skin if g else "5e2d24" if king else "322336"
        ob(P, "e", glove, *w, 0.135, 0.13, 0.136)
        for j in range(4):
            ob(
                P,
                "e",
                glove,
                w[0] + i * 0.092,
                w[1] + 0.064 - j * 0.043,
                w[2] + 0.071,
                0.076,
                0.023,
                0.078,
                r=0.075 * i,
            )
        ob(
            P,
            "o",
            glove,
            w[0] - i * 0.083,
            w[1] + 0.06,
            w[2] + 0.092,
            0.052,
            0.064,
            0.098,
        )
        ob(P, "o", gold, i * 0.547, 1.548, 0.338, 0.058, 0.058, 0.022, 1)
        for j in range(4):
            ob(
                P,
                "o",
                gold,
                i * (0.375 + 0.081 * j),
                1.47 - 0.012 * j,
                0.337,
                0.018,
                0.018,
                0.019,
                1,
            )
    if aim >= 0:
        bow(P @ T(0.22, 1.64, 1.08), aim, t > 57.33)
    ob(P, "b", "00bfcd", 0, 1.46, 0.335, 0.071, 0.071, 0.035, 1, r=0.78)
    if wing > 0:
        wings(P @ T(0, 1.48, -0.4, s=wing), t)
    Q = P @ T(0, 1.81, 0, tilt, yaw, 0.035 * sin(t * 2))
    if g:
        ob(Q, "e", red, 0, 0.47, -0.167, 0.69, 0.724, 0.55)
        ob(Q, "cyl", red, 0, -0.05, 0, 0.55, 0.105, 0.425)
    ob(Q, "e", skin, 0, 0.422, 0.023, 0.54, 0.495, 0.466)
    ob(Q, "e", hair, 0, 0.83, -0.025, 0.578, 0.224, 0.488)
    for i in [-1, 1]:
        ob(Q, "e", hair, 0.495 * i, 0.54, -0.02, 0.093, 0.41 if g else 0.303, 0.424)
        if g:
            ob(Q, "e", hair, 0.475 * i, 0.19, 0.34, 0.096, 0.495, 0.101, r=i * 0.105)
        ob(Q, "e", hair, i * 0.275, 0.803, 0.382, 0.278, 0.119, 0.14, r=0.16 * i)
        for j in range(7):
            ob(
                Q,
                "e",
                hair if j % 3 else ("ffad57" if g else "f1dbb7" if king else "4b2b31"),
                i * (0.05 + 0.074 * j),
                0.844 + 0.047 * cos(j * 0.82),
                0.483,
                0.053,
                0.138 + 0.022 * sin(j),
                0.064,
                r=(-0.28 + 0.031 * j) * i,
            )
        if g:
            for j in range(9):
                ob(
                    Q,
                    "o",
                    hair,
                    i * (0.531 + 0.036 * cos(2 * j)),
                    0.345 - 0.077 * j,
                    0.384 + 0.056 * sin(j * 2),
                    0.071,
                    0.084,
                    0.065,
                )
            ob(Q, "o", gold, i * 0.53, -0.32, 0.394, 0.078, 0.052, 0.075, 1)
        if king:
            for j in range(5):
                ob(
                    Q,
                    "e",
                    hair,
                    i * (0.061 + j * 0.08),
                    0.008 + 0.015 * j,
                    0.445,
                    0.08,
                    0.22 - 0.02 * j,
                    0.079,
                    r=i * 0.21,
                )
        if not g:
            for j in range(3):
                ob(
                    Q,
                    "o",
                    "b87053",
                    i * (0.27 + 0.046 * j),
                    0.24 + 0.023 * cos(j * 3),
                    0.489,
                    0.012,
                    0.011,
                    0.007,
                )

        B = Q @ T(i * 0.213, 0.394, 0.489, b=0.032 * i)
        if blink < 0.9:
            B = B @ T(s=1)
            h = 1 - blink
            ob(B, "o", black, 0, 0, 0, 0.136, 0.111 * h, 0.018)
            ob(B, "o", "fff9e8", 0, -0.01, 0.006, 0.129, 0.094 * h, 0.019)
            x = -0.02 * i + 0.025 * sin(t * 1.4)
            ob(
                B,
                "o",
                "058798" if g else "834226",
                x,
                0,
                0.02,
                0.081,
                0.093 * h,
                0.013,
                0.36,
            )
            ob(B, "o", black, x, 0.006, 0.03, 0.052, 0.073 * h, 0.009)
            ob(
                B,
                "o",
                "ffffff",
                x - 0.023,
                0.043 * h,
                0.041,
                0.022,
                0.023 * h,
                0.005,
                2,
            )
            ob(B, "o", "ffffff", x + 0.03, -0.029 * h, 0.04, 0.009, 0.01 * h, 0.004, 2)
        ob(B, "b", black, 0, 0.09 * (1 - blink), 0.023, 0.147, 0.014, 0.009, r=i * 0.08)
        ob(
            B,
            "e",
            hair if not king else dark,
            0,
            0.17,
            0.003,
            0.151,
            0.024,
            0.018,
            r=i * (0.146 - 0.36 * smile),
        )
        if g:
            ob(B, "o", "f98b77", i * 0.097, -0.137, -0.001, 0.075, 0.022, 0.006)
        line(
            Q,
            "632335",
            (0, 0.128, 0.49),
            (i * 0.104, 0.115 + 0.042 * smile, 0.49),
            0.011,
        )
    if 51.4 < t < 53.85 or (42 < t < 43.75 and king) or (g and 28 < t < 30.1):
        ob(
            Q,
            "o",
            "471529",
            0,
            0.112,
            0.491,
            0.079,
            0.023 + 0.02 * abs(sin(10 * t)),
            0.018,
        )
    if king:
        ob(Q, "e", "c7b3a9", 0, 0.014, 0.248, 0.421, 0.179, 0.28)
        if not nocrown:
            crown(Q @ T(y=1.04))
    else:
        for j in range(6):
            ob(
                Q,
                "e",
                hair,
                (j - 2.5) * 0.166,
                0.892 + 0.067 * cos(j),
                0.258,
                0.127,
                0.226,
                0.217,
                r=-0.53,
            )


def wings(P, t):
    for i in [-1, 1]:
        B = P @ T(a=0.04, b=i * 0.24, c=i * (0.26 * sin(5 * t) + 0.13))
        p = (i * 1.09, 1.01, 0)
        q = (i * 2.89, 1.51, -0.32)
        line(B, dark, (0, 0, 0), p, 0.113)
        line(B, gold, p, q, 0.048, 0.9)
        e = (0, -0.55, -0.3)
        for j in range(5):
            h = (i * (0.78 + 0.49 * j), -0.99 + 0.112 * j * j, -0.61)
            mid = tuple((np.array(e) + h) / 2 + [0, 0.25, 0])
            tri(B, "9a234c", p, e, mid)
            tri(B, "dd3150", p, mid, h)
            line(B, "3e183b", p, h, 0.041)
            e = h
        tri(B, red, p, e, q)
        tri(B, red, p, (0, -0.55, -0.3), (0, 0, 0))


def dragon(P, t):
    for j in range(8):
        ob(
            P,
            "cone",
            gold,
            0,
            0.37 - j * 0.146,
            -j * 0.292,
            0.16,
            0.26 - j * 0.018,
            0.143,
            0.86,
            a=-0.41,
        )
    for i in [-1, 1]:
        for j in range(5):
            ob(
                P,
                "e",
                "b15935",
                0,
                0.37 - j * 0.147,
                0.596 - j * 0.022,
                0.391 - j * 0.041,
                0.081,
                0.045,
                0.71,
            )
            ob(
                P,
                "cone",
                "bc7731",
                i * 0.51,
                0.21 - j * 0.128,
                0.284,
                0.124,
                0.167,
                0.098,
                0.62,
                r=i * 0.52,
            )

    wings(P, t)
    for j in range(10):
        f = j / 10
        ob(
            P,
            "o",
            dark,
            0.69 * f * sin(t * 3 + 5 * f),
            -0.28 - 0.81 * f,
            -2.95 * f,
            0.57 * (1 - f),
            0.58 * (1 - f),
            0.61 * (1 - f),
            0.32,
        )
    ob(P, "o", "492040", 0, 0.09, 0, 0.66, 0.74, 0.71, 0.25)
    Q = P @ T(0, 0.53 + 0.08 * sin(4 * t), 0.48, 0.12 * sin(t * 2), 0.16 * cos(t * 2))
    ob(Q, "e", "371932", 0, 0.26, 0.15, 0.7, 0.548, 0.676, 0.22)
    ob(Q, "e", "57223a", 0, -0.043, 0.793, 0.516, 0.258, 0.472)
    for i in [-1, 1]:
        line(Q, gold, (i * 0.39, 0.61, -0.09), (i * 0.836, 1.33, -0.59), 0.2, 1, "cone")
        ob(Q, "o", "ff8c26", i * 0.381, 0.328, 0.804, 0.19, 0.105, 0.048, 2, r=i * 0.32)
        ob(Q, "o", black, i * 0.381, 0.328, 0.848, 0.029, 0.096, 0.015)
        ob(
            Q,
            "e",
            "611f33",
            i * 0.39,
            0.468,
            0.783,
            0.309,
            0.087,
            0.093,
            0.34,
            r=i * 0.29,
        )
        ob(Q, "o", white, i * 0.32, 0.351, 0.857, 0.032, 0.029, 0.016, 2)
        ob(Q, "o", black, i * 0.228, 0.046, 1.25, 0.071, 0.043, 0.021)
        line(
            Q,
            white,
            (i * 0.39, -0.168, 0.999),
            (i * 0.38, -0.373, 1.041),
            0.063,
            0,
            "cone",
        )
        line(P, gold, (i * 0.5, 0.422, 0.48), (0, -0.093, 0.813), 0.023, 1)
    bell(P @ T(0, -0.38, 0.835, c=0.2 * sin(5 * t), s=1.2))


scenery = {}


def castle(t, warm):
    if warm not in scenery:
        layout(t, warm)
        scenery[warm] = {k: list(v[3]) for k, v in meshes.items()}
    else:
        for k, ls in scenery[warm].items():
            meshes[k][3].extend(ls)
    prog["clock"] = t


def layout(t, warm):
    prog["clock"] = t
    R = random.Random(33)
    ob(I, "o", "fffaff", 0, 0, 0, 64, 64, 64, -1)
    ob(I, "c", "d5dbed" if not warm else "b3a3a8", 0, -0.22, 0, 7, 0.19, 6)
    for j in range(-5, 6):
        for i in range(-6, 7):
            ob(
                I,
                "c",
                "abbcd2" if not warm else "938982",
                i * 1.1 + j % 2 * 0.55,
                -0.06,
                j * 1.1,
                0.55,
                0.06,
                0.55,
                3,
            )
    for i in range(-8, 9):
        ob(I, "b", "727999", i * 0.86, 0.379, -4.2, 0.427, 0.415, 0.45, 3)
        if i % 2 == 0:
            ob(I, "b", "9ca5c3", i * 0.86, 0.99, -4.2, 0.39, 0.24, 0.46)
    for i in (-1, 1):
        for z in (-3.6,):
            P = T(i * 4, 0, z)
            ob(P, "c", "585578", 0, 2.4, 0, 0.53, 2.4, 0.59)
            for h in (0.31, 0.72, 3.93, 4.23):
                ob(P, "b", "b48862", 0, h, 0, 0.62, 0.082, 0.675, 0.5)
            ob(P, "c", red, -i * 0.57, 2.83, 0, 0.046, 1, 0.44)
            ob(
                P,
                "o",
                "ff9f30",
                -i * 0.95,
                2 + 0.04 * sin(t * 9),
                0,
                0.142,
                0.284,
                0.136,
                2,
            )
            line(P, black, (-i * 0.54, 1.32, 0), (-i * 0.95, 1.87, 0), 0.072)
    for j in range(22):
        a = j * 2.4
        x = sin(a) * (10 + j * 0.53)
        z = cos(a) * (10 + j * 0.53)
        h = R.uniform(2.5, 8)
        P = T(x, -4, z)
        ob(P, "cyl", "56557b", 0, h / 2, 0, 1.24, h / 2, 1.24, 3)
        ob(P, "cone", "1b3053", 0, h + 1.31, 0, 1.58, 1.94, 1.58)
        ob(P, "o", gold, 0, h + 3.25, 0, 0.115, 0.115, 0.115, 2)
        for k in range(6):
            Q = P @ T(b=k * pi / 3)
            for y in (h - 1, h - 2.52):
                ob(Q, "b", "ffb647", 0, y, 1.24, 0.161, 0.414, 0.06, 2)
        for r in [h - 0.11, h - 0.38, h - 2.03]:
            ob(P, "cyl", "c49b67", 0, r, 0, 1.33, 0.072, 1.33, 0.45)
        for i in [-1, 1]:
            ob(P, "cyl", "736078", i * 1.23, h * 0.38, 0, 0.5, h * 0.38, 0.5, 3)
            ob(P, "cone", "34314c", i * 1.23, h * 0.76 + 0.66, 0, 0.72, 1.11, 0.72)
        line(P, gold, (0, h + 3.1, 0), (0, h + 4.23, 0), 0.028, 1)
        tri(
            P,
            red,
            (0, h + 4.23, 0),
            (0, h + 3.54, 0),
            (1.37, h + 3.83 + 0.21 * sin(t * 3 + j), 0.18),
        )
    garden(t, warm)


def garden(t, warm):
    R = random.Random(114)
    for i in [-1, 1]:
        for j in range(7):
            x = i * (3.45 + 0.41 * R.random())
            z = -3.2 + j * 0.75
            ob(I, "o", "376541", x, 0.14, z, 0.731, 0.31, 0.68, 4)
            for n in range(10):
                a = R.random() * tau
                pt = (x + 0.58 * cos(a), 0.22 + R.random() * 0.41, z + 0.5 * sin(a))
                ob(
                    I,
                    "o",
                    R.choice(["66862a", "184a36", "41732b", "86aa41"]),
                    *pt,
                    0.13,
                    0.26,
                    0.123,
                    4,
                    r=cos(a),
                )
                if n % 2:
                    col = R.choice([red, "ffcc69", "fbcad2", "ccb9ff"])
                    ob(I, "o", col, pt[0], pt[1] + 0.176, pt[2], 0.068, 0.061, 0.079)
                    for l in range(5):
                        a = l * tau / 5
                        tri(
                            I,
                            col,
                            (pt[0], pt[1] + 0.196, pt[2]),
                            (
                                pt[0] + 0.131 * cos(a),
                                pt[1] + 0.251,
                                pt[2] + 0.126 * sin(a),
                            ),
                            (
                                pt[0] + 0.113 * cos(a + 0.9),
                                pt[1] + 0.219,
                                pt[2] + 0.113 * sin(a + 0.9),
                            ),
                        )
        for j in range(2):
            x = i * (4.65 + 1.74 * j)
            z = -3.23 - j * 1.39
            for n in range(7):
                a = n * 2.4
                B = (x + cos(a) * 1.34, 2.87 + R.uniform(-0.69, 1.4), z + sin(a))
                line(I, "44293a", (x, 1.2, z), B, 0.095)
                for b in range(5):
                    ob(
                        I,
                        "o",
                        R.choice(["295344", "97a932", "557b34", "48784b", "597e2f"]),
                        B[0] + R.random() - 0.5,
                        B[1] + R.random(),
                        B[2] + R.random() - 0.5,
                        0.68,
                        0.46,
                        0.71,
                        4,
                    )
            if j == 0:
                leafR = random.Random(3)
                for n in range(200):
                    B = (
                        x + leafR.uniform(-1.96, 1.96),
                        leafR.uniform(2.76, 4.79),
                        z + leafR.random() * 1.31,
                    )
                    ob(
                        I,
                        "e",
                        leafR.choice(["899f39", "7a8e25", "526f35", "c3b93e"]),
                        *B,
                        0.153,
                        0.075,
                        0.087,
                        4,
                        r=sin(n) * 0.91,
                    )
            line(I, "4d3041", (x, 0, z), (x, 3, z), 0.2)
        for j in range(10):
            x = i * R.uniform(0.8, 11)
            z = R.uniform(-10, -7)
            y = R.uniform(0.65, 3)
            for n in range(5):
                ob(
                    I,
                    "cone",
                    "244c47",
                    x,
                    y + n * 0.37 - 1,
                    z,
                    0.92 - n * 0.14,
                    1.03,
                    0.92 - n * 0.14,
                    4,
                )
    for j in range(15):
        a = j * 0.419
        ob(I, "cone", "4e5172", 21 * cos(a), -6, 21 * sin(a), 6, R.uniform(9, 16), 7, 4)
