"""What other errors than the bend of the plan would do: metres of depth against degrees of misfit, by traced rays. Looked at after the score.

    python3 causes.py > causes.txt          ten seconds"""
import numpy as np

from bent import WATER, lander, rays

H = WATER["ble"]
Z = np.arange(0, H + 1, rays.CELL)
DEEP, SPEED = rays.COLUMN["mild"]
MILD = np.interp(Z, DEEP, SPEED)


def path(speed, depth, away):
    rays.H, rays.Z = H, Z
    a = rays.arrive(speed, depth, away)
    return a[0][0], a[1][0], a[1][1] - a[0][1]                                  # degrees of the direct sound and of the echo, delay


def placed(q, water=H):
    r, d = lander.locate(np.array([q[0]]), np.array([q[2]]), water)
    return d[0], q[1] - np.degrees(np.arctan2(water + d[0], r[0]))


WATERS = {
    "sharp water instead of mild": np.interp(Z, *rays.COLUMN["sharp"]),
    "upper 100 m faster, 10 m/s at the surface": MILD + 10 * np.clip(1 - Z / 100, 0, 1),
    "5 m/s faster above 200 m, fading to 400 m": MILD + 5 * np.clip((400 - Z) / 200, 0, 1),
    "all layers 40 m deeper": np.interp(Z, [DEEP[0], *(q + 40 for q in DEEP[1:-1]), DEEP[-1]], SPEED),
    "lowest 200 m slower, 5 m/s at the floor": MILD - 5 * np.clip((Z - H + 200) / 200, 0, 1),
    "lowest 60 m slower, 2 m/s at the floor": MILD - 2 * np.clip((Z - H + 60) / 60, 0, 1),
    "all water 10 m/s faster": MILD + 10,
}
if __name__ == "__main__":
    for depth, away in ((450.0, 1000.0), (450.0, 1800.0), (450.0, 2800.0), (600.0, 2800.0), (300.0, 1800.0)):
        q = path(MILD, depth, away)
        d0, m0 = placed(q)
        print(f"whale {depth:.0f} m deep and {away:.0f} m away, in mild water seen at {d0:.0f} m")
        cases = {n: placed(path(s, depth, away)) for n, s in WATERS.items()}
        cases["recorder tilted by 1 degree"] = placed((q[0] + 1, q[1] + 1, q[2]))
        for n, (d, m) in cases.items():
            print(f"    {n:42s} {d - d0:+4.0f} m, misfit {m - m0:+.2f} degrees")
