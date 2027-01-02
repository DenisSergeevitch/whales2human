"""Paired suffix exchanges in published Blake minute summaries, Python 3.11+."""

import csv
import gzip
import hashlib
import math
from ast import literal_eval
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations, pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as src:
        yield from csv.DictReader(src)


def groups():
    days = {}
    held = set()
    for r in rows(HERE.parent / "adeon-trains/dates.csv"):
        if r["site"] == "BLE":
            d = date.fromisoformat(r["date"])
            days[d] = r["part"]
    out = {}
    previous = date.min
    for d, part in sorted(days.items()):
        if (d - previous).days > 2:
            start = d.strftime("%Y%m%d")
        out[d.strftime("%Y%m%d")] = (start, part)
        if part == "held":
            held.add(start)
        previous = d
    assert not held.intersection(g for g, p in out.values() if p == "dev")
    return out


def delta(x, y):
    return (
        (round(float(y["bearing"]) * 10) - round(float(x["bearing"]) * 10) + 1800)
        % 3600
        - 1800
    ) / 10


def forecast(x, y, m):
    def features(t):
        prev, cur = t[m - 1], t[m]
        drift = delta(prev, cur)
        ratio = float(prev["interval"]) / float(cur["interval"])
        return max(-1, min(1, drift / 2)), max(
            -1, min(1, math.log(ratio) / math.log(1.1))
        )

    b, cb = features(x)
    a, ca = features(y)
    sep = delta(x[m], y[m])
    own = 0.5 + 0.2 * b
    p = own + 0.1 * a * math.cos(math.radians(sep))
    vote = math.copysign(0.1, sep)
    return own, p, p + vote * ca, p + vote * cb


def point(row, radius, flat):
    angle = math.radians(float(row["bearing"]))
    if radius:
        h = 0 if flat else math.radians(float(row["height"]))
        r, z = radius * math.cos(h), 868 - radius * math.sin(h)
    else:
        r, z = float(row["range"]), float(row["depth"])
    return r * math.cos(angle), r * math.sin(angle), z


def speed(t, u, m, radius=1000, flat=False, extend=True):
    knots = [
        point(t[m - 1], radius, flat),
        point(t[m], radius, flat),
        point(u[m + 2], radius, flat),
    ]
    if extend:
        knots.append(point(u[m + 3], radius, flat))
    if any(not 0 <= z <= 1500 for _, _, z in knots):
        return math.inf
    return max(
        math.dist(x, y) / dt for x, y, dt in zip(knots, knots[1:], (60, 120, 60))
    )


def echo(a, b, slack):
    if any(not t[k] for t in (a, b) for k in ("range", "depth")):
        return None
    x, y = point(a, None, False), point(b, None, False)
    dt = (
        120
        + 60 * slack
        - (math.dist(y, (0, 0, 868)) - math.dist(x, (0, 0, 868))) / 1500
    )
    return max(0, math.dist(x, y) - 300 * slack) / dt if dt > 0 else math.inf


def partner(windows, rec, stamp, ids, m):
    if rec != "BLE2018-384":
        return "-"
    pairs = []
    for j in (m, m + 2):
        r = windows.get((stamp, j))
        if not r or r["full"] != "True" or r["multi"] != "False":
            return "-"
        i, a, k, b = literal_eval(r["group"])
        if {i, k} != set(ids):
            return "-"
        pairs.append(tuple((r["B"], {i: a, k: b}[n]) for n in ids))
    return (
        "same"
        if pairs[0] == pairs[1]
        else "swap"
        if pairs[0] == pairs[1][::-1]
        else "-"
    )


def sign(x):
    return int(x > 1e-12) - int(x < -1e-12)


def evaluate(ts, m, probs):
    gain = []
    scores = []
    for suff in (ts, ts[::-1]):
        labels = [int(delta(t[m + 2], t[m + 3]) > 0) for t in suff]
        losses = [[(p - y) ** 2 for p in ps] for y, ps in zip(labels, probs)]
        g = [p - q for _, p, q, _ in losses]
        gain.append([*g, sum(g) / 2])
        scores.append(tuple(round(sum(col) / 2, 7) for col in zip(*losses)))
    flips = [sign(x) * sign(y) < 0 for x, y in zip(*gain)]

    def maximum(**kw):
        return tuple(
            max(speed(t, u, m, **kw) for t, u in zip(ts, suff))
            for suff in (ts, ts[::-1])
        )

    def fixes(slack):
        speeds = [echo(t[m], u[m + 2], slack) for t in ts for u in ts]
        return "-" if None in speeds else (max(speeds[::3]), max(speeds[1:3]))

    prefix = maximum(extend=False)
    final = maximum()
    flat = maximum(flat=True)
    near = maximum(radius=500)
    tests = {
        "bridge": max(prefix) <= 2.5,
        "3d": max(final) <= 2.5,
        "flat": max(flat) <= 2.5,
        "near": max(near) <= 2.5,
        "fast": max(final) <= 5,
    }
    return flips, tests, (scores, prefix, final, flat, near, fixes(False), fixes(True))


def challenge(ts, m):
    # The nearest point in the prefix cone is a projection in a vertical plane.
    def lower(t, u):
        post = u[m + 2]
        if not post["range"] or not post["depth"]:
            return None
        r, z = float(post["range"]), 868 - float(post["depth"])
        angle = abs(math.degrees(math.atan2(z, r)) - float(t[m]["height"]))
        gap = math.radians(min(90, max(0, angle - 0.5)))
        return max(0, math.hypot(r, z) * math.sin(gap) - 1)

    def peak(suff, mid):
        speeds = []
        for t, v, u in zip(ts, mid, suff):
            knots = [
                point(w[k], 1000, False)
                for w, k in [(t, m - 1), (t, m), (v, m + 1), (u, m + 2), (u, m + 3)]
            ]
            if any(not 0 <= z <= 1500 for _, _, z in knots):
                return math.inf
            speeds.extend(math.dist(a, b) / 60 for a, b in pairwise(knots))
        return max(speeds)

    complete = all(
        m + 1 in t
        and int(t[m + 1]["clicks"]) >= 12
        and t[m + 1]["height"]
        and t[m + 1]["bearing"]
        for t in ts
    )
    bounds = []
    for suff in (ts, ts[::-1]):
        fixes = [d for t, u in zip(ts, suff) if (d := lower(t, u)) is not None]
        bounds.append(max(fixes, default=None))
        middle = [peak(suff, v) for v in (ts, ts[::-1])] if complete else []
        print(
            "fixes",
            len(fixes),
            "lower m",
            max(fixes, default=None),
            "middle speeds",
            middle,
        )
    return bounds


def main():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        h, path = line.split()
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == h, path
    blocks = groups()
    panel = defaultdict(set)
    for r in rows(HERE.parent / "adeon-trains/files.csv"):
        if r["recorder"] in {"BLE3", "BLE4"}:
            name, stamp, _ = Path(r["path"]).name.split(".")
            assert blocks[stamp[:8]][1] == "dev"
            panel[{"AMAR384": "BLE2018-384", "AMAR705": "BLE2019-705"}[name]].add(stamp)
    windows = {
        (r["A"], int(r["minute"])): r
        for r in rows(HERE.parent / "two-track-minutes/audit/windows.csv")
    }
    kind = {(r["recorder"], r["day"]): r["kind"] for r in rows(DATA / "days.csv")}
    counts = Counter()
    by = defaultdict(Counter)
    checks = defaultdict(list)
    dates = Counter()
    print("panel dates", sorted({s[:8] for ss in panel.values() for s in ss}))
    for rec, files in panel.items():
        side = "A" if rec == "BLE2018-384" else "B"
        print(
            rec, len(files), "overlap", len(files & {r[side] for r in windows.values()})
        )

        def table(folder, rec=rec, files=files):
            for r in rows(DATA / folder / (rec + ".csv.gz")):
                if r["recording"] in files:
                    yield r

        records = {r["recording"]: r for r in table("recordings")}
        counts["unlisted"] += len(files - records.keys())
        tracks = defaultdict(dict)
        for t in table("whales"):
            if float(t["steady"] or 0) >= 60 and 0.5 <= float(t["uneven"] or 0) < 10:
                tracks[t["recording"]][int(t["whale"])] = {}
            else:
                counts["poor_track"] += 1
        for r in table("minutes"):
            d = tracks[r["recording"]].get(int(r["whale"]))
            if d is not None:
                d[int(r["minute"])] = r
        for stamp, row in sorted(records.items()):
            if float(row["fit"] or 0) < 70 or kind.get((rec, stamp[:8])) == "other":
                counts["poor_file"] += 1
                continue
            block = blocks[stamp[:8]][0]
            counts["files"] += 1
            dates[stamp[:8]] += 1
            by[block]["files"] += 1

            def ready(t, k):
                return (
                    k in t
                    and int(t[k]["clicks"]) >= 12
                    and t[k]["height"]
                    and t[k]["bearing"]
                )

            for m in range(1, int(float(row["seconds"]) // 60) - 3):
                for ids in combinations(sorted(tracks[stamp]), 2):
                    ts = [tracks[stamp][n] for n in ids]
                    counts["pair_slots"] += 1
                    if not all(
                        ready(t, k) and float(t[k]["interval"] or 0) > 0
                        for t in ts
                        for k in (m - 1, m)
                    ):
                        counts["history"] += 1
                        continue
                    x, y = ts
                    sep = delta(x[m], y[m])
                    past = [delta(t[m - 1], t[m]) for t in ts]
                    if any(d in (0, -180) for d in [sep, *past]):
                        counts["prior_tie"] += 1
                        continue
                    probs = [forecast(x, y, m), forecast(y, x, m)]
                    cut = [{k: v for k, v in t.items() if k <= m} for t in ts]
                    assert probs == [forecast(*cut, m), forecast(*cut[::-1], m)]
                    counts["issued"] += 1
                    if not all(ready(t, k) for t in ts for k in (m + 2, m + 3)):
                        counts["lost"] += 1
                        continue
                    end = delta(x[m + 2], y[m + 2])
                    if sep * end >= 0 or abs(sep) + abs(end) >= 180:
                        counts["no_cross"] += 1
                        continue
                    after = [delta(t[m + 2], t[m + 3]) for t in ts]
                    if any(d in (0, -180) for d in after):
                        counts["post_tie"] += 1
                        continue
                    flips, tests, details = evaluate(ts, m, probs)
                    other = partner(windows, rec, stamp, ids, m)
                    for tally in (counts, by[block]):
                        tally.update(
                            {
                                "cross": 1,
                                "label": after[0] * after[1] < 0,
                                "pair_flip": flips[2],
                                "individual": sum(flips[:2]),
                                "echo": details[-1] != "-",
                                "linked": other != "-",
                            }
                        )
                        for key, ok in tests.items():
                            tally[key] += ok
                            tally[key + "_flip"] += ok and flips[2]
                    print(rec, stamp, m, ids, sep, end, past, after, flips, other)
                    bounds = challenge(ts, m)
                    if None not in bounds:
                        checks["all"].append(bounds)
                        if flips[2]:
                            checks["gain flips"].append(bounds)
                    print(
                        "p",
                        probs,
                        "loss, bridge, full, flat, near, echo, slack",
                        details,
                    )
    print("used dates", len(dates), sorted(dates.items()))
    print("total", dict(counts))
    for group, bounds in checks.items():
        for seconds, slack in [(120, 0), (180, 0), (120, 300)]:
            cap = seconds * 2.5 / (1 - 2.5 / 1500) + slack
            rejected = [sum(x > cap for x in col) for col in zip(*bounds)]
            print(
                group,
                seconds,
                "s",
                slack,
                "m",
                "rejected listed / exchanged",
                rejected,
                "of",
                len(bounds),
            )
    for block, c in sorted(by.items()):
        print(block, dict(c), "omit", counts["3d_flip"] - c["3d_flip"])


if __name__ == "__main__":
    main()
