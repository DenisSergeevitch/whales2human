"""Independent reimplementation of other_pause.py for a cross-check.

Different structure from the main scorer (separate helpers, separate
loop) but the same pre-scored plan: same cohort screen, same features,
same leave-one-date-out Brier, same consistency rule. It must reproduce
the cohort counts, the per-date gain table, the verdict and the permuted
control. Run on the same pinned raw file.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from statistics import mean

RAW_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def load(path):
    with open(path, "rb") as f:
        blob = f.read()
    if hashlib.sha256(blob).hexdigest() != RAW_SHA:
        raise ValueError("unexpected sha")
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def isnum(s):
    return s is not None and s.isascii() and s.isdigit()


def daykey(d):
    # Month may be a Hebrew name: מרץ = 03, מאי = 05. Those dates are known.
    HEBREW_MONTHS = {"מרץ": "03", "מאי": "05"}
    p = d.split("-")
    if len(p) != 3:
        return "?", False
    dd, mm, yy = p
    if mm in HEBREW_MONTHS:
        mm = HEBREW_MONTHS[mm]
    return (dd if isnum(dd) else "UU") + "-" + (mm if isnum(mm) else "UU") + "-" + yy, \
        (isnum(dd) and isnum(mm) and isnum(yy))


def parse_mark(r, idx):
    tag, rec = r["Tag"], r["REC"]
    try:
        n = int(r["nClicks"])
        dur = float(r["Duration"])
        start = float(r["TsTo"])
        whale = int(r["Whale"])
    except (ValueError, TypeError, KeyError):
        return None
    # Role from Whale only: 1 = tag wearer, >= 2 merged into the other role.
    # Focal is not required (blank on 157 rows, all Whale >= 2).
    if whale == 1:
        role = 1
    elif whale >= 2:
        role = 0
    else:
        return None
    if not (2 <= n <= 41):
        return None
    ics = []
    for k in range(1, n):
        try:
            ics.append(float(r.get(f"ICI{k}") or 0.0))
        except ValueError:
            ics.append(0.0)
    if len(ics) < 1 or any(x <= 0 for x in ics) or abs(sum(ics) - dur) > 1e-3:
        return None
    return dict(tag=tag, rec=rec, start=start, dur=dur, end=start + dur,
                role=role, count=n, last=ics[-1], idx=idx)


def group_and_segment(raw):
    by_group = defaultdict(list)
    for i, r in enumerate(raw, 1):
        m = parse_mark(r, i)
        if m:
            by_group[(m["tag"], m["rec"])].append(m)
    segs = []
    ties = 0
    for key, ms in by_group.items():
        ms = sorted(ms, key=lambda m: m["start"])
        seen = set(); dedup = []
        for m in ms:
            if m["start"] in seen:
                ties += 1
                continue
            seen.add(m["start"]); dedup.append(m)
        if not dedup:
            continue
        cur = [dedup[0]]
        for m in dedup[1:]:
            if m["start"] - cur[-1]["start"] > 10.0:
                segs.append(cur); cur = []
            cur.append(m)
        if cur:
            segs.append(cur)
    return segs, ties


def build_rows(segs, raw):
    tag_day = {}
    for r in raw:
        dk, known = daykey(r["Date"])
        t = r["Tag"]
        if t not in tag_day or (known and not tag_day[t][1]):
            tag_day[t] = (dk, known)
    rows = []
    for seg in segs:
        tag = seg[0]["tag"]
        dk, known = tag_day.get(tag, ("?", False))
        for i in range(3, len(seg)):
            x = seg[i]
            role_c = seg[i - 1]["role"]
            if len({m["role"] for m in seg[:i]}) < 2:
                continue
            other = 1 - role_c
            own = [m for m in seg[:i] if m["role"] == role_c]
            if len(own) < 2:
                continue
            c1, c0 = own[-1], own[-2]
            u = x["start"] - seg[i - 1]["end"]
            v = c1["start"] - c0["end"]
            last_ic = math.log(max(c1["last"], 1e-6))
            count = c1["count"]
            repeat = 1 if seg[i - 1]["role"] == seg[i - 2]["role"] else 0
            phase = 1 if seg[i - 3]["role"] != seg[i - 2]["role"] else 0
            oth = [m for m in seg[:i] if m["role"] == other]
            o_pause = (oth[-1]["start"] - oth[-2]["end"]) if len(oth) >= 2 else None
            rows.append(dict(tag=tag, day=dk, known=known, i=i,
                             y=int(x["role"] != role_c),
                             u=u, v=v, last_ic=last_ic, count=count,
                             repeat=repeat, phase=phase, o=o_pause))
    return rows


def B(r):
    return [r["u"], r["v"], r["last_ic"], r["count"], r["repeat"], r["phase"]]


def BO(r):
    return B(r) + [r["o"]]


def solve(A, b):
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12:
            raise ValueError("singular")
        for i in range(c + 1, n):
            f = M[i][c] / M[c][c]
            for j in range(c, n + 1):
                M[i][j] -= f * M[c][j]
    w = [0.0] * n
    for i in range(n - 1, -1, -1):
        w[i] = (M[i][n] - sum(M[i][j] * w[j] for j in range(i + 1, n))) / M[i][i]
    return w


def model(X, y, lam=0.05):
    n = len(X); p = len(X[0])
    mu = [sum(X[i][j] for i in range(n)) / n for j in range(p)]
    sd = [math.sqrt(sum((X[i][j] - mu[j]) ** 2 for i in range(n)) / n) for j in range(p)]
    sc = [s if s > 1e-10 else 1.0 for s in sd]
    Z = [[(X[i][j] - mu[j]) / sc[j] for j in range(p)] for i in range(n)]
    ym = sum(y) / n
    yc = [y[i] - ym for i in range(n)]
    A = [[sum(Z[i][k] * Z[i][j] for i in range(n)) + (lam if k == j else 0.0)
          for j in range(p)] for k in range(p)]
    b = [sum(Z[i][k] * yc[i] for i in range(n)) for k in range(p)]
    w = solve(A, b)

    def pred(x):
        z = [(x[j] - mu[j]) / sc[j] for j in range(p)]
        return min(1.0, max(0.0, ym + sum(z[j] * w[j] for j in range(p))))
    return pred


def score(rows, label):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    days = sorted(by_day)
    table = []
    for d in days:
        test = by_day[d]
        train = [r for r in rows if r["day"] != d]
        if len(train) < 2:
            continue
        pB = model([B(r) for r in train], [r["y"] for r in train])
        pO = model([BO(r) for r in train], [r["y"] for r in train])
        lB = mean((r["y"] - pB(B(r))) ** 2 for r in test)
        lO = mean((r["y"] - pO(BO(r))) ** 2 for r in test)
        table.append((d, len(test), sum(r["y"] for r in test), lB, lO, lB - lO))
    gains = [t[5] for t in table]
    mB = mean(t[3] for t in table); mO = mean(t[4] for t in table); mg = mean(gains)
    wins = sum(g > 0 for g in gains)
    dlo = [(sum(gains) - g) / (len(gains) - 1) for g in gains]
    ok = (mg > 0 and wins > len(gains) / 2 and min(dlo) > 0 and len(table) >= 6)
    print(f"[{label}] B {mB:.6f}  B+O {mO:.6f}  gain {mg:+.6f}  "
          f"{wins}/{len(gains)} pos  del-min {min(dlo):+.6f}  "
          f"{'PASS' if ok else 'FAIL/ABSTAIN'}")
    for d, n, sw, lB, lO, g in table:
        print(f"  {d}  n={n} sw={sw}  B={lB:.6f}  B+O={lO:.6f}  gain={g:+.6f}")
    # permuted control
    rng = random.Random(20261222)
    strata = defaultdict(list)
    for r in rows:
        strata[(r["day"], r["count"])].append(r["o"])
    act = []; perm = []
    for d in days:
        test = by_day[d]
        train = [r for r in rows if r["day"] != d]
        if len(train) < 2:
            continue
        def resample(r, seed):
            pool = strata.get((r["day"], r["count"]))
            if not pool:
                return r["o"]
            rr = random.Random(seed)
            return pool[rr.randrange(len(pool))]
        tr_perm = [dict(r, o=resample(r, 1000 + r["i"])) for r in train]
        te_perm = [dict(r, o=resample(r, 2000 + r["i"])) for r in test]
        pPa = model([BO(r) for r in train], [r["y"] for r in train])
        pPp = model([BO(r) for r in tr_perm], [r["y"] for r in tr_perm])
        act.append(mean((r["y"] - pPa(BO(r))) ** 2 for r in test))
        perm.append(mean((r["y"] - pPp(BO(r))) ** 2 for r in te_perm))
    ma = mean(act); mp = mean(perm)
    print(f"[{label}] perm: B+O(actual) {ma:.6f}  B+O(perm) {mp:.6f}  "
          f"{'BEATS/MATCHES' if mp <= ma else 'worse'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    args = ap.parse_args()
    raw = load(args.table)
    segs, ties = group_and_segment(raw)
    rows = build_rows(segs, raw)
    parent = [r for r in rows if r["o"] is not None]
    known = [r for r in parent if r["known"]]
    unknown = [r for r in parent if not r["known"]]
    print(f"parent {len(rows)}  primary {len(parent)}  "
          f"known {len(known)}  unknown {len(unknown)}")
    print(f"known-dates {len({r['day'] for r in known})}  "
          f"known-switches {sum(r['y'] for r in known)}  ties {ties}")
    if len(known) < 30 or len({r["day"] for r in known}) < 6:
        print("abstain")
        return
    score(known, "primary")


if __name__ == "__main__":
    main()
