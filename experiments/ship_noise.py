#!/usr/bin/env python3
"""Ship noise and the timing between two callers. Plan: ship-noise-plan.md.

Usage: python3 -I experiments/ship_noise.py RETAGGED.csv codasp_w_urn.csv [--details]
Standard library only. Exploratory: see the plan for data already examined.
"""
import csv
import hashlib
import random
import sys
from collections import defaultdict

SHA = {
    "retagged": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "noise": "7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a",
}
DATE = {"061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31",
        "091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10", "103": "2016-04-12",
        "106": "2014-04-16", "114": "2014-04-24", "115": "2016-04-24", "119": "2014-04-29",
        "133": "2016-05-12", "134": "2016-05-13"}
PLAN_TAGS = ("sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw106a sw114b "
             "sw115b sw119a sw134a").split()
SEED, SURROGATES, DRAWS = 82, 500, 9999


def read(path, key):
    data = open(path, "rb").read()
    if hashlib.sha256(data).hexdigest() != SHA[key]:
        sys.exit(f"{key}: SHA-256 differs from the plan")
    return list(csv.DictReader(data.decode("utf-8").splitlines()))


def load(retagged, noise):
    urn = {}
    for r in read(noise, "noise"):
        urn[int(r["codanum"])] = (int(r["URN"]), float(r["Duration"]))
    codas, joined = [], 0
    for r in read(retagged, "retagged"):
        num = int(float(r["codaNUM2018"]))
        label = None
        if num in urn:
            joined += 1
            if abs(urn[num][1] - float(r["Duration"])) > 1e-3:
                sys.exit(f"coda {num}: durations differ between the two tables")
            if urn[num][0] in (0, 1):
                label = urn[num][0]
        codas.append(dict(tag=r["Tag"], rec=r["REC"], t=float(r["TsTo"]), d=float(r["Duration"]),
                          who=r["Whale"], focal=r["Focal"] in ("1", "1.0"), urn=label))
    return codas, joined


def pick_tags(codas):
    """One tag per date: most labelled codas, ties to more rows."""
    labelled, rows = defaultdict(int), defaultdict(int)
    for c in codas:
        rows[c["tag"]] += 1
        labelled[c["tag"]] += c["urn"] is not None
    best = {}
    for tag in rows:
        if labelled[tag] and (tag[2:5] not in best or
                              (labelled[tag], rows[tag]) > (labelled[best[tag[2:5]]], rows[best[tag[2:5]]])):
            best[tag[2:5]] = tag
    return sorted(best.values())


def bouts(codas, tags, gap):
    by = defaultdict(list)
    for c in codas:
        if c["tag"] in tags:
            by[c["tag"], c["rec"]].append(c)
    out = []
    for (tag, rec), rows in by.items():
        rows.sort(key=lambda c: c["t"])
        cur = [rows[0]]
        for c in rows[1:]:
            if c["t"] - cur[-1]["t"] > gap:
                out.append(cur)
                cur = [c]
            else:
                cur.append(c)
        out.append(cur)
    out.sort(key=lambda b: (b[0]["tag"], b[0]["t"]))
    return out


def count(events, window):
    """events: (start, duration, label) sorted by start. Returns overlaps, turns."""
    ov = tt = 0
    for (t0, d0, w0), (t1, _, w1) in zip(events, events[1:]):
        if w0 != w1:
            lag = t1 - (t0 + d0)
            if lag < 0:
                ov += 1
            elif lag <= window:
                tt += 1
    return ov, tt


def surrogate(per_label, rng):
    events = []
    for who, (starts, durs) in per_label.items():
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        rng.shuffle(gaps)
        durs = durs[:]
        rng.shuffle(durs)
        t = starts[0]
        events.append((t, durs[0], who))
        for g, d in zip(gaps, durs[1:]):
            t += g
            events.append((t, d, who))
    events.sort()
    return events


def score_bouts(codas, tags, gap=60.0, window=2.0):
    rng = random.Random(SEED)
    scored, skipped = [], defaultdict(int)
    for b in bouts(codas, tags, gap):
        labels = {c["urn"] for c in b if c["urn"] is not None}
        who = {c["who"] for c in b}
        if len(b) < 6 or len(who) < 2:
            skipped["short or one label"] += 1
            continue
        if not labels:
            skipped["no noise label"] += 1
            continue
        if len(labels) == 2:
            skipped["both noise labels"] += 1
            continue
        events = [(c["t"], c["d"], c["who"]) for c in b]
        per = {}
        for w in sorted(who):  # a set's order changes between runs and would change the seeded draws
            mine = [c for c in b if c["who"] == w]
            per[w] = ([c["t"] for c in mine], [c["d"] for c in mine])
        ov, tt = count(events, window)
        eov = ett = 0
        for _ in range(SURROGATES):
            a, c = count(surrogate(per, rng), window)
            eov += a
            ett += c
        own_gaps = [y - x for s, _ in per.values() for x, y in zip(s, s[1:])]
        scored.append(dict(tag=b[0]["tag"], date=DATE[b[0]["tag"][2:5]], rec=b[0]["rec"], start=b[0]["t"],
                           noise=labels.pop(), n=len(b), pairs=len(b) - 1, who=len(who),
                           nonfocal=sum(not c["focal"] for c in b), dur=sum(c["d"] for c in b),
                           own_gap=sum(own_gaps), own_n=len(own_gaps),
                           ov=ov, tt=tt, eov=eov / SURROGATES, ett=ett / SURROGATES))
    return scored, dict(skipped)


def diffs(rows, labels=None):
    """Return (D_overlap, D_turn) or None if a condition is empty."""
    s = [[0.0] * 5 for _ in range(2)]
    for i, r in enumerate(rows):
        k = r["noise"] if labels is None else labels[i]
        for j, f in enumerate(("pairs", "ov", "eov", "tt", "ett")):
            s[k][j] += r[f]
    if not s[0][0] or not s[1][0]:
        return None
    ex = [((c[1] - c[2]) / c[0], (c[3] - c[4]) / c[0]) for c in s]
    return ex[1][0] - ex[0][0], ex[1][1] - ex[0][1]


def condition(rows, k):
    c = [r for r in rows if r["noise"] == k]
    p = sum(r["pairs"] for r in c)
    n = sum(r["n"] for r in c)
    return dict(bouts=len(c), dates=len({r["date"] for r in c}), codas=n, pairs=p,
                ov=sum(r["ov"] for r in c), tt=sum(r["tt"] for r in c),
                eov=sum(r["eov"] for r in c), ett=sum(r["ett"] for r in c),
                nonfocal=sum(r["nonfocal"] for r in c) / n if n else float("nan"),
                who=sum(r["who"] for r in c) / len(c) if c else float("nan"),
                dur=sum(r["dur"] for r in c) / n if n else float("nan"),
                own_gap=sum(r["own_gap"] for r in c) / max(1, sum(r["own_n"] for r in c)))


def rotation_tails(rows, group, observed, lowest=0):
    """Rotate the label sequence within each group (bouts in time order).

    lowest=0 draws every offset, zero included. lowest=1 is the plan's non-zero rule, which
    leaves out every joint rotation that keeps a date as observed and so understates the tail.
    """
    rng = random.Random(SEED + 1)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r[group]].append(i)
    hits = [0, 0, 0, 0]  # overlap low, overlap high, turn high, turn low
    for _ in range(DRAWS):
        labels = [r["noise"] for r in rows]
        for idx in groups.values():
            if len(idx) > 1:
                k = rng.randrange(lowest, len(idx))
                seq = [rows[i]["noise"] for i in idx]
                for j, i in enumerate(idx):
                    labels[i] = seq[(j + k) % len(idx)]
        d = diffs(rows, labels)
        if d is None:
            continue
        hits[0] += d[0] <= observed[0]
        hits[1] += d[0] >= observed[0]
        hits[2] += d[1] >= observed[1]
        hits[3] += d[1] <= observed[1]
    return [(1 + h) / (1 + DRAWS) for h in hits]


def bootstrap(rows):
    rng = random.Random(SEED + 2)
    by = defaultdict(list)
    for r in rows:
        by[r["date"]].append(r)
    dates = sorted(by)
    out = [[], []]
    for _ in range(DRAWS):
        d = diffs([r for k in rng.choices(dates, k=len(dates)) for r in by[k]])
        if d:
            out[0].append(d[0])
            out[1].append(d[1])
    q = lambda v, p: sorted(v)[int(p * (len(v) - 1))]
    return [(q(v, .025), q(v, .975)) for v in out], len(out[0])


def report(name, codas, tags, group="date", gap=60.0, window=2.0, full=False, details=False):
    rows, skipped = score_bouts(codas, tags, gap, window)
    d = diffs(rows)
    print(f"\n== {name}: gap {gap:g} s, turn window {window:g} s, {len(tags)} tags ==")
    if d is None:
        print("one condition is empty")
        return None
    cond = [condition(rows, k) for k in (0, 1)]
    for k, c in zip(("quiet", "noise"), cond):
        print(f"{k}: bouts {c['bouts']}, dates {c['dates']}, codas {c['codas']}, pairs {c['pairs']}, "
              f"overlaps {c['ov']} vs {c['eov']:.1f} expected (excess {(c['ov'] - c['eov']) / c['pairs']:+.4f}), "
              f"turns {c['tt']} vs {c['ett']:.1f} (excess {(c['tt'] - c['ett']) / c['pairs']:+.4f})")
    tails = rotation_tails(rows, group, d)
    planned = rotation_tails(rows, group, d, lowest=1)
    print(f"D_overlap {d[0]:+.4f}, tail in predicted direction (lower) {tails[0]:.4f}, opposite {tails[1]:.4f}; "
          f"as planned, non-zero offsets only: {planned[0]:.4f}, {planned[1]:.4f}")
    print(f"D_turn    {d[1]:+.4f}, tail in predicted direction (higher) {tails[2]:.4f}, opposite {tails[3]:.4f}; "
          f"as planned, non-zero offsets only: {planned[2]:.4f}, {planned[3]:.4f}")
    if not full:
        return None
    print("skipped bouts:", skipped)
    for k, c in zip(("quiet", "noise"), cond):
        print(f"coverage {k}: non-focal share {c['nonfocal']:.3f}, labels per bout {c['who']:.2f}, "
              f"codas per bout {c['codas'] / c['bouts']:.1f}, mean duration {c['dur']:.3f} s, "
              f"mean own start-to-start interval {c['own_gap']:.2f} s")
    ci, valid = bootstrap(rows)
    print(f"date bootstrap 95% ({valid} valid draws): D_overlap {ci[0][0]:+.4f} to {ci[0][1]:+.4f}, "
          f"D_turn {ci[1][0]:+.4f} to {ci[1][1]:+.4f}")
    dates = sorted({r["date"] for r in rows})
    both, loo = 0, []
    print("date, tag, quiet bouts/pairs, noise bouts/pairs, D_overlap, D_turn")
    for day in dates:
        mine = [r for r in rows if r["date"] == day]
        q, n = condition(mine, 0), condition(mine, 1)
        dd = diffs(mine)
        both += dd is not None
        print(f"{day}, {mine[0]['tag']}, {q['bouts']}/{q['pairs']}, {n['bouts']}/{n['pairs']}, "
              + (f"{dd[0]:+.4f}, {dd[1]:+.4f}" if dd else "one condition only"))
        rest = diffs([r for r in rows if r["date"] != day])
        if rest:
            loo.append(rest)
    print(f"dates with both conditions: {both}")
    print(f"leave one date out: D_overlap {min(x[0] for x in loo):+.4f} to {max(x[0] for x in loo):+.4f}, "
          f"D_turn {min(x[1] for x in loo):+.4f} to {max(x[1] for x in loo):+.4f}")
    enough = both >= 5 and min(c["pairs"] for c in cond) >= 150
    stable_ov = all(x[0] < 0 for x in loo) and d[0] < 0
    stable_tt = all(x[1] > 0 for x in loo) and d[1] > 0
    if not enough:
        verdict = "inconclusive (too few dates or pairs)"
    elif (tails[0] <= .025 and stable_ov) or (tails[2] <= .025 and stable_tt):
        verdict = "supported (exploratory)"
    elif (d[0] > 0 and tails[1] <= .025) or (d[1] < 0 and tails[3] <= .025):
        verdict = "against"
    else:
        verdict = "inconclusive"
    print("VERDICT:", verdict)
    if details:
        print("tag, rec, start s, label, codas, labels, overlaps, expected, turns, expected")
        for r in rows:
            print(f"{r['tag']}, {r['rec']}, {r['start']:.1f}, {'noise' if r['noise'] else 'quiet'}, {r['n']}, "
                  f"{r['who']}, {r['ov']}, {r['eov']:.2f}, {r['tt']}, {r['ett']:.2f}")
    return verdict


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    codas, joined = load(*args)
    tags = pick_tags(codas)
    print(f"rows {len(codas)}, joined to the noise table {joined}, "
          f"labelled 0/1 {sum(c['urn'] is not None for c in codas)}")
    print("one tag per date:", " ".join(tags))
    if tags != sorted(PLAN_TAGS):
        sys.exit("tag choice differs from the plan")
    report("PRIMARY", codas, tags, full=True, details="--details" in sys.argv)
    print("\nSensitivity, not used for the verdict")
    every = sorted({c["tag"] for c in codas if c["urn"] is not None})
    report("all tags, labels rotated within tag", codas, every, group="tag")
    report("turn window 1 s", codas, tags, window=1.0)
    report("turn window 3 s", codas, tags, window=3.0)
    report("bout gap 30 s", codas, tags, gap=30.0)
    report("bout gap 120 s", codas, tags, gap=120.0)


if __name__ == "__main__":
    main()
