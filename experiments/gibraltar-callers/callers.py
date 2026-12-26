#!/usr/bin/env python3
"""Named callers of pilot whale groups off Gibraltar: do the tags share a clock, and what could a reply test detect?

python3 callers.py TABLE.csv --audit              counts, spans and the clock question. No call is compared in time across whales
python3 callers.py TABLE.csv --power              planted replies on random clock offsets
python3 callers.py TABLE.csv --score OFFSETS.csv  the frozen test. Needs the start of every tag (columns TAG, START, in seconds
                                                  on one clock per group), which is not public
Needs numpy.
"""
import argparse, collections, csv, hashlib, sys
import numpy as np

SHA = "57884b23407a81c279482d73fe985229b5359fc222a55c611649c31e0e5582b8"
REPLY = 10.0                       # a reply starts within this many seconds
NEAR, FAR = 60.0, 600.0            # clock shifts that keep minutes and break seconds
MIN = 20                           # calls a tag needs


def read(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("input differs from the pinned file")
    tags = collections.defaultdict(list)
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        tags[r["TAG"]].append((float(r["START_TIME"]), float(r["DURATION"]) if r["DURATION"] else 0.0, float(r["NL"]),
                               r["ANIMAL_TYPE"], r["DIVE_CONTEXT"]))
    return {t: sorted(v) for t, v in sorted(tags.items())}


def groups(tags, least=0):
    g = collections.defaultdict(list)
    for t, v in tags.items():
        if len(v) >= least:
            g[t[:8]].append(t)
    return {k: v for k, v in g.items() if len(v) > 1}


def answered(trains):
    """Calls after which another whale of the group starts to call within REPLY seconds, and the calls that count.
    A call counts only while another whale's train is running."""
    hit = n = 0
    for i, a in enumerate(trains):
        got = np.zeros(len(a), bool); on = np.zeros(len(a), bool)
        for j, b in enumerate(trains):
            if i != j:
                k = np.searchsorted(b, a, side="right")
                got |= (k < len(b)) & (np.append(b, np.inf)[k] - a <= REPLY)
                on |= (a >= b[0] - REPLY) & (a <= b[-1])
        hit += (got & on).sum(); n += on.sum()
    return hit, n


def test(sets, rng, draws):
    """Observed share against the same with every whale's clock moved by 1 to 10 minutes. sets: trains per group."""
    obs = [answered(s) for s in sets]
    null = np.empty((draws, len(sets)))
    for d in range(draws):
        for g, s in enumerate(sets):
            h, n = answered([a + rng.choice([-1, 1]) * rng.uniform(NEAR, FAR) * (i > 0) for i, a in enumerate(s)])
            null[d, g] = h / n * obs[g][1] if n else 0.0
    o, e = sum(h for h, _ in obs), null.sum(1)
    return o, sum(n for _, n in obs), e.mean(), (1 + (e >= o).sum()) / (draws + 1), [h / m if m else np.nan for (h, _), m in zip(obs, null.mean(0))]


def audit(tags):
    for g, names in groups(tags).items():
        print(g)
        for t in names:
            v = tags[t]
            print(f"  {t}  {v[0][3]:13} {len(v):4} calls, from {v[0][0]:6.0f} to {v[-1][0]:6.0f} s, "
                  f"{sum(x[4].startswith('Deep') for x in v):3} in deep dives")
    use = groups(tags, MIN)
    print(f"\n{sum(map(len, tags.values()))} calls, {len(tags)} tags, {len(groups(tags))} groups; with {MIN} calls or more: "
          f"{sum(map(len, use.values()))} tags, {len(use)} groups, {sum(len(tags[t]) for v in use.values() for t in v)} calls")
    first = [(g, min(v, key=lambda t: tags[t][0][0])) for g, v in groups(tags).items()]
    print("tag with the earliest first call: " + ", ".join(f"{t} at {tags[t][0][0]:.0f} s of {', '.join(x[-1] for x in groups(tags)[g])}"
                                                        for g, t in first))


def noise(tags):
    """If the times shared one clock, the noise at calls of two whales within a minute should agree."""
    print("\nnoise at the nearest calls of two whales, within 60 s if the times were on one clock")
    for g, v in groups(tags).items():
        x, y = [], []
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                ta, tb = (np.array([c[0] for c in tags[t]]) for t in (a, b))
                na, nb = (np.array([c[2] for c in tags[t]]) for t in (a, b))
                k = np.abs(tb[None] - ta[:, None]).argmin(1); near = np.abs(tb[k] - ta) <= 60
                if near.sum() >= 5:
                    x += list(na[near] - na[near].mean()); y += list(nb[k][near] - nb[k][near].mean())
        print(f"  {g}: " + (f"r {np.corrcoef(x, y)[0, 1]:+.2f}, {len(x)} pairs" if len(x) > 10 else "too few pairs"))


def power(tags):
    rng = np.random.default_rng(1)
    base = [[np.array([x[0] for x in tags[t]]) for t in v] for v in groups(tags, MIN).values()]
    for share in (0, .05, .1, .15, .2):
        ok = 0; ratio = []
        for _ in range(100):
            sets = []
            for s in base:
                mid = [np.median(a) + rng.uniform(-1800, 1800) for a in s]
                s = [a - m for a, m in zip(s, mid)]
                out = [list(a) for a in s]
                for i, a in enumerate(s):                      # a share of calls gets a reply: a call of another whale is moved there
                    for t in a[rng.random(len(a)) < share]:
                        j = rng.choice([k for k in range(len(s)) if k != i])
                        b = np.array(out[j]); near = np.abs(b - t).argmin()
                        if abs(b[near] - t) < 300:
                            out[j][near] = t + rng.uniform(.5, REPLY)
                sets.append([np.sort(a) for a in out])
            o, n, e, p, _ = test(sets, rng, 99)
            ok += p <= .05; ratio.append(o / e if e else np.nan)
        print(f"{share:.0%} of calls answered on purpose: found in {ok}%, median observed/expected {np.nanmedian(ratio):.2f}")


def score(tags, path):
    start = {r["TAG"]: float(r["START"]) for r in csv.DictReader(open(path, encoding="utf-8-sig"))}
    use = {g: [t for t in v if t in start] for g, v in groups(tags, MIN).items()}
    use = {g: v for g, v in use.items() if len(v) > 1}
    o, n, e, p, each = test([[np.array([x[0] for x in tags[t]]) + start[t] for t in v] for v in use.values()],
                            np.random.default_rng(20261226), 9999)
    print(f"{o} of {n} calls followed by another whale within {REPLY:.0f} s, {e:.1f} expected, ratio {o / e:.2f}, p {p:.4f}")
    print("  ".join(f"{g} {r:.2f}" for g, r in zip(use, each)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("table"); ap.add_argument("--audit", action="store_true"); ap.add_argument("--power", action="store_true")
    ap.add_argument("--score", metavar="OFFSETS")
    a = ap.parse_args(); d = read(a.table)
    if a.audit: audit(d), noise(d)
    elif a.power: power(d)
    elif a.score: score(d, a.score)
    else: sys.exit("choose --audit, --power or --score OFFSETS")
