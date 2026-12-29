import csv, gzip, hashlib, sys, importlib.util
from pathlib import Path
import copy
from multiprocessing import Pool
import numpy as np

root = Path(sys.argv[1])


def pinned(name, digest):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


src = pinned(
    "other/scale.py", "964d68c158a923fba39af2071a5202150657cb5eec7db319f847347da54e71cc"
)
tab = pinned(
    "other/table.csv.gz",
    "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee",
)
spec = importlib.util.spec_from_file_location("scale", src)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
T = A.Table(tab)
with gzip.open(tab, "rt") as h:
    keys = [
        tuple(row["recording_" + z].split(".")[1] for z in ("384", "705"))
        for row in csv.DictReader(h)
    ]
day = np.array([p[0][:8] for p in keys])
assert len(keys) == len(T.w) and np.array_equal(day >= "20191105", T.late)

dates = np.unique(day)
assert np.all(T.r2 > 0) and len(dates) == 12 and np.array_equal(dates[T.day], day)
axis = np.array([28.0, 33.0])
axis /= np.linalg.norm(axis)


def pos(p):
    # Compare both epochs in the 705 frame, allowing the 384 yaw to float.
    q = np.arctan2(-p[1], -p[0]) - np.deg2rad(p[3])
    return np.hypot(*p[:2]) * np.array([np.cos(q), np.sin(q)])


def fit_part(data, keep, how, start=None):
    t = A.some(data, keep)
    f = A.fit(t, t.w, how, start)
    return pos(f.x), bool(f.success and np.all(np.isfinite(f.x)) and f.x[4] > 0)


def metrics(x, y):
    return np.array(
        [
            *(y - x),
            np.linalg.norm(y - x),
            np.linalg.norm(y) - np.linalg.norm(x),
            (y - x) @ axis,
        ]
    )


def fmt(v):
    return " ".join(f"{a:.3f}" for a in v)


def observed(how):
    x, ok1 = fit_part(T, ~T.late, how)
    y, ok2 = fit_part(T, T.late, how)
    m = metrics(x, y)
    print("B frame, x y norm (m)")
    for key, v in zip(("early", "late"), (x, y)):
        print(key, fmt([*v, np.linalg.norm(v)]))
    print("omission dx dy distance radial projection (m), fit ok")
    print("none", fmt(m), ok1 and ok2)
    good = ok1 and ok2
    proj = []
    for date in dates:
        late = date >= A.SECOND
        v, ok = fit_part(T, (T.late == late) & (day != date), how)
        r = metrics(x, v) if late else metrics(v, y)
        print(date, fmt(r), ok)
        good = good and ok
        proj.append(r[-1])
    return m, good, min(proj)


def noise(how):
    fit = A.fit(T, T.w, how)
    p = fit.x
    assert fit.success and p[4] > 0
    a, r, t = A.model(p, T)
    assert np.all(r > 0)
    dt = T.dt - t
    clock = np.array([np.median(dt[T.pair == k]) for k in np.unique(T.pair)])[T.pair]
    return p, a, r, t, clock, A.turn(T.a2 - a), np.log(T.r2 / r), dt - clock


def replicate(args):
    how, params, signs = args
    p, a, r, t, clock, da, dr, dt = params
    sign = signs[T.day]
    sim = copy.copy(T)
    sim.a2 = A.turn(a + sign * da)
    sim.r2 = r * np.exp(sign * dr)
    sim.dt = t + clock + sign * dt
    if np.all(signs == 1):
        for e in (A.turn(sim.a2 - T.a2), sim.r2 - T.r2, sim.dt - T.dt):
            assert np.max(np.abs(e)) < 1e-8
    x, ok1 = fit_part(sim, ~T.late, how, p.copy())
    y, ok2 = fit_part(sim, T.late, how, p.copy())
    return metrics(x, y), ok1 and ok2


def evaluate(how, signs, pool):
    print(how)
    measure, good, proj = observed(how)
    params = noise(how)
    ref, ok = replicate((how, params, np.ones(len(dates))))
    gap = np.linalg.norm(ref[:2] - measure[:2])
    print("positive signs", fmt(ref), ok, "vector discrepancy (m)", fmt([gap]))
    results = pool.map(replicate, [(how, params, z) for z in signs])
    v = np.array([a for a, b in results if b])
    print("valid and failed replicates", len(v), len(results) - len(v))
    if not len(v):
        return False
    for j, title in [(2, "distance"), (3, "radial")]:
        q = np.percentile(v[:, j], [5, 50, 95])
        print(
            title,
            "5 50 95 (m)",
            fmt(q),
            "at least observed",
            np.sum(v[:, j] >= measure[j]),
        )
    return bool(
        good
        and ok
        and len(v) == len(results)
        and gap <= 1
        and proj > 0
        and 26 <= measure[2] <= 75
        and measure[2] > np.percentile(v[:, 2], 95)
    )


if __name__ == "__main__":
    for label, keep in [("early", ~T.late), ("late", T.late)]:
        sizes = [len(set(a[keep])) for a in (day, T.pair, T.whale)]
        print(label, "days pairs local IDs rows", *sizes, keep.sum())
        assert sizes[0] >= 2
    signs = np.random.default_rng(3512).choice([-1, 1], size=(199, len(dates)))
    print("unique sign patterns", len(np.unique(signs, axis=0)))
    with Pool(4) as pool:
        checks = [evaluate(h, signs, pool) for h in ("bearings and far", A.HOW)]
    print("passes by model", *checks, "stable", all(checks))
