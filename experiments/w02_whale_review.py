"""Post hoc after review (not in the frozen plan). Standalone: does not import
the scorer.

The reviewer noted that exchanging labels within a whale is looser than the
published within-tag null (it pools FORK's three days), and that the frozen
leave-one-out never removes both carrying whales. This prints:

1. per-whale exact p by brute-force enumeration (recount of the post hoc values);
2. the published within-tag null (each tag is one whale on one day), overall,
   without FORK and PINCHY together, and without FORK, ATWOOD and PINCHY;
3. a bootstrap resampling dates (all whales of a date together);
4. the between-whale Spearman correlation the plan asked for.

    python3 -I experiments/w02_whale_review.py --retag RETAG.csv
"""
import argparse
import csv
import hashlib
import random
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(retag):
    assert hashlib.sha256(Path(retag).read_bytes()).hexdigest() == \
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    name = {}
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            name.setdefault(r["Tag"], set()).add(r["Name"])
    ev = list(csv.DictReader(open(HERE / "dive-events.csv", newline="", encoding="utf-8")))
    for e in ev:
        (e["whale"],) = name[e["tag"]]
        for k in ("fast", "descending", "away"):
            e[k] = int(e[k])
    return ev


def enum(group, lab):
    n, k = len(group), sum(e[lab] for e in group)
    d = {}
    for pos in combinations(range(n), k):
        h = sum((i in pos) == bool(e["away"]) for i, e in enumerate(group))
        d[h] = d.get(h, 0) + 1
    return d


def test(ev, key, lab):
    blocks = {}
    for e in ev:
        blocks.setdefault(e[key], []).append(e)
    tot = {0: 1}
    for g in blocks.values():
        d = enum(g, lab)
        tot = _conv(tot, d)
    s = sum(tot.values())
    obs = sum(e[lab] == e["away"] for e in ev)
    return obs, sum(h * c for h, c in tot.items()) / s, sum(c for h, c in tot.items() if h >= obs) / s


def _conv(a, b):
    out = {}
    for x, cx in a.items():
        for y, cy in b.items():
            out[x + y] = out.get(x + y, 0) + cx * cy
    return out


def ranks(v):
    s = sorted(v)
    return [sum(i for i, x in enumerate(s) if x == y) / s.count(y) for y in v]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ev = load(ap.parse_args().retag)
    print("1. per-whale exact p (enumeration), informative whales only")
    for w in sorted({e["whale"] for e in ev}):
        g = [e for e in ev if e["whale"] == w]
        if 0 < sum(e["fast"] for e in g) < len(g):
            o, x, p = test(g, "whale", "fast")
            mo, mx, mp = test(g, "whale", "descending")
            print(f"   {w:<8} n {len(g):>2}: sound {o}/{x:.2f} p {p:.3f} | movement {mo}/{mx:.2f} p {mp:.3f}")
    print("2. within-tag null (labels exchanged within each tag = one whale on one day)")
    for label, drop in (("all", ()), ("without FORK, PINCHY", ("FORK", "PINCHY")),
                        ("without FORK, ATWOOD, PINCHY", ("FORK", "ATWOOD", "PINCHY"))):
        sub = [e for e in ev if e["whale"] not in drop]
        for lab in ("fast", "descending"):
            o, x, p = test(sub, "tag", lab)
            print(f"   {label:<29} ({len(sub):>2} trips, {len({e['whale'] for e in sub}):>2} whales, "
                  f"{len({e['date'] for e in sub})} dates) {lab:<10}: {o}/{x:.2f} p {p:.4f}")
    print("3. date bootstrap of P(away|fast) - P(away|slower), 10,000 draws, seed 20261221")
    dates = sorted({e["date"] for e in ev})
    rng = random.Random(20261221)
    vals = []
    for _ in range(10000):
        pick = [e for d in (rng.choice(dates) for _ in dates) for e in ev if e["date"] == d]
        f = [e["away"] for e in pick if e["fast"]]
        s = [e["away"] for e in pick if not e["fast"]]
        if f and s:
            vals.append(sum(f) / len(f) - sum(s) / len(s))
    vals.sort()
    print(f"   {len(vals)} usable draws, 95% {vals[int(.025 * len(vals))]:.3f} to {vals[int(.975 * len(vals)) - 1]:.3f}")
    print("4. between whales with >= 2 trips: share fast vs share away")
    ws = [w for w in sorted({e["whale"] for e in ev}) if sum(e["whale"] == w for e in ev) >= 2]
    fx, ay = [], []
    for w in ws:
        g = [e for e in ev if e["whale"] == w]
        fx.append(sum(e["fast"] for e in g) / len(g))
        ay.append(sum(e["away"] for e in g) / len(g))
        print(f"   {w:<8} fast {fx[-1]:.2f} away {ay[-1]:.2f}")
    rx, ry = ranks(fx), ranks(ay)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    print(f"   Spearman {num / den:.3f} over {len(ws)} whales")


if __name__ == "__main__":
    main()
