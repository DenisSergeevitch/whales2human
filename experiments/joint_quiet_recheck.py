"""Recheck of joint settling (#1112) against a pre-level-matched null.

Usage: python3 -I experiments/joint_quiet_recheck.py RETAGGED_CSV S06_DIR

Written separately from recount_quiet.py and quiet_offsets.py. Only the
file hashes and the release-stop / break constants are copied from
@eugeneasib's recount_quiet.py (#1112), whose release stops come from
@vezmenov's turn_window.py. Plan: experiments/joint-quiet-recheck-plan.md.
(Credit names added to this docstring after the second review; no code
changed.)
"""
import csv
import hashlib
import math
import statistics
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

CSV_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PRH_SHA = {
    "119a": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "119b": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "078b": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "078c": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "091a": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "091b": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
}
STOP_S = {"119a": 33470, "119b": 31620, "090b": 32485}   # release, seconds
BREAK_S = {"078c": 16346, "091a": 6432}                 # trace break, seconds
TOL = Decimal("0.002")
FACTOR = math.log(1.25)
SHIFTS = [d for d in range(-300, 301) if abs(d) >= 10]
MIN_MATCH = 5
DRAWS = 10000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Coda:
    __slots__ = ("row", "tag", "day", "ici", "wearer", "rec", "t")

    def __init__(self, row, tag, day, ici, wearer, rec, t):
        self.row, self.tag, self.day, self.ici = row, tag, day, ici
        self.wearer, self.rec, self.t = wearer, rec, t


def read_codas(path):
    assert sha(path) == CSV_SHA, "S19A retagged CSV differs from pinned release"
    out = []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row_id, r in enumerate(csv.DictReader(fh), start=2):
            k = int(r["nClicks"])
            if k < 5 or k > 40:
                continue
            ici = [Decimal(r["ICI%d" % j]) for j in range(1, k)]
            if any(g <= 0 for g in ici):
                continue
            whale, focal = int(r["Whale"]), r["Focal"]
            if whale == 1 and focal == "1.0":
                wearer = True
            elif whale > 1 and focal == "0.0":
                wearer = False
            else:
                continue
            tag = r["Tag"][2:]
            out.append(Coda(row_id, tag, r["Date"][-4:] + tag[:3], ici,
                            wearer, r["REC"], Decimal(r["TsTo"])))
    return out


def same_pattern(a, b):
    if len(a.ici) != len(b.ici):
        return False
    return max(abs(x - y) for x, y in zip(a.ici, b.ici)) <= TOL


def build_cues(codas):
    """Rebuild the merged 51 cues; return (cues, set of matched row ids)."""
    by_day = defaultdict(lambda: defaultdict(list))
    for c in codas:
        by_day[c.day][c.tag].append(c)
    cues, matched_rows, n_raw, n_aligned = [], set(), 0, 0
    for day in sorted(by_day):
        tags = sorted(by_day[day])
        for ia in range(len(tags)):
            for ib in range(ia + 1, len(tags)):
                A, B = by_day[day][tags[ia]], by_day[day][tags[ib]]
                wearers = [c for c in A + B if c.wearer]
                pairs = [(x, y) for x in A if not x.wearer
                         for y in B if not y.wearer and same_pattern(x, y)]
                count = defaultdict(int)
                for x, y in pairs:
                    count[x.row] += 1
                    count[y.row] += 1
                kept = defaultdict(list)
                for x, y in pairs:
                    if count[x.row] != 1 or count[y.row] != 1:
                        continue
                    if any(same_pattern(u, w) for u in (x, y) for w in wearers):
                        continue
                    kept[(x.rec, y.rec)].append((x, y))
                    matched_rows.update((x.row, y.row))
                    n_raw += 1
                aligned = []
                for grp in kept.values():
                    for x, y in grp:
                        offs = [u.t - v.t for u, v in grp
                                if sum(u.ici) < x.t - u.t <= 120
                                and sum(v.ici) < y.t - v.t <= 120]
                        if offs and abs((x.t - y.t) - statistics.median(offs)) <= Decimal("0.1"):
                            aligned.append((x.t, y.t, x.row, y.row))
                n_aligned += len(aligned)
                la = lb = None
                for ta, tb, ra, rb in sorted(aligned):
                    if la is None or (ta - la >= 8 and tb - lb >= 8):
                        cues.append(dict(day=day, ta=tags[ia], tb=tags[ib],
                                         sa=float(ta), sb=float(tb), ra=ra, rb=rb))
                        la, lb = ta, tb
    print("rebuilt: matched %d, aligned %d, disjoint %d" % (n_raw, n_aligned, len(cues)))
    return cues, matched_rows


class Trace:
    def __init__(self, folder, tag):
        yr = "14" if tag.startswith("119") else "15"
        p = Path(folder) / ("sw%s_%sprh10.mat" % (yr, tag))
        assert sha(p) == PRH_SHA[tag], "prh differs: " + p.name
        m = loadmat(p, variable_names=("fs", "pitch"), squeeze_me=True)
        assert float(m["fs"]) == 10.0
        self.x = np.asarray(m["pitch"], dtype=float)
        self.d = np.abs(np.diff(self.x))       # d[k] = |x[k+1]-x[k]|
        self.end = min(len(self.x), STOP_S.get(tag, 10 ** 6) * 10) - 300
        self.brk = BREAK_S.get(tag, None)
        fin = np.isfinite(self.x).astype(int)
        self.cfin = np.concatenate([[0], np.cumsum(fin)])

    def valid(self, i):
        lo, hi = i - 141, i + 161
        if lo < 0 or hi > self.end:
            return False
        if self.brk is not None and lo <= self.brk * 10 < hi:
            return False
        return self.cfin[hi] - self.cfin[lo] == hi - lo

    def block(self, s):
        """Sum of 19 successive absolute changes over samples s..s+19."""
        return float(self.d[s:s + 19].sum())

    def pre_post(self, i):
        return self.block(i - 20), self.block(i + 20)


def passes(pre, post):
    return post < 0.8 * pre


def onset(sec):
    return math.ceil(sec * 10)


def eq_date(rates_by_day, skip=()):
    vals = [statistics.mean(v) for d, v in sorted(rates_by_day.items()) if d not in skip and v]
    return statistics.mean(vals) if vals else float("nan")


def test1(cues, tr, rng):
    print("\n== Test 1: joint rule vs pre-matched joint shifts ==")
    obs, ctl, outcomes, days = defaultdict(list), defaultdict(list), [], []
    pct = {"a": [], "b": []}
    abst = []
    unmatched_ctl = defaultdict(list)
    for c in cues:
        A, B = tr[c["ta"]], tr[c["tb"]]
        ia, ib = onset(c["sa"]), onset(c["sb"])
        assert A.valid(ia) and B.valid(ib), "cue window invalid"
        pa, qa = A.pre_post(ia)
        pb, qb = B.pre_post(ib)
        hit = passes(pa, qa) and passes(pb, qb)
        res, allres = [], []
        pre_ctl_a, pre_ctl_b = [], []
        for dlt in SHIFTS:
            ja, jb = ia + 10 * dlt, ib + 10 * dlt
            if not (A.valid(ja) and B.valid(jb)):
                continue
            ca, cqa = A.pre_post(ja)
            cb, cqb = B.pre_post(jb)
            pre_ctl_a.append(ca)
            pre_ctl_b.append(cb)
            both = passes(ca, cqa) and passes(cb, cqb)
            allres.append(both)
            if pa > 0 and pb > 0 and ca > 0 and cb > 0 and \
                    abs(math.log(ca / pa)) <= FACTOR and abs(math.log(cb / pb)) <= FACTOR:
                res.append(both)
        for key, cue_pre, arr in (("a", pa, pre_ctl_a), ("b", pb, pre_ctl_b)):
            arr = np.array(arr)
            pct[key].append(((arr < cue_pre).sum() + 0.5 * (arr == cue_pre).sum()) / len(arr))
        unmatched_ctl[c["day"]].append(statistics.mean(allres))
        if len(res) < MIN_MATCH or pa <= 0 or pb <= 0:
            abst.append((c["ra"], c["rb"], len(res)))
            continue
        obs[c["day"]].append(1.0 if hit else 0.0)
        ctl[c["day"]].append(statistics.mean(res))
        outcomes.append(np.array(res, dtype=float))
        days.append(c["day"])
        print("cue %d/%d %s pre %.2f/%.2f post %.2f/%.2f hit %d matched %d ctl %.3f"
              % (c["ra"], c["rb"], c["day"], pa, pb, qa, qb, hit, len(res), statistics.mean(res)))
    print("abstained (rows, matched shifts):", abst)
    print("per date: n, cue rate, matched-control rate, unmatched-control rate")
    for d in sorted(obs):
        print(" ", d, len(obs[d]), round(statistics.mean(obs[d]), 4),
              round(statistics.mean(ctl[d]), 4), round(statistics.mean(unmatched_ctl[d]), 4))
    o, e = eq_date(obs), eq_date(ctl)
    print("equal-date cue %.4f, matched control %.4f, gain %.4f" % (o, e, o - e))
    print("unmatched (any pre) control equal-date %.4f" % eq_date(unmatched_ctl))
    o2, e2 = eq_date(obs, ("2015091",)), eq_date(ctl, ("2015091",))
    print("without 2015-04-01: cue %.4f, control %.4f, gain %.4f" % (o2, e2, o2 - e2))
    for skip in sorted(obs):
        print("  omit %s gain %.4f" % (skip, eq_date(obs, (skip,)) - eq_date(ctl, (skip,))))
    # Monte Carlo: one matched shift per cue.
    uniq = sorted(set(days))
    idx = [np.array([k for k, d in enumerate(days) if d == u]) for u in uniq]
    draws = np.empty(DRAWS)
    for r in range(DRAWS):
        pick = np.array([o_[rng.integers(len(o_))] for o_ in outcomes])
        draws[r] = np.mean([pick[ix].mean() for ix in idx])
    p = float((draws >= o - 1e-12).mean())
    print("MC equal-date draws: mean %.4f, 95%% range %.4f-%.4f, p(>= cue) %.4f"
          % (draws.mean(), np.quantile(draws, .025), np.quantile(draws, .975), p))
    # POST HOC (added after the first run): the same draws without 2015-04-01.
    keep = [k for k, u in enumerate(uniq) if u != "2015091"]
    d2 = np.empty(DRAWS)
    for r in range(DRAWS):
        pick = np.array([o_[rng.integers(len(o_))] for o_ in outcomes])
        d2[r] = np.mean([pick[idx[k]].mean() for k in keep])
    print("POST HOC MC without 2015-04-01: mean %.4f, 95%% range %.4f-%.4f, p(>= cue %.4f) %.4f"
          % (d2.mean(), np.quantile(d2, .025), np.quantile(d2, .975), o2, float((d2 >= o2 - 1e-12).mean())))
    print("pre percentile among own-tag shifts: median a %.3f, b %.3f; share > .5: a %d/%d, b %d/%d"
          % (np.median(pct["a"]), np.median(pct["b"]),
             sum(x > .5 for x in pct["a"]), len(pct["a"]),
             sum(x > .5 for x in pct["b"]), len(pct["b"])))
    survive = (o - e) >= 0.10 and p <= 0.05 and (o2 - e2) >= 0.10
    print("TEST 1 VERDICT:", "survives" if survive else "fails (not distinguishable from pre-level matched shifts)")
    return o - e, p


def test2(codas, matched_rows, tr, rng):
    print("\n== Test 2: single-tag rule on unmatched external codas, same 8 tags ==")
    per_tag = defaultdict(list)
    for c in codas:
        if not c.wearer and c.tag in tr and c.row not in matched_rows:
            per_tag[c.tag].append(c)
    obs, ctl, raw12 = defaultdict(list), defaultdict(list), defaultdict(list)
    outcomes, days = [], []
    counts = dict(candidates=0, taken=0, invalid=0, abstain=0, scored=0)
    for tag in sorted(per_tag):
        T = tr[tag]
        last = None
        for c in sorted(per_tag[tag], key=lambda z: z.t):
            counts["candidates"] += 1
            if last is not None and c.t - last < 8:
                continue
            last = c.t
            counts["taken"] += 1
            i = onset(float(c.t))
            if not T.valid(i):
                counts["invalid"] += 1
                continue
            pre, post = T.pre_post(i)
            hit = passes(pre, post)
            # unmatched +-12 s, as in the merged design
            sh = [passes(*T.pre_post(i + 120 * s)) for s in (-1, 1)]
            res = []
            if pre > 0:
                for dlt in SHIFTS:
                    j = i + 10 * dlt
                    if not T.valid(j):
                        continue
                    cp, cq = T.pre_post(j)
                    if cp > 0 and abs(math.log(cp / pre)) <= FACTOR:
                        res.append(passes(cp, cq))
            if len(res) < MIN_MATCH:
                counts["abstain"] += 1
                continue
            counts["scored"] += 1
            obs[c.day].append(1.0 if hit else 0.0)
            ctl[c.day].append(statistics.mean(res))
            raw12[c.day].append(statistics.mean(sh))
            outcomes.append(np.array(res, dtype=float))
            days.append(c.day)
    print("counts:", counts)
    print("per date: n, cue rate, matched-control rate, unmatched +-12 s rate")
    for d in sorted(obs):
        print(" ", d, len(obs[d]), round(statistics.mean(obs[d]), 4),
              round(statistics.mean(ctl[d]), 4), round(statistics.mean(raw12[d]), 4))
    o, e, u = eq_date(obs), eq_date(ctl), eq_date(raw12)
    print("equal-date cue %.4f, matched control %.4f, gain %.4f; unmatched +-12 s %.4f, gain %.4f"
          % (o, e, o - e, u, o - u))
    uniq = sorted(set(days))
    idx = [np.array([k for k, d in enumerate(days) if d == x]) for x in uniq]
    draws = np.empty(DRAWS)
    for r in range(DRAWS):
        pick = np.array([o_[rng.integers(len(o_))] for o_ in outcomes])
        draws[r] = np.mean([pick[ix].mean() for ix in idx])
    p = float((draws >= o - 1e-12).mean())
    print("MC equal-date draws: mean %.4f, 95%% range %.4f-%.4f, p(>= cue) %.4f"
          % (draws.mean(), np.quantile(draws, .025), np.quantile(draws, .975), p))
    print("TEST 2 VERDICT:", "single-tag settling beyond matched shifts"
          if (o - e) >= 0.10 and p <= 0.05 else "no single-tag settling beyond matched shifts")


def main(csv_path, folder):
    codas = read_codas(csv_path)
    cues, matched_rows = build_cues(codas)
    assert len(cues) == 51 and len(matched_rows) == 222
    tr = {t: Trace(folder, t) for t in PRH_SHA}
    rng = np.random.default_rng(20261222)
    test1(cues, tr, rng)
    test2(codas, matched_rows, tr, rng)


if __name__ == "__main__":
    # Optional third argument (post hoc sensitivity only): matching factor.
    if len(sys.argv) > 3:
        FACTOR = math.log(float(sys.argv[3]))
        print("POST HOC sensitivity: matching factor", sys.argv[3])
    main(sys.argv[1], sys.argv[2])
