"""Independent recount for experiments/match_latency.py.

Second implementation from experiments/match-latency-plan.md. It does not import the
scorer. It rebuilds coda types, eligibility, features, leave-one-date-out ridge scores
and the exact sign-flip test, then checks the documented primary numbers.
"""
import csv
import hashlib
import math
from collections import defaultdict
from itertools import product

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = {
    "106a": "20140416", "114b": "20140424", "119b": "20140429",
    "061b": "20150302", "078a": "20150319", "085a": "20150326",
    "090b": "20150331",
}
TAG_DATE = {
    "106a": "20140416", "106b": "20140416",
    "114a": "20140424", "114b": "20140424",
    "119a": "20140429", "119b": "20140429",
    "061b": "20150302", "078a": "20150319", "078b": "20150319",
    "078c": "20150319", "085a": "20150326", "090a": "20150331",
    "090b": "20150331", "091a": "20150401", "091b": "20150401",
    "097a": "20150407", "100a": "20150410", "100b": "20150410",
    "115b": "20160424", "133a": "20160512", "133b": "20160512",
    "134a": "20160513",
}
LAM = 1.0
MARGIN = 0.5
HORIZON = 10.0
MAX_AGE = 30.0


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(path):
    assert sha(path) == S01_SHA, "S01 checksum differs"
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Coda:
    def __init__(self, row, role, start, gaps):
        self.row, self.role, self.start, self.gaps = row, role, start, gaps
        self.n = len(gaps) + 1
        self.end = start + sum(gaps)
        self.ok = 3 <= self.n <= 12 and all(0.02 <= g <= 1.5 for g in gaps)


def shape(c):
    g = sorted(c.gaps)
    m = len(g)
    med = g[m // 2] if m % 2 else (g[m // 2 - 1] + g[m // 2]) / 2
    top = max(c.gaps)
    return (c.n, "R" if top <= 1.5 * med else c.gaps.index(top) + 1)


def duplicates(rows):
    day_rows = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        day = TAG_DATE.get(tag)
        n = int(r["nClicks"])
        if day is None or n < 2:
            continue
        gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
        day_rows[day].append((tag, i + 2, n, gaps))
    flagged = set()
    for entries in day_rows.values():
        for i in range(len(entries)):
            t1, r1, n1, g1 = entries[i]
            for t2, r2, n2, g2 in entries[i + 1:]:
                if t1 != t2 and n1 == n2 and max(abs(a - b) for a, b in zip(g1, g2)) <= 0.002:
                    flagged.add(r1)
                    flagged.add(r2)
    return flagged


def build(rows, dup):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        tag = r["REC"][2:6]
        if tag not in DEV:
            continue
        n = int(r["nClicks"])
        groups[(DEV[tag], r["REC"])].append(
            Coda(i + 2, r["Whale"], float(r["TsTo"]),
                 [float(r[f"ICI{k}"]) for k in range(1, n)]))
    ops = []
    for (day, rec), codas in sorted(groups.items()):
        codas = sorted(codas, key=lambda c: (c.start, c.row))
        roles = defaultdict(list)
        for c in codas:
            roles[c.role].append(c)
        tmap = {c.row: shape(c) for c in codas if c.ok}

        def typ(c):
            return tmap[c.row]

        def share(window_end, ty):
            cell = [c for c in codas if c.ok and window_end - 120.0 <= c.end <= window_end]
            return (sum(1 for c in cell if tmap[c.row] == ty) + 0.5) / (len(cell) + 1.0)

        for x in codas:
            if not x.ok:
                continue
            mine = roles[x.role]
            k = mine.index(x)
            if k == 0:
                continue
            pb = mine[k - 1]
            if not pb.ok or x.start - pb.start > MAX_AGE:
                continue
            past = [c for c in codas if c.role != x.role and c.end <= x.start - MARGIN]
            if not past:
                continue
            ca = sorted(past, key=lambda c: (c.end, c.row))[-1]
            if not ca.ok or ca.start <= pb.end or x.start - ca.end > HORIZON:
                continue
            if any(c is not x and x.start - MARGIN <= c.start < x.start for c in codas):
                continue
            ca_role = roles[ca.role]
            j = ca_role.index(ca)
            pa = ca_role[j - 1] if j else None
            if pa is None or not pa.ok or pa.end > ca.start or ca.start - pa.start > MAX_AGE:
                continue
            if any(c.row in dup for c in (pb, ca, x, pa)):
                continue
            pbb = mine[k - 2] if k >= 2 else None
            pbb_ok = pbb is not None and pbb.ok and 0 < pb.start - pbb.start <= MAX_AGE
            previous_other = [c for c in codas if c.role != x.role and c.end <= pb.start]
            previous_other = max(previous_other, key=lambda c: (c.end, c.row)) if previous_other else None
            if previous_other is not None and 0 <= pb.start - previous_other.end <= HORIZON:
                prev_delay = max(1e-3, pb.start - previous_other.end)
                prev_missing = 0.0
            else:
                prev_delay = HORIZON
                prev_missing = 1.0
            b_recent = sum(1 for c in codas if c.role == x.role and ca.end - 30 <= c.end <= ca.end)
            all_recent = sum(1 for c in codas if ca.end - 10 <= c.end <= ca.end)
            features = [
                math.log(pb.start - pbb.start) if pbb_ok else math.log(MAX_AGE),
                0.0 if pbb_ok else 1.0,
                math.log(max(1e-3, ca.end - pb.end)),
                math.log(prev_delay), prev_missing,
                math.log1p(b_recent), math.log1p(all_recent),
                float(ca.n), math.log(max(1e-3, ca.end - ca.start)),
                math.log(max(1e-3, sum(ca.gaps) / len(ca.gaps))),
                share(ca.end, typ(ca)), share(ca.end, typ(pb)),
                float(typ(pbb) != typ(pb)) if pbb_ok else 0.5,
            ]
            ops.append({"date": day, "rec": rec, "rows": (pb.row, ca.row, x.row),
                        "latency": x.start - ca.end, "y": math.log(x.start - ca.end),
                        "match": float(typ(ca) == typ(pb)), "features": features})
    return ops


def solve(a, b):
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[piv] = m[piv], m[i]
        if abs(m[i][i]) < 1e-14:
            m[i][i] = 1e-14
        for r in range(n):
            if r != i:
                q = m[r][i] / m[i][i]
                for j in range(i, n + 1):
                    m[r][j] -= q * m[i][j]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit(rows, cue):
    X = [o["features"] + ([o[cue]] if cue else []) for o in rows]
    y = [o["y"] for o in rows]
    p = len(X[0])
    mu = [sum(row[j] for row in X) / len(X) for j in range(p)]
    sd = [math.sqrt(sum((row[j] - mu[j]) ** 2 for row in X) / len(X)) or 1.0 for j in range(p)]
    Z = [[1.0] + [(row[j] - mu[j]) / sd[j] for j in range(p)] for row in X]
    G = [[sum(z[a] * z[b] for z in Z) + (LAM if a == b and a else 0.0)
          for b in range(p + 1)] for a in range(p + 1)]
    rhs = [sum(z[a] * yy for z, yy in zip(Z, y)) for a in range(p + 1)]
    return solve(G, rhs), mu, sd


def predict(model, rows, cue):
    w, mu, sd = model
    preds = []
    for o in rows:
        raw = o["features"] + ([o[cue]] if cue else [])
        z = [1.0] + [(raw[j] - mu[j]) / sd[j] for j in range(len(raw))]
        preds.append(sum(a * b for a, b in zip(w, z)))
    return preds


def mse(p, rows):
    return sum((v - o["y"]) ** 2 for v, o in zip(p, rows)) / len(rows)


def main():
    import sys
    path = sys.argv[1]
    rows = load(path)
    dup = duplicates(rows)
    ops = build(rows, dup)
    dates = sorted({o["date"] for o in ops})
    n = len(ops)
    matched = sum(o["match"] for o in ops)
    base = fit(ops, None)
    full = fit(ops, "match")
    gains = {}
    for d in dates:
        tr = [o for o in ops if o["date"] != d]
        te = [o for o in ops if o["date"] == d]
        eb = mse(predict(fit(tr, None), te, None), te)
        ef = mse(predict(fit(tr, "match"), te, "match"), te)
        gains[d] = eb - ef
    mean_gain = sum(gains.values()) / len(gains)
    gains_list = [gains[d] for d in dates]
    obs = abs(sum(gains_list))
    p = sum(1 for signs in product((1, -1), repeat=len(dates))
            if abs(sum(s * g for s, g in zip(signs, gains_list))) >= obs - 1e-15) / (2 ** len(dates))
    coef = full[0][len(ops[0]["features"]) + 1]
    mse_b = mse(predict(base, ops, None), ops)
    mse_f = mse(predict(full, ops, "match"), ops)
    print(f"opportunities {n} matched {int(matched)} dates {len(dates)}")
    for d in dates:
        print(f"date {d} n={sum(1 for o in ops if o['date'] == d)} gain={gains[d]:+.8f}")
    print(f"mean gain {mean_gain:+.8f} signflip p={p:.4f} coef {coef:+.6f}")
    print(f"in-sample MSE base {mse_b:.8f} full {mse_f:.8f}")

    checks = [
        ("opportunities", n, 282),
        ("matched", int(matched), 143),
        ("dates", len(dates), 6),
        ("positive dates", sum(g > 0 for g in gains_list), 1),
        ("coef", coef, -0.064817),
        ("mean gain", mean_gain, -0.02869242),
        ("signflip p", p, 0.15625),
        ("MSE base", mse_b, 0.38969042),
        ("MSE full", mse_f, 0.38854062),
    ]
    ok = True
    for name, got, want in checks:
        if isinstance(want, int):
            good = got == want
        else:
            good = abs(got - want) <= 5e-7
        print(("OK " if good else "MISMATCH ") + f"{name}: {got!r} vs {want!r}")
        ok &= good
    print("CHECK", "OK" if ok else "FAILED")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
