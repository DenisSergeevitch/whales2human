"""Follow-up to #3063. Offline aggregate analysis. No external API required."""

import csv
import gzip
import hashlib
import json
import math
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import UTC, datetime
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import median

import pyarrow.parquet as pq

US, MIN = 1_000_000, 60_000_000
A, B = "BLE2018-384", "BLE2019-705"
START, STOP = "20191028", "20191117"


def verify(root):
    # Read the original pins rather than maintaining a second manifest.
    plan = Path(__file__).resolve().parents[1] / "plan.md"
    pins = (
        plan.read_text(encoding="utf-8").split("```text\n")[1].split("```")[0].strip().splitlines()
    )
    if len(pins) != 9:
        raise ValueError("expected nine original inputs")
    pins.append(
        "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1  experiments/whale-minutes/recorders.csv"
    )
    for line in pins:
        digest, rel = line.split()
        with (root / rel).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("check input " + rel)


def rows(p):
    with (gzip.open if p.suffix == ".gz" else open)(p, "rt", newline="") as f:
        yield from csv.DictReader(f)


def load(root, device):
    src = root / "experiments" / "whale-minutes"
    days = {r["day"]: r for r in rows(src / "days.csv") if r["recorder"] == device}
    intervals, track, depth, events = {}, {}, {}, defaultdict(lambda: defaultdict(dict))
    for r in rows(src / "recordings" / (device + ".csv.gz")):
        name = r["recording"]
        if (
            START <= name < STOP
            and float(r["fit"] or -1) >= 70
            and days.get(name[:8], {}).get("kind") != "other"
        ):
            start = int(datetime.strptime(name, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC).timestamp())
            start -= 51 * (device == A)
            intervals[name] = (start, start + int(r["seconds"]))
    for r in rows(src / "whales" / (device + ".csv.gz")):
        if (
            r["recording"] in intervals
            and int(r["steady"] or 0) >= 60
            and 0.5 <= float(r["uneven"] or 0) < 10
        ):
            track[r["recording"], int(r["whale"])] = (
                int(Decimal(r["pulses"]) * 100) if r["pulses"] else None
            )
    for r in rows(src / "minutes" / (device + ".csv.gz")):
        name, w = r["recording"], int(r["whale"])
        if (name, w) in track:
            depth[name, w, int(r["minute"])] = tuple(
                float(r[x]) if r[x] else None for x in ("depth", "range")
            )
    t = pq.read_table(
        root / "clicks" / (device + ".parquet"),
        columns=["recording", "whale", "second", "bearing", "height"],
        filters=[
            ("recording", ">=", START),
            ("recording", "<", STOP),
            ("whale", ">=", 0),
            ("echo", "=", False),
        ],
    )
    for name, w, sec, az, el in zip(*(c.to_pylist() for c in t.columns)):
        if (name, w) in track and math.isfinite(az):
            events[name][w].setdefault(round(sec * US), (az, el))
    return intervals, days, events, track, depth


def angle(a, b):
    return abs(math.remainder(a - b, 360.0))


def active(events, offset):
    marks, bearings = {}, {}
    for w, data in events.items():
        subset = {t - offset: val for t, val in data.items() if offset <= t < offset + MIN}
        if len(subset) < 12:
            continue
        radians = [math.radians(p[0]) for p in subset.values()]
        x, y = sum(map(math.cos, radians)), sum(map(math.sin, radians))
        if math.hypot(x, y) >= 0.5 * len(radians):
            marks[w] = subset
            bearings[w] = math.degrees(math.atan2(y, x))
    return marks, bearings


def separated(ab):
    return any(angle(a, b) >= 15 for a, b in combinations(ab.values(), 2))


def fixed(x, y, lo, hi):
    """Earliest one-to-one pairs with lo <= A minus B < hi, in microseconds."""
    i = j = 0
    hits = []
    while i < len(x) and j < len(y):
        d = x[i] - y[j]
        if d < lo:
            i += 1
        elif d >= hi:
            j += 1
        else:
            hits.append((x[i], y[j]))
            i += 1
            j += 1
    return hits


def detect(x, y, n):
    diffs = sorted(a - b for a in x for b in y if abs(a - b) < 2 * US)
    if len(diffs) < n:
        return []
    counts = {d: bisect_left(diffs, d + 30000) - bisect_left(diffs, d) for d in diffs}
    # Differences are sorted. The first maximum is the earliest peak.
    peak = max(counts, key=counts.get)
    second = max((v for d, v in counts.items() if abs(peak - d) > 100000), default=0)
    if counts[peak] < max(n, 2 * second):
        return []
    hits = fixed(x, y, peak, peak + 30000)
    return hits if len(hits) >= n else []


def shared(a, b):
    return len({x // (10 * US) for x, _ in a} & {x // (10 * US) for x, _ in b})


def quartets(a, b, early):
    (ma, ba), (mb, bb) = a, b
    # Full-minute activity and directions have already been screened on both sides.
    end = MIN // 2 if early else MIN
    edges = {}
    for i, j in product(sorted(ma), sorted(mb)):
        h = detect(
            sorted(t for t in ma[i] if t < end),
            sorted(t for t in mb[j] if t < end),
            6 if early else 12,
        )
        if h:
            edges[i, j] = h
    da, db = Counter(i for i, j in edges), Counter(j for i, j in edges)
    valid = [(i, j) for i, j in edges if da[i] == db[j] == 1]
    result = {}
    for (i, j), (k, l) in combinations(valid, 2):
        if angle(ba[i], ba[k]) < 15 or angle(bb[j], bb[l]) < 15:
            continue
        h1, h2 = edges[i, j], edges[k, l]
        if shared(h1, h2) >= (1 if early else 3):
            result[i, j, k, l] = (h1, h2)
    return result


def late(q, h, a, b, swap=False, roll=0):
    i, j, k, l = q
    pairs = []
    for u, v, hit in zip((i, k), (l, j) if swap else (j, l), h):
        offset = median(x - y for x, y in hit)
        xs = sorted(x for x in a[0][u] if x >= MIN // 2)
        ys = sorted(MIN // 2 + (y + roll * US) % (MIN // 2) for y in b[0][v] if y >= MIN // 2)
        pairs.append(fixed(xs, ys, math.ceil(offset - 15000), math.floor(offset + 15000) + 1))
    return min(map(len, pairs)) >= 6 and shared(*pairs) >= 1


def split_bins(h):
    return [[(x, y) for x, y in h if x // (10 * US) == m] for m in range(6)]


def contrast(h, g):
    d = [
        median(x - y for x, y in u) - median(x - y for x, y in v)
        for u, v in zip(h, g)
        if min(len(u), len(v)) >= 2
    ]
    if len(d) < 3:
        return None
    center = median(d)
    # Require at least three bins with the sign of the median.
    return (
        abs(center) >= 5000
        and sum(x * center > 0 for x in d) >= 3
        and median(abs(x - center) for x in d) <= 3000
    )


def sham(h):
    # Restart the artificial split inside each 10 s bin.
    return contrast([item[::2] for item in h], [item[1::2] for item in h])


def halfwidth(height, eps):
    if height is None or not math.isfinite(height) or abs(height) >= 90 - eps:
        return 180.0
    return math.degrees(math.asin(math.sin(math.radians(eps)) / math.cos(math.radians(height))))


def cones(q, h1, h2, a, b):
    i, j, k, l = q
    counts = Counter()
    for u, v in zip(h1, h2):
        if not u or not v:
            continue
        (x, y), (xx, yy) = min(
            product(u, v), key=lambda p: (abs(p[0][0] - p[1][0]), p[0][0], p[1][0])
        )
        if abs(x - xx) > 250000:
            continue
        counts[0] += 1
        for eps in (3, 5, 10):
            if all(
                angle(az1, az2) > halfwidth(el1, eps) + halfwidth(el2, eps)
                for (az1, el1), (az2, el2) in [(a[0][i][x], a[0][k][xx]), (b[0][j][y], b[0][l][yy])]
            ):
                counts[eps] += 1
    # cone0 means temporal coverage alone, without any directional test.
    return {f"cone{e}": counts[e] >= 3 for e in (0, 3, 5, 10)}


def pulse(a, b, c, d, limit):
    return (
        abs(a - b) < 10
        and abs(c - d) < 10
        and min(abs(i - j) for i, j in product((a, b), (c, d))) > limit
    )


def panel(root):
    ca, da, ea, ta, za = load(root, A)
    cb, db, eb, tb, zb = load(root, B)
    for ra, (start, stop) in sorted(ca.items()):
        for m, t in enumerate(range(start, stop - 59, 60)):
            choices = [k for k, (lo, hi) in cb.items() if lo <= t and t + 60 <= hi]
            if len(choices) != 1:
                continue
            rb = choices[0]
            ua, ub = t - start, t - cb[rb][0]
            a, b = active(ea[ra], ua * US), active(eb[rb], ub * US)
            date = datetime.fromtimestamp(t, UTC).strftime("%Y%m%d")
            flags = [da.get(ra[:8], {}), db.get(rb[:8], {})]
            pilot = [r.get("jasco_pilot", "") for r in flags]
            rec = {
                "day": date,
                "before": date < "20191105",
                "A": ra,
                "B": rb,
                "minute": m,
                "sperm": all(r.get("kind") == "sperm" for r in flags),
                "jasco": "positive"
                if any(float(x or 0) > 0 for x in pilot)
                else ("unknown" if "" in pilot else "zero"),
                "cand": separated(a[1]),
                "candB": separated(b[1]),
            }
            if not (rec["cand"] and rec["candB"]):
                yield rec
                continue
            early = quartets(a, b, True)
            full = quartets(a, b, False)
            q0 = min(early, default=None)
            rec["early_group"] = q0
            rec.update(
                early=bool(early), multiEarly=len(early) > 1, full=bool(full), multi=len(full) > 1
            )
            if early:
                for key, swap, roll in [
                    ("late", False, 0),
                    ("swap", True, 0),
                    ("plus", False, 10),
                    ("minus", False, -10),
                ]:
                    rec[key] = late(q0, early[q0], a, b, swap, roll)
            if not full:
                yield rec
                continue
            q = min(full)
            i, j, k, l = q
            h, g = map(split_bins, full[q])
            rec.update(features(h, g, b, j, l))
            delta = contrast(h, g)
            fake = [v for v in (sham(h), sham(g)) if v is not None]
            rec.update(
                same=q == q0 and rec.get("late", False),
                delta=bool(delta),
                deltaAvail=delta is not None,
                controlAvail=bool(fake),
                paired=delta is not None and bool(fake),
                falseSplit=any(fake),
                **cones(q, h, g, a, b),
            )
            rec["triple"] = rec["cone5"] and rec["same"] and rec["delta"]
            rec["triple10"] = rec["cone10"] and rec["same"] and rec["delta"]
            rec["group"] = tuple(q)
            p = ta[ra, i], tb[rb, j], ta[ra, k], tb[rb, l]
            rec["ipiAvailable"] = None not in p
            if rec["ipiAvailable"]:
                p1, p2, p3, p4 = p
                rec["ipiClose"] = abs(p1 - p2) < 10 and abs(p3 - p4) < 10
                for cut in (30, 50):
                    rec["ipi" + str(cut)] = pulse(*p, cut)
                    rec["swapIpi" + str(cut)] = pulse(p1, p4, p3, p2, cut)
            # Whole-second file starts. At exactly 30 s take the earlier centre.
            n = (ub + 29) // 60
            assert abs(60 * n - ub) <= 30
            (z1, r1), (z2, r2) = za.get((ra, i, m), (None, None)), za.get((ra, k, m), (None, None))
            z3, z4 = zb.get((rb, j, n), (None, None))[0], zb.get((rb, l, n), (None, None))[0]
            rec["depthA"] = None not in (z1, z2)
            rec["depthFull"] = None not in (z1, z2, z3, z4)
            rec["range"] = rec["depthFull"] and None not in (r1, r2) and max(r1, r2) <= 4000
            rec["deep"] = rec["range"] and abs(z1 - z2) >= 100
            if rec["depthFull"]:
                rec.update(dzA=z1 - z2, dzB=z3 - z4)
            rec["b_minute_for_depth"] = n
            if rec["deep"]:
                rec["sameOrder"] = (z1 - z2) * (z3 - z4) > 0
                rec["order"] = rec["sameOrder"] and abs(z3 - z4) >= 50
                rec["opposite"] = (z1 - z2) * (z3 - z4) < 0 and abs(z3 - z4) >= 50
            yield rec


def summarize(rs):
    c = Counter(k for row in rs for k, v in row.items() if v is True)

    def sizes(seq):
        return [len(seq), len({(r["A"], r["B"]) for r in seq}), len({r["day"] for r in seq})]

    result = {"windows": len(rs)}
    for key in (
        "cand",
        "full",
        "multi",
        "early",
        "multiEarly",
        "late",
        "swap",
        "plus",
        "minus",
        "same",
        "deltaAvail",
        "delta",
        "paired",
        "falseSplit",
        "cone0",
        "cone3",
        "cone5",
        "cone10",
        "triple",
        "triple10",
        "depthA",
        "depthFull",
        "range",
        "deep",
        "sameOrder",
        "order",
        "opposite",
    ):
        result[key] = c[key]
    result["inFullLate"] = sum(bool(r.get("late") and r.get("full")) for r in rs)
    result["inFullEarly"] = sum(bool(r.get("early") and r.get("full")) for r in rs)
    result["pairedDelta"] = sum(bool(r.get("paired") and r.get("delta")) for r in rs)
    result["pairedSham"] = sum(bool(r.get("paired") and r.get("falseSplit")) for r in rs)
    result["units_windows_recordings_dates"] = {
        k: sizes([r for r in rs if r.get(k)])
        for k in (
            "cand",
            "full",
            "early",
            "late",
            "same",
            "paired",
            "delta",
            "cone5",
            "triple",
            "triple10",
            "deep",
            "order",
        )
    }
    unique = {(r["A"], r["B"], r["group"]): r for r in rs if r.get("full")}
    result["tracks"] = {
        "groups": len(unique),
        **{
            k: sum(bool(r.get(k)) for r in unique.values())
            for k in ("ipiAvailable", "ipi30", "swapIpi30", "ipi50", "swapIpi50")
        },
    }
    return result


def features(h, g, b, j, l):
    """Signed delay contrast and local horizontal projection for the same two links."""
    ds, ex, ey = [], [], []

    def vector(matches, w):
        xx, yy = 0.0, 0.0
        for _, t in matches:
            az, el = map(math.radians, b[0][w][t])
            xx += math.cos(el) * math.cos(az)
            yy += math.cos(el) * math.sin(az)
        return xx / len(matches), yy / len(matches)

    for u, v in zip(h, g):
        if min(len(u), len(v)) < 2:
            continue
        x1, y1 = vector(u, j)
        x2, y2 = vector(v, l)
        ex.append(x1 - x2)
        ey.append(y1 - y2)
        ds.append((median(x - y for x, y in u) - median(x - y for x, y in v)) / 1000)
    if len(ds) < 3:
        return {}
    return {"d_ms": median(ds), "local_x": median(ex), "local_y": median(ey)}


def geometry(rs, root):
    # Local axes have no absolute north. Each calendar day sums to one.
    catalog = {r["recorder"]: r for r in rows(root / "experiments/whale-minutes/recorders.csv")}
    a, b = (math.radians(float(catalog[key]["latitude"])) for key in (A, B))
    dlon = math.radians(float(catalog[A]["longitude"]) - float(catalog[B]["longitude"]))
    dist = (
        2
        * 6371000
        * math.asin(
            math.sqrt(
                math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(dlon / 2) ** 2
            )
        )
    )
    # No selection by stability, late transfer, depth or direction-cone result.
    valid = [r for r in rs if "d_ms" in r]
    counts = Counter(r["day"] for r in valid)

    def fit(omit):
        xx = xy = yy = xd = yd = 0.0
        for r in valid:
            if r["day"] == omit:
                continue
            x, y, d, w = r["local_x"], r["local_y"], r["d_ms"], 1 / counts[r["day"]]
            xx += w * x**2
            yy += w * y**2
            xy += w * x * y
            xd += w * x * d
            yd += w * y * d
        det = xx * yy - xy**2
        return (xd * yy - yd * xy) / det, (yd * xx - xd * xy) / det

    def metrics(subset):
        out = {"n": len(subset), "max_abs_d_ms": max(abs(r["d_ms"]) for r in subset)}
        for L in (89, 250, 280):
            for tol in (0, 10):
                out[f"over_{L}m_plus_{tol}ms"] = sum(
                    abs(r["d_ms"]) > 2 * L / 1.5 + tol for r in subset
                )
        for key in ("fit", "fixed89", "swap", "zero"):
            err = [abs(r["d_ms"] - r["pred_" + key]) for r in subset]
            out[key] = {"median_abs_error_ms": median(err), "within10": sum(x <= 10 for x in err)}
        return out

    report = {"haversine_m": dist, "all_fit_m": 1.5 * math.hypot(*fit(None))}
    for day in sorted(counts):
        cx, cy = fit(day)
        length = 1.5 * math.hypot(cx, cy)
        test = [r for r in valid if r["day"] == day]
        for r in test:
            est = r["local_x"] * cx + r["local_y"] * cy
            r.update(pred_fit=est, pred_fixed89=est * 89 / length, pred_swap=-est, pred_zero=0.0)
        report[day] = dict(train_length_m=length, **metrics(test))
    report["total"] = metrics(valid)
    return report


def start_time(r):
    stamp = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    return int(stamp.timestamp()) - 51 + 60 * r["minute"]


def report(result, geo, rs, out):
    """Publish small aggregate counts and ten locator rows. Keep detailed replays local."""
    print("T-3063 | exploratory checks on the same recordings")
    print("Counts are minutes. Before = before 2019-11-05 UTC. After includes that date.")
    print("group windows A full early late swap +10 -10 early_and_full late_and_full same_ID")
    for key, v in result.items():
        print(
            key,
            *(
                v[k]
                for k in (
                    "windows",
                    "cand",
                    "full",
                    "early",
                    "late",
                    "swap",
                    "plus",
                    "minus",
                    "inFullEarly",
                    "inFullLate",
                    "same",
                )
            ),
        )
    print(
        "\nMultiple eligible quartets: full",
        result["all"]["multi"],
        "early",
        result["all"]["multiEarly"],
    )
    print(
        "group common real sham cone_coverage cone3 cone5 cone10 joint5 joint10 depths range eligible order same_sign swapped"
    )
    for key, v in result.items():
        print(
            key,
            *(
                v[k]
                for k in (
                    "paired",
                    "pairedDelta",
                    "pairedSham",
                    "cone0",
                    "cone3",
                    "cone5",
                    "cone10",
                    "triple",
                    "triple10",
                    "depthFull",
                    "range",
                    "deep",
                    "order",
                    "sameOrder",
                    "opposite",
                )
            ),
        )
    print("\nUnits: minutes, distinct recording pairs, UTC days")
    for k, v in result["all"]["units_windows_recordings_dates"].items():
        print(k, *v)
    print("Distinct sets of tracks within each recording pair")
    for k, v in result["all"]["tracks"].items():
        print(k, v)
    print("ipiClose", len({(r["A"], r["B"], r["group"]) for r in rs if r.get("ipiClose")}))
    for k in ("joint10_unique", "depthIntersection", "priority", "outlier280"):
        hits = [r for r in rs if r.get(k)]
        print(k, len(hits), len({(r["A"], r["B"]) for r in hits}), len({r["day"] for r in hits}))
    print(
        "\nPost-score geometry. Coordinate distance {:.3f} m. All-date fit {:.3f} m.".format(
            geo["haversine_m"], geo["all_fit_m"]
        )
    )
    print("test_date n training_m then pooled median absolute error (ms) / within 10 ms")
    print("Models in order: fitted, fixed 89 m, reversed sign, zero")
    for key, v in geo.items():
        if isinstance(v, dict):
            length = ("{:.3f}".format(v["train_length_m"])) if key != "total" else "-"
            print(
                key,
                v["n"],
                length,
                *[
                    "{:.3f}/{}".format(v[k]["median_abs_error_ms"], v[k]["within10"])
                    for k in ("fit", "fixed89", "swap", "zero")
                ],
            )
    for k, v in geo["total"].items():
        if k.startswith("over_"):
            print(k, v)
    print("Leave-one-date-out range of fractions. Omit dates with no denominator.")
    for top, den in [
        ("late", "early"),
        ("pairedDelta", "paired"),
        ("pairedSham", "paired"),
        ("triple", "full"),
        ("order", "deep"),
    ]:
        u = result["all"]
        vals = [
            (u[top] - g[top]) / (u[den] - g[den])
            for d, g in result.items()
            if d.isdigit() and 0 < g[den] < u[den]
        ]
        print(top, den, f"{min(vals):.4f} to {max(vals):.4f}")
    with (out / "cases.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "reason",
                "start_utc",
                "A",
                "minute_A",
                "B",
                "minute_B_for_depth",
                "A1",
                "B1",
                "A2",
                "B2",
                "multiple_full",
                "multiple_early",
                "depth_difference_A_m",
                "depth_difference_B_m",
                "lag_difference_ms",
                "forecast_ms",
            ]
        )
        for r in rs:
            if not (r["depthIntersection"] or r["outlier280"]):
                continue
            reason = "check_lag" if r["outlier280"] else "priority" if r["priority"] else "depth"
            writer.writerow(
                [
                    reason,
                    r["start_utc"],
                    r["A"],
                    r["minute"],
                    r["B"],
                    r["b_minute_for_depth"],
                    *r["group"],
                    int(r["multi"]),
                    int(r["multiEarly"]),
                    r.get("dzA"),
                    r.get("dzB"),
                    "{:.3f}".format(r["d_ms"]),
                    "{:.3f}".format(r["pred_fit"]),
                ]
            )


def run(root, out):
    verify(root)
    rs = list(panel(root))
    result = {"all": summarize(rs)}
    if [result["all"][k] for k in ("windows", "cand", "full")] != [570, 228, 143]:
        raise ValueError("Mismatch against #3063")
    for key, crit in {
        "before": lambda r: r["before"],
        "after": lambda r: not r["before"],
        "sperm": lambda r: r["sperm"],
        "pilot_zero": lambda r: r["jasco"] == "zero",
        "pilot_na": lambda r: r["jasco"] == "unknown",
        "pilot_yes": lambda r: r["jasco"] == "positive",
    }.items():
        result[key] = summarize([r for r in rs if crit(r)])
    for day in sorted({r["day"] for r in rs}):
        result[day] = summarize([r for r in rs if r["day"] == day])
    out.mkdir(exist_ok=True, parents=True)
    (out / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    geo = geometry(rs, root)
    (out / "geometry.json").write_text(json.dumps(geo, indent=2, sort_keys=True) + "\n")
    for r in rs:
        r["joint10_unique"] = bool(
            r.get("triple10") and not (r.get("multi") or r.get("multiEarly"))
        )
        r["depthIntersection"] = bool(r.get("triple10") and r.get("order"))
        r["priority"] = r["depthIntersection"] and not (r.get("multi") or r.get("multiEarly"))
        r["outlier280"] = bool(r.get("d_ms") is not None and abs(r["d_ms"]) > 280 * 2 / 1.5 + 10)
        r["start_utc"] = datetime.fromtimestamp(start_time(r), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    fields = ["day", "A", "minute", "B", "group"] + sorted(
        set().union(*(set(r) for r in rs)) - {"day", "A", "minute", "B", "group"}
    )
    with (out / "windows.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(rs)
    with (out / "shortlist.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(r for r in rs if r["depthIntersection"] or r["outlier280"])
    report(result, geo, rs, out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -I check.py INPUTS OUTPUT_DIRECTORY")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
