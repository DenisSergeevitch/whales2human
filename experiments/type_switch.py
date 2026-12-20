"""Does one role's change of coda type predict the next role's change? See type-switch-plan.md."""
import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from itertools import product
from pathlib import Path

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
ALT = {"106a": "106b", "114b": "114a", "119b": "119a", "078a": "078b", "090b": "090a"}
LATER = dict(zip("091 097 100 115 133 134".split(),
                 "20150401 20150407 20150410 20160424 20160512 20160513".split()))
SHA = {"S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
FEATURES = ["b_prev_switch", "b_rate", "others_rate", "log_gap", "c_copies_pb", "pa_equals_pb"]


def read(root, name):
    path = Path(root) / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise SystemExit(f"checksum mismatch: {name}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Coda:
    def __init__(self, row, role, start, gaps):
        self.row, self.role, self.start, self.gaps = row, role, start, gaps
        self.n = len(gaps) + 1
        self.end = start + sum(gaps)
        self.ok = 3 <= self.n <= 12 and all(0.02 <= g <= 1.5 for g in gaps)


def ctype(c, secondary):
    if not secondary:
        return c.n
    g = sorted(c.gaps)
    med = g[len(g) // 2] if len(g) % 2 else (g[len(g) // 2 - 1] + g[len(g) // 2]) / 2
    big = max(c.gaps)
    return (c.n, "R" if big <= 1.5 * med else c.gaps.index(big) + 1)


def s01(root, tags):
    """tags: {tag: (group, date)}; returns {(group, date, rec): [Coda]}"""
    recs = defaultdict(list)
    for i, r in enumerate(read(root, "S01/sperm-whale-dialogues.csv")):
        tag = r["REC"][2:6]
        if tag not in tags:
            continue
        n = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
        recs[tags[tag] + (r["REC"],)].append(Coda(i + 2, r["Whale"], float(r["TsTo"]), gaps))
    return recs


def disputed_rows(root):
    """Post hoc cross-view screen (after review, not in the frozen plan), as in the T02
    latest-gap audit: a role-1 coda on one tag that has an equal-length (>= 2 clicks)
    role-1 coda with every gap within 2 ms on another tag of the same day is a disputed
    wearer credit. Both rows are flagged. All S01 tags are compared, whichever view is scored."""
    by_day = defaultdict(list)
    for i, r in enumerate(read(root, "S01/sperm-whale-dialogues.csv")):
        n = int(r["nClicks"])
        if r["Whale"] == "1" and n >= 2:
            by_day[r["REC"][2:5]].append((r["REC"][2:6], i + 2, n, [float(r[f"ICI{k}"]) for k in range(1, n)]))
    flagged, links = set(), []
    for day, rows in by_day.items():
        for x, y in ((x, y) for k, x in enumerate(rows) for y in rows[k + 1:]):
            if x[0] != y[0] and x[2] == y[2] and all(abs(g - h) <= 0.002 for g, h in zip(x[3], y[3])):
                flagged.update((x[1], y[1]))
                links.append((day, x[1], y[1]))
    return flagged, links


def later_tags(root):
    counts = defaultdict(int)
    for r in read(root, "S01/sperm-whale-dialogues.csv"):
        counts[r["REC"][2:6]] += 1
    out = {}
    for day, date in LATER.items():
        best = max((t for t in counts if t[:3] == day), key=lambda t: (counts[t], t))
        out[best] = ("later", date)
    return out


def haifa(root):
    recs = defaultdict(list)
    for i, r in enumerate(read(root, "S05/Haifa_annotations.csv")):
        gaps = [float(r[f"ICI{k}"]) for k in range(1, 40) if float(r[f"ICI{k}"]) > 0]
        recs[("haifa", "20230708", r["Recording"])].append(
            Coda(i + 2, r["SegmentWhale"], float(r["TfS"]), gaps))
    return recs


def rate(pairs, t0, t1, sec, cutoff):
    """Switch rate over pairs whose later coda starts in [t0, t1). Both codas must have
    ended by the availability cutoff (X_B start minus margin), so no unfinished coda counts."""
    s = [ctype(a, sec) != ctype(b, sec) for a, b in pairs
         if t0 <= b.start < t1 and max(a.end, b.end) <= cutoff]
    return (sum(s) + 0.5) / (len(s) + 1)


def opportunities(recs, secondary=False, margin=0.5, disputed=frozenset()):
    out, abst = [], defaultdict(int)
    for key, codas in sorted(recs.items()):
        codas.sort(key=lambda c: (c.start, c.row))
        by_role = defaultdict(list)
        for c in codas:
            by_role[c.role].append(c)
        pairs = {role: [(a, b) for a, b in zip(cs, cs[1:]) if a.ok and b.ok and b.start - a.start <= 30]
                 for role, cs in by_role.items()}
        for x in codas:
            if not x.ok:
                abst["X_B ineligible"] += 1
                continue
            mine = by_role[x.role]
            k = mine.index(x)
            if k == 0:
                abst["first coda of role"] += 1
                continue
            pb = mine[k - 1]
            if not pb.ok or x.start - pb.start > 30:
                abst["no P_B"] += 1
                continue
            prior = [c for c in codas if c.role != x.role and c.end <= x.start - margin]
            if not prior:
                abst["no cue"] += 1
                continue
            ca = max(prior, key=lambda c: (c.end, c.row))
            if not ca.ok or ca.start <= pb.end or x.start - ca.end > 10:
                abst["cue not between / late / ineligible"] += 1
                continue
            if any(c is not x and x.start - margin <= c.start < x.start for c in codas):
                abst["start inside margin"] += 1
                continue
            if any(o.n == ca.n and abs(o.start - ca.start) <= 1 and
                   all(abs(g - h) <= 0.003 for g, h in zip(o.gaps, ca.gaps)) for o in (pb, x)):
                abst["duplicate view"] += 1
                continue
            amine = by_role[ca.role]
            j = amine.index(ca)
            pa = amine[j - 1] if j else None
            if pa is None or not pa.ok or pa.end > ca.start or ca.start - pa.start > 30:
                abst["no P_A"] += 1
                continue
            bpp = mine[k - 2] if k >= 2 else None
            if any(c is not None and c.row in disputed for c in (bpp, pb, pa, ca, x)):
                abst["disputed role-1 credit (post hoc)"] += 1
                continue
            t = lambda c: ctype(c, secondary)
            bprev = (0.5 if bpp is None or not bpp.ok or pb.start - bpp.start > 30
                     else float(t(bpp) != t(pb)))
            others = [p for role, ps in pairs.items() if role != x.role for p in ps if p[1] is not ca]
            nxt = [c for c in amine[j + 1:] if c.start >= x.start]
            fut = None
            if nxt and nxt[0].ok and nxt[0].start - x.start <= 30:
                fut = float(t(nxt[0]) != t(ca))
            out.append(dict(
                group=key[0], date=key[1], rec=key[2], rows=(pb.row, ca.row, x.row),
                y=float(t(x) != t(pb)), cue=float(t(ca) != t(pa)), future=fut,
                f=[bprev, rate(pairs[x.role], x.start - 120, x.start, secondary, x.start - margin),
                   rate(others, ca.start - 120, ca.start, secondary, x.start - margin),
                   math.log(x.start - pb.start), float(t(ca) == t(pb)), float(t(pa) == t(pb))]))
    return out, abst


def inventory(recs, ops, abst, label):
    """Every source coda is a candidate X_B: it is either retained or excluded once."""
    total = sum(len(c) for c in recs.values())
    excl = sum(abst.values())
    print(f"[{label}] candidate codas {total} = retained {len(ops)} + excluded {excl}"
          f" ({'reconciled' if total == len(ops) + excl else 'MISMATCH'});"
          f" future placebo missing {sum(o['future'] is None for o in ops)}")
    print(f"[{label}] abstentions", dict(sorted(abst.items())))
    per = defaultdict(int)
    for key, c in recs.items():
        per[key[1]] += len(c)
    print(f"[{label}] candidate codas / retained by date:",
          ", ".join(f"{d} {per[d]}/{sum(o['date'] == d for o in ops)}" for d in sorted(per)))


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                q = m[r][i] / m[i][i]
                m[r] = [u - q * v for u, v in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def design(ops, cue):
    return [o["f"] + ([o[cue]] if cue else []) for o in ops]


def fit(x, y, lam=1.0):
    k = len(x[0])
    mu = [sum(r[j] for r in x) / len(x) for j in range(k)]
    sd = [math.sqrt(sum((r[j] - mu[j]) ** 2 for r in x) / len(x)) or 1.0 for j in range(k)]
    z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(k)] for r in x]
    w = [0.0] * (k + 1)
    for _ in range(50):
        p = [1 / (1 + math.exp(-sum(a * b for a, b in zip(w, r)))) for r in z]
        g = [sum((pi - yi) * r[j] for pi, yi, r in zip(p, y, z)) + (lam * w[j] if j else 0) for j in range(k + 1)]
        h = [[sum(pi * (1 - pi) * r[i] * r[j] for pi, r in zip(p, z)) + (lam if i == j and i else 0)
              for j in range(k + 1)] for i in range(k + 1)]
        step = solve(h, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return w, mu, sd


def predict(model, r):
    w, mu, sd = model
    s = w[0] + sum(wj * (v - m) / d for wj, v, m, d in zip(w[1:], r, mu, sd))
    return min(max(1 / (1 + math.exp(-s)), 1e-9), 1 - 1e-9)


def bits(p, y):
    return -math.log2(p if y else 1 - p)


def gains(train, test, cue):
    """per-opportunity log-loss gain (baseline - full) in bits."""
    y = [o["y"] for o in train]
    base, full = fit(design(train, None), y), fit(design(train, cue), y)
    return [bits(predict(base, o["f"]), o["y"]) - bits(predict(full, o["f"] + [o[cue]]), o["y"]) for o in test]


def lodo(ops, cue):
    dates = sorted({o["date"] for o in ops})
    return {d: gains([o for o in ops if o["date"] != d], [o for o in ops if o["date"] == d], cue) for d in dates}


def signflip(vals):
    obs = sum(vals) / len(vals)
    hits = sum(sum(s * v for s, v in zip(sg, vals)) / len(vals) >= obs - 1e-15
               for sg in product((1, -1), repeat=len(vals)))
    return hits / 2 ** len(vals)


def mh_logor(ops, cue="cue"):
    num = den = 0.0
    for rec in {o["rec"] for o in ops}:
        cell = [o for o in ops if o["rec"] == rec]
        n = len(cell)
        a = sum(o[cue] and o["y"] for o in cell)
        b = sum(o[cue] and not o["y"] for o in cell)
        c = sum((not o[cue]) and o["y"] for o in cell)
        d = n - a - b - c
        num += a * d / n
        den += b * c / n
    return math.log((num + 1e-9) / (den + 1e-9))


def rotation(ops):
    recs = defaultdict(list)
    for o in ops:
        recs[o["rec"]].append(o)
    obs = mh_logor(ops)
    tail = []
    for j in range(1, 200):
        rot = []
        for cell in recs.values():
            m, s = len(cell), (j * len(cell)) // 200
            rot += [dict(o, cue=cell[(i + s) % m]["cue"]) for i, o in enumerate(cell)]
        tail.append(mh_logor(rot) >= obs - 1e-12)
    return obs, sum(tail) / len(tail)


def describe(ops, label):
    print(f"[{label}] opportunities {len(ops)}")
    for d in sorted({o["date"] for o in ops}):
        cell = [o for o in ops if o["date"] == d]
        s1 = [o["y"] for o in cell if o["cue"]]
        s0 = [o["y"] for o in cell if not o["cue"]]
        print(f"  date {d} n={len(cell)} B switch after A switch {int(sum(s1))}/{len(s1)}"
              f" after A same {int(sum(s0))}/{len(s0)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--secondary", action="store_true")
    ap.add_argument("--margin", type=float, default=0.5)
    ap.add_argument("--alt", action="store_true", help="alternate tags on five development dates")
    ap.add_argument("--transfer", action="store_true", help="score S05 and the later S01 dates once")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--no-screen", action="store_true",
                    help="earlier version: skip the post hoc cross-view screen of role-1 credits")
    a = ap.parse_args()
    disputed = frozenset()
    if not a.no_screen:
        disputed, links = disputed_rows(a.root)
        per = defaultdict(int)
        for day, *_ in links:
            per[day] += 1
        print(f"[screen] post hoc cross-view screen: {len(links)} role-1 links touch {len(disputed)} rows;"
              " links by day", dict(sorted(per.items())))
    tags = {(ALT.get(t, t) if a.alt else t): ("dev", d) for t, d in DEV.items()}
    devrecs = s01(a.root, tags)
    dev, abst = opportunities(devrecs, a.secondary, a.margin, disputed)
    inventory(devrecs, dev, abst, "development")
    describe(dev, "development")
    for cue in ("cue", "future"):
        ops = [o for o in dev if o[cue] is not None]
        g = lodo(ops, cue)
        means = {d: sum(v) / len(v) for d, v in g.items() if v}
        dm = sum(means.values()) / len(means)
        big = max(g, key=lambda d: len(g[d]))
        rest = [means[d] for d in means if d != big]
        pos = sum(means[d] > 0 for d in means if len(g[d]) >= 10)
        n10 = sum(len(g[d]) >= 10 for d in means)
        print(f"{cue}: n={len(ops)} date-mean gain {dm:+.5f} bits; pooled {sum(map(sum, g.values())) / len(ops):+.5f};"
              f" positive {pos}/{n10} dates with >=10; sign-flip p {signflip(list(means.values())):.4f};"
              f" without largest date {big} {sum(rest) / len(rest):+.5f}")
        for d in sorted(means):
            print(f"  {cue} {d} n={len(g[d])} gain {means[d]:+.5f}")
    both = [o for o in dev if o["future"] is not None]
    gc, gf = lodo(both, "cue"), lodo(both, "future")
    print("same-denominator date-mean: cue {:+.5f} future {:+.5f} (n={})".format(
        sum(sum(v) / len(v) for v in gc.values()) / len(gc),
        sum(sum(v) / len(v) for v in gf.values()) / len(gf), len(both)))
    obs, tail = rotation(dev)
    print(f"MH log odds ratio {obs:+.4f}, rotation tail {tail:.3f}")
    if a.details:
        for o in dev:
            print("op", o["date"], o["rec"], *o["rows"], int(o["cue"]), o["future"], int(o["y"]),
                  *[round(v, 4) for v in o["f"]])
    if a.transfer:
        for label, recs in (("S05", haifa(a.root)), ("later S01", s01(a.root, later_tags(a.root)))):
            ops, ab = opportunities(recs, a.secondary, a.margin, disputed if label != "S05" else frozenset())
            inventory(recs, ops, ab, label)
            describe(ops, label)
            g = gains(dev, ops, "cue")
            per = defaultdict(list)
            for o, v in zip(ops, g):
                per[o["rec"] if label == "S05" else o["date"]].append(v)
            rng = random.Random(1)
            keys = sorted(per)
            boot = sorted(sum(sum(per[k]) for k in s) / sum(len(per[k]) for k in s)
                          for s in ([rng.choice(keys) for _ in keys] for _ in range(2000)))
            print(f"[{label}] pooled gain {sum(g) / len(g):+.5f} bits, 95% bootstrap over"
                  f" {len(keys)} groups {boot[49]:+.5f} to {boot[1949]:+.5f};"
                  f" positive groups {sum(sum(v) > 0 for v in per.values())}/{len(keys)}")
            obs, tail = rotation(ops)
            print(f"[{label}] MH log odds ratio {obs:+.4f}, rotation tail {tail:.3f}")
            # Post-hoc (not in the frozen plan): the future placebo's association on the same opportunities.
            both = [o for o in ops if o["future"] is not None]
            print(f"[{label}] post-hoc, n={len(both)}: MH log OR cue {mh_logor(both):+.4f},"
                  f" future placebo {mh_logor(both, 'future'):+.4f}")
            if a.details:
                for o, v in zip(ops, g):
                    print("op", o["date"], o["rec"], *o["rows"], int(o["cue"]), o["future"], int(o["y"]),
                          f"{v:+.4f}")


if __name__ == "__main__":
    main()
