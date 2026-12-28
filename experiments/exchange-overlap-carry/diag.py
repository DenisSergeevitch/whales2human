"""POST HOC diagnostic, written after result.json was seen.

Why does the sign of the cue flip between the 3.0 s window (plan) and the
1.5 s sensitivity? Cross-tabulate, for the scored events of the planned 3.0 s
rule, the class of the cue change (overlap / near entry 0-1.5 s / late entry
1.5-3 s) against the class of the scored change. Uses check.py's parser so the
events are identical to the recount (the number of events is asserted).

Corrected 26 December 2026, after a review: this table does not show why the sign
flips. timing_split.py shows that the overlap/late pattern sits in the changes
whose cue shares A's coda, where the cue needs clicks after the prediction time.

usage: python3 -I diag.py --data DIR --out FILE
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # noqa: E402


def cls(g):
    return "overlap" if g < 0 else ("near" if g <= 1.5 else "late")


def events_with_gaps(rows, W=3.0):
    rows = sorted(rows, key=lambda r: (r[0], r[1]))
    xid, latest, x = [], None, 0
    for r in rows:
        if latest is not None and r[0] - latest > 10.0:
            x += 1
        xid.append(x)
        latest = r[1] if latest is None else max(latest, r[1])
    ch = []
    for k in range(1, len(rows)):
        a, b = rows[k - 1], rows[k]
        if xid[k] != xid[k - 1] or a[2] == b[2] or not a[0] < b[0]:
            continue
        if b[0] - a[1] > W:
            continue
        if min(abs(p - q) for p in a[3] for q in b[3]) < 0.001:
            continue
        ch.append((k, b[0] - a[1]))
    out = []
    for i, (k, g) in enumerate(ch):
        cands = [c for c in ch[:i] if c[0] < k and xid[c[0]] == xid[k]]
        if not cands:
            continue
        a0 = rows[k - 1][0]
        A, B = rows[k - 1][2], rows[k][2]
        bs = [r for j, r in enumerate(rows[:k - 1]) if xid[j] == xid[k] and r[2] == B and r[0] < a0]
        As = [r for j, r in enumerate(rows[:k - 1]) if xid[j] == xid[k] and r[2] == A and r[0] < a0]
        if len(bs) < 2 or not As:
            continue
        out.append((cls(cands[-1][1]), cls(g), cands[-1][0] == k - 1))
    return out


def table(units, keep):
    t = {}
    shared = {"cue_shares_outgoing_coda": 0, "n": 0}
    for u, rows in units.items():
        if not keep(u):
            continue
        for c, o, sh in events_with_gaps(rows):
            t.setdefault(c, {}).setdefault(o, 0)
            t[c][o] += 1
            shared["n"] += 1
            shared["cue_shares_outgoing_coda"] += int(sh)
    return {"table_cue_by_outcome": t, **shared}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    s01 = check.s01_rows(os.path.join(a.data, "S01", "sperm-whale-dialogues.csv"))
    s04 = check.s04_rows(a.data)
    res = {"note": "POST HOC, after result.json",
           "dev": table(s01, lambda u: u[2:5] in check.DEV),
           "later": table(s01, lambda u: u[2:5] in check.LATER),
           "may": table(s04, lambda u: True)}
    for name, units, days in [("dev", s01, check.DEV), ("later", s01, check.LATER),
                              ("may", s04, None)]:
        got = check.collect(units, lambda u: days is None or u[2:5] in days, lambda u: u)
        assert res[name]["n"] == len(got[2])
    # Does the cue alone help, and does the rival alone help, over a constant?
    import numpy as np
    Fd, Xd, Yd, _, _ = check.collect(s01, lambda u: u[2:5] in check.DEV, lambda u: u)
    mu, sd = Fd.mean(0), Fd.std(0)
    sd[sd == 0] = 1
    one = lambda n: np.ones((n, 1))
    def mats(F, X):
        Z = (F - mu) / sd
        return {"const": one(len(F)),
                "cue_only": np.column_stack([one(len(F)), X]),
                "rival": np.column_stack([one(len(F)), Z])}
    Md = mats(Fd, Xd)
    w = {k: check.fitw(M, Yd) for k, M in Md.items()}
    res["gain_over_constant"] = {}
    for name, units, keep in [("may", s04, lambda u: True),
                              ("later", s01, lambda u: u[2:5] in check.LATER)]:
        F, X, Y, _, _ = check.collect(units, keep, lambda u: u)
        M = mats(F, X)
        base = check.loglik(M["const"], w["const"], Y)
        res["gain_over_constant"][name] = {
            k: float((check.loglik(M[k], w[k], Y) - base).mean())
            for k in ("cue_only", "rival")}
    res["dev_cue_only_coef"] = float(w["cue_only"][1])
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(res["gain_over_constant"]))


if __name__ == "__main__":
    main()
