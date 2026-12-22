"""Independent check of T-46: W01 scored within each S02 Pacific clan.

The checking agent wrote this from experiments/clan-timing-plan.md (commit
846d29c) and the launch W01 rule, without reading experiments/clan_timing.py.
It shares no code with clan_timing.py. Bootstrap bounds and the permutation p
depend on how the random generator is used, so they may differ slightly.
Usage: python3 -I experiments/clan_timing_check.py "$D/S02/pacific_coda_data.csv"
"""
import csv
import hashlib
import random
import sys
from collections import defaultdict
from fractions import Fraction

QUAL = ("PALI", "RI", "SH")
S02_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def med(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def pace_of(g):
    q = g[:8]
    if len(q) < 8:
        return None
    if min(q) < 0.015 - 1e-8:
        return None
    if max(q[0], q[1]) > 0.23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    if q[k] >= 0.1 - 1e-10:
        p = med(q[k + 1:k + 7])
    else:
        p = med(q[0:6])
    return p if 0.030 <= p <= 0.060 else None


def load(path):
    groups = defaultdict(list)  # (clan, date) -> list of calls
    meta = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            g = []
            for i in range(1, 31):
                g.append(float(r[f"ICI{i}"] or 0))
            while g and g[-1] == 0:
                g.pop()
            if len(g) < 8:
                continue
            p = pace_of(g)
            if p is None:
                continue
            key = (r["clan_name"], r["date"])
            groups[key].append((g, p, r["loc"], r["year"], r["within_clan_correlation"], r["grpvar"]))
            meta[key] = (r["loc"], r["year"])
    return groups, meta


def score_group(calls):
    """Return eligible, issued, hits, list of (hit, ref, exact, ref_exact, peers_max_left, left)."""
    out = []
    issued = hits = 0
    remaining = [0, 0, 0, 0]
    for idx, (g, p, *_rest) in enumerate(calls):
        trig = None
        for i in range(7, len(g)):
            if g[i] >= 0.100:
                trig = i + 1
                break
        if trig is None:
            continue
        issued += 1
        left = len(g) - trig
        remaining[min(3, left)] += 1
        hit = left <= 2
        hits += hit
        t0 = sum(g[:trig])
        cand = []
        for jdx, (h, hp, *_r) in enumerate(calls):
            if len(h) < trig:
                continue
            if any(x >= 0.100 for x in h[7:trig]):
                continue
            dt = abs(sum(h[:trig]) - t0)
            dp = abs(hp - p)
            if dt <= 0.100 and dp <= 0.010:
                cand.append((dt + 4 * dp, jdx, len(h) - trig))
        if not cand:
            continue
        cand.sort(key=lambda c: (c[0], c[1]))
        near = cand[:3]
        ref = Fraction(sum(1 for c in near if c[2] <= 2), len(near))
        refx = Fraction(sum(1 for c in near if c[2] == 1), len(near))
        out.append((hit, ref, left == 1, refx, max(c[2] for c in near), len(g) + 1))
    return len(calls), issued, hits, out, remaining


def verdict(dates):
    # dates: list of (O_d, E_d, n_d)
    n = sum(d[2] for d in dates)
    O = sum(d[0] for d in dates)
    E = sum(d[1] for d in dates)
    D = O - E
    best = max(dates, key=lambda d: d[0] - d[1])
    D_wo = D - (best[0] - best[1])
    up = sum(1 for d in dates if d[0] > d[1])
    down = sum(1 for d in dates if d[0] < d[1])
    tie = len(dates) - up - down
    if D <= 0:
        v = "FAILS"
    elif D >= 2 and D_wo > 0 and up > down:
        v = "HOLDS"
    else:
        v = "INCONCLUSIVE"
    return n, O, E, D, D_wo, up, tie, down, v


def main(path):
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != S02_SHA256:
        sys.exit(f"S02 SHA-256 mismatch: {digest}")
    groups, meta = load(path)
    per_clan = defaultdict(list)  # clan -> list of (date, O, E, n, loc, year)
    tot = defaultdict(lambda: [0, 0, 0])
    totrem = defaultdict(lambda: [0, 0, 0, 0])
    exact = defaultdict(lambda: [0, Fraction(0)])
    post = defaultdict(lambda: [0, 0, Fraction(0)])
    misses = []
    for (clan, date), calls in sorted(groups.items()):
        el, iss, hits, out, rem = score_group(calls)
        tot[clan][0] += el
        tot[clan][1] += iss
        tot[clan][2] += hits
        for i in range(4):
            totrem[clan][i] += rem[i]
        if out:
            O = sum(o[0] for o in out)
            E = sum(o[1] for o in out)
            per_clan[clan].append((date, O, E, len(out), meta[clan, date][0], meta[clan, date][1]))
            exact[clan][0] += sum(o[2] for o in out)
            exact[clan][1] += sum(o[3] for o in out)
            for o in out:
                if not o[0]:
                    misses.append((clan, date, meta[clan, date], o[5] + 0))
                if o[4] >= 3:
                    post[clan][0] += 1
                    post[clan][1] += o[0]
                    post[clan][2] += o[1]
    # Implementation check
    el = sum(t[0] for t in tot.values())
    iss = sum(t[1] for t in tot.values())
    hits = sum(t[2] for t in tot.values())
    n = sum(d[3] for v in per_clan.values() for d in v)
    O = sum(d[1] for v in per_clan.values() for d in v)
    E = sum(d[2] for v in per_clan.values() for d in v)
    ndates = sum(len(v) for v in per_clan.values())
    up = sum(1 for v in per_clan.values() for d in v if d[1] > d[2])
    dn = sum(1 for v in per_clan.values() for d in v if d[1] < d[2])
    print(f"TOTAL eligible {el}, within two {hits}/{iss}, matched {O}/{n} vs {float(E):.2f} "
          f"on {ndates} dates ({up} up, {ndates-up-dn} tied, {dn} down)")
    print("remaining [0,1,2,3+] pooled:", [sum(totrem[c][i] for c in totrem) for i in range(4)])
    for clan in sorted(tot, key=lambda c: -tot[c][0]):
        print(f"\n== {clan}: eligible {tot[clan][0]}, within two {tot[clan][2]}/{tot[clan][1]}, remaining {totrem[clan]}")
        dates = [(d[1], d[2], d[3]) for d in per_clan[clan]]
        if not dates:
            print("  no matched forecasts")
            continue
        nn, Oc, Ec, Dc, Dwo, u, t, dw, v = verdict(dates)
        qual = nn >= 15 and len(dates) >= 4
        print(f"  matched {Oc}/{nn} vs {float(Ec):.2f}  D {float(Dc):+.2f}  E/n {float(Ec/nn):.2f}  "
              f"dates {len(dates)} up/tied/down {u}/{t}/{dw}  D w/o best {float(Dwo):+.2f}  "
              f"qualifies {qual}  verdict {v if qual else 'descriptive'}")
        lodo = [float(Dc - (d[0] - d[1])) for d in dates]
        print(f"  leave-one-date-out D range {min(lodo):+.2f} .. {max(lodo):+.2f}")
        ry = defaultdict(lambda: [0, Fraction(0), 0])
        for d in per_clan[clan]:
            k = (d[4], d[5])
            ry[k][0] += d[1]
            ry[k][1] += d[2]
            ry[k][2] += d[3]
        for k, (o, e, m) in sorted(ry.items()):
            print(f"    region-year {k}: {o}/{m} vs {float(e):.2f}")
        for d in per_clan[clan]:
            print(f"    date {d[0]} {d[4]} {d[5]}: {d[1]}/{d[3]} vs {float(d[2]):.2f}")
        print(f"  exact-one {exact[clan][0]}/{nn} vs {float(exact[clan][1]):.2f}")
        p = post[clan]
        print(f"  post-hoc (>=1 peer with 3+ left): {p[1]}/{p[0]} vs {float(p[2]):.2f}")
    print("\nmatched misses (clan, date, region-year, clicks in the coda):", misses)
    # Bootstrap per qualifying clan (my own RNG use; exact bounds may differ)
    rng = random.Random(20261220)
    for clan in QUAL:
        dd = [float(d[1] - d[2]) for d in per_clan[clan]]
        bs = sorted(sum(rng.choice(dd) for _ in dd) for _ in range(10000))
        print(f"bootstrap {clan}: [{bs[249]:.2f}, {bs[9749]:.2f}]")
    # Heterogeneity permutation
    items = [(clan, d[1] - d[2], d[3]) for clan in QUAL for d in per_clan[clan]]

    def stat(labels):
        Dc = defaultdict(Fraction)
        nc = defaultdict(int)
        for lab, (_, dd, m) in zip(labels, items):
            Dc[lab] += dd
            nc[lab] += m
        return sum(Dc[c] ** 2 / nc[c] for c in Dc if nc[c])
    labs = [i[0] for i in items]
    s0 = stat(labs)
    rng = random.Random(20261220)
    ge = 0
    for _ in range(10000):
        perm = labs[:]
        rng.shuffle(perm)
        ge += stat(perm) >= s0 - Fraction(1, 10**9)
    print(f"heterogeneity stat {float(s0):.3f}, permutation p {ge/10000:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
