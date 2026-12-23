"""Reanalysis of coda-duration matching across whales in S01 dialogues.

Question: do two whales that OVERLAP match coda durations more closely than
time-matched cross-role pairs that do not overlap?  Published rubato claim
(Sharma et al. 2024, Nat. Commun.) contrasted overlapping pairs with all
same-type non-overlapping pairs from the whole archive; here we use a nearby
same-session control.

Conventions fixed in review (2026-12-22):
- B must start STRICTLY later than A (b["start"] > a["start"]). Exact ties in
  the published 0.1 ms resolution are dropped and counted.
- A coda credited to role 1 on two tags of the same day, with the same click
  count and every gap within 2 ms (any clock), is a disputed focal credit
  (method of T-12's review correction). Both rows are flagged and any pair
  touching a flagged row is dropped.
- Uncertainty is grouped by DATE: tags on one date are views of the same
  exchange, so the bootstrap resamples dates, not pairs or tags.

Inputs: original S01 sperm-whale-dialogues.csv (checked by SHA-256).
No downloads, no third-party packages.
"""
import argparse
import csv
import hashlib
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

# The seven development dates, as used in experiments/closing.py.
DEV = {
    "sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b",
    "sw061b", "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b",
}

# Deployment date of every S01 tag used here (S19A Date column; the corrected
# map in listener_ceiling_review.py). Two tags on one date hear one exchange.
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24",
    "sw114b": "2014-04-24", "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
    "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
    "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07", "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24", "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}

# Median normalised gap vector of five-click codas on the development dates.
# Shape 0.346, 0.330, 0.166, 0.158 (sum 1) is the dominant "regular" 5-click coda.
SHAPE = (0.346, 0.330, 0.166, 0.158)
SHAPE_TOL = 0.06
HORIZON = 10.0   # B must start no later than 10 s after A's start
NEAR = 3.0       # non-overlap close control: B starts within 3 s of A's end
DUP_GAP = 0.002  # same click count and every gap within 2 ms: one disputed credit
FOCAL = "1"      # local role of the tag wearer


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != HASH:
        raise SystemExit(f"{path} differs from the S01 release")
    calls = []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        # Row numbers count the header as row one, as elsewhere in the project.
        for row_no, row in enumerate(csv.DictReader(fh), start=2):
            n = int(row["nClicks"])
            g = [float(row[f"ICI{i}"]) for i in range(1, n)]
            start = float(row["TsTo"])
            calls.append({
                "tag": row["REC"][:6], "role": row["Whale"], "row": row_no,
                "start": start, "end": start + sum(g),
                "dur": sum(g), "n": n, "gaps": g,
            })
    calls.sort(key=lambda c: (c["tag"], c["start"], c["role"]))
    prev = {}
    for c in calls:
        key = (c["tag"], c["role"])
        c["prev"] = prev.get(key)
        prev[key] = c["dur"]
    return calls


def is_target(c):
    if c["n"] != 5:
        return False
    total = sum(c["gaps"])
    v = [g / total for g in c["gaps"]]
    return sum((a - b) ** 2 for a, b in zip(v, SHAPE)) ** 0.5 < SHAPE_TOL


def disputed_rows(calls):
    """Codas credited to role 1 on two tags of the same date.

    Same click count and every gap within 2 ms on any clock. Both rows are
    flagged, because either credit may be wrong (method of T-12's review
    correction applied to local roles). Returns the set of flagged row numbers.
    """
    by_day = defaultdict(list)
    for c in calls:
        if c["role"] == FOCAL:
            by_day[DATES[c["tag"]]].append(c)
    flagged = set()
    for items in by_day.values():
        for i, c in enumerate(items):
            for d in items[i + 1:]:
                if c["tag"] == d["tag"] or c["n"] != d["n"]:
                    continue
                if all(abs(x - y) < DUP_GAP for x, y in zip(c["gaps"], d["gaps"])):
                    flagged.update((c["row"], d["row"]))
    return flagged


def pairs_for_tag(cs, disputed=frozenset()):
    """Cross-role pairs: for each A, same-type B of another role starting
    strictly later and no later than HORIZON after A's start.

    Exact ties in the published start times are dropped; pairs touching a
    disputed focal credit are dropped. Returns (pairs, n_ties, n_disputed).
    """
    out, ties, hidden = [], 0, 0
    ts = [c for c in cs if is_target(c)]
    for i, a in enumerate(ts):
        for b in ts[i + 1:]:
            if b["start"] > a["start"] + HORIZON:
                break
            if b["role"] == a["role"]:
                continue
            if b["start"] == a["start"]:
                ties += 1
                continue
            if b["start"] < a["start"]:
                continue
            if a["row"] in disputed or b["row"] in disputed:
                hidden += 1
                continue
            if b["start"] < a["end"]:
                kind = "overlap"
            elif b["start"] <= a["end"] + NEAR:
                kind = "near"
            else:
                kind = "far"
            out.append((a, b, kind))
    return out, ties, hidden


def diff(a, b):
    return abs(a["dur"] - b["dur"])


def summarize(pairs):
    """Per kind: (pairs, median |A-B|, mean |A-B|, median |B - own previous|).

    The source paper's 0.099 s figure is a mean; medians are the headline
    here, so means are reported beside them.
    """
    rows = {}
    for kind in ("overlap", "near", "far"):
        vals = [diff(a, b) for a, b, k in pairs if k == kind]
        own = [abs(b["dur"] - b["prev"]) for a, b, k in pairs
               if k == kind and b["prev"] is not None]
        rows[kind] = (len(vals), median(vals) if vals else None,
                      sum(vals) / len(vals) if vals else None,
                      median(own) if own else None)
    return rows


def perm_test(pairs, n_draws=10000, seed=20261220):
    """Two-sided permutation test of overlap vs near median and mean.

    Shuffle the overlap/near labels among pairs, within tag and then within
    date (date-block permutation), so both views are reported. The same
    shuffles give the median and mean contrasts.
    """
    for block in ("tag", "date"):
        groups = defaultdict(list)
        for a, b, k in pairs:
            if k in ("overlap", "near"):
                key = b["tag"] if block == "tag" else DATES[b["tag"]]
                groups[key].append((diff(a, b), k))

        def stat(assign, how):
            o = [d for d, k in assign if k == "overlap"]
            n = [d for d, k in assign if k == "near"]
            if not o or not n:
                return None
            if how == "mean":
                return sum(o) / len(o) - sum(n) / len(n)
            return median(o) - median(n)

        for how in ("median", "mean"):
            obs = stat([(d, k) for items in groups.values() for d, k in items], how)
            rng = random.Random(seed if block == "tag" else seed + 1)
            hits = 0
            for _ in range(n_draws):
                assign = []
                for items in groups.values():
                    labels = [k for _, k in items]
                    rng.shuffle(labels)
                    assign.extend((d, k) for (d, _), k in zip(items, labels))
                s = stat(assign, how)
                if s is None:
                    continue
                if abs(s) >= abs(obs):
                    hits += 1
            yield block, how, obs, (hits + 1) / (n_draws + 1)


def boot_ci(pairs, block="date", n_draws=4000, seed=7):
    """Bootstrap CI for median(overlap) - median(near), resampling units."""
    units = defaultdict(list)
    for a, b, k in pairs:
        if k in ("overlap", "near"):
            key = b["tag"] if block == "tag" else DATES[b["tag"]]
            units[key].append((diff(a, b), k))
    keys = sorted(units)
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_draws):
        o, n = [], []
        for _ in keys:
            chosen = units[keys[rng.randrange(len(keys))]]
            o += [d for d, k in chosen if k == "overlap"]
            n += [d for d, k in chosen if k == "near"]
        if o and n:
            diffs.append(median(o) - median(n))
    diffs.sort()
    n = len(diffs)
    return diffs[int(0.025 * n)], diffs[int(0.975 * n)]


def random_baseline(cs):
    """All cross-role same-type pairs from one tag regardless of time."""
    ts = [c for c in cs if is_target(c)]
    vals = [diff(a, b) for i, a in enumerate(ts) for b in ts[i + 1:]
            if b["role"] != a["role"]]
    return len(vals), median(vals) if vals else None


def add_residuals(calls):
    """Deviation of each coda's duration from the recent median of the same
    role's previous target-type codas (last five)."""
    hist = defaultdict(list)
    for c in calls:
        key = (c["tag"], c["role"])
        recent = hist[key][-5:]
        c["res"] = (c["dur"] - median(recent)) if len(recent) >= 2 and is_target(c) else None
        if is_target(c):
            hist[key].append(c["dur"])


def residual_r(pairs):
    out = {}
    for kind in ("overlap", "near", "far"):
        S = [(a, b) for a, b, k in pairs if k == kind and a.get("res") is not None
             and b.get("res") is not None]
        if len(S) < 3:
            out[kind] = (len(S), None)
            continue
        xs = [a["res"] for a, b in S]
        ys = [b["res"] for a, b in S]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        vx = sum((x - mx) ** 2 for x in xs)
        vy = sum((y - my) ** 2 for y in ys)
        out[kind] = (len(S), cov / (vx * vy) ** 0.5 if vx and vy else None)
    return out


def report(calls, label, disputed=frozenset()):
    by_tag = defaultdict(list)
    for c in calls:
        by_tag[c["tag"]].append(c)
    allpairs, ties, hidden = [], 0, 0
    print(f"\n== {label}: {len(by_tag)} tags, {len({DATES[t] for t in by_tag})} dates ==")
    print(f"{'date':11} {'tag':8} {'n_tgt':>5} {'overlap':>16} {'near':>16} {'far':>16} {'rand':>8}")
    print(f"  disputed focal-credit rows flagged: {len(disputed)}")
    for tag in sorted(by_tag, key=lambda t: (DATES[t], t)):
        cs = by_tag[tag]
        ps, t, h = pairs_for_tag(cs, disputed)
        allpairs += ps
        ties, hidden = ties + t, hidden + h
        r = summarize(ps)
        rn, rm = random_baseline(cs)
        fmt = lambda k: f"{r[k][0]:>3} {r[k][1]:.3f}" if r[k][0] else "  -"
        rm_s = f"{rm:.3f}" if rm is not None else "  -"
        print(f"{DATES[tag]:11} {tag:8} {sum(1 for c in cs if is_target(c)):>5} "
              f"{fmt('overlap'):>16} {fmt('near'):>16} {fmt('far'):>16} {rm_s:>8}")
    print(f"  skipped: {ties} exact start ties, {hidden} pairs touching disputed focal credits")
    print("\noverall:")
    for k, (n, m, mu, own) in summarize(allpairs).items():
        print(f"  {k:8} n={n:4} median|A-B|={m:.4f}  mean|A-B|={mu:.4f}  own-prev median={own:.4f}")
    by_date = defaultdict(list)
    for p in allpairs:
        by_date[DATES[p[1]["tag"]]].append(p)
    print("  by date (overlap med / near med / diff ms):")
    for date in sorted(by_date):
        ps = by_date[date]
        rows = summarize(ps)
        o, n = rows["overlap"][1], rows["near"][1]
        d = f"{(o - n) * 1000:+.1f}" if o is not None and n is not None else "-"
        print(f"    {date}  n={rows['overlap'][0]:4}/{rows['near'][0]:4}  "
              f"{o if o is None else round(o, 4)}  {n if n is None else round(n, 4)}  {d}")
    for block, how, obs, p in perm_test(allpairs):
        print(f"  permutation ({block} blocks) {how}(overlap)-{how}(near) = {obs:+.4f}  p={p:.4f}")
    lo, hi = boot_ci(allpairs, "tag")
    print(f"  tag bootstrap 95% CI [{lo:+.4f}, {hi:+.4f}]")
    lo, hi = boot_ci(allpairs, "date")
    print(f"  date bootstrap 95% CI [{lo:+.4f}, {hi:+.4f}]")
    dates = sorted({DATES[p[1]["tag"]] for p in allpairs})
    print("  leaving one date out:")
    for date in dates:
        ps = [p for p in allpairs if DATES[p[1]["tag"]] != date]
        rows = summarize(ps)
        o, n = rows["overlap"][1], rows["near"][1]
        d = f"{(o - n) * 1000:+.1f}" if o is not None and n is not None else "-"
        print(f"    without {date}: {d} ms")
    add_residuals(calls)
    print("  residual (own recent median removed) correlation A->B:",
          {k: (n, round(r, 3) if r is not None else None)
           for k, (n, r) in residual_r(allpairs).items()})
    cnt = defaultdict(int)
    for a, b, k in allpairs:
        cnt[(k, a["role"], b["role"])] += 1
    print("  pairs by (kind,A-role,B-role), top:",
          sorted(cnt.items(), key=lambda x: -x[1])[:8])
    return allpairs


def export_csv(calls, path, disputed=frozenset()):
    """Per-tag derived summary: counts and medians for each group."""
    by_tag = defaultdict(list)
    for c in calls:
        by_tag[c["tag"]].append(c)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "date", "split", "n_target", "overlap_n", "overlap_med", "near_n",
                    "near_med", "far_n", "far_med", "same_tag_pairs_med",
                    "ties_dropped", "disputed_pairs_dropped"])
        for tag in sorted(by_tag):
            cs = by_tag[tag]
            ps, ties, hidden = pairs_for_tag(cs, disputed)
            r = summarize(ps)
            _, rm = random_baseline(cs)
            w.writerow([tag, DATES[tag], "dev" if tag in DEV else "reserved",
                        sum(1 for c in cs if is_target(c)),
                        r["overlap"][0], f"{r['overlap'][1]:.4f}" if r["overlap"][0] else "",
                        r["near"][0], f"{r['near'][1]:.4f}" if r["near"][0] else "",
                        r["far"][0], f"{r['far'][1]:.4f}" if r["far"][0] else "",
                        f"{rm:.4f}" if rm is not None else "", ties, hidden])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--split", choices=("dev", "reserved", "all"), default="dev")
    ap.add_argument("--csv", default=None)
    args = ap.parse_args()
    calls = load(args.dominica)
    if args.split == "dev":
        sel = [c for c in calls if c["tag"] in DEV]
    elif args.split == "reserved":
        sel = [c for c in calls if c["tag"] not in DEV]
    else:
        sel = calls
    disputed = disputed_rows(calls)
    report(sel, args.split, disputed)
    if args.csv:
        export_csv(sel, args.csv, disputed)


if __name__ == "__main__":
    main()
