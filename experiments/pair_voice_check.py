"""Second, separately written implementation of pair-voice-plan.md.

Does not import pair_range.py or pair_voice.py. Rebuilds the T-297 links with
its own matching (dictionary on click count, then gap vectors, then the
offset window), joins S19A by REC, click count, start time and the full gap
vector, and recomputes n, medians, delta, agreement counts and the verdict.
The permutation uses a different seed and draw order, so p values differ in
the last digits; the decision thresholds are what must agree.

    python3 -I experiments/pair_voice_check.py "$D"
"""
import bisect
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

PINS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A/dswp-2014-2016-retagged-maor-2025.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


def open_pinned(root, name):
    p = Path(root) / name
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if h.hexdigest() != PINS[name]:
        sys.exit(f"hash mismatch for {name}")
    return p.open(newline="", encoding="utf-8-sig")


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def main(root):
    s01 = []
    with open_pinned(root, "S01/sperm-whale-dialogues.csv") as f:
        rd = csv.reader(f)
        head = next(rd)
        col = {h: i for i, h in enumerate(head)}
        for line, v in enumerate(rd, start=2):
            n = int(v[col["nClicks"]])
            g = [float(v[col[f"ICI{k}"]]) for k in range(1, n)]
            t0 = float(v[col["TsTo"]])
            times = [t0]
            for x in g:
                times.append(times[-1] + x)
            s01.append(dict(line=line, rec=v[col["REC"]], tag=v[col["REC"]][2:6], n=n, g=g,
                            t0=t0, times=times, one=v[col["Whale"]] == "1"))
    by_tag = defaultdict(list)
    for r in s01:
        by_tag[r["tag"]].append(r)

    # S19A index by REC and click count
    s19 = defaultdict(list)
    with open_pinned(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv") as f:
        rd = csv.reader(f)
        head = next(rd)
        col = {h: i for i, h in enumerate(head)}
        for v in rd:
            n = int(v[col["nClicks"]])
            m = min(n, 40)
            g = [float(v[col[f"ICI{k}"]]) for k in range(1, m)]
            vals = []
            for k in range(1, m + 1):
                s = v[col[f"IPI{k}"]].strip()
                if not s:
                    continue
                x = float(s)
                if 0 < x < 65535 and x == x:
                    vals.append(x)
            s19[(v[col["REC"]], n)].append((float(v[col["TsTo"]]), g, vals))
    coda_ipi = {}
    for r in s01:
        hits = [vals for t, g, vals in s19.get((r["rec"], r["n"]), [])
                if abs(t - r["t0"]) < 0.0005 and len(g) >= len(r["g"])
                and all(abs(x - y) <= 1e-4 for x, y in zip(r["g"], g))]
        coda_ipi[r["line"]] = median(hits[0]) if len(hits) == 1 and len(hits[0]) >= 3 else None

    # candidate links per same-day tag pair: dictionary on click count first
    clicks = {t: sorted(c for r in rs for c in r["times"]) for t, rs in by_tag.items()}
    days = defaultdict(list)
    for t in sorted(by_tag):
        days[t[:3]].append(t)
    out = {}
    for day, tags in days.items():
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                a, b = tags[i], tags[j]
                bn = defaultdict(list)
                for y in by_tag[b]:
                    if y["n"] >= 3 and min(y["g"]) > 0:
                        bn[y["n"]].append(y)
                cand = []
                for x in by_tag[a]:
                    if x["n"] < 3 or min(x["g"]) <= 0:
                        continue
                    for y in bn.get(x["n"], []):
                        if all(abs(p - q) < 0.002 for p, q in zip(x["g"], y["g"])):
                            cand.append((x, y))
                anyc = {x["line"] for x, _ in cand} | {y["line"] for _, y in cand}
                votes = Counter(round(y["t0"] - x["t0"]) for x, y in cand).most_common(2)
                if not votes or votes[0][1] < 5 or (len(votes) == 2 and votes[0][1] == votes[1][1]):
                    continue
                kept = [(x, y) for x, y in cand if abs(y["t0"] - x["t0"] - votes[0][0]) <= 1.5]
                use = Counter()
                for x, y in kept:
                    use[x["line"]] += 1
                    use[y["line"]] += 1

                def clash(r):
                    mine = set(r["times"])
                    arr = clicks[r["tag"]]
                    for c in r["times"]:
                        k = bisect.bisect_left(arr, c - 0.002)
                        while k < len(arr) and arr[k] <= c + 0.002:
                            if arr[k] not in mine:
                                return True
                            k += 1
                    return False

                directed = []
                for x, y in kept:
                    if use[x["line"]] > 1 or use[y["line"]] > 1 or x["one"] == y["one"]:
                        continue
                    if clash(x) or clash(y):
                        continue
                    directed.append((x, y, 1 if x["one"] else -1))
                out[(a, b)] = (directed, anyc)

    print("pair | links a/b | valid a/b | sig a, sig b, E | med a, med b, delta | agree a, b | p1 p2 | verdict")
    for (a, b), (directed, anyc) in sorted(out.items()):
        if not directed:
            continue
        sig = {}
        for t in (a, b):
            v = [coda_ipi[r["line"]] for r in by_tag[t]
                 if r["one"] and r["line"] not in anyc and coda_ipi[r["line"]] is not None]
            sig[t] = (median(v), len(v))
        E = sig[a][0] - sig[b][0]
        vals = [((coda_ipi[x["line"]] + coda_ipi[y["line"]]) / 2, s) for x, y, s in directed
                if coda_ipi[x["line"]] is not None and coda_ipi[y["line"]] is not None]
        A = [v for v, s in vals if s == 1]
        B = [v for v, s in vals if s == -1]
        na_all = sum(s == 1 for *_, s in directed)
        line = f"{a}-{b} | {na_all}/{len(directed) - na_all} | {len(A)}/{len(B)}"
        if not A or not B:
            print(line + " | one direction only")
            continue
        d = median(A) - median(B)
        ka = sum(abs(v - sig[a][0]) < abs(v - sig[b][0]) for v in A)
        kb = sum(abs(v - sig[b][0]) < abs(v - sig[a][0]) for v in B)
        sg = 1 if E > 0 else -1
        allv = [v for v, _ in vals]
        rng = random.Random(20261221)
        c1 = c2 = 0
        R = 20000
        for _ in range(R):
            idx = set(rng.sample(range(len(allv)), len(A)))
            dd = median([allv[i] for i in idx]) - median([allv[i] for i in range(len(allv)) if i not in idx])
            c1 += dd * sg >= d * sg - 1e-12
            c2 += abs(dd) >= abs(d) - 1e-12
        p1, p2 = (c1 + 1) / (R + 1), (c2 + 1) / (R + 1)
        if abs(E) < 0.10 or min(sig[a][1], sig[b][1]) < 10 or len(A) < 5 or len(B) < 5:
            ver = "inconclusive, no contrast"
        elif ka / len(A) >= 2 / 3 and kb / len(B) >= 2 / 3 and d * sg >= 0.5 * abs(E) and p1 <= 0.01:
            ver = "two voices"
        elif abs(d) <= 0.05 and p2 > 0.05:
            # revised rule (#747 review): one voice needs the bout-level
            # equivalence check in pair_voice.py, which this check does not run
            ver = "inconclusive, no detectable contrast (or one voice if equivalent)"
        else:
            ver = "mixed"
        print(f"{line} | {sig[a][0]:.4f} (n {sig[a][1]}), {sig[b][0]:.4f} (n {sig[b][1]}), {E:+.4f} | "
              f"{median(A):.4f}, {median(B):.4f}, {d:+.4f} | {ka}/{len(A)}, {kb}/{len(B)} | "
              f"{p1:.5f} {p2:.5f} | {ver}")


if __name__ == "__main__":
    main(sys.argv[1])
