"""NEW. Does another whale start a coda while one is still clicking?

Implements experiments/coda-overlap-plan.md. Standard library only.
Usage: python3 -I experiments/coda_overlap.py path/to/sperm-whale-dialogues.csv
"""
import csv
from bisect import bisect_left, bisect_right
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DEV = {"2014-04-16", "2014-04-24", "2014-04-29",
       "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
DRAWS = 1000
WINDOWS = ("pre", "in", "post")


def load(path):
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA:
            raise SystemExit("Checksum mismatch for S01 dialogues")
    codas, mismatch = [], 0
    with open(path, newline="", encoding="utf-8") as f:
        for row_no, r in enumerate(csv.DictReader(f), start=2):
            icis = [float(r[f"ICI{k}"]) for k in range(1, 29) if float(r[f"ICI{k}"]) > 0]
            span = sum(icis)
            if abs(span - float(r["Duration"])) > 0.002:
                mismatch += 1
            tag = r["REC"][2:6]
            year = "14" if tag[:3] in ("106", "114", "119") else "15"
            day = datetime.strptime(year + tag[:3], "%y%j").date().isoformat()
            codas.append(dict(row=row_no, rec=r["REC"], tag=tag, day=day,
                              role=int(r["Whale"]), t0=float(r["TsTo"]),
                              d=span, icis=icis))
    return codas, mismatch


def choose_views(codas):
    per = Counter((c["day"], c["tag"]) for c in codas)
    days = defaultdict(list)
    for (day, tag), n in per.items():
        days[day].append((-n, tag))
    primary, alternate = {}, {}
    for day, opts in days.items():
        opts.sort()
        primary[day] = opts[0][1]
        if len(opts) > 1:
            alternate[day] = opts[1][1]
    return primary, alternate


def is_copy(b, a):
    return (abs(b["t0"] - a["t0"]) <= 1.0 and len(b["icis"]) == len(a["icis"])
            and all(abs(x - y) <= 0.002 for x, y in zip(b["icis"], a["icis"])))


def build(codas, views):
    """Return per-REC structures: roles -> codas, list of ordered pairs, copies dropped."""
    recs = defaultdict(lambda: defaultdict(list))
    for c in codas:
        if views.get(c["day"]) == c["tag"]:
            recs[c["rec"]][c["role"]].append(c)
    out, dropped = [], 0
    for rec, roles in sorted(recs.items()):
        starts = [c["t0"] for cs in roles.values() for c in cs]
        ends = [c["t0"] + c["d"] for cs in roles.values() for c in cs]
        lo, hi = min(starts), max(ends)
        pairs = []
        for a in sorted(roles):
            for b in sorted(roles):
                if a == b:
                    continue
                kept = [x for x in roles[b] if not any(is_copy(x, y) for y in roles[a])]
                dropped += len(roles[b]) - len(kept)
                if kept:
                    pairs.append((a, b, roles[a], kept))
        if pairs:
            out.append(dict(rec=rec, day=roles[next(iter(roles))][0]["day"],
                            lo=lo, span=hi - lo, pairs=pairs))
    return out, dropped


def window_counts(a_codas, b_onsets):
    bs = sorted(b_onsets)
    n = dict.fromkeys(WINDOWS, 0)
    for a in a_codas:
        a0, d = a["t0"], a["d"]
        a1 = a0 + d
        n["pre"] += bisect_left(bs, a0) - bisect_left(bs, a0 - d)
        n["in"] += bisect_left(bs, a1) - bisect_right(bs, a0)
        n["post"] += bisect_left(bs, a1 + d) - bisect_left(bs, a1)
    return n


def latencies(a_codas, b_onsets):
    """(d, latency) for A codas whose first later B onset is within 6 s, no A onset between."""
    a_starts = sorted(x["t0"] for x in a_codas)
    bs = sorted(b_onsets)
    out = []
    for a in a_codas:
        k = bisect_right(bs, a["t0"])
        if k == len(bs) or bs[k] - a["t0"] > 6:
            continue
        b0 = bs[k]
        if bisect_left(a_starts, b0) - bisect_right(a_starts, a["t0"]) > 0:
            continue
        out.append((a["d"], b0 - a["t0"]))
    return out


def slope(points):
    if len(points) < 3:
        return float("nan")
    mx = sum(x for x, _ in points) / len(points)
    my = sum(y for _, y in points) / len(points)
    sxx = sum((x - mx) ** 2 for x, _ in points)
    return sum((x - mx) * (y - my) for x, y in points) / sxx if sxx else float("nan")


def rotate(onsets, lo, span, shift):
    return [lo + ((t - lo + shift) % span) for t in onsets]


def keyed(pair):
    a, b, _, _ = pair
    return "wearer" if 1 in (a, b) else "other"


def run(recs, label):
    """Observed and null counts by (day, group, window); latency slope and null."""
    obs = defaultdict(int)
    lat = []
    for r in recs:
        for p in r["pairs"]:
            n = window_counts(p[2], [x["t0"] for x in p[3]])
            for w in WINDOWS:
                obs[(r["day"], keyed(p), w)] += n[w]
            lat += latencies(p[2], [x["t0"] for x in p[3]])
    rng = random.Random(0)
    null = []
    null_slopes = []
    for _ in range(DRAWS):
        draw = defaultdict(int)
        dl = []
        for r in recs:
            shifts = {}
            for p in r["pairs"]:
                b = p[1]
                if b not in shifts:
                    shifts[b] = rng.uniform(0, r["span"])
                onsets = rotate([x["t0"] for x in p[3]], r["lo"], r["span"], shifts[b])
                n = window_counts(p[2], onsets)
                for w in WINDOWS:
                    draw[(r["day"], keyed(p), w)] += n[w]
                dl += latencies(p[2], onsets)
        null.append(draw)
        null_slopes.append(slope(dl))
    return obs, null, lat, null_slopes


def total(table, days, groups, w):
    return sum(table.get((d, g, w), 0) for d in days for g in groups)


def summarize(obs, null, days, groups, w):
    o = total(obs, days, groups, w)
    ts = [total(n, days, groups, w) for n in null]
    e = sum(ts) / len(ts)
    p = (1 + sum(abs(t - e) >= abs(o - e) for t in ts)) / (len(ts) + 1)
    return o, e, p


def ratio(o, e):
    return o / e if e else float("nan")


def report(recs, label, dropped):
    days = sorted({r["day"] for r in recs})
    groups = ("wearer", "other")
    obs, null, lat, null_slopes = run(recs, label)
    n_pairs = sum(len(r["pairs"]) for r in recs)
    n_a = sum(len(p[2]) for r in recs for p in r["pairs"])
    print(f"\n== {label}: {len(days)} dates, {len(recs)} RECs with pairs, {n_pairs} ordered pairs, "
          f"{n_a} A-coda/pair combinations, {dropped} B codas dropped as likely copies")
    print(f"{'date':<11} " + " ".join(f"{w:>17}" for w in WINDOWS) + "   IN O/E")
    eligible = []
    for d in days:
        cells = [summarize(obs, null, [d], groups, w) for w in WINDOWS]
        print(f"{d:<11} " + " ".join(f"{o:>6} vs {e:>7.2f}" for o, e, _ in cells)
              + f"   {ratio(cells[1][0], cells[1][1]):.3f}")
        if cells[1][1] >= 5:
            eligible.append(ratio(cells[1][0], cells[1][1]))
    pooled = {w: summarize(obs, null, days, groups, w) for w in WINDOWS}
    for w in WINDOWS:
        o, e, p = pooled[w]
        print(f"pooled {w:<5} O={o} E={e:.2f} O/E={ratio(o, e):.3f} p={p:.4f}")
    below = sum(x < 1 for x in eligible)
    above = sum(x > 1 for x in eligible)
    print(f"dates with E_in>=5: {len(eligible)}; below 1: {below}; above 1: {above}")
    for g in groups:
        o, e, p = summarize(obs, null, days, [g], "in")
        print(f"H2 {g:<6} pairs IN O={o} E={e:.2f} O/E={ratio(o, e):.3f} p={p:.4f}")
    s = slope(lat)
    ns = sorted(x for x in null_slopes if x == x)
    lo, hi = ns[int(0.025 * len(ns))], ns[int(0.975 * len(ns)) - 1]
    print(f"H3 slope of B latency on A duration: {s:.3f} (n={len(lat)}); "
          f"null mean {sum(ns)/len(ns):.3f}, 2.5-97.5% [{lo:.3f}, {hi:.3f}]")
    if len(days) > 2:
        dels = []
        for d in days:
            rest = [x for x in days if x != d]
            o, e, _ = summarize(obs, null, rest, groups, "in")
            dels.append(f"{d}:{ratio(o, e):.3f}")
        print("IN O/E with one date deleted: " + " ".join(dels))
    return pooled, below, above, len(eligible)


def verdict(pooled, below, above, n_elig, confirm):
    o, e, p = pooled["in"]
    r = ratio(o, e)
    post = ratio(*pooled["post"][:2])
    if not confirm:
        if r <= 0.80 and p <= 0.01 and below >= 5 and post > r:
            return "turn-taking candidate"
        if r >= 1.25 and p <= 0.01 and above >= 5:
            return "chorus candidate"
        return "no reliable departure"
    if r < 0.90 and p <= 0.05 and below >= 4:
        return "deficit confirmed"
    if r > 1.10 and p <= 0.05 and above >= 4:
        return "excess confirmed"
    return "not confirmed"


def main(path):
    codas, mismatch = load(path)
    primary, alternate = choose_views(codas)
    print(f"{len(codas)} codas; {mismatch} with |sum ICI - Duration| > 2 ms")
    print("Primary views: " + ", ".join(f"{d} sw{t}" for d, t in sorted(primary.items())))
    for name, keep in (("Development", DEV), ("Later dates", None)):
        views = {d: t for d, t in primary.items() if (d in DEV) == (keep is not None)}
        recs, dropped = build(codas, views)
        res = report(recs, name + " primary view", dropped)
        print("Decision:", verdict(*res, confirm=keep is None))
    alt_dev = {d: t for d, t in alternate.items() if d in DEV}
    recs, dropped = build(codas, alt_dev)
    report(recs, "Development alternate view (multi-tag dates only)", dropped)


if __name__ == "__main__":
    main(sys.argv[1])
