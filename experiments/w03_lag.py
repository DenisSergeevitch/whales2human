"""W03 lag check: cutoff-free score, within-recording exact null, leave-one-out, margin check.

Reads only experiments/paired-starts.csv. Plan: experiments/w03-lag-plan.md.
"""
import csv
import itertools
import math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def auc(rows, labels):
    pos = [r["lag"] for r, y in zip(rows, labels) if y]
    neg = [r["lag"] for r, y in zip(rows, labels) if not y]
    if not pos or not neg:
        return None
    s = sum(Fraction(1) if p < n else Fraction(1, 2) if p == n else 0 for p in pos for n in neg)
    return s / (len(pos) * len(neg))


def main():
    with (HERE / "paired-starts.csv").open(newline="", encoding="utf-8") as f:
        rows = [
            {"rec": r["recording"], "date": r["date"], "lag": float(r["lag_ms"]),
             "margin": float(r["margin_ms"]), "y": r["both_split"] == "1",
             "calls": {r["earlier"], r["later"]}}
            for r in csv.DictReader(f)
        ]
    y = [r["y"] for r in rows]
    obs = auc(rows, y)
    print(f"opportunities {len(rows)}, joint changes {sum(y)}, recordings {len({r['rec'] for r in rows})}, dates {len({r['date'] for r in rows})}")
    print(f"observed AUC {float(obs):.4f} ({obs})")

    # Exact within-recording null.
    recs = sorted({r["rec"] for r in rows})
    idx = {k: [i for i, r in enumerate(rows) if r["rec"] == k] for k in recs}
    choices = [list(itertools.combinations(idx[k], sum(y[i] for i in idx[k]))) for k in recs]
    total = hits = 0
    for combo in itertools.product(*choices):
        lab = [False] * len(rows)
        for group in combo:
            for i in group:
                lab[i] = True
        total += 1
        hits += auc(rows, lab) >= obs
    print(f"within-recording reassignments {total}, AUC >= observed {hits}, exact p {hits / total:.4f}")

    # Leave one recording out.
    loo = []
    for k in recs:
        keep = [r for r in rows if r["rec"] != k]
        a = auc(keep, [r["y"] for r in keep])
        loo.append(a)
        print(f"drop {k}: n {len(keep)}, AUC {'n/a' if a is None else f'{float(a):.4f}'}")
    worst = min(a for a in loo if a is not None)
    print(f"minimum leave-one-recording-out AUC {float(worst):.4f}")

    # Margin check: margin = lag - first gap of earlier call.
    gaps = [r["lag"] - r["margin"] for r in rows if r["y"]]
    print("split-five first gaps (ms):", ", ".join(f"{g:.2f}" for g in gaps))
    print("non-change first gaps (ms):", ", ".join(f"{r['lag'] - r['margin']:.2f}" for r in rows if not r["y"]))
    flips = []
    for r in rows:
        if r["y"]:
            continue
        n = sum(r["lag"] - g < 0 for g in gaps)
        if n:
            flips.append((r["rec"], r["lag"], n))
    for rec, lag, n in flips:
        print(f"non-change {rec} lag {lag:.2f} ms negative under {n}/3 split gaps")
    print(f"non-change opportunities that would turn negative: {len(flips)}")

    fail = hits / total >= 0.05 or worst < 0.75
    print("verdict short-lag association:", "FAILS" if fail else "survives", "this check")
    print("verdict margin sign:", "not informative beyond lag" if len(flips) >= 2 else "adds information")

    # Post hoc, added after review in #778 (not in the frozen plan): rows that share a call
    # are not independent units, so reassign joint changes over call-connected components.
    parent = list(range(len(rows)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in itertools.combinations(range(len(rows)), 2):
        if rows[i]["rec"] == rows[j]["rec"] and rows[i]["calls"] & rows[j]["calls"]:
            parent[find(i)] = find(j)
    comps = {}
    for i in range(len(rows)):
        comps.setdefault(find(i), []).append(i)
    comps = list(comps.values())
    print(f"post hoc: {len(comps)} call-connected components from {len(rows)} opportunities")
    for c in comps:
        if len(c) > 1:
            print(f"  shared calls in {rows[c[0]]['rec']}: " + ", ".join("/".join(sorted(rows[i]["calls"])) for i in c))

    # (a) A joint change goes to a uniformly chosen component of its recording, then to a row in it.
    per_rec = []
    for k in recs:
        ck = [c for c in comps if rows[c[0]]["rec"] == k]
        m = sum(y[i] for i in idx[k])
        opts = []
        for cs in itertools.combinations(ck, m):
            for pick in itertools.product(*cs):
                w = Fraction(1, math.comb(len(ck), m))
                for c in cs:
                    w /= len(c)
                opts.append((pick, w))
        per_rec.append(opts)
    p_rows = Fraction(0)
    for combo in itertools.product(*per_rec):
        lab = [False] * len(rows)
        w = Fraction(1)
        for pick, wi in combo:
            w *= wi
            for i in pick:
                lab[i] = True
        if auc(rows, lab) >= obs:
            p_rows += w
    print(f"post hoc component-preserving null, row drawn within component: p {p_rows} = {float(p_rows):.4f}")

    # (b) Each component collapsed to one unit at its shortest lag.
    units = [{"rec": rows[c[0]]["rec"], "lag": min(rows[i]["lag"] for i in c)} for c in comps]
    uy = [any(y[i] for i in c) for c in comps]
    uobs = auc(units, uy)
    uidx = {k: [n for n, u in enumerate(units) if u["rec"] == k] for k in recs}
    uchoices = [list(itertools.combinations(uidx[k], sum(uy[n] for n in uidx[k]))) for k in recs]
    utotal = uhits = 0
    for combo in itertools.product(*uchoices):
        lab = [False] * len(units)
        for group in combo:
            for n in group:
                lab[n] = True
        utotal += 1
        uhits += auc(units, lab) >= uobs
    print(f"post hoc collapsed to components (shortest lag): AUC {float(uobs):.4f} ({uobs}), "
          f"{uhits} of {utotal} reassignments at or above it, p {uhits / utotal:.4f}")
    print("post hoc reading: both p values are descriptive only (few components, rows that shaped W03)")


if __name__ == "__main__":
    main()
