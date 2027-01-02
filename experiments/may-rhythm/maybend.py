"""Direct timing witnesses and acceleration bounds. Only relative gaps are needed."""

import argparse
import csv
import itertools
from fractions import Fraction as F
from math import log
from pathlib import Path

HERE = Path(__file__).resolve().parent
FS = 60000
C = 1450
V = 5
E = F(1, 2000)
PPM = F(20, 10**6)
ORDER = ("R", "S")
EPOCHS = (1, 2)
METHODS = ("interior", "peak", "through_peak", "extended")
YS = ("A", "R", "S")


def read():
    out = {m: {} for m in METHODS}
    with (HERE / "may-bend-input.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 4
    for row in rows:
        k = row.pop("site")
        d = {key: int(value) for key, value in row.items()}
        key = k, d["opening"]
        a = d["elapsed_first"]
        b = a + d["first_gap"]
        p = [a, b, b + d["second_gap"]]
        for m, group in out.items():
            bounds = []
            for j, t in enumerate(p, 1):
                lo = d[f"early{j}"] if m in ("through_peak", "extended") else 0
                hi = d[f"late{j}"] if m == "extended" else 0
                u = t + (d["mid_correction"] if j == 2 and m == "interior" else 0)
                assert lo <= 0 <= hi
                bounds.append((F(u + lo, FS), F(u + hi, FS)))
            group[key] = bounds
    assert all(set(entries) == set(itertools.product(ORDER, EPOCHS)) for entries in out.values())
    return out


def interval(sets):
    return max(a for a, b in sets), min(b for a, b in sets)


def middle(pair):
    a, b = pair
    assert a <= b
    return (a + b) / 2


def gaps(times):
    return [b - a for a, b in itertools.pairwise(times)]


def ratio(times):
    a, b = gaps(times)
    return b / a


def translated(data):
    return {
        (k, l): [t[0] + F(d, C) for t in data[k, l]]
        for k, d in zip(ORDER, (30, 60))
        for l in EPOCHS
    }


def schedule(marks, equal):
    """Origins fixed across all cases. First R path is 30 m in both openings."""
    arrivals = {}
    for l in EPOCHS:
        if equal:
            for k in ORDER:
                arrivals[k, l] = [
                    v + s * (1 if l == 1 else -1) * E for v, s in zip(marks[k, l], (-1, 1, -1))
                ]
        else:
            profile = [sum(marks[k, l][j] - marks[k, l][0] for k in ORDER) / 2 for j in range(3)]
            for k in ORDER:
                arrivals[k, l] = [marks[k, l][0] + p for p in profile]
    return arrivals


def fit(arrivals, speed):
    """One-dimensional, both receivers farther along the same ray."""
    d = F(C + speed, C - speed)
    boxes = {}
    ratios = []
    for l in EPOCHS:
        boxes[l] = []
        for pair in zip(*(gaps(arrivals[k, l]) for k in ORDER)):
            if max(pair) > min(pair) * d:
                return None
            boxes[l].append((max(pair) / d, min(pair) * d))
        (a, b), (c, h) = boxes[l]
        ratios.append((c / b, h / a))
    limits = interval(ratios)
    if limits[0] > limits[1]:
        return None
    r = middle(limits)
    out = {}
    for l in EPOCHS:
        (a, b), (c, h) = boxes[l]
        size = middle(interval([(a, b), (c / r, h / r)]))
        out[l] = [size, r * size]
    return out


def speed_edge(arrivals):
    a, b = F(0), F(V)
    assert fit(arrivals, a) is None and fit(arrivals, b)
    for _ in range(48):
        m = (a + b) / 2
        if fit(arrivals, m):
            b = m
        else:
            a = m
    assert fit(arrivals, a) is None and fit(arrivals, b)
    return a, b


def build(arrivals, equal):
    pt = {k: [] for k in YS}
    durations = fit(arrivals, V) if equal else {l: gaps(arrivals["R", l]) for l in EPOCHS}
    assert durations
    for l in EPOCHS:
        es = arrivals["R", l][0] - F(30, C)
        x = F(0)
        for j in range(3):
            pt["A"].append((es, x))
            for k in ORDER:
                stamp = arrivals[k, l][j]
                pt[k].append((stamp, x + C * (stamp - es)))
            if j < 2:
                t = durations[l][j]
                spans = [t] + [gaps(arrivals[k, l])[j] for k in ORDER]
                shared = middle(((C - V) * max(spans), (C + V) * min(spans)))
                x += C * t - shared
                es += t
    return pt


def audit(pt, marks, equal):
    speeds = {}
    for k in YS:
        z = pt[k]
        assert len(z) == 6
        speeds[k] = []
        for (t, x), (s, y) in itertools.pairwise(z):
            assert s > t
            speeds[k].append((y - x) / (s - t))
        assert max(map(abs, speeds[k])) <= V
    ratios = [ratio([t for t, x in pt["A"][j : j + 3]]) for j in (0, 3)]
    assert (ratios[0] == ratios[1]) == equal
    errors = []
    lengths = []
    for k in ORDER:
        for i, ((es, x), (ar, y)) in enumerate(zip(pt["A"], pt[k])):
            assert ar > es and C * (ar - es) == y - x and y - x >= 10
            err = ar - marks[k, 1 + i // 3][i % 3]
            assert abs(err) <= E
            errors.append(abs(err))
            lengths.append(y - x)
            # Within a segment linear interpolation of corresponding stamps
            # preserves the identity. Subsonic motion ensures uniqueness.
    assert len(errors) == 12
    return dict(
        model="equal" if equal else "different",
        ratio1=str(ratios[0]),
        ratio2=str(ratios[1]),
        max_error_ms=float(max(errors) * 1000),
        min_path_m=round(float(min(lengths)), 8),
        **{"max_" + k + "_mps": round(float(max(map(abs, speeds[k]))), 9) for k in YS},
    )


def point_rows(pt, equal):
    for k in YS:
        for i, (t, x) in enumerate(pt[k]):
            yield {
                "model": "equal" if equal else "different",
                "actor": k,
                "index": i + 1,
                "constructed_time_s": str(t),
                "constructed_x_m": str(x),
            }


def bound(seq, err, h, a):
    (l1, h1), (l2, h2), (l3, h3) = seq
    assert h1 + err < l2 - err and h2 + err < l3 - err
    lo = (l3 - h2 - 2 * err) / (h2 - l1 + 2 * err)
    hi = (h3 - l2 + 2 * err) / (l2 - h1 - 2 * err)
    upper = F(C + V, C - V)
    lower = 1 / upper
    duration = (h3 - l1 + 2 * err) / ((1 - PPM) * lower)
    minus = a * (1 + upper**2) / (C - V)
    plus = minus + V**2 * (1 + upper) ** 2 / h / (C - V)

    def inflate(curvature):
        return min(upper / lower, 1 + curvature * duration / (2 * lower)) * (1 + PPM) / (1 - PPM)

    return lo / inflate(plus), hi * inflate(minus)


def outcomes(data, e, h, a):
    rows = {k: [bound(data[k, l], e, h, a) for l in EPOCHS] for k in ORDER}
    rows["common"] = [interval(q) for q in zip(rows["R"], rows["S"])]
    return rows


def decision(ranges):
    (x, y), (z, w) = ranges
    if x > y or z > w:
        return "incompatible"
    if x > w:
        return "first higher"
    if z > y:
        return "second higher"
    return "overlap"


def critical(data, h, key):
    def flag(a):
        return decision(outcomes(data, E, h, a)[key])

    l, r = F(0), F(100)
    start = flag(l)
    if start in ("overlap", "incompatible"):
        return start + " at zero"
    if flag(r) != "overlap":
        return "above 100"
    for _ in range(44):
        m = (l + r) / 2
        if flag(m) == "overlap":
            r = m
        else:
            l = m
    assert flag(l) == start and flag(r) == "overlap"
    return round(float(r), 9)


def checks(cases):
    grid = []
    cuts = []
    for method, seq in cases.items():
        for h in (2, 5, 10, 20, 50, 100):
            for k in (*ORDER, "common"):
                cuts.append(
                    {"centers": method, "H": h, "site": k, "transition_mps2": critical(seq, h, k)}
                )
                if h == 10:
                    print("critical", *cuts[-1].values())
            for e in map(F, (".5", "0", ".25", "1", "1.5", "2")):
                for a in map(F, ("0", ".5", "1", "2.5", "5", "10", "20", "50")):
                    for key, v in outcomes(seq, e / 1000, h, a).items():
                        (j, k), (l, m) = v
                        row = {
                            "centers": method,
                            "H": h,
                            "mark_ms": float(e),
                            "acceleration": float(a),
                            "site": key,
                            "decision": decision(v),
                            "X1_lo": round(log(j), 9),
                            "X1_hi": round(log(k), 9),
                            "X2_lo": round(log(l), 9),
                            "X2_hi": round(log(m), 9),
                        }
                        grid.append(row)
                        if h == 10 and a == 5 and e == F(1, 2) and key == "common":
                            print("bounds", *row.values())
    assert len(grid) == 3456 and len(cuts) == 72
    return grid, cuts


def table(out, filename, rows):
    with (out / filename).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(out):
    data = read()
    marks = translated(data["interior"])
    summary = []
    points = []
    for equal in (False, True):
        sightings = schedule(marks, equal)
        path = build(sightings, equal)
        summary.append(audit(path, marks, equal))
        points.extend(point_rows(path, equal))
        print("exact", *summary[-1].values())
        if equal:
            lo, hi = speed_edge(sightings)
            print("equal template speed cutoff", float(lo), float(hi))
    grid, cuts = checks(data)
    if out:
        out.mkdir(exist_ok=True, parents=True)
        for name, rows in [
            ("models", summary),
            ("paths", points),
            ("bounds", grid),
            ("cuts", cuts),
        ]:
            table(out, f"may-bend-{name}.tsv", rows)
    print("Times and positions are constructed. No inference of paths, attachment or actions.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", nargs="?", type=Path)
    main(p.parse_args().out)
