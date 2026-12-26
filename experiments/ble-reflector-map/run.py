import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


import subprocess, re, math
from PIL import Image

R = 6371000
folder = Path(sys.argv[2])


def report(pdf, sha):
    path = folder / pdf
    g.checked(path, sha)
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    line = next(l for l in text.splitlines() if re.match(r"^\s*BLE\s+29", l))
    v = list(map(float, re.findall(r"\d+\.\d+", line)))
    assert len(v) == 4
    return [(29 + x / 60, -78 - y / 60) for x, y in (v[:2], v[2:])], float(
        line.split()[-1]
    )


p, d = report(
    "EN626.pdf", "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29"
)
q, e = report(
    "AR040.pdf", "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87"
)


def distance(a, b):
    x, y = np.radians(a)
    h, k = np.radians(b)
    return (
        2
        * R
        * np.arcsin(
            np.sqrt(
                np.sin((x - h) / 2) ** 2
                + np.cos(x) * np.cos(h) * np.sin((y - k) / 2) ** 2
            )
        )
    )


print("release m, estimated bottom m, nominal slant m, A/B shift m")
print(
    "%.3f %.3f %.3f %.3f %.3f"
    % (
        distance(p[0], q[0]),
        distance(p[1], q[1]),
        math.hypot(distance(p[1], q[1]), d - e),
        distance(*p),
        distance(*q),
    )
)
for a, b in zip(p, q):
    dx, dy = np.radians(np.subtract(a, b)) * R
    assert (
        abs(
            math.hypot(dx, dy * math.cos(math.radians((a[0] + b[0]) / 2)))
            - distance(a, b)
        )
        < 0.001
    )
lower = {}
for r in g.cases(root):
    t = r["start_utc"]
    if t not in short:
        continue
    a, _, f = original(r)
    k = min(f)
    lower[t] = min(median(a[0][i][x][1] for x, y in h) for i, h in zip(k[::2], f[k]))
assert len(lower) == 17


def trace():
    receiver = np.array([0.0, 0.0, 867.0])
    for t in range(57):
        u = np.array([450 + 0.6 * t, 900 - 0.3 * t, 450 + 0.25 * t])
        v = u.copy()
        v[0] = -1100 - u[0]
        hit = receiver + (v - receiver) * (-550 / v[0])
        assert (
            abs(
                np.linalg.norm(hit - u)
                + np.linalg.norm(hit - receiver)
                - np.linalg.norm(v - receiver)
            )
            < 1.0e-6
        )
        yield np.linalg.norm(hit[:2]), 867 - hit[2]


wall = list(trace())
print(
    "wall horizontal distance and height above A (m)",
    *[("%.2f..%.2f" % (min(z), max(z))) for z in zip(*wall)],
)


profiles = []
extra = []


def grid(name, pin):
    path = folder / name
    g.checked(path, pin)
    with Image.open(path) as im:
        dx, dy, _ = im.tag_v2[33550]
        _, _, _, lon, lat, _ = im.tag_v2[33922]
        z = np.asarray(im, dtype=float)
    z[(z >= 0) | (z <= -6000)] = np.nan
    for tag, (y0, x0) in zip(["drop", "bottom"], p):
        mx = R * np.pi / 180 * math.cos(math.radians(y0))
        my = R * np.pi / 180
        X, Y = np.meshgrid(
            (lon + (np.arange(z.shape[1]) + 0.5) * dx - x0) * mx,
            (lat - (np.arange(z.shape[0]) + 0.5) * dy - y0) * my,
        )
        h = np.hypot(X, Y)
        origin = z.flat[np.argmin(h)] + 1
        if not np.isfinite(origin):
            print(name, tag, "nearest cell missing")
            continue
        height = z - origin
        slope = np.degrees(np.arctan(np.hypot(*np.gradient(z, dy * my, dx * mx))))
        angle = np.degrees(np.arctan2(height, h))
        diag = np.hypot(dx * mx, dy * my)
        print(
            name,
            tag,
            "dx dy nearest bed %.2f %.2f %.2f" % (dx * mx, dy * my, 1 - origin),
        )
        for lo, hi in [(100, 1000), (1000, 5000), (100, 5000)]:
            ok = (h >= lo) & (h < hi)
            n = np.isfinite(z[ok]).sum()
            if not n:
                continue
            top = np.nanmax(angle[ok])
            print(
                "annulus",
                lo,
                hi,
                "valid/all",
                n,
                int(ok.sum()),
                "depth min max, max slope, top ray",
                "%.2f %.2f %.2f %.2f"
                % (-np.nanmax(z[ok]), -np.nanmin(z[ok]), np.nanmax(slope[ok]), top),
            )
            if (lo, hi) == (100, 5000):
                print(
                    "above by >2,5,10 degrees",
                    *[sum(v > top + k for v in lower.values()) for k in [2, 5, 10]],
                )
        if tag == "bottom":
            # Post hoc relief summary, relative to receiver. Include all grid orientations.
            bearing = np.degrees(np.arctan2(X, Y)) % 360
            for lo in range(0, 5000, 500):
                for sector in range(0, 360, 30):
                    ok = (
                        (h >= max(100, lo))
                        & (h < lo + 500)
                        & (bearing >= sector)
                        & (bearing < sector + 30)
                        & np.isfinite(z)
                    )
                    if ok.any():
                        profiles.append(
                            [
                                name,
                                max(lo, 100),
                                lo + 500,
                                sector,
                                int(ok.sum()),
                                *[
                                    "%.2f" % v
                                    for v in (
                                        np.min(-z[ok]),
                                        np.median(-z[ok]),
                                        np.max(-z[ok]),
                                        np.max(angle[ok]),
                                    )
                                ],
                            ]
                        )
            # Conservative relief-only bound. Includes 300 m shifts, ± one pixel diagonal.
            rises = z[h < 1000 + diag]
            extra.append(
                (
                    name,
                    min(rise for radius, rise in wall)
                    - (np.nanmax(rises) - np.nanmin(rises)),
                )
            )
        delta = np.array(
            [
                np.nanmin(abs(height[abs(h - radius) <= diag] - rise))
                for radius, rise in wall
            ]
        )
        print(
            "wall epochs with grid, least vertical miss m, within 10/50",
            np.isfinite(delta).sum(),
            "%.2f" % np.nanmin(delta),
            sum(delta <= 10),
            sum(delta <= 50),
        )


grid("m4", "13052af2a273aca928a9c155a813611b4d597ceb24c6b27c610f2adc222baed2")
grid("m2", "f6466a974ce6366857eb0a9cd2d8066643bbf26a30992afe30b0739d8f3870db")
print("utc lower median A elevation deg")
for k, v in sorted(lower.items()):
    print(k, "%.3f" % v)

with (Path(sys.argv[3]) / "relief.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        "grid inner_m outer_m clockwise_start_deg cells shallow_m median_m deep_m max_angle_deg".split()
    )
    w.writerows(profiles)
print("post hoc extra checks")
cat = {
    r["recorder"]: r for r in mod.rows(root / "experiments/whale-minutes/recorders.csv")
}
aa, bb = [
    (float(cat[t]["latitude"]), float(cat[t]["longitude"])) for t in (mod.A, mod.B)
]
print(
    "catalogue, miss A, miss B to printed drops m",
    "%.3f %.3f %.3f" % (distance(aa, bb), distance(aa, p[0]), distance(bb, q[0])),
)
for name, z in extra:
    print(name, "wall vertical shortfall lower bound, shifts <=300m", "%.2f" % z)
