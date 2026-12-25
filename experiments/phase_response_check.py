"""Independent recount for T-178, development and confirmation dates. Own parsers, linear scans, no shared code.

Usage: python3 -I experiments/phase_response_check.py "$D" [--sample dev|confirm] [--skip SHEET ...]
Hashes every input it reads before use, including skipped sheets, and prints the versions. Prints cue counts and
mean log cycle change against the rotation null for late (phase >= 0.5) and early cues, pooled and per date,
leave-one-date-out values, and the interval over whole dates. The interval is computed twice: from every possible
resample of the dates with its exact probability, and from 2,000 draws with the seed in the plan.
xlrd==2.0.2 is needed for --sample confirm only.
"""
import argparse
import csv
import hashlib
import itertools
import math
import random
from pathlib import Path

DEV = {"sw106a": "20140416", "sw114b": "20140424", "sw119b": "20140429", "sw061b": "20150302",
       "sw078a": "20150319", "sw085a": "20150326", "sw090b": "20150331"}
LATER = {"sw091b": "20150401", "sw097a": "20150407", "sw100b": "20150410", "sw115b": "20160424",
         "sw133b": "20160512", "sw134a": "20160513"}
S01 = ("S01/sperm-whale-dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
S19A = ("dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
S04_LIST = "95773d4471f83667"  # start of the SHA-256 of the sorted "digest  name" lines of the 27 sheets


def verified(root, name, sha):
    data = (root / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"SHA-256 mismatch for {name}")
    return root / name


def s01(root, tags):
    path = verified(root, *S01)
    print(f"input {S01[0]} sha256 {S01[1][:16]}")
    recs = {}
    with open(path, newline="") as f:
        rd = csv.reader(f)
        h = next(rd)
        iw, it = h.index("Whale"), h.index("TsTo")
        for r in rd:
            day = tags.get(r[0][:6])
            if day is None:
                continue
            dur = sum(float(r[3 + k]) for k in range(int(r[1]) - 1))
            if dur > 0:
                recs.setdefault((day, r[0]), []).append((r[iw], float(r[it]), float(r[it]) + dur))
    return recs


def s19a(root):
    path = verified(root, *S19A)
    print(f"input {S19A[0]} sha256 {S19A[1][:16]}")
    recs = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Tag"] == "sw103a":
                dur = sum(float(r["ICI%d" % k]) for k in range(1, int(r["nClicks"])))
                if dur > 0:
                    recs.setdefault(("20160412", r["REC"]), []).append((r["Whale"], float(r["TsTo"]), float(r["TsTo"]) + dur))
    return recs


def s04(root, skip):
    import xlrd
    listed = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if name.startswith("S04/") and name.endswith(".xls"):
            listed[name] = sha
    text = "".join(f"{listed[n]}  {n}\n" for n in sorted(listed))
    if not hashlib.sha256(text.encode()).hexdigest().startswith(S04_LIST):
        raise SystemExit("inputs.sha256 lists different S04 sheets or digests than this recount expects")
    recs = {}
    for name in sorted(listed):
        path = verified(root, name, listed[name])
        if path.stem in skip:
            continue
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = [sh.row_values(j) for j in range(1, sh.nrows)]
        if {v[1] for v in rows} != {0, 1}:
            continue  # no two roles
        day = {"sw140": "20180520", "sw143": "20180523"}[path.stem[:5]]
        for v in rows:
            t = [x for x in v[4:] if x != ""]
            if len(t) >= 2:
                recs.setdefault((day, path.stem), []).append((v[1], t[0], t[-1]))
    print(f"input {len(listed)} S04 sheets, list sha256 {S04_LIST}")
    return recs


def count(recs):
    """Per date: observed [late sum, late n, early sum, early n], then the same four averaged over rotations."""
    days, used, codas = {}, 0, 0
    for (day, _), rows in recs.items():
        t0 = min(x[1] for x in rows) - 1
        span = max(x[2] for x in rows) + 1 - t0
        if len({x[0] for x in rows}) < 2 or span < 30:
            continue
        used, codas = used + 1, codas + len(rows)
        tot = days.setdefault(day, [0.0] * 8)
        for w in {x[0] for x in rows}:
            mine = sorted((x[1], x[2]) for x in rows if x[0] == w)
            oth = [x[1] for x in rows if x[0] != w]
            shifted = [[t0 + (t - t0 + 5 + j * (span - 10) / 200) % span for t in oth] for j in range(200)]
            for k in range(1, len(mine) - 1):
                b, e = mine[k]
                P, T = b - mine[k - 1][0], mine[k + 1][0] - b
                if not (1 <= P <= 15 and 0 < T <= 30):
                    continue
                r = math.log(T / P)
                hi = b + min(P, T)
                for base, weight, trains in ((0, 1, [oth]), (4, 1 / 200, shifted)):
                    for train in trains:
                        first = min((t for t in train if e < t < hi), default=None)
                        if first is not None:
                            i = base + (0 if (first - b) / P >= 0.5 else 2)
                            tot[i] += r * weight
                            tot[i + 1] += weight
    return days, used, codas


def delta(rows, weights=None, i=0):
    weights = weights or [1] * len(rows)
    a, n, x, m = (sum(w * r[j] for w, r in zip(weights, rows)) for j in (i, i + 1, i + 4, i + 5))
    return a / n - x / m if n and m else None


def exact_interval(rows):
    """2.5% and 97.5% points of delta_late over all resamples of the dates, each with its probability."""
    n, got = len(rows), []
    for pick in itertools.combinations_with_replacement(range(n), n):
        w = [pick.count(i) for i in range(n)]
        d = delta(rows, w)
        if d is not None:
            p = math.factorial(n)
            for c in w:
                p //= math.factorial(c)
            got.append((d, p))
    got.sort()
    total, run, lo = sum(p for _, p in got), 0, None
    for d, p in got:
        run += p
        if lo is None and run >= 0.025 * total:
            lo = d
        if run >= 0.975 * total:
            return lo, d


def drawn_interval(rows):
    rng = random.Random(20261220)
    got = sorted(d for d in (delta([rng.choice(rows) for _ in rows]) for _ in range(2000)) if d is not None)
    return got[int(0.025 * len(got))], got[int(0.975 * len(got)) - 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--sample", choices=["dev", "confirm"], default="dev")
    ap.add_argument("--skip", nargs="*", default=[])
    a = ap.parse_args()
    recs = s01(a.root, DEV) if a.sample == "dev" else {**s01(a.root, LATER), **s04(a.root, a.skip), **s19a(a.root)}
    days, used, codas = count(recs)
    rows = [days[d] for d in sorted(days)]
    print(f"recount {a.sample}: {used} recordings, {codas} codas, {len(days)} dates")
    s = [sum(r[i] for r in rows) for i in range(8)]
    for name, i in (("late", 0), ("early", 2)):
        print(f"{name}: {s[i + 1]:.0f} cues, r {s[i] / s[i + 1]:+.4f} vs null {s[i + 4] / s[i + 5]:+.4f}, "
              f"delta {delta(rows, i=i):+.4f}")
    lo, hi = exact_interval(rows)
    lo2, hi2 = drawn_interval(rows)
    print(f"late interval over dates: all resamples [{lo:+.4f}, {hi:+.4f}], 2000 draws [{lo2:+.4f}, {hi2:+.4f}]")
    for k, d in enumerate(sorted(days)):
        r = days[d]
        print(f"date {d}: late {r[1]:.0f} cues {r[0] / r[1]:+.4f} vs {r[4] / r[5]:+.4f}, "
              f"early {r[3]:.0f} cues {r[2] / r[3]:+.4f} vs {r[6] / r[7]:+.4f}, "
              f"without it delta_late {delta(rows[:k] + rows[k + 1:]):+.4f}")


if __name__ == "__main__":
    main()
