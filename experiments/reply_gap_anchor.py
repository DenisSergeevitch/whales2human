"""T-138. Is the shortage of other-voice starts after a coda timed from its end or its start?

Plan: experiments/reply-gap-anchor-plan.md (frozen in commit 81a83d8).
Standard library only. Inputs are SHA-256 checked and read from an external directory.
"""
import argparse
import csv
import hashlib
import random
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import median

LO, HI = 0.25, 2.0          # shortage window from #124, seconds after the reference
N_ROT, MIN_SPAN = 200, 30.0
SEED = 20261220
RULE = {"v2": True}  # --v1 restores the rule frozen in 81a83d8

FILES = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
LATER = dict(zip("091b 097a 100b 115b 133b 134a".split(),
                 "20150401 20150407 20150410 20160424 20160512 20160513".split()))
ALL_DEV = dict(DEV, **{"106b": "20140416", "114a": "20140424", "119a": "20140429",
                       "078b": "20150319", "078c": "20150319", "090a": "20150331"})


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise SystemExit(f"SHA-256 mismatch for {name}")
    return path


def load(root, sample):
    """Return {(day, rec): [(row, role, start, end), ...]} with times in seconds."""
    recs = defaultdict(list)
    if sample == "birth":
        path, tags = checked(root, "S05/Haifa_annotations.csv"), None
    else:
        path = checked(root, "S01/sperm-whale-dialogues.csv")
        tags = {"dev": DEV, "later": LATER, "alltags": ALL_DEV, "s01": dict(DEV, **LATER)}[sample]
    with path.open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            if tags is None:
                day, rec, role, s, n = "20230708", r["Recording"], int(r["SegmentWhale"]), float(r["TfS"]), 40
            else:
                tag = r["REC"][2:6]
                if tag not in tags:
                    continue
                day, rec, role, s, n = tags[tag], r["REC"], int(r["Whale"]), float(r["TsTo"]), int(r["nClicks"])
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n) if r.get(f"ICI{k}") not in (None, "", "NaN")]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            if not gaps:
                continue
            recs[day, rec].append((row, role, s, s + sum(gaps)))
    return recs


def prepare(recs, excluded):
    """Keep RECs with two or more roles and a span of at least MIN_SPAN seconds."""
    out = {}
    for key, calls in recs.items():
        roles = {c[1] for c in calls}
        t0 = min(c[2] for c in calls) - 1.0
        t1 = max(c[3] for c in calls) + 1.0
        if len(roles) < 2 or t1 - t0 < MIN_SPAN:
            excluded.append((key, len(calls), len(roles), round(t1 - t0, 1)))
            continue
        starts = {b: sorted(c[2] for c in calls if c[1] == b) for b in roles}
        out[key] = (calls, starts, t0, t1 - t0)
    return out


def windows(s, e, m):
    """End and start windows, both cut to times after e + LO. None if empty."""
    we = (e + LO, e + HI)
    lo, hi = max(s + m + LO, e + LO), s + m + HI
    return we, ((lo, hi) if hi > lo else None)


def count(ts, w):
    return bisect_right(ts, w[1]) - bisect_right(ts, w[0]) if w else 0


def rotate(ts, t0, span, d):
    return sorted(t0 + (t - t0 + d) % span for t in ts)


def offsets(span):
    return [5.0 + k * (span - 10.0) / N_ROT for k in range(N_ROT)]


def split(we, ws):
    """v2: the parts of the two windows that differ. Returns (end-only, start-only, overlap) intervals."""
    if ws is None:
        return we, None, None
    lo, hi = max(we[0], ws[0]), min(we[1], ws[1])
    return we, ws, ((lo, hi) if hi > lo else None)


def score(data, m, keep=lambda a, b: True, starts_of=None, details=None, v2=None):
    """Per-day sums [O_end, E_end, O_start, E_start, pairs].

    v1 (plan 81a83d8): whole end window against whole start window.
    v2 (plan revision): end window minus the overlap against start window minus the overlap.
    """
    v2 = RULE["v2"] if v2 is None else v2
    days = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0])
    for (day, rec), (calls, starts, t0, span) in sorted(data.items()):
        st = starts_of[day, rec] if starts_of else starts
        for b, ts in st.items():
            pairs = [(row, a, s, e) for row, a, s, e in calls if a != b and keep(a, b)]
            if not pairs:
                continue
            wins = [windows(s, e, m) for _, _, s, e in pairs]
            rots = [rotate(ts, t0, span, d) for d in offsets(span)]
            acc = days[day]
            for (row, a, s, e), (we, ws) in zip(pairs, wins):
                ov = split(we, ws)[2] if v2 else None
                oe, os_, oo = count(ts, we), count(ts, ws), count(ts, ov)
                ee = sum(count(r, we) for r in rots) / N_ROT
                es = sum(count(r, ws) for r in rots) / N_ROT if ws else 0.0
                eo = sum(count(r, ov) for r in rots) / N_ROT if ov else 0.0
                acc[0] += oe - oo
                acc[2] += os_ - oo
                acc[1] += ee - eo
                acc[3] += es - eo
                acc[4] += 1
                if details is not None and oe:
                    details.append((day, rec, row, a, b, round(e - s, 4), oe))
    return dict(days)


def summarise(days):
    o_e, e_e, o_s, e_s, n = (sum(v[i] for v in days.values()) for i in range(5))
    re = o_e / e_e if e_e else float("nan")
    rs = o_s / e_s if e_s else float("nan")
    return dict(n=n, O_end=o_e, E_end=e_e, OE_end=re, O_start=o_s, E_start=e_s, OE_start=rs, D=rs - re)


def bootstrap(days, reps=2000, seed=SEED):
    keys, rng, ds = sorted(days), random.Random(seed), []
    for _ in range(reps):
        pick = [days[rng.choice(keys)] for _ in keys]
        s = [sum(v[i] for v in pick) for i in range(4)]
        if s[1] and s[3]:
            ds.append(s[2] / s[3] - s[0] / s[1])
    ds.sort()
    return ds[int(0.025 * len(ds))], ds[int(0.975 * len(ds)) - 1]


def lodo(days):
    return {k: summarise({j: v for j, v in days.items() if j != k})["D"] for k in sorted(days)}


def verdict(days, need=None):
    """need: leave-one-date-out fits that must share the sign (v1: all; v2: all but one)."""
    s, (lo, hi), lv = summarise(days), bootstrap(days), lodo(days)
    need = (len(lv) - 1 if RULE["v2"] else len(lv)) if need is None else need
    if s["OE_end"] > 0.8 and s["OE_start"] > 0.8:
        return "no shortage to locate", s, (lo, hi), lv
    if s["OE_end"] <= 0.8 and s["D"] > 0 and lo > 0 and sum(d > 0 for d in lv.values()) >= need:
        return "supports H_end", s, (lo, hi), lv
    if s["OE_start"] <= 0.8 and s["D"] < 0 and hi < 0 and sum(d < 0 for d in lv.values()) >= need:
        return "supports H_start", s, (lo, hi), lv
    return "inconclusive", s, (lo, hi), lv


def coda_median(data):
    return median(e - s for calls, _, _, _ in data.values() for _, _, s, e in calls)


def synthetic(data, m, kind, rng):
    """Break the link by one random rotation per voice, then thin starts in the hypothesised window."""
    out = {}
    for key, (calls, starts, t0, span) in data.items():
        new = {}
        for b, ts in starts.items():
            r = rotate(ts, t0, span, rng.uniform(5.0, span - 5.0))
            if kind != "null":
                wins = []
                for _, a, s, e in calls:
                    if a == b:
                        continue
                    wins.append((e + LO, e + HI) if kind == "end" else (s + m + LO, s + m + HI))
                r = [t for t in r if not (any(lo < t <= hi for lo, hi in wins) and rng.random() < 0.5)]
            new[b] = r
        out[key] = new
    return out


def report(label, days):
    v, s, (lo, hi), lv = verdict(days)
    print(f"{label}: pairs {s['n']}, end O/E {s['O_end']:.0f}/{s['E_end']:.2f} = {s['OE_end']:.3f}, "
          f"start O/E {s['O_start']:.0f}/{s['E_start']:.2f} = {s['OE_start']:.3f}, "
          f"D {s['D']:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {v}")
    return v, s, lv


def profile(data, m, ref):
    """Post hoc, exploratory. O/E of B starts in 0.5 s bins after A's end (ref 'end') or after s_A + m."""
    durs = sorted(e - s for c, _, _, _ in data.values() for _, _, s, e in c)
    q1, q2 = durs[len(durs) // 3], durs[2 * len(durs) // 3]
    bins = [(k * 0.5, (k + 1) * 0.5) for k in range(8)]
    out = {}
    for name, lo_, hi_ in (("short", 0, q1), ("long", q2, 99)):
        o, ex = [0] * len(bins), [0.0] * len(bins)
        for (day, rec), (calls, starts, t0, span) in data.items():
            for b, ts in starts.items():
                rots = [rotate(ts, t0, span, d) for d in offsets(span)]
                for _, a, s, e in calls:
                    if a == b or not lo_ <= e - s < hi_:
                        continue
                    r0 = e if ref == "end" else s + m
                    for i, (x, y) in enumerate(bins):
                        w = (max(r0 + x, e), r0 + y)   # only after A's last click
                        if w[1] <= w[0]:
                            continue
                        o[i] += count(ts, w)
                        ex[i] += sum(count(r, w) for r in rots) / N_ROT
        out[name] = (o, ex)
        print(f"profile {ref} {name} third: " + " ".join(
            f"{x:.1f}-{y:.1f}:{oo}/{ee:.1f}" for (x, y), oo, ee in zip(bins, o, ex)))
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path, help="external input directory with S01/ and S05/")
    p.add_argument("--sample", choices=["s01", "dev", "later", "birth", "alltags"], default="dev")
    p.add_argument("--power", type=int, default=0, help="synthetic sets per scenario (plan: 100)")
    p.add_argument("--details", action="store_true")
    p.add_argument("--v1", action="store_true", help="score with the original whole-window rule")
    p.add_argument("--profile", action="store_true", help="post hoc O/E profile by time bin")
    a = p.parse_args()
    RULE["v2"] = not a.v1
    print("rule", "v1 whole windows, all LODO" if a.v1 else "v2 differing parts, all but one LODO")

    excluded = []
    data = prepare(load(a.root, a.sample), excluded)
    m = coda_median(data)
    ncalls = sum(len(c) for c, _, _, _ in data.values())
    print(f"sample {a.sample}: {len(data)} RECs, {ncalls} codas, {len(excluded)} RECs excluded, "
          f"median duration m = {m:.4f} s")
    for x in excluded:
        print("excluded", *x)

    if a.power:
        rng = random.Random(SEED)
        for kind in ("null", "end", "start"):
            tally = defaultdict(int)
            for _ in range(a.power):
                syn = synthetic(data, m, kind, rng)
                tally[verdict(score(data, m, starts_of=syn))[0]] += 1
            print(f"power {kind}: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
        return

    if a.profile:
        profile(data, m, "end")
        profile(data, m, "start")
        return
    det = [] if a.details else None
    days = score(data, m, details=det)
    v, s, lv = report("primary", days)
    print("leave one date out D:", " ".join(f"{k} {d:+.3f}" for k, d in lv.items()))
    if a.sample == "birth":
        # one date: blocks are recordings
        by_rec = {}
        for key, val in data.items():
            by_rec.update({key[1]: x for x in score({key: val}, m).values()})
        lo, hi = bootstrap(by_rec)
        print(f"recording-block bootstrap D [{lo:+.3f}, {hi:+.3f}] over {len(by_rec)} recordings")
    for k in sorted(days):
        t = summarise({k: days[k]})
        print(f"date {k}: pairs {t['n']}, end {t['O_end']:.0f}/{t['E_end']:.2f}, "
              f"start {t['O_start']:.0f}/{t['E_start']:.2f}, D {t['D']:+.3f}")
    if a.sample != "birth":
        report("wearer as recipient (B = 1)", score(data, m, keep=lambda x, y: y == 1))
        report("wearer as caller (A = 1)", score(data, m, keep=lambda x, y: x == 1))
    durs = sorted(e - s for c, _, _, _ in data.values() for _, _, s, e in c)
    q1, q2 = durs[len(durs) // 3], durs[2 * len(durs) // 3]
    for name, lo_, hi_ in (("short third", 0, q1), ("middle third", q1, q2), ("long third", q2, 99)):
        sub = {k: (([c for c in calls if lo_ <= c[3] - c[2] < hi_]), st, t0, sp)
               for k, (calls, st, t0, sp) in data.items()}
        t = summarise(score(sub, m))
        print(f"{name} [{lo_:.3f}, {hi_:.3f}) s: pairs {t['n']}, end O/E {t['OE_end']:.3f}, "
              f"start O/E {t['OE_start']:.3f}, D {t['D']:+.3f}")
    if det is not None:
        print("B starts inside the end window (day, REC, A row, A role, B role, A duration s, count):")
        for d in det:
            print("hit", *d)


if __name__ == "__main__":
    main()
