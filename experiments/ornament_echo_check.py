#!/usr/bin/env python3
"""Independent recount for experiments/ornament_echo.py (standard library only).

Written separately from the scorer: a single forward pass per recording keeps
running state instead of searching lists. Rebuilds the eligible turns from the
plan's rules (experiments/ornament-echo-plan.md), prints the exclusion counts,
the cue-by-outcome table per date, the mirror and wearer tables, and repeats
the abstain decision of the plan.
"""
import argparse
import csv
import pickletools
from collections import Counter, defaultdict

DEP_DATE = {  # from the plan (copied from experiments/ornament_change.py)
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31", "sw091a": "2015-04-01",
    "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw115b": "2016-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw133a": "2016-05-12",
    "sw133b": "2016-05-12", "sw134a": "2016-05-13",
}


def labels_from(path):
    out = []
    for op, arg, _ in pickletools.genops(open(path, "rb").read()):
        if op.name in ("GLOBAL", "STACK_GLOBAL", "REDUCE", "BUILD", "INST", "OBJ", "NEWOBJ"):
            raise SystemExit("refusing: pickle builds objects")
        if op.name == "BININT1":
            out.append(arg)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    ap.add_argument("--posthoc", action="store_true", help="post hoc section added after review")
    a = ap.parse_args()
    lab = labels_from(a.ornaments)
    recs = defaultdict(list)
    with open(a.dialogues, newline="") as f:
        for k, r in enumerate(csv.DictReader(f)):
            s = float(r["TsTo"])
            nc = int(r["nClicks"])
            ici = tuple(float(r[f"ICI{i}"]) for i in range(1, min(nc, 29)))
            recs[r["REC"]].append((s, k, s + float(r["Duration"]), int(r["Whale"]), lab[k], (nc, ici)))
    ex = Counter()
    turns = []
    for rec, cs in recs.items():
        cs.sort()
        date = DEP_DATE[rec[:6]]
        for j, (s, k, e, w, o, sg) in enumerate(cs):
            ex["targets"] += 1
            # heard cue: other-role coda with the latest end <= s
            h = None
            for c in cs:
                if c[3] != w and c[1] != k and c[2] <= s:
                    if h is None or (c[2], c[0]) > (h[2], h[0]):
                        h = c
            if h is None:
                ex["no other-role coda ended before"] += 1
                continue
            if s - h[2] > 10.0:
                ex["heard coda > 10 s before"] += 1
                continue
            if any(c[3] == w and h[0] < c[0] < s for c in cs):
                ex["B called between H and T"] += 1
                continue
            if any(c[3] != w and c[0] < s < c[2] for c in cs):
                ex["other voice running at T start"] += 1
                continue
            p = None
            for c in cs[:j]:
                if c[3] == w and c[0] < h[0]:
                    p = c
            if p is None or s - p[0] > 60.0:
                ex["no own coda before H within 60 s"] += 1
                continue
            fut = [c for c in cs if c[3] == h[3] and c[0] > s and c[0] - e <= 10.0]
            fo = min(fut)[4] if fut else None
            turns.append(dict(date=date, y=o, x=h[4], f=fo, wear=(w == 1 or h[3] == 1),
                              dep=rec[:6], ici_T=sg[1], ici_H=h[5][1]))
    ex["eligible"] = len(turns)
    print("eligibility:", dict(ex))

    def tab(ts, cue, name):
        t = Counter((u[cue], u["y"]) for u in ts)
        n = len(ts)
        ncue = t[(1, 0)] + t[(1, 1)]
        nout = t[(0, 1)] + t[(1, 1)]
        exp = ncue * nout / n if n else 0
        print(f"{name}: n {n}, cue+ {ncue}, outcome+ {nout}, both {t[(1, 1)]} (pooled expectation {exp:.2f})")
        return ncue, t[(1, 1)]

    ncue, both = tab(turns, "x", "primary")
    by = defaultdict(list)
    for u in turns:
        by[u["date"]].append(u)
    for d in sorted(by):
        tab(by[d], "x", f"  {d}")
    mir = [u for u in turns if u["f"] is not None]
    tab(mir, "x", "mirror units, heard")
    tab(mir, "f", "mirror units, unheard")
    tab([u for u in turns if u["wear"]], "x", "wearer subset")
    abst = ncue < 20 or both < 5
    print(f"abstain rule (cue+ >= 20 and cue+&outcome+ >= 5 needed): {'ABSTAIN' if abst else 'score'}")
    if a.posthoc:
        posthoc(turns, recs)


def strat(ts, cue):
    """Date-stratified expectation and exact P(>= observed) under within-date shuffles."""
    from math import comb
    by = defaultdict(list)
    for u in ts:
        by[u["date"]].append(u)
    dist, exp, obs = [1.0], 0.0, 0
    for g in by.values():
        n = len(g)
        K = sum(u["y"] for u in g)
        m = sum(u[cue] for u in g)
        obs += sum(u["y"] * u[cue] for u in g)
        exp += m * K / n
        pmf = [comb(K, i) * comb(n - K, m - i) / comb(n, m) for i in range(min(K, m) + 1)]
        new = [0.0] * (len(dist) + len(pmf) - 1)
        for i, p in enumerate(dist):
            for j, q in enumerate(pmf):
                new[i + j] += p * q
        dist = new
    return obs, exp, sum(dist[obs:])


def cp_upper(x, n, a=0.05):
    from math import comb
    lo, hi = x / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        cdf = sum(comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(x + 1))
        lo, hi = (mid, hi) if cdf > a else (lo, mid)
    return hi


def posthoc(turns, recs):
    """POST HOC after review: independent recount of the post hoc numbers, plus a
    duplicate-view check (one call logged on two same-date tags)."""
    print("\n== POST HOC (after review) ==")
    for name, ts, cue in (("primary", turns, "x"),
                          ("mirror heard", [u for u in turns if u["f"] is not None], "x"),
                          ("mirror unheard", [u for u in turns if u["f"] is not None], "f")):
        o, e, p = strat(ts, cue)
        print(f"{name}: echoes {o}, date-stratified expectation {e:.2f}, P(>= {o}) = {p:.3f}")
    ncue = sum(u["x"] for u in turns)
    both = sum(u["x"] * u["y"] for u in turns)
    print(f"one-sided 95% Clopper-Pearson upper bound {both}/{ncue}: {cp_upper(both, ncue):.3f}")
    # duplicate views: a target coda whose click count and every interval match
    # (within 2 ms) a coda of another deployment on the same date
    sig = defaultdict(list)
    for rec, cs in recs.items():
        for c in cs:
            sig[(DEP_DATE[rec[:6]], len(c[5][1]))].append((rec[:6], c[5][1], c[1]))
    def dup(date, ici, dep):
        return any(d != dep and len(i2) == len(ici) and all(abs(p - q) <= 0.002 for p, q in zip(ici, i2))
                   for d, i2, _ in sig[(date, len(ici))])
    for u in turns:
        u["dupT"] = dup(u["date"], u["ici_T"], u["dep"])
        u["dupH"] = dup(u["date"], u["ici_H"], u["dep"])
    nd = [u for u in turns if not (u["dupT"] or u["dupH"])]
    print(f"turns whose T or H matches a coda on another same-date tag: {len(turns) - len(nd)} of {len(turns)}")
    o, e, p = strat(nd, "x")
    print(f"without them: turns {len(nd)}, cue+ {sum(u['x'] for u in nd)}, echoes {o}, "
          f"expectation {e:.2f}, P(>= {o}) = {p:.3f}")


if __name__ == "__main__":
    main()
