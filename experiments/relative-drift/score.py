"""Frozen three-track forecast. Run at repository root, add --cases for the audit trail."""

import csv
import gzip
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
TABLES = HERE.parent / "whale-minutes"


def rows(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        yield from csv.DictReader(f)


def inventory():
    files = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if path.parent.name == "recordings":
            files.append(path)
    frame = [
        (p.name[:-7], r["recording"], int(r["seconds"]))
        for p in files
        for r in rows(p)
        if int(r["whales"]) >= 3 and float(r["fit"] or 0) >= 70 and int(r["seconds"]) >= 300
    ]
    assert frame == [
        (r["recorder"], r["recording"], int(r["seconds"])) for r in rows(HERE / "frame.csv")
    ]
    if "--extra" in sys.argv:
        for line in (HERE / "extra.sha256").read_text().splitlines():
            digest, name = line.split()
            if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
                raise ValueError(name)
        frame = [
            (r["recorder"], r["recording"], int(r["seconds"])) for r in rows(HERE / "extra.csv")
        ]
    blocks = {}
    last = None
    for d in sorted({stamp[:8] for _, stamp, _ in frame}):
        day = date.fromisoformat(d)
        if last is None or (day - last).days > 2:
            block = d
        blocks[d] = block
        last = day
    return frame, blocks


def wrap(x):
    return (x + 1800) % 3600 - 1800


def clip(x):
    return max(-1, min(1, x))


def forecast(tracks, data, m, tally):
    pace, drift = {}, {}
    previous, now = data.get(m - 1, {}), data.get(m, {})
    for j, r in tracks.items():
        tally["track slots"] += 1
        if not (int(r["steady"]) >= 60 and 0.5 <= float(r["uneven"] or 0) < 10):
            tally["quality"] += 1
            continue
        if int(r["first"]) > 60 * (m + 1) - 150:
            tally["early or absent"] += 1
            continue
        if any(
            j not in w or w[j][0] is None or w[j][1] < 12 or not w[j][2] for w in (previous, now)
        ):
            tally["history"] += 1
            continue
        pace[j] = clip(math.log(previous[j][2] / now[j][2]) / math.log(1.1))
        drift[j] = wrap(now[j][0] - previous[j][0])

    for b in sorted(pace):
        neighbours = []
        for j in pace:
            old, new = [wrap(w[j][0] - w[b][0]) for w in (previous, now)]
            if old * new > 0 and all(150 <= abs(v) <= 1650 for v in (old, new)):
                neighbours.append((abs(new), j))
        neighbours.sort()
        if not neighbours:
            tally["no A"] += 1
            continue
        a = neighbours[0][1]
        c = next(
            (
                k
                for _, k in neighbours[1:]
                if all(abs(wrap(w[k][0] - w[a][0])) >= 150 for w in (previous, now))
            ),
            None,
        )
        if c is None:
            tally["no C"] += 1
            continue
        s = 1 if wrap(now[a][0] - now[b][0]) > 0 else -1
        d = s * wrap(drift[b] - drift[c])
        common = drift[a] * drift[b] > 0 and drift[a] * drift[c] > 0
        opposite = s * wrap(now[c][0] - now[b][0]) < 0
        yield (a, b, c, s, d, pace[a], pace[b], pace[c], opposite, common)


def outcome(data, m, b, c, s):
    early, late = data.get(m + 2, {}), data.get(m + 3, {})
    values = [w.get(k) for w in (early, late) for k in (b, c)]
    if any(v is None or v[0] is None for v in values):
        return "missing"
    if any(v[1] < 12 for v in values):
        return "sparse"
    delta = s * wrap((late[b][0] - late[c][0]) - (early[b][0] - early[c][0]))
    return "tie" if not delta or abs(delta) == 1800 else int(delta > 0)


def continuous(data, m, trio):
    for j in range(m + 1, m + 4):
        w = data.get(j, {})
        for k in trio:
            if k not in w or w[k][1] < 12 or w[k][0] is None:
                return False
            if abs(wrap(w[k][0] - data[j - 1][k][0])) > 60:
                return False
        if any(abs(wrap(w[a][0] - w[b][0])) < 150 for a, b in combinations(trio, 2)):
            return False
    return True


def collect():
    frame, blocks = inventory()
    print("frame, dates, blocks", len(frame), len(blocks), len(set(blocks.values())))
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in rows(TABLES / "days.csv")}
    tally, cases = Counter(), []
    for recorder in sorted({r for r, _, _ in frame}):
        selected = {}
        for r, stamp, seconds in frame:
            if r != recorder:
                continue
            if r in ("VAC2018-506", "VAC2019-510"):
                tally["dead deployment"] += 1
            elif kinds[r, stamp[:8]] == "other":
                tally["other day"] += 1
            elif seconds < 360:
                tally["short file"] += 1
            else:
                selected[stamp] = seconds
        tracks, minutes = defaultdict(dict), defaultdict(lambda: defaultdict(dict))
        for kind in ("whales", "minutes"):
            for row in rows(TABLES / kind / (recorder + ".csv.gz")):
                f = row["recording"]
                if f not in selected:
                    continue
                j = int(row["whale"])
                if kind == "whales":
                    tracks[f][j] = row
                else:
                    angle = round(10 * float(row["bearing"])) if row["bearing"] else None
                    minutes[f][int(row["minute"])][j] = (
                        angle,
                        int(row["clicks"]),
                        round(1000 * float(row["interval"] or 0)),
                    )
        for f, seconds in selected.items():
            w, data = tracks[f], minutes[f]
            shifted = {
                t: {
                    k: (wrap(x + 370 * t) if x is not None else x, n, v)
                    for k, (x, n, v) in u.items()
                }
                for t, u in data.items()
            }
            for m in range(2, seconds // 60 - 3):
                tally["anchors"] += 1
                issues = list(forecast(w, data, m, tally))
                prefix = {t: v for t, v in data.items() if t <= m}
                assert issues == list(forecast(w, prefix, m, Counter()))
                rotated = list(forecast(w, shifted, m, Counter()))
                assert [z[:-1] for z in issues] == [z[:-1] for z in rotated]
                for z, rot in zip(issues, rotated):
                    a, b, c, s, d, ca, cb, cc, opposed, common = z
                    y = outcome(data, m, b, c, s)
                    assert outcome(shifted, m, b, c, s) == y
                    p = 0.5 + 0.2 * clip(d / 20)
                    pulses = [round(1000 * float(w[k]["pulses"] or 0)) for k in (a, b, c)]
                    cases.append(
                        {
                            "rec": recorder,
                            "file": f,
                            "day": f[:8],
                            "block": blocks[f[:8]],
                            "m": m,
                            "A": a,
                            "B": b,
                            "C": c,
                            "side": s,
                            "d": d,
                            "cue": ca,
                            "common": common,
                            "changed": common != rot[-1],
                            "opposed": opposed,
                            "stable": continuous(data, m, (a, b, c)),
                            "distinct": min(pulses) > 0
                            and all(abs(x - y) > 500 for x, y in combinations(pulses, 2)),
                            "base": p,
                            "plus": p + 0.1 * ca,
                            "own": p + 0.1 * cb,
                            "third": p + 0.1 * cc,
                            "reverse": p - 0.1 * ca,
                            "coin": 0.5,
                            "y": y,
                        }
                    )
    print(dict(tally))
    return cases


def grouped(cases, key):
    groups = defaultdict(list)
    for r in cases:
        groups[r[key]].append(r)
    return dict(sorted(groups.items()))


MODELS = ["base", "plus", "own", "third", "reverse", "coin"]


def losses(cases, keys=("block", "day", "file_id")):
    if not keys:
        return [mean((r[k] - r["y"]) ** 2 for r in cases) for k in MODELS]
    return list(map(mean, zip(*(losses(g, keys[1:]) for g in grouped(cases, keys[0]).values()))))


def report(cases):
    print(
        "prefix and yaw checks",
        len(cases),
        "common labels changed",
        sum(r["changed"] for r in cases),
    )
    for sign, g in grouped(cases, "direction").items():
        print(sign, len(g), dict(Counter(r["y"] for r in g)))
    scored = [r for r in cases if isinstance(r["y"], int)]
    print(
        "issued/scored files dates blocks",
        *[[len(grouped(g, k)) for k in ("file_id", "day", "block")] for g in (cases, scored)],
    )
    print("set n blocks", *MODELS, "gain")

    def show(label, g):
        if not g:
            print(label, 0)
            return
        v = losses(g)
        print(label, len(g), len(grouped(g, "block")), *(f"{x:.6f}" for x in v + [v[0] - v[1]]))
        return v[0] - v[1]

    show("all", scored)
    for key in ("common", "opposed", "stable", "distinct"):
        show(key, [r for r in scored if r[key]])
    for site in ("VAC", "HAT2018-381"):
        show("without-" + site, [r for r in scored if not r["rec"].startswith(site)])
    show("unaligned", [r for r in scored if r["cue"] and r["cue"] * r["d"] <= 0])
    moving = [r for r in scored if r["cue"] * r["d"]]
    print(
        "aligned before/after of",
        sum(r["cue"] * r["d"] > 0 for r in moving),
        sum((r["cue"] > 0) == r["y"] for r in moving),
        len(moving),
    )
    for key in ("day", "block"):
        for k, g in grouped(scored, key).items():
            show(key + " " + k, g)
    if scored:
        gains = [a - b for a, b, *_ in (losses(g) for g in grouped(scored, "block").values())]
        rng = random.Random(1916)
        sims = sorted(mean(rng.choices(gains, k=len(gains))) for _ in range(9999))
        print("interval", sims[249], sims[9749])
        for k in grouped(scored, "block"):
            show("drop " + k, [r for r in scored if r["block"] != k])


if __name__ == "__main__":
    cases = collect()
    for r in cases:
        r["file_id"] = r["rec"] + "/" + r["file"]
        r["direction"] = "faster" if r["cue"] > 0 else "slower" if r["cue"] < 0 else "equal"
    report(cases)
    if "--cases" in sys.argv and cases:
        writer = csv.DictWriter(sys.stdout, fieldnames=cases[0].keys())
        writer.writeheader()
        writer.writerows(cases)
