"""Turn-length forecast: does A's run of codas predict B's next run length?

Plan: experiments/turn-length-plan.md (frozen before scoring).
Usage: python3 -I experiments/turn_length.py D [--details] [--sensitivity]
D holds S01/sperm-whale-dialogues.csv and S05/Haifa_annotations.csv.
Standard library only.
"""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict

HASHES = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}
# One tag per development date: the tag with the most rows.
DEV_TAGS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
CONFLICT_S = 0.010
REASONS = ["no preceding turn", "conflict", "A open", "A not finished (overlap)",
           "target open", "no closed previous B turn"]
N_PERM = 1000
SEED = 20261220


def check(D, rel):
    h = hashlib.sha256(open(f"{D}/{rel}", "rb").read()).hexdigest()
    if h != HASHES[rel]:
        sys.exit(f"hash mismatch for {rel}: {h}")


def load(D):
    """Return {segment: [coda]} for S01 dev tags and S05; coda = dict."""
    for rel in HASHES:
        check(D, rel)
    s01, s05 = defaultdict(list), defaultdict(list)
    with open(f"{D}/S01/sperm-whale-dialogues.csv", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            tag = r["REC"][:6]
            if tag not in DEV_TAGS:
                continue
            gaps = [float(r[f"ICI{k}"]) for k in range(1, 29)]
            st = float(r["TsTo"])
            s01[r["REC"]].append(dict(row=i + 2, role=r["Whale"], start=st,
                                      end=st + sum(g for g in gaps if g > 0),
                                      date=DEV_TAGS[tag]))
    with open(f"{D}/S05/Haifa_annotations.csv", newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f)):
            gaps = [float(r[f"ICI{k}"]) for k in range(1, 40)]
            st = float(r["TfS"])
            s05[r["Recording"]].append(dict(row=i + 2, role=r["SegmentWhale"], start=st,
                                            end=st + sum(g for g in gaps if g > 0),
                                            date=r["Recording"]))
    return s01, s05


def targets(segs, G, allow_overlap=False):
    """Build turns per segment and return (eligible targets, exclusion counter, candidates)."""
    out, excl, ncand = [], Counter(), 0
    for seg, codas in segs.items():
        codas.sort(key=lambda c: (c["start"], c["row"]))
        conflict = set()
        for a in range(len(codas)):
            for b in range(a + 1, len(codas)):
                if codas[b]["start"] - codas[a]["start"] >= CONFLICT_S:
                    break
                if codas[a]["role"] != codas[b]["role"]:
                    conflict.update((a, b))
        turns = []
        for k, c in enumerate(codas):
            if turns and turns[-1]["role"] == c["role"]:
                turns[-1]["idx"].append(k)
            else:
                turns.append(dict(role=c["role"], idx=[k]))
        for t in turns:
            t["start"] = codas[t["idx"][0]]["start"]
            t["end"] = max(codas[k]["end"] for k in t["idx"])
            t["n"] = len(t["idx"])
            t["conf"] = any(k in conflict for k in t["idx"])
        for j, t in enumerate(turns):
            inner = all(codas[b]["start"] - codas[a]["end"] <= G
                        for a, b in zip(t["idx"], t["idx"][1:]))
            pre = j > 0 and t["start"] - turns[j - 1]["end"] <= G
            post = j + 1 < len(turns) and turns[j + 1]["start"] - t["end"] <= G
            t["closed"] = inner and pre and post
        for j, t in enumerate(turns):
            ncand += 1
            if j == 0:
                excl[REASONS[0]] += 1
                continue
            A = turns[j - 1]
            t0 = t["start"]
            prevB = None
            # Plan: B's previous turn is its most recent closed turn that ENDED before t0
            # (end-time condition added in review of PR #161; earlier version omitted it).
            for k in range(j - 2, -1, -1):
                if turns[k]["role"] == t["role"] and turns[k]["closed"]:
                    if turns[k]["end"] >= t0:
                        excl["(audit) closed B run skipped, still calling at t0"] += 1
                        continue
                    prevB = turns[k]
                    break
            involved = [A, t] + ([turns[j - 2]] if j >= 2 else []) + \
                       ([turns[j + 1]] if j + 1 < len(turns) else []) + ([prevB] if prevB else [])
            if any(x["conf"] for x in involved):
                excl[REASONS[1]] += 1
                continue
            if not A["closed"]:
                excl[REASONS[2]] += 1
                continue
            nA = A["n"]
            if A["end"] >= t0:
                if not allow_overlap:
                    excl[REASONS[3]] += 1
                    continue
                nA = sum(1 for k in A["idx"] if codas[k]["end"] < t0)
                if nA == 0:
                    excl[REASONS[3]] += 1
                    continue
            if not t["closed"]:
                excl[REASONS[4]] += 1
                continue
            if prevB is None:
                excl[REASONS[5]] += 1
                continue
            others = [x["n"] for x in turns[:j - 1] if x["closed"] and x["end"] < t0]
            n60 = sum(1 for c in codas if t0 - 60 <= c["end"] < t0)
            fut = next((x["n"] for x in turns[j + 1:] if x["role"] == A["role"] and x["closed"]), None)
            out.append(dict(date=t.get("date") or codas[t["idx"][0]]["date"], seg=seg,
                            row=codas[t["idx"][0]]["row"], roleA=A["role"], roleB=t["role"],
                            nBp=prevB["n"], nA=nA, nB=t["n"], local=sum(others) / len(others),
                            n60=n60, fut=fut))
    return out, excl, ncand


def feats(x, cue, key="nA"):
    f = [1.0, math.log(x["nBp"]), math.log(x["local"]), math.log(1 + x["n60"])]
    if cue:
        f.append(math.log(x[key]) if key in ("nA", "fut") else x[key])
    return f


def ols(X, y):
    p = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(p)] + [sum(r[i] * v for r, v in zip(X, y))]
         for i in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(A[r][c]))
        if abs(A[piv][c]) < 1e-12:
            raise SystemExit("singular design")
        A[c], A[piv] = A[piv], A[c]
        for r in range(p):
            if r != c:
                m = A[r][c] / A[c][c]
                A[r] = [a - m * b for a, b in zip(A[r], A[c])]
    return [A[i][p] / A[i][i] for i in range(p)]


def pred(b, f):
    return sum(u * v for u, v in zip(b, f))


def lodo(rows, key="nA", values=None):
    """Leave-one-date-out. Returns {date: (n, mse_base, mse_cue)} and per-row predictions."""
    vals = values if values is not None else [math.log(r[key]) for r in rows]
    Fb = [feats(r, False) for r in rows]
    Fc = [f + [v] for f, v in zip(Fb, vals)]
    y = [math.log(r["nB"]) for r in rows]
    dates = sorted({r["date"] for r in rows})
    res, preds = {}, [None] * len(rows)
    for d in dates:
        tr = [i for i, r in enumerate(rows) if r["date"] != d]
        te = [i for i, r in enumerate(rows) if r["date"] == d]
        bb = ols([Fb[i] for i in tr], [y[i] for i in tr])
        bc = ols([Fc[i] for i in tr], [y[i] for i in tr])
        eb = ec = 0.0
        for i in te:
            pb, pc = pred(bb, Fb[i]), pred(bc, Fc[i])
            preds[i] = (pb, pc)
            eb += (y[i] - pb) ** 2
            ec += (y[i] - pc) ** 2
        res[d] = (len(te), eb / len(te), ec / len(te))
    return res, preds


def datemean(res):
    return sum(b - c for _, b, c in res.values()) / len(res)


def spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def report_excl(name, excl, ncand, n):
    tot = sum(excl[r] for r in REASONS)
    print(f"{name}: candidates {ncand} = retained {n} + excluded {tot}"
          f" [{'ok' if ncand == n + tot else 'MISMATCH'}]")
    for r in REASONS:
        print(f"  excluded {r}: {excl[r]}")
    print(f"  audit: earlier closed B runs skipped because still calling at t0: "
          f"{excl['(audit) closed B run skipped, still calling at t0']}")


def transfer(dev, s05rows, value_mae=False):
    Fb = [feats(r, False) for r in dev]
    Fc = [feats(r, True) for r in dev]
    y = [math.log(r["nB"]) for r in dev]
    bb, bc = ols(Fb, y), ols(Fc, y)
    seg = defaultdict(lambda: [0, 0.0, 0.0])
    for r in s05rows:
        yy = math.log(r["nB"])
        pb, pc = pred(bb, feats(r, False)), pred(bc, feats(r, True))
        s = seg[r["seg"]]
        s[0] += 1
        if value_mae:
            s[1] += abs(r["nB"] - math.exp(pb))
            s[2] += abs(r["nB"] - math.exp(pc))
        else:
            s[1] += (yy - pb) ** 2
            s[2] += (yy - pc) ** 2
    return {k: (v[0], v[1] / v[0], v[2] / v[0]) for k, v in seg.items()}, bb, bc


def mae_lodo(rows):
    res, preds = lodo(rows)
    out = defaultdict(lambda: [0, 0.0, 0.0])
    for r, (pb, pc) in zip(rows, preds):
        o = out[r["date"]]
        o[0] += 1
        o[1] += abs(r["nB"] - math.exp(pb))
        o[2] += abs(r["nB"] - math.exp(pc))
    return {d: (v[0], v[1] / v[0], v[2] / v[0]) for d, v in out.items()}


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    D = args[0]
    details = "--details" in args
    s01, s05 = load(D)

    dev, excl, ncand = targets(s01, 10.0)
    report_excl("development (S01, 7 dates, one tag each)", excl, ncand, len(dev))
    bydate = defaultdict(list)
    for r in dev:
        bydate[r["date"]].append(r)
    print("\ndate        targets  segs  meanLA  meanLB  LB=1   spearman(LA,LB)")
    for d in sorted(bydate):
        rs = bydate[d]
        print(f"{d}  {len(rs):7d}  {len({r['seg'] for r in rs}):4d}  "
              f"{sum(r['nA'] for r in rs) / len(rs):6.3f}  {sum(r['nB'] for r in rs) / len(rs):6.3f}  "
              f"{sum(r['nB'] == 1 for r in rs) / len(rs):5.3f}  "
              f"{spearman([r['nA'] for r in rs], [r['nB'] for r in rs]):+.3f}")
    # Display only (added after scoring): B keeps the floor for >=2 codas, split by A's run.
    print("\ndate        A=1: B>=2/n    A>=2: B>=2/n")
    tot = [0, 0, 0, 0]
    for d in sorted(bydate):
        rs = bydate[d]
        one = [r for r in rs if r["nA"] == 1]
        many = [r for r in rs if r["nA"] >= 2]
        c = [sum(r["nB"] >= 2 for r in one), len(one), sum(r["nB"] >= 2 for r in many), len(many)]
        tot = [a + b for a, b in zip(tot, c)]
        print(f"{d}  {c[0]:4d}/{c[1]:<4d}      {c[2]:4d}/{c[3]:<4d}")
    print(f"all         {tot[0]:4d}/{tot[1]:<4d}      {tot[2]:4d}/{tot[3]:<4d}")
    floor_dates = sum(len(v) >= 10 for v in bydate.values())
    print(f"data floor: {len(dev)} targets (need 150), {floor_dates} dates with >=10 (need 5)")

    res, preds = lodo(dev)
    print("\nleave-one-date-out, squared error of log L_B")
    print("date        n   base_mse  cue_mse   saving")
    for d in sorted(res):
        n, b, c = res[d]
        print(f"{d}  {n:4d}  {b:.5f}  {c:.5f}  {b - c:+.5f}")
    obs = datemean(res)
    pos = sum(b - c > 0 for _, b, c in res.values())
    print(f"date-mean saving {obs:+.5f}; positive on {pos}/{len(res)} dates")
    pooled_b = sum(n * b for n, b, _ in res.values()) / len(dev)
    pooled_c = sum(n * c for n, _, c in res.values()) / len(dev)
    print(f"pooled mse base {pooled_b:.5f} cue {pooled_c:.5f}")

    # Full-data cue coefficient (descriptive only).
    Fc = [feats(r, True) for r in dev]
    bc = ols(Fc, [math.log(r["nB"]) for r in dev])
    print("all-dev coefficients (int, logBprev, logLocal, logAct, logLA): " +
          " ".join(f"{v:+.4f}" for v in bc))
    # Uncertainty (added after scoring, display only): segment-block bootstrap of the
    # all-dev log L_A coefficient, 2,000 resamples of whole segments.
    brng = random.Random(SEED + 1)
    segs = sorted({r["seg"] for r in dev})
    byseg = {s: [r for r in dev if r["seg"] == s] for s in segs}
    co = []
    for _ in range(2000):
        rows = [r for s in (brng.choice(segs) for _ in segs) for r in byseg[s]]
        try:
            co.append(ols([feats(r, True) for r in rows], [math.log(r["nB"]) for r in rows])[4])
        except SystemExit:
            continue
    co.sort()
    print(f"earlier version, segment bootstrap ({len(segs)} segments, {len(co)} fits; ignores date "
          f"clustering): log L_A coefficient 95% interval "
          f"{co[int(0.025 * len(co))]:+.4f} to {co[int(0.975 * len(co)) - 1]:+.4f}")
    # Post hoc after review of PR #161: segments are nested in 7 dates, so resample dates.
    # (a) date-cluster bootstrap: resample the 7 dates with replacement.
    # (b) date-first hierarchical: resample dates, then segments within each drawn date.
    dates = sorted(bydate)
    segs_by_date = {d: sorted({r["seg"] for r in bydate[d]}) for d in dates}

    def coef(rows):
        return ols([feats(r, True) for r in rows], [math.log(r["nB"]) for r in rows])[4]

    for label, hier, seed in (("date-cluster", False, SEED + 2), ("date-then-segment", True, SEED + 3)):
        rg = random.Random(seed)
        co, bad = [], 0
        for _ in range(2000):
            rows = []
            for d in (rg.choice(dates) for _ in dates):
                ss = [rg.choice(segs_by_date[d]) for _ in segs_by_date[d]] if hier else segs_by_date[d]
                for sg in ss:
                    rows.extend(byseg[sg])
            try:
                co.append(coef(rows))
            except SystemExit:
                bad += 1
        co.sort()
        print(f"{label} bootstrap (7 dates, 2000 resamples, {bad} singular skipped): log L_A "
              f"coefficient 95% interval {co[int(0.025 * len(co))]:+.4f} to "
              f"{co[int(0.975 * len(co)) - 1]:+.4f}")
    jk = {d: coef([r for r in dev if r["date"] != d]) for d in dates}
    print("leave-one-date-out coefficient: " + " ".join(f"{d}:{v:+.4f}" for d, v in jk.items()))

    # Control 1: within-segment shuffle of log L_A.
    rng = random.Random(SEED)
    segidx = defaultdict(list)
    for i, r in enumerate(dev):
        segidx[r["seg"]].append(i)
    base_vals = [math.log(r["nA"]) for r in dev]
    ge = 0
    perm_vals = []
    for _ in range(N_PERM):
        v = base_vals[:]
        for idx in segidx.values():
            sh = [base_vals[i] for i in idx]
            rng.shuffle(sh)
            for i, s in zip(idx, sh):
                v[i] = s
        pr, _ = lodo(dev, values=v)
        m = datemean(pr)
        perm_vals.append(m)
        ge += m >= obs
    perm_vals.sort()
    print(f"\nshuffle control: p = {(1 + ge) / (N_PERM + 1):.4f}; "
          f"median {perm_vals[N_PERM // 2]:+.5f}, 95th pct {perm_vals[int(0.95 * N_PERM)]:+.5f}")

    # Control 2: future placebo on the subset with A's next closed turn.
    sub = [r for r in dev if r["fut"] is not None]
    rc, _ = lodo(sub)
    rp, _ = lodo(sub, key="fut")
    print(f"future placebo subset {len(sub)}/{len(dev)}: cue date-mean {datemean(rc):+.5f}, "
          f"placebo (A's next turn, look-ahead) {datemean(rp):+.5f}")

    # Control 3: drop dominant date from training and evaluation.
    dom = max(bydate, key=lambda d: len(bydate[d]))
    rd, _ = lodo([r for r in dev if r["date"] != dom])
    print(f"dominant date {dom} ({len(bydate[dom])} targets) dropped and refit: "
          f"date-mean {datemean(rd):+.5f}, positive on "
          f"{sum(b - c > 0 for _, b, c in rd.values())}/{len(rd)}")

    # Transfer to S05, frozen on all development dates.
    s5, ex5, nc5 = targets(s05, 10.0)
    print()
    report_excl("transfer (S05, 17 segments, one encounter)", ex5, nc5, len(s5))
    tr, _, _ = transfer(dev, s5)
    print("segment      n   meanLA  meanLB  LB=1   base_mse  cue_mse   saving")
    for k in sorted(tr):
        n, b, c = tr[k]
        rs = [r for r in s5 if r["seg"] == k]
        print(f"{k}  {n:4d}  {sum(r['nA'] for r in rs) / n:6.3f}  {sum(r['nB'] for r in rs) / n:6.3f}  "
              f"{sum(r['nB'] == 1 for r in rs) / n:5.3f}  {b:.5f}  {c:.5f}  {b - c:+.5f}")
    big = {k: v for k, v in tr.items() if v[0] >= 5}
    print(f"S05 segment-mean saving (segments with >=5 targets, {len(big)}): {datemean(big):+.5f}; "
          f"positive on {sum(b - c > 0 for _, b, c in big.values())}/{len(big)}")
    print(f"S05 roles of B {dict(Counter(r['roleB'] for r in s5))}; A runs of one coda "
          f"{sum(r['nA'] == 1 for r in s5)}/{len(s5)}")
    if s5:
        print(f"S05 spearman(LA,LB) pooled {spearman([r['nA'] for r in s5], [r['nB'] for r in s5]):+.3f}")

    if "--sensitivity" in args:
        print("\nsensitivity (pre-registered, not used for the verdict)")
        for G in (5.0, 20.0):
            rows, e, nc = targets(s01, G)
            r_, _ = lodo(rows)
            print(f"G={G:g}s: {len(rows)} targets, date-mean {datemean(r_):+.5f}, "
                  f"positive {sum(b - c > 0 for _, b, c in r_.values())}/{len(r_)}")
        rows, e, nc = targets(s01, 10.0, allow_overlap=True)
        r_, _ = lodo(rows)
        print(f"overlapping handovers allowed: {len(rows)} targets, date-mean {datemean(r_):+.5f}, "
              f"positive {sum(b - c > 0 for _, b, c in r_.values())}/{len(r_)}")
        m = mae_lodo(dev)
        print(f"count MAE (dev, date-mean): base {sum(v[1] for v in m.values()) / len(m):.4f} "
              f"cue {sum(v[2] for v in m.values()) / len(m):.4f}")
        tm, _, _ = transfer(dev, s5, value_mae=True)
        tmb = {k: v for k, v in tm.items() if v[0] >= 5}
        print(f"count MAE (S05, segment-mean): base {sum(v[1] for v in tmb.values()) / len(tmb):.4f} "
              f"cue {sum(v[2] for v in tmb.values()) / len(tmb):.4f}")

    if details:
        print("\ntrial set date segment B_row roleA roleB L_Bprev L_A L_B local n60 fut base cue saving")
        for r, (pb, pc) in zip(dev, preds):
            y = math.log(r["nB"])
            print(f"trial dev {r['date']} {r['seg']} {r['row']} {r['roleA']} {r['roleB']} "
                  f"{r['nBp']} {r['nA']} {r['nB']} {r['local']:.3f} {r['n60']} {r['fut']} "
                  f"{pb:.4f} {pc:.4f} {(y - pb) ** 2 - (y - pc) ** 2:+.4f}")


if __name__ == "__main__":
    main()
