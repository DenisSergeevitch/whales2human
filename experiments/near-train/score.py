"""Rebuild directions after adding one real train. See plan.md for the two estimands."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
YEARS = ("2022", "2023", "2024")
sys.path[:0] = [str(EXP / d) for d in ("slow-per-whale", "slow-listeners")]


def verify(data):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((EXP.parent / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    plan = (HERE / "plan.md").read_text()
    for year in YEARS:
        digest = hashlib.sha256((data / f"{year}.parquet").read_bytes()).hexdigest()
        if f"    {year} {digest}" not in plan:
            raise ValueError(year)


def benchmark():
    import after

    rows = [r for r in after.read(YEARS) if len(r.heard)]
    y = np.concatenate([after.shares(r) for r in rows])
    x = np.array([np.histogram(d, (0, 30, 90, 200))[0] for r in rows for d in after.angles(r)], float)
    days = after.number([after.day(r) for r in rows for _ in r.heard])
    print("Published tables:", len(rows), "files with directions,", len(y), "directions,",
          round(y.sum(), 2), "credits, factors", np.exp(after.fit(y, x, days, np.ones(len(y)))))


def inputs(data, year):
    import company

    names = [r["recording"].split(".")[1] for r in company.rows("slow-audience", year + "-around")]
    lengths = {r["recording"].split(".")[1]: int(r["seconds"])
               for r in company.rows("slow-listeners", year + "-recordings")}
    starts = defaultdict(list)
    for r in company.rows("slow-listeners", year + "-bouts"):
        starts[r["recording"].split(".")[1]].append(float(r["begin"]))
    assert len(set(names)) == len(names) and set(starts) <= set(names) <= lengths.keys()
    # Read only detected marks, not the retrospective trajectory labels.
    with duckdb.connect(config={"threads": 2}) as con:
        result = con.execute("""
            WITH marks AS (
                SELECT *, round(x*1000)::BIGINT AS i, round(y*1000)::BIGINT AS j,
                          round(up*1000)::BIGINT AS k FROM read_parquet(?)
            )
            SELECT recording, second AS t, round(bearing::DOUBLE,1) AS a,
                   round(loud::DOUBLE,1) AS s, round(low::DOUBLE,2) AS l
            FROM marks WHERE round(loud::DOUBLE,1)>11.8 AND round(alike::DOUBLE,2)>0.40
              AND i*i+j*j+k*k BETWEEN 774401 AND 1254399 ORDER BY recording, t
        """, [str(data / f"{year}.parquet")]).fetchnumpy()
    marks = np.column_stack([result[k] for k in ("t", "a", "s", "l")]).astype(float)
    marks[:, 1] = np.round(turn(marks[:, 1] - 90), 1)
    ids, idx = np.unique(result["recording"], return_index=True)
    by_name = dict(zip(ids, np.split(marks, idx[1:])))
    for n in sorted(names):
        yield n, lengths[n], starts.get(n, []), by_name.get(n, marks[:0])


def turn(x):
    return (x + 180) % 360 - 180


def inside(x, b):
    return np.round(abs(turn(x - b)), 2) < 6


def listing(z):
    """Same greedy list as slow.listeners, counting cones by sorted circular bearings."""
    if len(z) < 40:
        return []
    g = np.arange(-180, 180)
    a = np.sort(z[:, 1])
    full = np.concatenate([a - 360, a, a + 360])
    counts = full.searchsorted(g + 6) - full.searchsorted(g - 6, side="right")
    keep = []
    while counts.max() >= 30:
        b = int(g[counts.argmax()])
        gaps = np.diff(z[inside(z[:, 1], b), 0])
        if np.sum((gaps > .25) & (gaps < 1.6)) >= 20:
            keep.append(b)
        counts[abs(turn(g - b)) < 13] = 0
    return keep


def bouts(z):
    import slow

    return slow.bouts(*z.T) if len(z) >= 5 else []


def prefix(z, cut, counts):
    first = listing(z[z[:, 0] < cut - 60])
    recent = z[z[:, 0] >= cut - 60]
    second = listing(recent)
    counts["cuts"] += 1
    counts["initial"] += len(first)
    for b in first:
        if not any(inside(c, b) for c in second):
            counts["not_relisted"] += 1
            continue
        own = recent[inside(recent[:, 1], b)]
        if not len(own) or own[-1, 0] < cut - 2.5:
            counts["no_recent_mark"] += 1
            continue
        options = [(abs(turn(a - b)), a) for a in second
                   if all(abs(turn(a - p)) >= 13 for p in first)]
        if not options or min(options)[0] >= 90:
            counts["no_new_A_in_band"] += 1
            continue
        distance, a = min(options)
        yield b, a, len(second), len(own), int(distance < 30)


def forecast(n, seconds, z, counts):
    for cut in range(120, seconds - 119, 120):
        left, mid, right = z[:, 0].searchsorted([cut - 120, cut, cut + 120])
        cases = list(prefix(z[left:mid], cut, counts))
        if cases:
            future = bouts(z[mid:right])
            for b, a, size, own, near in cases:
                hit = any(v[0] >= cut + 3 and inside(v[5], b) for v in future)
                yield n, cut, b, a, size, own, near, int(hit)


def select(z, starts, seconds):
    rows = [v for v in bouts(z) if min(abs(v[0] - s) for s in starts) <= 1]
    if not rows:
        return "no_start_match"
    rows = [v for v in rows if v[0] >= 30 and v[1] <= seconds - 30]
    if not rows:
        return "margin"
    centers = listing(z)
    matched = [(v[0], v[5], b) for v in rows for b in centers if inside(v[5], b)]
    if not matched:
        return "no_credit"
    isolated = [v for v in matched if all(c == v[2] or abs(turn(c-v[2])) >= 60 for c in centers)]
    return min(isolated) if isolated else "not_isolated"


def mix(z, train, seconds, onset, a, shift):
    added = train.copy()
    added[:, 0] += onset - 30
    added[:, 1] = np.round(turn(added[:, 1] + a), 1)
    added[:, 2] = np.round(added[:, 2] + shift, 1)
    added = added[(added[:, 0] < seconds) & (added[:, 2] > 11.8)]
    merged = np.vstack([z, added])
    return merged[merged[:, 0].argsort(kind="stable")], len(added)


def challenge(year, hosts, donors, counts):
    for n, seconds, z, (start, original, b) in hosts:
        dates = [d for d in sorted(donors) if d != n[:8]]
        if not dates:
            counts["no_donor"] += 1
            continue
        donor, train = donors[next((d for d in dates if d > n[:8]), dates[0])]
        counts["hosts"] += 1
        for shift in (0, -5):
            for delta in (-45, -21, -13, -8, 8, 13, 21, 45):
                a = turn(b + delta)
                m, added = mix(z, train, seconds, start, a, shift)
                centers = listing(m)
                rows = [v[5] for v in bouts(m) if abs(v[0] - start) <= 1]
                target = [c for c in centers if inside(c, b)]
                pair = any(d != c and inside(d, a) for c in target for d in centers)
                row = any(inside(r, original) for r in rows)
                credit = any(inside(r, c) for r in rows for c in target)
                yield (year, n, donor, start, b, shift, delta, added, int(bool(target)),
                       int(pair), int(row), int(credit), int(credit and pair))


def run(data):
    tests, cases = [], []
    for year in YEARS:
        counts, donors, hosts = Counter(), {}, []
        for n, seconds, starts, z in inputs(data, year):
            counts["files"] += 1
            counts["marks"] += len(z)
            counts["published_rows"] += len(starts)
            cases.extend(forecast(n, seconds, z, counts))
            if starts:
                target = select(z, starts, seconds)
                if isinstance(target, str):
                    counts[target] += 1
                else:
                    hosts.append((n, seconds, z, target))
            elif n[:8] not in donors:
                part = z[z[:, 0] < 120]
                centers = listing(part)
                if len(centers) == 1:
                    train = part[inside(part[:, 1], centers[0])].copy()
                    if len(train) >= 60:
                        train[:, 1] = turn(train[:, 1] - centers[0])
                        donors[n[:8]] = n, train
        tests.extend(challenge(year, hosts, donors, counts))
        print(year, "donor pool dates", len(donors), dict(sorted(counts.items())), flush=True)
    return tests, cases


def write(path, fields, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def summarize(tests, cases, out):
    write(out / "placements.csv", "year host donor start b shift delta added listed pair row credit joint", tests)
    write(out / "cases.csv", "file cutoff b a size own near hit", cases)
    print("shift |angle| attempts B-listed pair row credit joint")
    for shift in (0, -5):
        for angle in (8, 13, 21, 45):
            group = [r[-5:] for r in tests if r[5] == shift and abs(r[6]) == angle]
            print(shift, angle, len(group), *np.sum(group, axis=0))
    daily = defaultdict(lambda: np.zeros(3, int))
    for year, n, donor, start, b, shift, delta, *scores in tests:
        if shift == 0:
            daily[year, n[:8]] += (delta == 45, scores[-2] * (abs(delta) in (13, 21)),
                                   scores[-2] * (abs(delta) == 45))
    write(out / "hosts.csv", "season date hosts near_hits control_hits",
          [(y, d, *v) for (y, d), v in sorted(daily.items())])
    if daily:
        largest = min(daily, key=lambda k: (-daily[k][0], k[1]))
        for name in ("all", *YEARS, "omit2023", "omit" + largest[1]):
            v = np.array([v for k, v in daily.items() if name in ("all", k[0])
                          or name == "omit2023" and k[0] != "2023"
                          or name == "omit" + largest[1] and k != largest])
            if not len(v):
                print(name, "no hosts")
                continue
            rng = np.random.default_rng(2803)
            draw = v[rng.integers(len(v), size=(2000, len(v)))].sum(1)
            total, near, far = v.sum(0)
            failed = sum(draw[:, 2] == 0)
            interval = "unresolved" if failed or not far else np.percentile(draw[:, 1]/(2*draw[:, 2]), [2.5, 97.5])
            print(name, len(v), "days", total, "hosts", near, far, near/(2*far) if far else None,
                  interval, "undefined", failed)
    cells = defaultdict(lambda: [[], []])
    for n, cut, b, a, size, own, near, hit in cases:
        cells[n[:8], size, own >= 60][near].append(hit)
    supported = defaultdict(lambda: np.zeros(5))
    print("all near, middle", *(sum(c[-2] == k for c in cases) for k in (1, 0)))
    for (day, size, busy), (controls, exposed) in cells.items():
        if controls and exposed:
            supported[day] += [len(exposed), sum(exposed), len(controls), sum(controls),
                               len(exposed) * np.mean(controls)]
    write(out / "dates.csv", "date near hits controls control_hits expected",
          [(d, *map(int, v[:4]), v[4]) for d, v in sorted(supported.items())])
    if supported:
        largest = min(supported, key=lambda d: (-supported[d][0], d))
        total = sum(supported.values())
        print(len(supported), "supported dates. Near, hits, controls, hits, expected", total,
              "omit", largest, total - supported[largest])
    else:
        print("No supported dates")


if __name__ == "__main__":
    data, out = map(Path, sys.argv[1:])
    verify(data)
    out.mkdir(parents=True, exist_ok=True)
    benchmark()
    summarize(*run(data), out)
