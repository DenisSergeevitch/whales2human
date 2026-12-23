"""W02 by whale. Scorer for experiments/w02-whale-plan.md.

Groups the 45 W02 events (dive-events.csv) by the tag wearer's S19A `Name`
and tests the sound and movement forecasts with fast or descending labels
exchanged within each whale. Prints counts only. Writes nothing.

    python3 -I experiments/w02_whale.py --retag RETAG.csv [--drop-disputed]
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DISPUTED = {"2100", "2152"}  # voice marker audit, see discoveries/dive.md
SEED, DRAWS = 20261221, 10000


def wearers(path, tags):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("S19A checksum mismatch")
    names, idns = defaultdict(set), defaultdict(set)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] in tags:
                names[r["Tag"]].add(r["Name"].strip())
                if r["IDN"].strip() not in ("", "0"):
                    idns[r["Tag"]].add(r["IDN"].strip())
    out = {}
    for t in sorted(tags):
        if len(names[t]) != 1 or "" in names[t]:
            raise SystemExit(f"{t}: wearer name not unique: {names[t]}")
        out[t] = (names[t].pop(), "/".join(sorted(idns[t])) or "-")
    return out


def ways(group, label):
    """Exact distribution of hits when `label` is exchanged within the group."""
    n = len(group)
    k = sum(r[label] for r in group)
    a = sum(r["away"] for r in group)
    w = Counter()
    for both in range(max(0, a + k - n), min(k, a) + 1):
        w[n - k - a + 2 * both] += comb(a, both) * comb(n - a, k - both)
    return w


def null(groups, label):
    dist = Counter({0: 1})
    for g in groups:
        new = Counter()
        for x, cx in dist.items():
            for y, cy in ways(g, label).items():
                new[x + y] += cx * cy
        dist = new
    return dist


def summary(rows, by, label):
    groups = list(by.values())
    dist = null(groups, label)
    tot = sum(dist.values())
    exp = sum(k * v for k, v in dist.items()) / tot
    obs = sum(r[label] == r["away"] for r in rows)
    p = sum(v for k, v in dist.items() if k >= obs) / tot
    return obs, exp, p


def group(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r)
    return dict(g)


def diff(rows):
    f = [r["away"] for r in rows if r["fast"] == 1]
    s = [r["away"] for r in rows if r["fast"] == 0]
    if not f or not s:
        return None
    return sum(f) / len(f) - sum(s) / len(s)


def spearman(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / (sxx * syy) ** 0.5 if sxx and syy else float("nan")


def run(rows, label_note):
    by = group(rows, "whale")
    print(f"\n== {label_note}: {len(rows)} events, {len(group(rows, 'tag'))} tags, "
          f"{len(group(rows, 'date'))} dates, {len(by)} whales")
    print("whale       IDN    tags                 dates  n fast  away|fast away|slow  sound hits/exp  movement hits/exp")
    informative, below = [], []
    for w in sorted(by, key=lambda k: (-len(by[k]), k)):
        g = by[w]
        nf = sum(r["fast"] for r in g)
        af = sum(r["away"] for r in g if r["fast"])
        aslow = sum(r["away"] for r in g if not r["fast"])
        so, se, _ = summary(g, {w: g}, "fast")
        mo, me, _ = summary(g, {w: g}, "descending")
        tags = ",".join(sorted({r["tag"] for r in g}))
        print(f"{w:<11} {g[0]['idn']:<6} {tags:<20} {len(group(g, 'date')):>5} {len(g):>2} {nf:>4}  "
              f"{af:>3}/{nf:<3}    {aslow:>3}/{len(g) - nf:<3}   {so:>3}/{se:6.2f}      {mo:>3}/{me:6.2f}")
        if 0 < nf < len(g):
            informative.append(w)
            if so < se - 1e-9:
                below.append(w)
    for label, name in (("fast", "sound"), ("descending", "movement")):
        o, e, p = summary(rows, group(rows, "tag"), label)
        print(f"{name}: within-tag null  hits {o}, expected {e:.2f}, exact p {p:.2e}")
        o, e, p = summary(rows, by, label)
        print(f"{name}: within-whale null hits {o}, expected {e:.2f}, exact p {p:.2e}")
    print(f"informative whales (fast and slower): {len(informative)} {informative}")
    print(f"informative whales with sound hits below expected: {below or 'none'}")
    worst = (0, None)
    print("leave one whale out (sound | movement):")
    for w in sorted(by):
        rest = [r for r in rows if r["whale"] != w]
        o, e, p = summary(rest, group(rest, "whale"), "fast")
        mo, me, mp = summary(rest, group(rest, "whale"), "descending")
        print(f"  without {w:<10} ({len(by[w]):>2}): sound {o}/{e:.2f} p {p:.2e} | movement {mo}/{me:.2f} p {mp:.2e}")
        if p > worst[0]:
            worst = (p, w)
    print(f"largest leave-one-out p (sound): {worst[0]:.2e} without {worst[1]}")
    multi = [w for w in by if len(by[w]) >= 2]
    fx = [sum(r["fast"] for r in by[w]) / len(by[w]) for w in multi]
    ay = [sum(r["away"] for r in by[w]) / len(by[w]) for w in multi]
    print(f"between whales (n>=2, {len(multi)} whales): Spearman(fast share, away share) {spearman(fx, ay):.3f}")
    rng = random.Random(SEED)
    names = sorted(by)
    vals = []
    for _ in range(DRAWS):
        pick = [r for _ in names for r in by[rng.choice(names)]]
        d = diff(pick)
        if d is not None:
            vals.append(d)
    vals.sort()
    lo, hi = vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]
    print(f"P(away|fast) - P(away|slower) = {diff(rows):.3f}; whale bootstrap 95% {lo:.3f} to {hi:.3f} "
          f"({len(vals)}/{DRAWS} draws with both kinds)")
    ok = summary(rows, by, "fast")[2] <= 0.01
    if not ok:
        v = "NO WITHIN-WHALE SUPPORT"
    elif len(informative) >= 4 and not below and worst[0] <= 0.05:
        v = "SPREAD OVER WHALES"
    else:
        v = "CARRIED BY FEW WHALES"
    print(f"VERDICT ({label_note}): {v}")
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--drop-disputed", action="store_true", help="sensitivity without rows 2100 and 2152")
    a = ap.parse_args()
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for k in ("fast", "descending", "away"):
            r[k] = int(r[k])
    who = wearers(a.retag, {r["tag"] for r in rows})
    for r in rows:
        r["whale"], r["idn"] = who[r["tag"]]
    print("S19A checksum OK. Wearer per tag:", ", ".join(f"{t}={n}" for t, (n, _) in sorted(who.items())))
    run(rows, "all 45 W02 events")
    if a.drop_disputed:
        run([r for r in rows if r["dialogue_row"] not in DISPUTED], "without rows 2100 and 2152")


if __name__ == "__main__":
    main()
