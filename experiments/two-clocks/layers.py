"""Registered stress for horizontally invariant water. Integer angle envelopes and rational lengths."""

import json
import math
from pathlib import Path
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import sine, interval, angle, diff, DEG

M = F(29, 31)
TESTS = {
    "layers": {},
    "short": {"base": 89},
    "axis15": {"line": 15},
    "late25": {"late": 25},
    "wide": {"elev": 10, "bearing": 12},
    "joint": {"line": 15, "late": 25, "elev": 10, "bearing": 12},
}


def flat(ray):
    return (ray[0], ray[1], 0.0)


def direction(angle_vector):
    return math.degrees(math.atan2(abs(angle_vector[2]), math.hypot(*angle_vector[:2])))


def coefficients(rays, j, base=250, line=10, elev=5, bearing=6, late=0):
    h = [direction(a) for a in rays]
    if max(h) > 30:
        return None
    # The horizontal bearing error upper bound encloses the observed spherical ray cap.
    assert sine(bearing * DEG)[0] * sine(60 * DEG)[0] >= sine(elev * DEG)[1]
    axes = [(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)]
    a = [interval(angle(axes[i], flat(rays[2 * i + j])), line + bearing) for i in (0, 1)]
    b = sum(z[0] for z in a)
    if b >= 180 * DEG:
        return None
    peak = min(90 * DEG, 180 * DEG - b, sum(z[1] for z in a))
    den = sine(peak)[1]
    if not den:
        return None
    out = []
    for i in (0, 1):
        L, H = a[1 - i]
        R = F(base) * sine(min(L, 180 * DEG - H))[0] / den
        t = interval(angle(flat(rays[2 * i]), flat(rays[2 * i + 1])), 2 * bearing)[0]
        k = 2 * sine(t // 2)[0] ** 2
        p = [
            F(1) / (M * sine(90 * DEG - interval(h[2 * i + side], elev)[1])[0])
            for side in (0, 1)
        ]
        g = min(F(1), M * M * k / p[1 - j])
        out.append((R, g - (1 - M) * p[j]))
    return out


def test(rays, ticks, **kw):
    bounds = []
    for j in (1, 0):
        terms = coefficients(rays, j, **kw)
        if terms is None:
            return None
        # A negative coefficient conveys no positive advantage. The travel metric still gives zero.
        floor = []
        for i, (R, K) in enumerate(terms):
            gap = F(ticks[2 * i + j] - ticks[2 * i + 1 - j], 16000)
            late = kw.get("late", 0)
            floor.append((max(0, K) * R - 1450 * (gap + F(4 + late, 1000)) - 20) * 1000 / 1470)
        bounds.append(max(floor))
    return min(bounds)


def joint_valid(r, report, headings):
    """Check a common straight ray witness, also an example of a layered profile."""
    w = report.get("world")
    if not w:
        return False
    v = w["xyz"]
    if (
        max(
            abs((u - vv + 180) % 360 - 180)
            for u, vv in zip(headings, report["pooled"], strict=True)
        )
        > 10
    ):
        return False
    for i, o in enumerate([(0.0, 0.0, 0.0), (281.0, 0.0, 0.0)]):
        u = [diff(v[3 * j : 3 * j + 3], o) for j in (0, 1)]
        if min(math.hypot(*a[:2]) for a in u) < 1.0e-6:
            return False
        for j, y in enumerate(u):
            for p in ["rays", "second"]:
                ray = r[p][2 * i + j]
                if abs(direction(y) - direction(ray)) > 5 or angle(flat(ray), flat(y)) > 16:
                    return False
            for p in ["rays", "second"]:
                # Comparing horizontal gaps also removes a common orientation error.
                predicted = angle(flat(u[0]), flat(u[1]))
                observed = angle(flat(r[p][2 * i]), flat(r[p][2 * i + 1]))
                if abs(predicted - observed) > 12:
                    return False
    return True


def run(path, name, calculation, report, pooled):
    summary = {}
    for group in ("close", "D", "E"):
        out = []
        counts = Counter()
        for r in calculation:
            if r["group"] != group or r.get("no_fit"):
                continue
            entry = report[group, r["index"]]
            if (
                not r["stable"]
                or "alt" not in entry
                or entry.get("difference", 999) > 5
                or not r["same"]
            ):
                continue
            w = entry["world"]
            if not w:
                continue
            ticks = entry["original"]
            if min(ticks[i + 1] - ticks[i] for i in (0, 2)) <= 64:
                continue
            if min(entry["ticks"][i + 1] - entry["ticks"][i] for i in (0, 2)) <= 64:
                continue
            heads = [v["angle"] for v in r["cal"]]
            entry["pooled"] = pooled[r["early"]]
            if not joint_valid(r, entry, heads):
                continue
            alt = []
            for i, v in enumerate(entry["alt"]):
                a = math.radians(entry["original_headings"][i // 2] - heads[i // 2])
                x, y, z = v
                shifted = [
                    x * math.cos(a) - y * math.sin(a),
                    x * math.sin(a) + y * math.cos(a),
                    z,
                ]
                alt.append(shifted)
            # Reject a new direction or timing that does not admit the common example.
            ok = True
            for i in (0, 1):
                station = (281.0 * i, 0.0, 0.0)
                vv = [diff(w["xyz"][3 * j : 3 * j + 3], station) for j in (0, 1)]
                gap = (entry["ticks"][2 * i + 1] - entry["ticks"][2 * i]) / 16000.0
                if (
                    abs(
                        w["emission"] + (math.hypot(*vv[1]) - math.hypot(*vv[0])) / 1500.0 - gap
                    )
                    > 0.004
                ):
                    ok = False
                for j, x in enumerate(vv):
                    # Remove the fitted yaw discrepancy before comparing local ray vectors.
                    a = math.radians(entry["pooled"][i] - heads[i])
                    c, s = math.cos(a), math.sin(a)
                    projected = (x[0] * c - x[1] * s, x[0] * s + x[1] * c, x[2])
                    for reading in (r["rays"], r["second"], alt):
                        if angle(projected, reading[2 * i + j]) > 5:
                            ok = False
            if not ok:
                continue
            bounds = {}
            for test_name, params in TESTS.items():
                times = [
                    test(r["rays"], ticks, **params),
                    test(r["second"], ticks, **params),
                    test(alt, entry["ticks"], **params),
                ]
                if any(v is None for v in times):
                    continue
                bounds[test_name] = min(times)
                if min(times) > 15:
                    counts[test_name] += 1
            if "layers" in bounds:
                out.append((r["index"], r["day"], bounds))
        print(name, group, "eligible", len(out), "certified", dict(counts))
        summary[group] = dict(
            eligible=len(out),
            counts={k: counts[k] for k in TESTS},
            floors={str(i): math.floor(k["layers"]) for i, d, k in out if k["layers"] > 15},
        )
        for i, d, k in out:
            if k["layers"] > 15:
                print(
                    " ",
                    i,
                    d,
                    "floor ms",
                    [(z, math.floor(v) if v > 15 else "-") for z, v in k.items()],
                )

    return summary


if __name__ == "__main__":
    from frame import fit
    from measure import samples
    from challenge import local_rays

    path = Path(sys.argv[1])
    data = json.loads((path / "extra/readings.json").read_text())
    measurements = json.loads((path / "corrected.json").read_text())
    report = {(r["group"], r["index"]): r for r in data}
    model = json.loads((path / "cal.json").read_text())
    pooled = {
        epoch: [fit(model, "pooled", dev, epoch)["angle"] for dev in (384, 705)]
        for epoch in (True, False)
    }
    original = json.loads((path / "fits/main.json").read_text())
    starts = {(g, i): [r["file384"], r["file705"]] for g, i, _, r, _ in samples()}
    for q in measurements:
        if "main" in q:
            report[q["group"], q["index"]]["original"] = q["ticks"]
    for rec in original:
        report[rec["group"], rec["index"]]["original_headings"] = [
            m["angle"] for m in rec["cal"]
        ]
    if path.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("External path required")
    export = {}
    for key in ("main", "overlap", "hum", "remove_both"):
        if key != "remove_both":
            rows = json.loads((path / f"fits/{key}.json").read_text())
        else:
            selected = [x for x in model if not (x["hum"] or x["overlap"])]
            rows = []
            for r in original:
                if r["overlap"] or r["hum"] or not r["stable"]:
                    continue
                st = starts[r["group"], r["index"]]
                h = [fit(selected, r["day"], dev, st[0] < "20191105") for dev in (384, 705)]
                if not all(h):
                    continue
                values = [m["angle"] for m in h]
                row = dict(r, cal=h)
                for other in ["rays", "second"]:
                    row[other] = local_rays(r, st, other, values).reshape(4, 3).tolist()
                rows.append(row)
        for rr in rows:
            rr["early"] = starts[rr["group"], rr["index"]][0] < "20191105"
        export[key] = run(path, key, rows, report, pooled)
    new = json.loads((path / "other-report.json").read_text())
    qualified = [r for r in new if not r["old"] and r.get("robust") and "main" in r]
    print("Unmatched control extension with measurable robust same order", len(qualified))
    if qualified:
        raise ValueError("Unexpected robust new example. Repeat the full layered check.")
    with (path / "layers.json").open("x") as f:
        json.dump(export, f, allow_nan=False)
