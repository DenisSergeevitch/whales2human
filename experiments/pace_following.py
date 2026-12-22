"""T-PRNUM. Does the wearer's next coda period follow another role's pace?

Plan: experiments/pace-following-plan.md (frozen before scoring).
Standard library only. Usage: python3 -I experiments/pace_following.py "$D" [--details] [--no-screen]

Post hoc (added after the first scoring, at review of #214): role-1 codas
credited to the wearer on two tags of the same day (equal click count, every
gap within 2 ms) are flagged on both tags before tags are selected, and any
event whose history, caller cue or target touches a flagged row is excluded
as `duplicate`. --no-screen reproduces the earlier, published version.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
REASONS = ["first", "prev_range", "no_next", "next_early", "next_far", "no_caller", "cue_range", "duplicate"]
DUP_TOL = 0.002  # seconds; same rule as the README duplicate note and overlap.py
FILES = {"S01": "S01/sperm-whale-dialogues.csv", "S05": "S05/Haifa_annotations.csv"}
SHUFFLES = 1000


def median(xs):
    """Median; averages the two central values for an even count."""
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return float("nan")
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def check(root, name):
    want = dict(reversed(l.split()) for l in
                Path(__file__).with_name("inputs.sha256").read_text().splitlines() if l.strip())
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != want[name]:
        raise SystemExit(f"checksum mismatch: {name}")


def gaps_of(r, keys):
    g = []
    for k in keys:
        v = r.get(k, "")
        g.append(0.0 if v in ("", "NaN", None) or math.isnan(float(v)) else float(v))
    while g and g[-1] == 0:
        g.pop()
    return g


def disputed(views):
    """Flag role-1 codas matched on another tag of the same day, on both sides.

    views: {(day, nClicks): [(row, tag, gaps)]} for every role-1 coda on every tag.
    """
    flagged, pairs = set(), 0
    for cs in views.values():
        for i, (ra, ta, ga) in enumerate(cs):
            for rb, tb, gb in cs[i+1:]:
                if ta != tb and all(abs(x - y) <= DUP_TOL for x, y in zip(ga, gb)):
                    flagged |= {ra, rb}
                    pairs += 1
    return flagged, pairs


def load(root):
    """Return units {(group, unit): [(row, role, start, end)]}, row counts and flagged S01 rows."""
    units, counts = defaultdict(list), Counter()
    views = defaultdict(list)
    tag_of = {}
    check(root, FILES["S01"])
    with (root / FILES["S01"]).open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if r["Whale"] == "1":
                n = int(r["nClicks"])
                views[tag[:3], n].append((i, tag, [float(r[f"ICI{k}"]) for k in range(1, n)]))
                tag_of[i] = tag
            if tag not in DEV:
                counts["S01 unused tag"] += 1
                continue
            g = gaps_of(r, [f"ICI{k}" for k in range(1, int(r["nClicks"]))])
            s = float(r["TsTo"])
            units["S01", tag, r["REC"]].append((i, int(r["Whale"]), s, s + sum(g)))
    check(root, FILES["S05"])
    with (root / FILES["S05"]).open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            g = gaps_of(r, [f"ICI{k}" for k in range(1, 40)])
            s = float(r["TfS"])
            units["S05", r["Recording"], r["Recording"]].append((i, int(r["SegmentWhale"]), s, s + sum(g)))
    for u in units.values():
        u.sort(key=lambda c: (c[2], c[0]))
    flagged, pairs = disputed(views)
    by_tag = Counter(tag_of[r] for r in flagged)
    return units, counts, (flagged, pairs, by_tag)


def events(calls, roles, counts, label, flagged=frozenset()):
    """Build events for B roles in one unit; count each B coda once."""
    out = []
    for b in roles:
        mine = [c for c in calls if c[1] == b]
        others = [c for c in calls if c[1] != b]
        for k, cur in enumerate(mine):
            tau = cur[3]
            reason = None
            if k == 0:
                reason = "first"
            else:
                P = cur[2] - mine[k-1][2]
                if not 0.5 <= P <= 30:
                    reason = "prev_range"
                elif k + 1 == len(mine):
                    reason = "no_next"
                elif mine[k+1][2] < tau:
                    reason = "next_early"
                elif mine[k+1][2] - cur[2] > 30:
                    reason = "next_far"
            if reason is None:
                done = [c for c in others if c[3] <= tau]
                recent = [c for c in done if c[3] > tau - 10]
                if not recent:
                    reason = "no_caller"
                else:
                    last = max(recent, key=lambda c: (c[3], c[2], -c[1]))
                    a = last[1]
                    mine_a = sorted((c for c in done if c[1] == a), key=lambda c: (c[3], c[2]))
                    if len(mine_a) < 2:
                        reason = "no_caller"
                    else:
                        Q = mine_a[-1][2] - mine_a[-2][2]
                        if not 0.5 <= Q <= 30:
                            reason = "cue_range"
            fut = [c for c in others if c[1] == a and c[2] > tau][:2] if reason is None else []
            if reason is None and flagged:
                touched = [mine[k-1], cur, mine[k+1], mine_a[-1], mine_a[-2]] + fut
                if any(c[0] in flagged for c in touched):
                    reason = "duplicate"
            counts[label, reason or "retained"] += 1
            if reason:
                continue
            T = mine[k+1][2] - cur[2]
            zf = None
            if len(fut) == 2 and 0.5 <= fut[1][2] - fut[0][2] <= 30:
                zf = math.log(fut[1][2] - fut[0][2])
            out.append(dict(row=cur[0], b=b, a=a, P=P, Q=Q, T=T, n=len(recent),
                            x=[math.log(P), math.log(1 + len(recent)), math.log(cur[3] - cur[2])],
                            z=math.log(Q), zf=zf, y=math.log(T)))
    return out


def solve(A, v):
    n = len(v)
    M = [row[:] + [v[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(X, y, lam=1.0):
    p, m = len(X[0]), len(X)
    mu = [sum(r[j] for r in X) / m for j in range(p)]
    sd = [math.sqrt(sum((r[j] - mu[j])**2 for r in X) / m) or 1.0 for j in range(p)]
    ybar = sum(y) / m
    S = [[(r[j] - mu[j]) / sd[j] for j in range(p)] for r in X]
    A = [[sum(s[i] * s[j] for s in S) + (lam if i == j else 0) for j in range(p)] for i in range(p)]
    beta = solve(A, [sum(s[i] * (t - ybar) for s, t in zip(S, y)) for i in range(p)])
    return lambda r: ybar + sum(b * (r[j] - mu[j]) / sd[j] for j, b in enumerate(beta)), beta


def mse(f, X, y):
    return sum((f(r) - t)**2 for r, t in zip(X, y)) / len(y)


def design(ev, cue="z", outcome="y"):
    return [e["x"] for e in ev], [e["x"] + [e[cue]] for e in ev], [e[outcome] for e in ev]


def lodo(by_date, cue="z", outcome="y"):
    rows = {}
    for d in by_date:
        train = [e for k, v in by_date.items() if k != d for e in v]
        test = by_date[d]
        Xb, Xu, y = design(train, cue, outcome)
        Tb, Tu, ty = design(test, cue, outcome)
        fb, _ = fit(Xb, y)
        fu, beta = fit(Xu, y)
        rows[d] = (len(test), mse(fb, Tb, ty), mse(fu, Tu, ty), beta[-1])
    return rows


def summary(rows):
    gains = [b - u for _, b, u, _ in rows.values()]
    return sum(gains) / len(gains), sum(g > 0 for g in gains), sum(r[3] > 0 for r in rows.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--no-screen", action="store_true",
                    help="earlier version: no cross-view duplicate screen")
    args = ap.parse_args()
    units, counts, (flagged, pairs, by_tag) = load(args.root)
    if args.no_screen:
        flagged = frozenset()
        print("== Duplicate screen OFF (earlier, published version)")
    else:
        print("== Duplicate screen (post hoc): role-1 codas with equal click count and every gap "
              f"within 2 ms on another tag of the same day")
        print(f"matching pairs {pairs}; flagged rows {len(flagged)}: "
              + ", ".join(f"{t} {n}" for t, n in sorted(by_tag.items())))
    dev, s05 = defaultdict(list), defaultdict(list)
    for (group, key, unit), calls in sorted(units.items()):
        if group == "S01":
            counts["S01 dev context only (not role 1)"] += sum(c[1] != 1 for c in calls)
            for e in events(calls, [1], counts, "S01", flagged):
                e["unit"] = unit
                dev[DEV[key]].append(e)
        else:
            for e in events(calls, sorted({c[1] for c in calls}), counts, "S05"):
                e["unit"] = unit
                s05[unit].append(e)

    print("== Reconciliation")
    s01_total = sum(1 for (g, *_), v in units.items() if g == "S01" for _ in v) + counts["S01 unused tag"]
    s01_b = sum(counts["S01", r] for r in REASONS + ["retained"])
    print(f"S01 rows {s01_total} = unused tags {counts['S01 unused tag']} + dev context only "
          f"{counts['S01 dev context only (not role 1)']} + dev role-1 codas {s01_b}")
    s05_total = sum(len(v) for (g, *_), v in units.items() if g == "S05")
    for lab, tot in (("S01", s01_b), ("S05", s05_total)):
        parts = " + ".join(f"{r} {counts[lab, r]}" for r in ["retained"] + REASONS)
        ok = tot == sum(counts[lab, r] for r in REASONS + ["retained"])
        print(f"{lab} B codas {tot} = {parts}  [{'reconciled' if ok else 'MISMATCH'}]")

    print("\n== Descriptive by date: median T/P when caller faster (Q<P) vs not (Q>=P)")
    for d, ev in dev.items():
        f = [e["T"] / e["P"] for e in ev if e["Q"] < e["P"]]
        s = [e["T"] / e["P"] for e in ev if e["Q"] >= e["P"]]
        print(f"{d} n={len(ev)} faster {len(f)} median {median(f):.3f} | not {len(s)} median {median(s):.3f}")

    print("\n== Leave one date out (MSE of ln T)")
    rows = lodo(dev)
    for d, (n, b, u, c) in rows.items():
        print(f"{d} n={n} base {b:.6f} update {u:.6f} gain {b-u:+.6f} z-coef {c:+.6f}")
    obs, pos, cpos = summary(rows)
    print(f"date-averaged gain {obs:+.6f}; positive dates {pos}/{len(dev)}; positive z-coef folds {cpos}/{len(dev)}")

    rng = random.Random(20261220)
    null = []
    for _ in range(SHUFFLES):
        shuf = defaultdict(list)
        for d, ev in dev.items():
            byu = defaultdict(list)
            for e in ev:
                byu[e["unit"]].append(e)
            for u, es in byu.items():
                zs = [e["z"] for e in es]
                rng.shuffle(zs)
                shuf[d].extend(dict(e, z=z) for e, z in zip(es, zs))
        null.append(summary(lodo(shuf))[0])
    null.sort()
    q95 = null[int(0.95 * SHUFFLES) - 1]
    ge = sum(g >= obs for g in null)
    print(f"within-REC shuffle: q95 {q95:+.6f}; {ge}/{SHUFFLES} shuffles >= observed")

    big = max(dev, key=lambda d: len(dev[d]))
    rest = {d: v for d, v in dev.items() if d != big}
    drop, dpos, _ = summary(lodo(rest))
    print(f"without {big} (refit on {len(rest)} dates): gain {drop:+.6f}; positive {dpos}/{len(rest)}")

    a = obs > 0 and obs > q95
    b = pos >= 5
    c = cpos >= 5
    dd = drop > 0
    print(f"criteria a {a} b {b} c {c} d {dd}")

    print("\n== Future-cue placebo (events with a future caller period)")
    sub = {d: [e for e in v if e["zf"] is not None] for d, v in dev.items()}
    sub = {d: v for d, v in sub.items() if len(v) >= 2}
    real = lodo(sub)
    plac = lodo(sub, cue="zf")
    print(f"events {sum(len(v) for v in sub.values())} on {len(sub)} dates; "
          f"real gain {summary(real)[0]:+.6f} ({summary(real)[1]}/{len(sub)} positive); "
          f"placebo gain {summary(plac)[0]:+.6f} ({summary(plac)[1]}/{len(sub)} positive)")

    print("\n== Power check: y' = y + 0.25 (z - ln P)")
    for ev in dev.values():
        for e in ev:
            e["yp"] = e["y"] + 0.25 * (e["z"] - e["x"][0])
    pw = summary(lodo(dev, outcome="yp"))
    print(f"injected gain {pw[0]:+.6f}; positive dates {pw[1]}/{len(dev)}; positive z-coef {pw[2]}/{len(dev)}")

    print("\n== S05 transfer (fit on all seven development dates)")
    alltrain = [e for v in dev.values() for e in v]
    Xb, Xu, y = design(alltrain)
    fb, _ = fit(Xb, y)
    fu, beta = fit(Xu, y)
    print(f"development-fit standardized z coefficient {beta[-1]:+.6f}")
    gains = []
    for u, ev in sorted(s05.items()):
        Tb, Tu, ty = design(ev)
        g = mse(fb, Tb, ty) - mse(fu, Tu, ty)
        flag = len(ev) >= 10
        if flag:
            gains.append(g)
        print(f"{u} n={len(ev)} gain {g:+.6f}{'' if flag else ' (under 10, not averaged)'}")
    s05_gain = sum(gains) / len(gains)
    print(f"S05 recording-averaged gain {s05_gain:+.6f}; positive {sum(g > 0 for g in gains)}/{len(gains)}")

    print("\n== Post hoc (exploratory): pooled median T/P split by Q<P, observed vs within-REC shuffles")
    def pooled(evs):
        f = [e["T"] / e["P"] for e in evs if e["Q"] < e["P"]]
        s = [e["T"] / e["P"] for e in evs if e["Q"] >= e["P"]]
        return median(f), median(s)
    allev = [e for v in dev.values() for e in v]
    of, os_ = pooled(allev)
    rng2 = random.Random(7)
    sims = []
    for _ in range(SHUFFLES):
        byu = defaultdict(list)
        for e in allev:
            byu[e["unit"]].append(e)
        sh = []
        for es in byu.values():
            qs = [e["Q"] for e in es]
            rng2.shuffle(qs)
            sh.extend(dict(e, Q=q) for e, q in zip(es, qs))
        f, s_ = pooled(sh)
        sims.append(s_ - f)
    print(f"observed faster {of:.3f} vs not {os_:.3f} (difference {os_-of:+.3f}); "
          f"shuffled difference median {median(sims):+.3f}, "
          f"{sum(x >= os_-of for x in sims)}/{SHUFFLES} shuffles at least as large")

    if not (a and b):
        verdict = "fails"
    elif not (c and dd) or s05_gain <= 0:
        verdict = "inconclusive"
    else:
        verdict = "supported"
    print(f"\nVERDICT: {verdict}")

    if args.details:
        print("\n== Development events: date,REC,row,caller,P,Q,T,n")
        for d, ev in dev.items():
            for e in ev:
                print(f"{d},{e['unit']},{e['row']},{e['a']},{e['P']:.4f},{e['Q']:.4f},{e['T']:.4f},{e['n']}")


if __name__ == "__main__":
    main()
