"""Follow-up: projected baseline, distance lower bounds and physical examples."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
from functools import lru_cache

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.optimize import least_squares
from raw import HERE, verified
from measure import RECS, samples, design, angle, pick
from frame import flags, contrasts, fit, transform, META, unit
from bound import decisions

TESTS = {
    "line10": {},
    "line15": {"total": 15},
    "line5": {"total": 5},
    "line25": {"total": 25},
    "small": {"baseline": 89},
    "baseline273": {"baseline": 273},
    "wide": {"ray": 10, "total": 15},
    "slack": {"error": 0.005},
    "reply": {"h": 0},
    "later": {"h": 0.050},
    "late": {"late": 0.025},
}


def distance_floors(a, b, uncertainty, base):
    x, y = max(0, a - uncertainty), max(0, b - uncertainty)
    upper_x, upper_y = min(180, a + uncertainty), min(180, b + uncertainty)
    if x + y > 180 + 1e-8:
        return None

    # If a triangle is degenerate or close to one, keep conservative zero lower limits.
    def sin(v):
        return math.sin(math.radians(v))

    scale = sin(min(max(90.0, x + y), upper_x + upper_y, 180.0))
    if scale < 1e-10:
        return [0.0, 0.0]
    return [
        base * max(0.0, min(sin(lo), sin(hi)) - 1e-12) / (scale + 1e-12)
        for lo, hi in ((y, upper_y), (x, upper_x))
    ]


def verdict(
    gap, rays, total=10, ray=5, h=0.015, error=0.002, late=0, baseline=250, ear=20, speed=20
):
    rays = np.asarray(rays).reshape(2, 2, 3)
    axis = [[1, 0, 0], [-1, 0, 0]]
    theta = [angle(*z) for z in rays]
    k = [1.0 - math.cos(math.radians(max(0.0, v - 2 * ray))) for v in theta]
    first = decisions(
        gap,
        theta,
        baseline=baseline,
        h=h,
        error=error,
        late=late,
        angle=ray,
        ear=ear,
        speed=speed,
    )
    margins = []
    table = []
    for j, sign in ((1, 1), (0, -1)):
        alpha = [angle(rays[i, j], axis[i]) for i in (0, 1)]
        floor = distance_floors(*alpha, total, baseline)
        if floor is None:
            return {"status": "empty angles"}
        length = []
        for i, r in enumerate(floor):
            dt = sign * gap[i] + h + late + 2 * error
            length.append(k[i] * r - max(1450 * dt, 1550 * dt) - ear - speed * h)
        table.append(dict(alpha=alpha, lower=floor, margin=length))
        margins.append(max(length))
    exclude = [v > 1e-6 or status != "open" for v, status in zip(margins, first, strict=True)]
    return dict(
        status="bounded",
        geometry=table,
        excluded=exclude,
        angles=theta,
        both=all(exclude),
        new=all(exclude) and "open" in first,
    )


def physical(w):
    base = w[0]
    stations = np.array([[0.0, 0.0, 0.0], [base, 0.0, 0.0]])
    sources = w[1:7].reshape(2, 3)
    dr = sources[None, :, :] - stations[:, None, :]
    length = np.linalg.norm(dr, axis=2)
    return length, dr / length[:, :, None]


def turn(rays, deg):
    a = np.radians(deg)[:, None]
    x, y, z = np.moveaxis(rays, -1, 0)
    return np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z], axis=2)


def witness(gap, rays, total=10, ray=5, error=0.002):
    """Search only for positive witnesses. Recheck the returned 3-D points directly."""
    rays = np.asarray(rays).reshape(2, 2, 3)
    limit = total - ray

    def residual(par):
        L, V = physical(par)
        pred = (L[:, 1] - L[:, 0]) / 1500
        dv = V - turn(rays, par[7:9])
        err = (pred[0] - pred[1]) - (gap[0] - gap[1])
        return np.r_[
            (dv / 0.045).ravel(), err / 0.001, par[7:9] / max(1, limit), (par[0] - 281) / 30
        ]

    for r in [2000.0, 600.0, 5000.0, 120.0]:
        start = 281.0
        line = unit(rays[0, 0] + rays[1, 0]), unit(rays[0, 1] + rays[1, 1])
        source = (np.array(line) * r) + np.array([start / 2, 0, 0])
        source[:, 2] = np.clip(source[:, 2], 1, 867)
        v = max(limit, 1e-10)
        res = least_squares(
            residual,
            np.r_[start, source.ravel(), 0.0, 0.0],
            bounds=(
                [250.0, -20000.0, -20000.0, 0.01, -20000.0, -20000.0, 0.01, -v, -v],
                [310.0, 20000.0, 20000.0, 867.99, 20000.0, 20000.0, 867.99, v, v],
            ),
            x_scale="jac",
            max_nfev=120,
        )
        L, V = physical(res.x)
        expected = turn(rays, res.x[7:9])
        miss = max(
            angle(a, b) for a, b in zip(V.reshape(-1, 3), expected.reshape(-1, 3), strict=True)
        )
        delta = np.array(gap) - (L[:, 1] - L[:, 0]) / 1500
        if miss < ray - 1e-7 and np.ptp(delta) < 4 * error - 1e-9 and L.min() > 1:
            return dict(
                state=res.x.tolist(),
                emission=float(delta.mean()),
                max_angle=miss,
                max_timing_error=float(np.ptp(delta) / 4),
            )
    return None


def directions(folder, case, row):
    beams = []
    for i, tick in enumerate(case["ticks"]):
        dev = 384 if i < 2 else 705
        z = pick(folder, dev, row["file" + str(dev)], tick, design(META[RECS[dev]]))
        beams.append(z)
    assert all(z[0] is not None for z in beams)
    obs = [angle(beams[i][0], beams[i + 1][0]) for i in (0, 2)]
    assert np.allclose(obs, case["main"], rtol=0, atol=1.0e-8)
    return beams


def inspect(dataset, training, mask, skip=None):
    if skip:
        training = [z for z in training if not z[skip]]

    @lru_cache(None)
    def orientation(day, device, early):
        return fit(training, day, device, early)

    for case, row, beams in dataset:
        day = case["day"]
        early = row["file384"] < "20191105"
        filters = mask(row["file384"], row["file705"])
        if skip and filters[skip]:
            continue
        cal = [orientation(day, d, early) for d in (384, 705)]
        if any(v is None for v in cal):
            yield dict(group=case["group"], index=case["index"], day=day, no_fit=True)
            continue

        def apply(j):
            return [
                (
                    transform(d, row["file" + str(d)], cal[i // 2]["angle"]) @ beams[i][j]
                ).tolist()
                for i, d in enumerate([384, 384, 705, 705])
            ]

        rays = apply(0)
        gap = case["gap"]
        tags = dict(
            group=case["group"],
            index=case["index"],
            day=day,
            cal=cal,
            **filters,
            gap=gap,
            rays=rays,
            same=gap[0] * gap[1] > 0,
            stable=case.get("repeat", 999.0) <= 5,
        )
        tags["tests"] = {k: verdict(gap, rays, **v) for k, v in TESTS.items()}
        if tags["stable"]:
            tags["second"] = apply(1)
            tags["center15"] = verdict(gap, tags["second"], total=15)
        tags["example"] = witness(gap, rays)
        yield tags


def summarize(records):
    for g in ("close", "D", "E"):
        group = [r for r in records if r["group"] == g and not r.get("no_fit")]
        print(g, len(group), "strict fit10", sum(bool(r["example"]) for r in group))
        print("New flags, with nominal witness, with nominal witness and same order")
        print(
            {
                k: [
                    sum(
                        1
                        for r in group
                        if r["tests"][k].get("new")
                        and (m == 0 or (r["example"] and (m == 1 or r["same"])))
                    )
                    for m in range(3)
                ]
                for k in TESTS
            }
        )
        both = [
            r
            for r in group
            if r["example"]
            and r["same"]
            and r["tests"]["line15"].get("new")
            and r.get("center15", {}).get("new")
        ]
        print("15° and centered", len(both), Counter(r["day"] for r in both))
        if g == "close":
            for r in group:
                print(
                    "Case",
                    r["index"],
                    "same",
                    r["same"],
                    "example",
                    bool(r["example"]),
                    "repeat",
                    r["stable"],
                    "both at 10,15",
                    *[r["tests"][k].get("both") for k in ("line10", "line15")],
                )


def run(args):
    folder = verified(args.data)
    exclude = flags(args.mask)
    model = list(contrasts(args.clicks, exclude))
    with (args.out / "cal.json").open("x") as fp:
        json.dump(model, fp, allow_nan=False)
    data = json.loads(args.measurements.read_text())
    dataset = []
    for case, (label, i, day, row, ticks) in zip(data, samples(), strict=True):
        assert (case["group"], case["index"], case["day"], case["ticks"]) == (
            label,
            i,
            day,
            ticks,
        )
        if "main" in case:
            dataset.append((case, row, directions(folder, case, row)))
    print("Training contrasts", len(model), len({q["day"] for q in model}))
    for skip in [None, "overlap", "hum"]:
        print("Exclusion", skip, flush=True)
        r = list(inspect(dataset, model, exclude, skip))
        summarize(r)
        with (args.out / f"{skip or 'main'}.json").open("x") as out:
            json.dump(r, out, allow_nan=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for p in ("data", "clicks", "mask", "measurements", "out"):
        parser.add_argument(p, type=Path)
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(HERE.parents[1]):
        parser.error("External output required")
    args.out.mkdir()
    run(args)
