"""Reconstruct direction histories on the recorder clock. See plan.md."""
import csv
import gzip
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import file_digest
from itertools import pairwise, product
from math import comb, floor, hypot
from pathlib import Path
from statistics import median
from typing import NamedTuple

import duckdb

HERE = Path(__file__).resolve().parent
MINUTES = HERE.parent / "whale-minutes"


def rows(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        return list(csv.DictReader(f))


def files(root, decimals=False):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        with ((root if name.endswith(".parquet") else HERE) / name).open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == digest, name
    kinds = {(r["recorder"], r["day"]): r["kind"] for r in rows(MINUTES / "days.csv")}
    cases = sorted(r["recording"] for r in rows(HERE.parent / "slow-answers/cases.csv"))
    assert len(set(cases)) == len(cases) == 56
    for device, year in zip(["AMAR511", "AMAR700", "AMAR370"], ["2022", "2023", "2024"]):
        keys = [c.split(".")[1] for c in cases if c.startswith(device + ".")]
        meta = rows(MINUTES / "recordings" / (year + ".csv.gz"))
        index = {r["recording"]: r for r in meta}
        assert len(index) == len(meta)
        data = duckdb.execute("""
            select recording, second, bearing, loud, low, echo, x, y, up, alike
            from read_parquet(?) where recording in (select unnest(?))
            order by recording, second, bearing
        """, [str(root / (year + ".parquet")), keys]).fetchall()
        clicks = defaultdict(list)
        for key, t, angle, loud, low, echo, x, y, z, alike in data:
            if decimals:
                loud, low, alike = round(loud, 1), round(low, 2), round(alike, 2)
            if loud > 11.8 and alike > .4 and abs(hypot(x, y, z) - 1) < .12:
                clicks[key].append((t, angle, loud, low, echo))
        for key in keys:
            rec = index[key]
            length = int(rec["seconds"])
            stamp = datetime.strptime(key, "%Y%m%dT%H%M%SZ")
            kind = kinds.get((year, key[:8])) or "?"
            assert stamp.date() == (stamp + timedelta(seconds=length)).date()
            good = float(rec["fit"] or 0) >= 70 and kind != "other"
            yield key, kind, length, [c for c in clicks[key] if 0 <= c[0] < length] if good else None


class Mark(NamedTuple):
    t: float
    release: int
    echo: bool


def arc(a, b):
    return abs((a - b + 180) % 360 - 180)


def groups(clicks, angle, length):
    chunks = []
    for c in clicks:
        if arc(c[1], angle) < 6:
            if not chunks or c[0] - chunks[-1][-1][0] > .7:
                chunks.append([])
            chunks[-1].append(c)
    out = []
    for i, block in enumerate(chunks):
        start, end = block[0][0], block[-1][0]
        d = floor(end + 2.5) + 1
        top = max(block, key=lambda c: c[2])
        if (start >= 2.5 and d <= length and end - start < .6
                and top[3] > .55 and arc(top[1], angle) < 4
                and (not i or start - chunks[i-1][-1][0] > 2.5)
                and (i+1 == len(chunks) or chunks[i+1][0][0] - end > 2.5)):
            out.append(Mark(start, d, any(c[4] for c in block)))
    return out


def runs(marks):
    run = []
    for mark in marks:
        if run and not 3.5 < mark.t - run[-1].t < 9:
            run = []
        run.append(mark)
        yield tuple(run)


def gaps(run):
    return [b.t - a.t for a, b in pairwise(run)]


def ratio(run):
    g = gaps(run)
    return g[-1] / median(g[:-1])


def copy_lag(a, b, tol=.10):
    """Intersect allowed intervals for one displacement of all of B."""
    allowed = [(-9, 9)]
    for x, y in product(a, b):
        delta = x.t - y.t
        bands = [(-9, delta-2.2), (delta-tol, delta+tol), (delta+2.2, 9)]
        allowed = [(max(l, p), min(r, q)) for (l, r), (p, q) in product(allowed, bands)
                   if max(l, p) <= min(r, q) + 1e-10]
        if not allowed:
            return None
    return allowed[0][0]


def extend(prefix, stream):
    whole = list(prefix)
    for m in stream[stream.index(prefix[-1])+1:]:
        if not 3.5 < m.t - whole[-1].t < 9:
            break
        whole.append(m)
    return whole


def evaluate(a, b, aa, bb, length):
    d = a[-1].release
    ag = gaps(a)
    ag[-2], ag[-1] = ag[-1], ag[-2]
    base = median(gaps(b))
    pred = (base, base * ratio(a), base * ag[-1] / median(ag[:-1]))
    lag = copy_lag(a, b)
    full = copy_lag(extend(a, aa), extend(b, bb))
    stress = copy_lag(a, b, .30)
    masked = any(abs(x.t-y.t) <= .5 for x, y in product(a, b))
    issue = next((name for fail, name in [
        (.95 <= ratio(a) <= 1.05, "ordinary"),
        (not .95 <= ratio(b) <= 1.05, "B-moving"),
        (lag is not None, "copy"), (masked, "mask"), (length < d+22, "edge")
    ] if fail), "issued")
    i = bb.index(b[-1]) + 1
    target = bb[i:i+2]
    bridge = target[0].t - b[-1].t if target else 0
    future = target[1].t - target[0].t if len(target) == 2 else 0
    outcome = "no-bridge"
    early = late = None
    if 3.5 < bridge < 9:
        early = tuple(abs(p - bridge) for p in pred)
        outcome = "no-gap"
        if 3.5 < future < 9:
            late = tuple(abs(p - future) for p in pred)
            outcome = next((name for fail, name in [
                (target[0].t <= d+.5, "underway"),
                (not .95 <= bridge/base <= 1.05, "bridge-shift"),
                (target[1].t > d+18, "late"),
                (any(abs(m.t-n.t) <= .5 for m, n in product(aa, target)), "target-mask"),
                (any(m.echo for m in (*a, *b, *target)), "echo")
            ] if fail), "scored")
    win = (issue == "issued" and outcome == "scored" and stress is None
           and target[0].t > d+1.5 and min(late[0], late[2]) - late[1] >= .1
           and late[0] - late[1] > early[0] - early[1])
    return dict(issue=issue, outcome=outcome, lag=lag, full=full, stress=stress,
                sign="+" if ratio(a) > 1 else "-", pred=pred, early=early, late=late,
                target=tuple(m.t for m in target), win=win)


def scan(clicks, length):
    grid = {g: groups(clicks, g, length) for g in range(-180, 180, 4)}
    releases = defaultdict(dict)
    for g, stream in grid.items():
        for run in runs(stream):
            releases[run[-1].release][g] = run
    active = {}
    pairs = {}
    checks = set()
    for d, new in sorted(releases.items()):
        active.update(new)
        for (u, a), (v, b) in product(new.items(), active.items()):
            if (min(len(a), len(b)) < 3 or b[-1].t <= d-9 or arc(u, v) <= 40
                    or not all(4.3 < median(gaps(r)[:-1]) < 8 for r in (a, b))):
                continue
            for g in (u, v):
                if (d, g) not in checks:
                    prefix = [c for c in clicks if c[0] < d]
                    expected = [m for m in grid[g] if m.release <= d]
                    assert groups(prefix, g, d) == expected
                    assert groups(prefix + [(d, g, 30, 1, False)], g, d) == expected
                    checks.add((d, g))
            r = evaluate(a, b, grid[u], grid[v], length)
            key = (d, a[-1].t, b[-1].t, u, v)
            pairs[key] = (a, b, r)
    return pairs, len(checks)


def fmt(seq):
    return ",".join(f"{n:.3f}" for n in seq) if seq else "-"


def tail(values):
    n, w = len(values), sum(values)
    return sum(comb(n, i) for i in range(w, n+1)) / 2**n


def report(results, minimum):
    print("minimum", minimum, "marks each")
    counts, dates, weeks = Counter(), defaultdict(set), {}
    history_counts = Counter()
    for key, pairs in sorted(results.items()):
        selected = [(k, a, b, r) for k, (a, b, r) in sorted(pairs.items())
                    if min(len(a), len(b)) >= minimum]
        alternatives = defaultdict(list)
        for k, a, b, r in selected:
            alternatives[k[:3]].append(r)
        counts["angles"] += len(selected)
        seen, prefixes = set(), set()
        for k, a, b, r in selected:
            abstain = r["issue"]
            result = r["outcome"]
            if (a, b) not in prefixes:
                prefixes.add((a, b))
                history_counts[abstain, r["sign"] if abstain != "ordinary" else "0"] += 1
            # Keep different continuations visible separately.
            tag = (a, b, tuple(r.items()))
            if tag in seen:
                continue
            seen.add(tag)
            day = key[:8]
            dates["pairs"].add(day)
            counts[abstain] += 1
            if abstain == "ordinary":
                continue
            dates["surprise"].add(day)
            peers = alternatives[k[:3]]
            robust = all(p["win"] and p["target"] == r["target"] for p in peers)
            if abstain == "issued":
                counts[r["sign"] + result] += 1
                dates["issued"].add(day)
                if day not in weeks:
                    weeks[day] = robust if result == "scored" else None
                    print("first", day, k[0], k[3:], weeks[day])
            print(key, k[0], k[3:], r["sign"], abstain, result, "peers", len(peers),
                  "lag/full/stress", *(round(r[x], 3) if r[x] is not None else "-"
                                       for x in ("lag", "full", "stress")),
                  "A", fmt([x.t for x in a]), "B", fmt([x.t for x in b]),
                  "next", fmt(r["target"]), "pred", fmt(r["pred"]),
                  "errors", fmt(r["early"]), fmt(r["late"]), "robust", robust)
        if prefixes:
            print(key, "prefixes", len(prefixes), "with continuations", len(seen))
    print("prefixes", sum(history_counts.values()), sorted(history_counts.items()))
    print("with continuations", sorted(counts.items()), "dates", sorted((k, len(v)) for k, v in dates.items()))
    scored = [(datetime.strptime(d, "%Y%m%d").strftime("%G-%V"), v)
              for d, v in weeks.items() if v is not None]
    if scored:
        print("wins", sum(v for w,v in scored), "/", len(scored),
              "tail", tail([v for w,v in scored]), "max deletion",
              max(tail([v for w,v in scored if w != skip]) for skip,_ in scored))


if __name__ == "__main__":
    decimals = "--decimal" in sys.argv
    results = {}
    total = checks = 0
    for key, kind, length, clicks in files(Path(sys.argv[1]), decimals):
        if clicks is None:
            print(key, "excluded", kind)
            continue
        pairs, n = scan(clicks, length)
        results[key] = pairs
        checks += n
        total += len(clicks)
        print(key, kind, length, len(clicks), len(pairs), n)
    print("files", len(results), "clicks", total, "prefix checks", checks)
    for size in ((4,) if decimals else (4, 5, 3)):
        report(results, size)
