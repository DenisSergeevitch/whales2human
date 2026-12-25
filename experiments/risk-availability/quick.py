"""Standalone step audit: only Python's standard library and the pinned #88 reader.
No imports from the optimizer. Counts all 15 neighbours with direct rational arithmetic.
"""

import argparse
import json
import runpy
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import product
from math import lcm
from pathlib import Path
from statistics import mean, median

DAYS = ["2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"]


def read_panels(path):
    """Use the reviewed #88 helper. Keep different views in separate REC groups."""
    src = Path(__file__).resolve().parents[1] / "third_click.py"
    if (
        sha256(src.read_bytes()).hexdigest()
        != "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd"
    ):
        raise ValueError("Expected the #88 reader")
    m = runpy.run_path(str(src))
    tags = m["DAYS"]
    train = set(tags)
    for names in (
        "sw091b sw097a sw100b sw115b sw133b sw134a",
        "sw091a sw097a sw100a sw115b sw133a sw134a",
    ):
        tags.update(dict(zip(names.split(), DAYS, strict=True)))
    with redirect_stdout(StringIO()):
        calls = m["read"](path)
        cases = m["opportunities"](calls)
    with redirect_stdout(StringIO()) as rejected:
        missing = m["opportunities"]({r: b for r, b in calls.items() if r[:6] == "sw133a"})
    assert not missing
    print("sw133a exclusions", rejected.getvalue().strip())
    expected = {q.b.row: (q.p.row, q.a.row, q.features()) for q in cases}
    actual = {}
    exposure = Counter()
    # Replay one decision at a time. Supply the original algorithm only
    # earlier starts and ties at B1. Replace B3 by a dummy in-range gap,
    # remove later B marks and discard all other decisions in that replay.
    for rec, items in calls.items():
        exposure[rec[:6]] += len(items)
        for b in items:
            if not b.gaps:
                continue
            prefix = [
                c if c.row != b.row else replace(c, gaps=(b.gaps[0], 15000))
                for c in items
                if c.start <= b.start
            ]
            with redirect_stdout(StringIO()):
                probe = m["opportunities"]({rec: prefix})
            for q in probe:
                if q.b.row == b.row:
                    actual[b.row] = q.p.row, q.a.row, q.features()
    assert expected == actual
    counts = Counter(q.b.rec[:6] for q in cases)
    provisional = Counter(
        {
            tag: sum(c.row in actual for r, cs in calls.items() if r[:6] == tag for c in cs)
            for tag in tags
        }
    )
    print("tag, day, starts, eligible by B2, scored")
    for tag, day in sorted(tags.items(), key=lambda x: x[1]):
        print(tag, day, exposure[tag], provisional[tag], counts[tag])
    bank = [q for q in cases if q.b.rec[:6] in train]
    later = [q for q in cases if q.b.rec[:6] not in train]
    assert len(bank) == 509 and len(later) == 177
    assert len(expected) == len(cases)
    return bank, later


def issue(bank, qs):
    # Build neighbours from the original vectors, independently of samples.py.
    vec = [(r, r.features()) for r in bank]

    def one(q):
        x = q.features()

        def dist(item):
            r, w = item
            return (
                sum(
                    k * abs(u - v)
                    for k, u, v in zip((1500, 600, 600, 600, 15, 6, 10**7), x, w, strict=True)
                ),
                r.b.row,
            )

        nearest = sorted([i for i in vec if i[0].day != q.day], key=dist)[:15]
        assert len(nearest) == 15
        a = [t.a.gaps[1] for t, _ in nearest]
        b = [t.b.gaps[1] for t, _ in nearest]
        centre = median(b)
        centre_a = median(a)
        peer = [abs(z - centre_a) for z in a]
        spread = median(peer)
        return (
            q.day,
            sum(abs(z - centre) > 30000 for z in b),
            int(abs(q.b.gaps[1] - centre) > 30000),
            abs(q.a.gaps[1] - centre_a) - spread,
            [z - spread for z in peer],
            q.b.row,
        )

    return [one(q) for q in qs]


def brute(train):
    n = Counter(r[0] for r in train)
    total = lcm(*n.values())
    # On each of 15 unit intervals recompute the active set of a
    # constant-sized step. Compare both endpoints and the stationary point.
    best = (0, 0, 0, 1)
    for s in (-1, 1):
        for cut in {s * r[3] for r in train if s * r[3] > 0}:
            by = Counter()
            for day, k, y, x, _, _ in train:
                if s * x >= cut:
                    cap = 15 - k if s == 1 else k
                    by[cap, s * (15 * y - k)] += total // n[day]
            for h in range(15):
                a = sum(w * r for (c, r), w in by.items() if c > h)
                b = sum(w for (c, r), w in by.items() if c > h)
                for z in (F(h), F(h + 1), F(a, b) if b else F(h)):
                    if not h <= z <= h + 1:
                        continue
                    v = sum(w * (r**2 - (r - min(z, c)) ** 2) for (c, r), w in by.items())
                    best = max(best, (v, -z, cut, s))
    v, neg, cut, s = best
    return cut, F(-s * neg, 15), F(v, total * len(n) * 225)


def score(rows, cut, delta, show=False):
    out = defaultdict(list)
    for day, k, y, x, peer, loc in rows:
        p = F(k, 15)
        active = min(F(1), max(F(0), p + delta))

        def apply(t, p=p, active=active):
            return active if (1 if delta > 0 else -1) * t >= cut else p

        q = apply(x)
        control = mean(map(apply, peer))
        old = (p - y) ** 2
        out[day].append((old, old - (q - y) ** 2, old - (control - y) ** 2, y, int(q != p)))
        if show:
            print("case", loc, day, x, y, p, q, control, old, (q - y) ** 2)
    daily = {d: list(map(mean, zip(*v, strict=True))) for d, v in out.items()}
    avg = [mean(a[i] for a in daily.values()) for i in range(3)]
    return daily, avg, sum(a[-1] for v in out.values() for a in v)


def run(path, show, check=None):
    bank, tests = read_panels(path)
    cut, delta, inside = brute(issue(bank, bank))
    print("step (absolute cut in us, risk change, in-sample gain):", cut, delta, float(inside))
    if check:
        assert (cut, str(delta)) == (check["step"]["threshold_us"], check["step"]["change_exact"])
    if show or check:
        for d in sorted({q.day for q in bank}):
            train = [q for q in bank if q.day != d]
            queries = [q for q in bank if q.day == d]
            inner_cut, inner_delta, _ = brute(issue(train, train))
            held, _, _ = score(issue(train, queries), inner_cut, inner_delta, show)
            if check:
                assert held[d][1] == F(check["forecasts"]["single"]["held"]["dates"][d]["exact"])
    # The fitted step is shared across all views. The held-date exercise above
    # fits its own training splits and never updates this rule.
    test = issue(bank, tests)
    tags = {q.b.row: q.b.rec[:6] for q in tests}
    views = {}
    for letters in map("".join, product("ba", repeat=3)):
        keep = {
            "sw097a",
            "sw115b",
            "sw134a",
            *("sw" + k + v for k, v in zip(("091", "100", "133"), letters, strict=True)),
        }
        sample = [r for r in test if tags[r[-1]] in keep]
        daily, avg, changed = score(sample, cut, delta, show and letters in ("bbb", "aaa"))
        base, gain, control = avg
        views[letters] = daily, gain
        if check:
            ref = check["step"]["views"][letters]
            assert F(ref["exact"]) == gain
            assert len(sample) == ref["n"] and sum(r[2] for r in sample) == ref["misses"]
            assert {d: t[1] for d, t in daily.items()} == {
                d: F(v["exact"]) for d, v in ref["dates"].items()
            }
            if letters in ("bbb", "aaa"):
                section = check["step"]["main" if letters == "bbb" else "alternate"]
                assert abs(float(control) - section["context_only"]) < 1e-13
        print(
            "view",
            letters,
            len(sample),
            sum(r[2] for r in sample),
            len(daily),
            changed,
            "base, step, gain, control gain",
            *(f"{float(t):.9f}" for t in (base, base - gain, gain, control)),
        )
        if letters in ("bbb", "aaa"):
            for day, v in sorted(daily.items()):
                print(day, "gain, control gain", float(v[1]), float(v[2]))
    main, alternate = views["bbb"][0], views["aaa"][0]
    common = sorted(main.keys() & alternate.keys())
    assert set(main) - set(common) == {"2016-05-12"} and len(common) == len(alternate) == 5
    for s in ("bb", "ba", "ab", "aa"):
        full, short = views[s + "b"][0], views[s + "a"][0]
        assert all(full[d] == short[d] for d in common)
        assert views[s + "b"][1] < F(1, 200)
    removal = mean(main[d][1] for d in common) - views["bbb"][1]
    switch = mean(alternate[d][1] - main[d][1] for d in common)
    assert removal + switch == views["aaa"][1] - views["bbb"][1]
    required = 6 * F(1, 200) - 5 * views["aaa"][1]
    print("remove one date, then change views on five", float(removal), float(switch))
    print(
        "required sixth-day gain", float(required), "observed on 133b", float(main["2016-05-12"][1])
    )
    first_alt = views["aab"][1]
    assert first_alt == (5 * views["aaa"][1] + main["2016-05-12"][1]) / 6
    print(
        "change views first on six dates, then drop one",
        float(first_alt - views["bbb"][1]),
        float(views["aaa"][1] - first_alt),
    )
    if check:
        print("PASS: step selection, seven held dates, eight view choices and two controls")
    return cut, delta, views


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("s01", type=Path)
    p.add_argument(
        "--cases",
        action="store_true",
        help="Also print held and later B row, day, x, y, p, prediction, control and losses (local use)",
    )
    p.add_argument("--check", type=Path, help="Cross-check the JSON from run.py")
    a = p.parse_args()
    run(a.s01, a.cases, json.loads(a.check.read_text()) if a.check else None)
