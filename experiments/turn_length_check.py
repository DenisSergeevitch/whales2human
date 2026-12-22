"""Independent recount for turn_length.py (does not import it).

Rebuilds turns with itertools.groupby, applies the frozen eligibility rules
from turn-length-plan.md in a separate order of evaluation, and refits both
forecasts with a QR (modified Gram-Schmidt) least-squares solver instead of
normal equations. Prints the counts and savings that the result page quotes.
Usage: python3 -I experiments/turn_length_check.py D
"""
import csv
import hashlib
import itertools
import math
import sys

TAGS = {"sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
        "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
        "sw090a": "2015-03-31"}
SHA = {"S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
G = 10.0


def read(D):
    for k, v in SHA.items():
        with open(f"{D}/{k}", "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == v, k
    segs = {}
    with open(f"{D}/S01/sperm-whale-dialogues.csv", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        ici = [head.index(f"ICI{k}") for k in range(1, 29)]
        for n, row in enumerate(rd, start=2):
            if row[0][:6] in TAGS:
                s = float(row[head.index("TsTo")])
                e = s + sum(max(0.0, float(row[c])) for c in ici)
                segs.setdefault(("dev", TAGS[row[0][:6]], row[0]), []).append(
                    (s, n, row[head.index("Whale")], e))
    with open(f"{D}/S05/Haifa_annotations.csv", newline="", encoding="utf-8-sig") as f:
        rd = csv.reader(f)
        head = next(rd)
        ici = [head.index(f"ICI{k}") for k in range(1, 40)]
        for n, row in enumerate(rd, start=2):
            s = float(row[head.index("TfS")])
            e = s + sum(max(0.0, float(row[c])) for c in ici)
            segs.setdefault(("s05", row[0], row[0]), []).append((s, n, row[1], e))
    return segs


def cases(codas):
    codas = sorted(codas)
    starts = [c[0] for c in codas]
    bad = set()
    for i in range(len(codas)):
        j = i + 1
        while j < len(codas) and starts[j] - starts[i] < 0.010:
            if codas[j][2] != codas[i][2]:
                bad |= {i, j}
            j += 1
    idx = list(range(len(codas)))
    runs = [(role, list(g)) for role, g in itertools.groupby(idx, key=lambda i: codas[i][2])]
    T = []
    for role, members in runs:
        T.append(dict(role=role, m=members, s=codas[members[0]][0],
                      e=max(codas[i][3] for i in members), bad=bool(bad & set(members))))
    for k, t in enumerate(T):
        ok_in = all(codas[b][0] - codas[a][3] <= G for a, b in zip(t["m"], t["m"][1:]))
        ok_pre = k >= 1 and t["s"] - T[k - 1]["e"] <= G
        ok_post = k + 1 <= len(T) - 1 and T[k + 1]["s"] - t["e"] <= G
        t["ok"] = ok_in and ok_pre and ok_post
    res = []
    for k, t in enumerate(T):
        if k == 0:
            res.append(("nopre", None))
            continue
        a = T[k - 1]
        t0 = t["s"]
        pb = next((T[q] for q in reversed(range(k - 1))
                   if T[q]["role"] == t["role"] and T[q]["ok"] and T[q]["e"] < t0), None)
        near = [T[q] for q in (k - 2, k - 1, k, k + 1) if 0 <= q < len(T)] + ([pb] if pb else [])
        if any(x["bad"] for x in near):
            reason = "conflict"
        elif not a["ok"]:
            reason = "Aopen"
        elif not a["e"] < t["s"]:
            reason = "overlap"
        elif not t["ok"]:
            reason = "Topen"
        elif pb is None:
            reason = "noprev"
        else:
            reason = "ok"
        if reason != "ok":
            res.append((reason, None))
            continue
        loc = [len(x["m"]) for x in T[:k - 1] if x["ok"] and x["e"] < t0]
        act = len([c for c in codas if t0 - 60 <= c[3] < t0])
        res.append(("ok", (math.log(len(pb["m"])), math.log(sum(loc) / len(loc)),
                           math.log(1 + act), math.log(len(a["m"])), math.log(len(t["m"])),
                           len(a["m"]), len(t["m"]))))
    return res


def lstsq(X, y):
    """Least squares by modified Gram-Schmidt QR."""
    n, p = len(X), len(X[0])
    Q = [[X[i][j] for i in range(n)] for j in range(p)]
    R = [[0.0] * p for _ in range(p)]
    for j in range(p):
        for i in range(j):
            R[i][j] = sum(a * b for a, b in zip(Q[i], Q[j]))
            Q[j] = [b - R[i][j] * a for a, b in zip(Q[i], Q[j])]
        R[j][j] = math.sqrt(sum(v * v for v in Q[j]))
        Q[j] = [v / R[j][j] for v in Q[j]]
    qty = [sum(a * b for a, b in zip(Q[j], y)) for j in range(p)]
    beta = [0.0] * p
    for j in reversed(range(p)):
        beta[j] = (qty[j] - sum(R[j][k] * beta[k] for k in range(j + 1, p))) / R[j][j]
    return beta


def design(c, cue):
    x = [1.0, c[0], c[1], c[2]]
    return x + [c[3]] if cue else x


def main():
    segs = read(sys.argv[1])
    data = {"dev": [], "s05": []}
    tally = {"dev": {}, "s05": {}}
    for (setname, unit, seg), codas in segs.items():
        for reason, c in cases(codas):
            tally[setname][reason] = tally[setname].get(reason, 0) + 1
            if c:
                data[setname].append((unit, c))
    for s in ("dev", "s05"):
        t = tally[s]
        print(s, "candidates", sum(t.values()), "retained", t.get("ok", 0),
              "excluded", {k: v for k, v in sorted(t.items()) if k != "ok"})
    dev = data["dev"]
    units = sorted({u for u, _ in dev})
    sav = []
    for u in units:
        tr = [c for v, c in dev if v != u]
        te = [c for v, c in dev if v == u]
        bb = lstsq([design(c, False) for c in tr], [c[4] for c in tr])
        bc = lstsq([design(c, True) for c in tr], [c[4] for c in tr])
        eb = sum((c[4] - sum(p * q for p, q in zip(bb, design(c, False)))) ** 2 for c in te) / len(te)
        ec = sum((c[4] - sum(p * q for p, q in zip(bc, design(c, True)))) ** 2 for c in te) / len(te)
        sav.append(eb - ec)
        print(f"{u} n={len(te)} saving={eb - ec:+.5f}")
    print(f"date-mean saving {sum(sav) / len(sav):+.5f}, positive {sum(v > 0 for v in sav)}/{len(sav)}")
    one = [c for _, c in dev if c[5] == 1]
    many = [c for _, c in dev if c[5] >= 2]
    print(f"B>=2 after A=1: {sum(c[6] >= 2 for c in one)}/{len(one)}; "
          f"after A>=2: {sum(c[6] >= 2 for c in many)}/{len(many)}")
    bb = lstsq([design(c, False) for _, c in dev], [c[4] for _, c in dev])
    bc = lstsq([design(c, True) for _, c in dev], [c[4] for _, c in dev])
    per = {}
    for u, c in data["s05"]:
        eb = (c[4] - sum(p * q for p, q in zip(bb, design(c, False)))) ** 2
        ec = (c[4] - sum(p * q for p, q in zip(bc, design(c, True)))) ** 2
        per.setdefault(u, []).append(eb - ec)
    big = [sum(v) / len(v) for v in per.values() if len(v) >= 5]
    print(f"S05 segment-mean saving {sum(big) / len(big):+.5f} over {len(big)} segments, "
          f"positive {sum(v > 0 for v in big)}; A runs of one coda "
          f"{sum(c[5] == 1 for _, c in data['s05'])}/{len(data['s05'])}")


if __name__ == "__main__":
    main()
