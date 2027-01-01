"""A new prop, two actors, two grips, one transferable object. Run in this folder."""

from world import I, T, ob, line, human, castle, render, cv2, np
from film import smooth


def lantern(root):
    ob(root, "e", "ffb148", 0, 0, 0, 0.155, 0.195, 0.155, 2)
    for i in (-1, 1):
        ob(root, "cyl", "7f4830", 0, 0.2 * i, 0, 0.197, 0.023, 0.197, 0.8)
        for j in (-1, 1):
            line(
                root,
                "d89851",
                (0.138 * i, -0.2, 0.138 * j),
                (0.138 * i, 0.2, 0.138 * j),
                0.016,
                0.65,
            )
    ob(root, "ring", "ffc359", 0, 0.31, 0, 0.109, 0.1, 0.109, 0.9, a=np.pi / 2)


def pose(u):
    castle(u * 3, False)
    reach = smooth((u - 0.12) / 0.37)
    take = smooth((u - 0.32) / 0.19)
    letgo = smooth((u - 0.64) / 0.21)
    settle = smooth((u - 0.67) / 0.33)
    p = np.array(
        [
            -0.44 + 0.44 * reach + 0.42 * settle,
            1.28 + 0.26 * reach - 0.29 * settle,
            0.44,
        ]
    )
    lantern(T(*p))
    for side, role in ((-1, "guard"), (1, "girl")):
        contact = 1 - letgo if side < 0 else take
        hands = {}
        for i in [-1, 1]:
            rest = np.array([side * 0.78, 0.98, 0.14 + side * i * 0.48])
            grip = p + [side * 0.185, -0.08, side * i * 0.13]
            hands[i] = rest + (grip - rest) * contact
        human(
            T(side * 1.14, 0, 0, b=-side * 1.18),
            role,
            u * 3,
            tilt=0.16 * contact,
            grip=hands,
            smile=0.7 * settle,
        )
    return render((0.1, 2.16, 7.3), (0, 1.69, 0), 49, "152252", "b5c5d0")


if __name__ == "__main__":
    cells = [
        cv2.resize(pose(t)[:, :, ::-1], (216, 384), interpolation=cv2.INTER_AREA)
        for t in [0, 0.3, 0.55, 0.74, 1]
    ]
    assert cv2.imwrite("lantern.jpg", np.hstack(cells))
