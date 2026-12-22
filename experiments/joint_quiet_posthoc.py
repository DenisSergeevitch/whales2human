"""POST HOC checks after review of the joint settling recheck.

Usage: python3 -I experiments/joint_quiet_posthoc.py RETAGGED_CSV S06_DIR

Second implementation: cues come from the merged #1112 selector
(recount_quiet.select by @eugeneasib), not from joint_quiet_recheck.py;
window scoring is rewritten with numpy here.
Adds: (a) assert the 17 merged hits; (b) Test 1 rescored, with 1 s and
non-overlapping 6 s shift steps (at least 3 matches for 6 s);
(c) each tag alone at the joint cues against single-tag matched shifts;
(d) Test 2 restricted to codas with no <=2 ms pattern match to any
external coda on another tag of the same day (strictly single-tag).
A leave-one-cue-cluster view was listed here but never implemented in
this script; it is check (i) of joint_quiet_posthoc2.py (docstring
corrected after the second review).
Note added after the maintainer's review (2026-12-22): (d) compares
only with external codas, so it misses codas that another tag logged as
its wearer's. Its pool is not strictly single-tag: 75 of the 237 scored
codas match a wearer row on another tag. joint_quiet_posthoc3.py
repeats (d) with wearer rows. Code and output here are unchanged.
"""
import csv
import math
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recount_quiet as rq  # noqa: E402  merged #1112 code (hashes, selector)

MERGED_HITS = {3544, 3556, 3557, 2043, 2064, 2090, 2099, 2106, 2147, 2181,
               2196, 2200, 2207, 2215, 2218, 2282, 2637}


def load(folder, tag):
    yr = "14" if tag.startswith("119") else "15"
    p = Path(folder) / f"sw{yr}_{tag}prh10.mat"
    rq.verify(p, rq.HASHES[tag])
    x = np.asarray(loadmat(p, variable_names=("pitch",), squeeze_me=True)["pitch"], float)
    cs = np.concatenate([[0.0], np.cumsum(np.nan_to_num(np.abs(np.diff(x))))])
    fin = np.concatenate([[0], np.cumsum(np.isfinite(x))])
    end = min(len(x), rq.STOP.get(tag, 999999) * 10) - 300
    brk = rq.BREAK.get(tag)
    return dict(cs=cs, fin=fin, end=end, brk=brk)


def ok(T, i):
    lo, hi = i - 141, i + 161
    if lo < 0 or hi > T["end"]:
        return False
    if T["brk"] is not None and lo <= T["brk"] * 10 < hi:
        return False
    return T["fin"][hi] - T["fin"][lo] == hi - lo


def blk(T, s):  # sum |dx| over samples s..s+19 (19 differences)
    return T["cs"][s + 19] - T["cs"][s]


def pp(T, i):
    return blk(T, i - 20), blk(T, i + 20)


def matched(T, i, pre, step, other=None):
    """Return list of pass flags at matched shifts (single or joint)."""
    out = []
    for d in range(-300, 301, step):
        if abs(d) < 10:
            continue
        j = i + 10 * d
        if not ok(T, j):
            continue
        a, b = pp(T, j)
        if a <= 0 or abs(math.log(a / pre)) > math.log(1.25):
            continue
        hit = b < 0.8 * a
        if other is not None:
            U, k, pre2 = other
            k2 = k + 10 * d
            if not ok(U, k2):
                continue
            a2, b2 = pp(U, k2)
            if a2 <= 0 or abs(math.log(a2 / pre2)) > math.log(1.25):
                continue
            hit = hit and b2 < 0.8 * a2
        out.append(hit)
    return out


def eqd(dct):
    return float(np.mean([np.mean(v) for v in dct.values() if v]))


def main(csv_path, folder):
    cues = rq.select(Path(csv_path))
    tr = {t: load(folder, t) for t in rq.HASHES}
    hits = set()
    rows = []
    for day, left, right, t, u, i, j in cues:
        A, B = tr[left], tr[right]
        ia, ib = math.ceil(t * 10), math.ceil(u * 10)
        pa, qa = pp(A, ia)
        pb, qb = pp(B, ib)
        ha, hb = qa < 0.8 * pa, qb < 0.8 * pb
        if ha and hb:
            hits.add(i)
        rows.append((day, A, B, ia, ib, pa, pb, ha, hb, i))
    assert hits == MERGED_HITS, sorted(hits ^ MERGED_HITS)
    print("(a) 17 merged hits reproduced by row:", len(hits))

    print("(b) Test 1 rescored")
    for step in (1, 6):
        obs, ctl, nab = defaultdict(list), defaultdict(list), 0
        for day, A, B, ia, ib, pa, pb, ha, hb, i in rows:
            m = matched(A, ia, pa, step, (B, ib, pb)) if pa > 0 and pb > 0 else []
            if len(m) < (5 if step == 1 else 3):
                nab += 1
                continue
            obs[day].append(float(ha and hb))
            ctl[day].append(float(np.mean(m)))
        per = {d: (len(obs[d]), round(np.mean(obs[d]), 3), round(np.mean(ctl[d]), 3)) for d in sorted(obs)}
        no91 = {d: v for d, v in obs.items() if d != "2015091"}
        c91 = {d: v for d, v in ctl.items() if d != "2015091"}
        print(f"  step {step} s (min matches {5 if step == 1 else 3}): abstain {nab}; per date {per}")
        print(f"   equal-date gain {eqd(obs) - eqd(ctl):.4f}; without 2015-04-01 {eqd(no91) - eqd(c91):.4f}")
        if step == 1:
            o90, c90 = np.array(obs["2015090"]), np.array(ctl["2015090"])
            print(f"   2015-03-31 alone: {o90.mean():.3f} vs {c90.mean():.3f}; cue-level paired differences:"
                  f" mean {np.mean(o90 - c90):.3f}, cues with hit {int(o90.sum())}/{len(o90)}")

    print("(c) each tag alone at the joint cues vs single-tag matched shifts (step 1 s)")
    sobs, sctl = defaultdict(list), defaultdict(list)
    for day, A, B, ia, ib, pa, pb, ha, hb, i in rows:
        for T, ix, pre, h in ((A, ia, pa, ha), (B, ib, pb, hb)):
            if pre <= 0:
                continue
            m = matched(T, ix, pre, 1)
            if len(m) >= 5:
                sobs[day].append(float(h))
                sctl[day].append(float(np.mean(m)))
    print("  per date", {d: (len(sobs[d]), round(np.mean(sobs[d]), 3), round(np.mean(sctl[d]), 3)) for d in sorted(sobs)})
    print(f"  equal-date single-tag at joint cues {eqd(sobs):.4f} vs matched {eqd(sctl):.4f}, gain {eqd(sobs) - eqd(sctl):.4f}")

    print("(d) Test 2 on strictly single-tag external codas")
    ext = defaultdict(list)  # (day) -> list of (tag, row, gaps, t)
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for r_id, r in enumerate(csv.DictReader(fh), 2):
            n = int(r["nClicks"])
            if not 5 <= n <= 40:
                continue
            g = [Decimal(r[f"ICI{k}"]) for k in range(1, n)]
            if min(g) <= 0 or not (int(r["Whale"]) > 1 and r["Focal"] == "0.0"):
                continue
            tag = r["Tag"][2:]
            ext[r["Date"][-4:] + tag[:3]].append((tag, r_id, g, Decimal(r["TsTo"])))

    def sim(a, b):
        return len(a) == len(b) and all(abs(x - y) <= Decimal(".002") for x, y in zip(a, b))

    obs, ctl, cnt = defaultdict(list), defaultdict(list), defaultdict(int)
    for day, lst in ext.items():
        for tag in sorted({x[0] for x in lst}):
            if tag not in tr:
                continue
            T, last = tr[tag], None
            for _, r_id, g, t in sorted((x for x in lst if x[0] == tag), key=lambda z: z[3]):
                cnt["all"] += 1
                if any(o[0] != tag and sim(g, o[2]) for o in lst):
                    cnt["has_match_on_other_tag"] += 1
                    continue
                if last is not None and t - last < 8:
                    continue
                last = t
                i = math.ceil(float(t) * 10)
                if not ok(T, i):
                    cnt["invalid"] += 1
                    continue
                a, b = pp(T, i)
                m = matched(T, i, a, 1) if a > 0 else []
                if len(m) < 5:
                    cnt["abstain"] += 1
                    continue
                cnt["scored"] += 1
                obs[day].append(float(b < 0.8 * a))
                ctl[day].append(float(np.mean(m)))
    print("  counts", dict(cnt))
    print("  per date", {d: (len(obs[d]), round(np.mean(obs[d]), 3), round(np.mean(ctl[d]), 3)) for d in sorted(obs)})
    gains = [np.mean(obs[d]) - np.mean(ctl[d]) for d in sorted(obs)]
    print(f"  equal-date {eqd(obs):.4f} vs {eqd(ctl):.4f}, gain {eqd(obs) - eqd(ctl):.4f}; per-date gains {np.round(gains, 3).tolist()}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
