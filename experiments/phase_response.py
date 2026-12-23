"""T-178. Does another voice's coda shift a whale's own coda clock? (phase response)

Plan: experiments/phase-response-plan.md. Standard library; xlrd==2.0.2 only for the S04 sheets.
Inputs are SHA-256 checked and read from an external directory D:
  D/S01/sperm-whale-dialogues.csv, D/S05/Haifa_annotations.csv, D/S04/*.xls,
  D/dswp-2014-2016-retagged-maor-2025.csv
"""
import argparse
import csv
import hashlib
import math
import random
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path

N_ROT, MIN_SPAN, SEED = 200, 30.0, 20261220
P_MIN, P_MAX, T_MAX = 1.0, 15.0, 30.0
SHA = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
    "dswp-2014-2016-retagged-maor-2025.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
LATER = dict(zip("091b 097a 100b 115b 133b 134a".split(),
                 "20150401 20150407 20150410 20160424 20160512 20160513".split()))


def opened(root, name, sha=None):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != (sha or SHA[name]):
        raise SystemExit(f"SHA-256 mismatch for {name}")
    return path


def gaps_of(r, n):
    g = []
    for k in range(1, n):
        v = r.get(f"ICI{k}")
        g.append(float(v) if v not in (None, "", "NaN") else 0.0)
    while g and g[-1] == 0:
        g.pop()
    return g


def load_s01(root, tags, recs):
    with opened(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            t = r["REC"][2:6]
            if t in tags:
                g = gaps_of(r, int(r["nClicks"]))
                if g:
                    s = float(r["TsTo"])
                    recs[tags[t], r["REC"]].append((row, int(r["Whale"]), s, s + sum(g)))


def load_birth(root, recs):
    with opened(root, "S05/Haifa_annotations.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            g = gaps_of(r, 40)
            if g:
                s = float(r["TfS"])
                recs["20230708", r["Recording"]].append((row, int(r["SegmentWhale"]), s, s + sum(g)))


def load_103a(root, recs):
    with opened(root, "dswp-2014-2016-retagged-maor-2025.csv").open(newline="", encoding="utf-8") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] == "sw103a":
                g = gaps_of(r, int(r["nClicks"]))
                if g:
                    s = float(r["TsTo"])
                    recs["20160412", r["REC"]].append((row, int(r["Whale"]), s, s + sum(g)))


def load_may(root, recs):
    import xlrd
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = opened(root, name, sha)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        focal = set(sheet.col_values(1)[1:])
        if not focal <= {0, 1} or len(focal) < 2:
            continue
        day = "20180523" if path.stem.startswith("sw143") else "20180520"
        for j in range(1, sheet.nrows):
            v = sheet.row_values(j)
            t = [float(x) for x in v[4:] if x != ""]
            if len(t) >= 2:
                recs[day, path.stem].append((j + 1, int(v[1]), t[0], t[-1]))


def load(root, sample):
    recs = defaultdict(list)
    if sample == "dev":
        load_s01(root, DEV, recs)
    elif sample == "confirm":
        load_s01(root, LATER, recs)
        load_may(root, recs)
        load_103a(root, recs)
    elif sample == "birth":
        load_birth(root, recs)
    out, excl = {}, 0
    for key, calls in recs.items():
        calls.sort(key=lambda c: c[2])
        t0, t1 = calls[0][2] - 1.0, max(c[3] for c in calls) + 1.0
        if len({c[1] for c in calls}) < 2 or t1 - t0 < MIN_SPAN:
            excl += 1
            continue
        out[key] = (calls, t0, t1 - t0)
    return out, excl


PLACEBO = {"on": False}  # post hoc: cue taken from B's next cycle, which cannot affect T


def cycles(calls):
    """Eligible B cycles: (role, row of b_k, b_k, e_k, P, T); with PLACEBO the window is the next cycle."""
    by = defaultdict(list)
    for row, who, s, e in calls:
        by[who].append((row, s, e))
    out = []
    for who, seq in by.items():
        for k in range(1, len(seq) - 1):
            P = seq[k][1] - seq[k - 1][1]
            T = seq[k + 1][1] - seq[k][1]
            if P_MIN <= P <= P_MAX and 0 < T <= T_MAX:
                if PLACEBO["on"]:
                    nxt = seq[k + 2][1] if k + 2 < len(seq) else float("inf")
                    # shift the window to start at b_{k+1}; the cue must precede b_{k+2}; outcome stays T
                    out.append((who, seq[k][0], seq[k + 1][1], seq[k + 1][2], P, T, nxt - seq[k + 1][1]))
                else:
                    out.append((who, seq[k][0], seq[k][1], seq[k][2], P, T, T))
    return out


def cue(others, b, e, P, T):
    """First other start a with e < a < b + P and a < b + T; returns phase or None."""
    i = bisect_left(others, e)
    while i < len(others) and others[i] <= e:
        i += 1
    if i < len(others) and others[i] < b + min(P, T):
        return (others[i] - b) / P
    return None


def collect(data, shift=None, details=None):
    """Per day: list of (phase, r) for observed cues, and null sums per offset index."""
    obs = defaultdict(list)
    null = defaultdict(lambda: [[0.0, 0, 0.0, 0] for _ in range(N_ROT)])  # late sum,n, early sum,n
    for (day, rec), (calls, t0, span) in sorted(data.items()):
        cyc = cycles(calls)
        roles = {c[1] for c in calls}
        other = {b: sorted(c[2] for c in calls if c[1] != b) for b in roles}
        offs = [5.0 + j * (span - 10.0) / N_ROT for j in range(N_ROT)]
        rot = {b: [sorted(t0 + (t - t0 + d) % span for t in other[b]) for d in offs] for b in roles}
        for who, row, b, e, P, T, lim in cyc:
            r = math.log(T / P)
            ph = cue(other[who], b, e, P, lim)
            if ph is not None:
                obs[day].append((ph, r))
                if details is not None:
                    details.append((day, rec, row, who, round(P, 3), round(T, 3), round(ph, 3), round(r, 4)))
            for j in range(N_ROT):
                q = cue(rot[who][j], b, e, P, lim)
                if q is not None:
                    cell = null[day][j]
                    if q >= 0.5:
                        cell[0] += r
                        cell[1] += 1
                    else:
                        cell[2] += r
                        cell[3] += 1
    return dict(obs), {k: v for k, v in null.items()}


def day_cells(obs, null, delta=0.0):
    """Per day: [late_sum, late_n, early_sum, early_n, null_late_sum, null_late_n, null_early_sum, null_early_n]."""
    cells = {}
    for day in set(obs) | set(null):
        o = obs.get(day, [])
        ls = sum(r + delta for p, r in o if p >= 0.5)
        ln = sum(1 for p, _ in o if p >= 0.5)
        es = sum(r for p, r in o if p < 0.5)
        en = sum(1 for p, _ in o if p < 0.5)
        nl = null.get(day, [[0.0, 0, 0.0, 0]] * N_ROT)
        cells[day] = [ls, ln, es, en, sum(c[0] for c in nl) / N_ROT, sum(c[1] for c in nl) / N_ROT,
                      sum(c[2] for c in nl) / N_ROT, sum(c[3] for c in nl) / N_ROT]
    return cells


def deltas(cells):
    s = [sum(c[i] for c in cells) for i in range(8)]
    late = s[0] / s[1] - s[4] / s[5] if s[1] and s[5] else float("nan")
    early = s[2] / s[3] - s[6] / s[7] if s[3] and s[7] else float("nan")
    return late, early, s


def boot(cells_by_day, reps=2000, seed=SEED):
    keys, rng, v = sorted(cells_by_day), random.Random(seed), []
    for _ in range(reps):
        d = deltas([cells_by_day[rng.choice(keys)] for _ in keys])[0]
        if d == d:
            v.append(d)
    v.sort()
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


def slope(pts):
    n = len(pts)
    if n < 3:
        return float("nan")
    mx, my = sum(p for p, _ in pts) / n, sum(r for _, r in pts) / n
    sxx = sum((p - mx) ** 2 for p, _ in pts)
    return sum((p - mx) * (r - my) for p, r in pts) / sxx if sxx else float("nan")


def verdict(cells, dev=True):
    late, early, s = deltas(list(cells.values()))
    lo, hi = boot(cells)
    lodo = [deltas([v for k, v in cells.items() if k != d])[0] for d in sorted(cells)]
    if dev:
        ok = late > 0 and lo > 0 and sum(x > 0 for x in lodo) >= len(lodo) - 1
        return ("candidate" if ok else "not a candidate"), late, early, (lo, hi), lodo, s
    v = "failed" if late <= 0 else ("supported" if lo > 0 else "inconclusive")
    return v, late, early, (lo, hi), lodo, s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--sample", choices=["dev", "confirm", "birth"], default="dev")
    ap.add_argument("--power", action="store_true", help="injection check on null rotations")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--placebo", action="store_true", help="post hoc future-cue control")
    ap.add_argument("--contrast", action="store_true", help="post hoc: real minus placebo, date bootstrap")
    ap.add_argument("--skip", nargs="*", default=[], help="S04 sheet stems to drop (sensitivity)")
    a = ap.parse_args()
    PLACEBO["on"] = a.placebo
    data, excl = load(a.root, a.sample)
    data = {k: v for k, v in data.items() if k[1] not in a.skip}
    print(f"sample {a.sample}: {len(data)} recordings, {sum(len(c) for c, _, _ in data.values())} codas, "
          f"{excl} recordings excluded (single role or under {MIN_SPAN:.0f} s)")

    if a.power:
        # Null worlds: use one rotation as if it were observed, compare with the remaining rotations.
        rng = random.Random(SEED)
        keys = sorted(data)
        for delta in (0.0, 0.10):
            passes = 0
            for _ in range(100):
                pick = {}
                for k in keys:
                    calls, t0, span = data[k]
                    d = rng.uniform(5.0, span - 5.0)
                    first = {}
                    for row, who, s, e in calls:
                        first.setdefault(who, []).append((row, who, s, e))
                    roles = sorted(first)
                    keep = roles[0]
                    moved = [c for c in first[keep]]
                    for rr in roles[1:]:
                        moved += [(row, who, t0 + (s - t0 + d) % span, t0 + (s - t0 + d) % span + (e - s))
                                  for row, who, s, e in first[rr]]
                    pick[k] = (sorted(moved, key=lambda c: c[2]), t0, span)
                obs, null = collect(pick)
                v = verdict(day_cells(obs, null, delta), dev=(a.sample == "dev"))[0]
                passes += v in ("candidate", "supported")
            print(f"power delta {delta:.2f}: rule passed in {passes}/100 null worlds")
        return

    if a.contrast:
        real = day_cells(*collect(data))
        PLACEBO["on"] = True
        plac = day_cells(*collect(data))
        PLACEBO["on"] = False
        days = sorted(real)
        def diff(ks, part):
            r, q = deltas([real[k] for k in ks]), deltas([plac[k] for k in ks])
            return r[part] - q[part]
        rng = random.Random(SEED)
        for part, name in ((0, "late"), (1, "early")):
            v = sorted(diff([rng.choice(days) for _ in days], part) for _ in range(2000))
            v = [x for x in v if x == x]
            print(f"contrast {name}: real minus placebo {diff(days, part):+.4f} "
                  f"[{v[int(.025 * len(v))]:+.4f}, {v[int(.975 * len(v)) - 1]:+.4f}]")
        return
    det = [] if a.details else None
    obs, null = collect(data, details=det)
    cells = day_cells(obs, null)
    v, late, early, (lo, hi), lodo, s = verdict(cells, dev=(a.sample == "dev"))
    print(f"late cues (phase >= 0.5): {s[1]} cues, mean r {s[0] / max(s[1], 1):+.4f} vs null "
          f"{s[4] / max(s[5], 1e-9):+.4f} (null n {s[5]:.1f}); delta_late {late:+.4f} [{lo:+.4f}, {hi:+.4f}]")
    print(f"early cues (phase < 0.5): {s[3]} cues, mean r {s[2] / max(s[3], 1):+.4f} vs null "
          f"{s[6] / max(s[7], 1e-9):+.4f}; delta_early {early:+.4f}")
    pts = [p for o in obs.values() for p in o]
    print(f"observed PRC slope {slope(pts):+.4f} over {len(pts)} cues")
    print("leave one date out delta_late:", " ".join(f"{d} {x:+.4f}" for d, x in zip(sorted(cells), lodo)))
    for d in sorted(cells):
        c = cells[d]
        print(f"date {d}: late {c[1]} cues {c[0] / max(c[1], 1):+.4f} vs {c[4] / max(c[5], 1e-9):+.4f}, "
              f"early {c[3]} cues {c[2] / max(c[3], 1):+.4f} vs {c[6] / max(c[7], 1e-9):+.4f}")
    print("verdict:", v)
    if det is not None:
        for x in det:
            print("cue", *x)


if __name__ == "__main__":
    main()
