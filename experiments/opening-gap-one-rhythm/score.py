#!/usr/bin/env python3
"""Score plan.md: the opening gap against the rest of a coda inside one rhythm band (numpy)."""

import argparse
import csv
import hashlib
import io
import json
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation, getcontext

import numpy as np

getcontext().prec = 40
SHA256 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
LOG_BANDS = {"left": ("-.12", ".12"), "middle": (".20", ".44"), "right": (".52", ".76")}
BANDS = {k: (Decimal(a).exp(), Decimal(b).exp()) for k, (a, b) in LOG_BANDS.items()}
EXPECTED = {"codas": 1269, "strata": 13, "dates": 13, "left": 229, "middle": 26, "right": 604, "outside": 410}
BAR_R2, BAR_P = 0.0493, 0.05
MIN_DATES, MIN_CODAS = 8, 100
SWEEPS, N_NULL = 50, 1999
SEEDS = {"left": 20270102, "right": 20270103}
SEED_BOOT, B_BOOT = 20270104, 2000
WORLD_SEED, WORLDS, WORLD_N = 5076, 100, 199
WORLD_MU = {"left": (0.2, 0.2, 0.2, 0.2), "right": (0.2, 0.2, 0.1055, 0.1055)}
WORLD_S = (0.0, 0.055, 0.11)


def band_of(g):
    ratio = (g[0] + g[1]) / (g[2] + g[3])
    return next((k for k, (lo, hi) in BANDS.items() if lo <= ratio < hi), "outside")


def load(text):
    """Return kept codas [(date, group, band, gaps)] in the order of plan.md."""
    days = defaultdict(list)
    for row in csv.DictReader(io.StringIO(text)):
        group = row["grpvar"].strip()
        if row["recloc"].strip() != "CAR" or not group.isdecimal() or not int(group):
            continue
        try:
            day = datetime.strptime(row["date"].strip(), "%m/%d/%Y").date()
            if day.year > 1995 or day.year != int(row["year"]) or row["nclicks"].strip() != "5":
                continue
            gaps = tuple(Decimal(row[f"ICI{i}"].strip()) for i in range(1, 5))
        except (ValueError, InvalidOperation):
            continue
        if any(not g.is_finite() or g <= Decimal(".015") for g in gaps):
            continue
        days[day.isoformat()].append((group, gaps))
    strata = defaultdict(list)
    for day, rows in days.items():
        kept = []
        for group, gaps in rows:
            if any(all(abs(a - b) < Decimal(".002") for a, b in zip(gaps, old)) for old in kept):
                continue
            kept.append(gaps)
            strata[day, group].append(gaps)
    return [(day, group, band_of(g), g)
            for (day, group), rows in sorted(strata.items()) if len(rows) >= 20 for g in rows]


def intake(codas):
    got = {"codas": len(codas), "strata": len({c[:2] for c in codas}), "dates": len({c[0] for c in codas})}
    got.update({k: sum(c[2] == k for c in codas) for k in (*BANDS, "outside")})
    return got


class Band:
    """The codas of one band, sorted by date. Each date is one cell."""

    def __init__(self, name, dates, gaps):
        order = sorted(range(len(dates)), key=lambda i: dates[i])
        self.name = name
        self.g = np.array([[float(v) for v in gaps[i]] for i in order])
        self.dates = sorted(set(dates))
        self.cell = np.array([self.dates.index(dates[i]) for i in order])
        self.size = np.bincount(self.cell)
        self.start = np.concatenate([[0], np.cumsum(self.size)[:-1]])
        self.x = np.log(self.g[:, 0])
        self.y = np.log(self.g[:, 1:].sum(axis=1))
        m = self.size
        self.mx = np.add.reduceat(self.x, self.start) / m
        self.my = np.add.reduceat(self.y, self.start) / m
        self.dx = self.x - self.mx[self.cell]
        self.sxx = np.add.reduceat(self.dx ** 2, self.start)
        self.sxx[m < 2] = 0
        self.syy = np.add.reduceat((self.y - self.my[self.cell]) ** 2, self.start)
        self.lo, self.hi = (math.exp(float(v)) for v in LOG_BANDS[name])
        assert self.inside(np.arange(len(self.x)), np.arange(len(self.x))).all()

    def inside(self, head, tail):
        """May coda `head` (first gap) take the other three gaps of coda `tail`?"""
        ratio = (self.g[head, 0] + self.g[tail, 1]) / (self.g[tail, 2] + self.g[tail, 3])
        return (ratio >= self.lo) & (ratio < self.hi)

    def enough(self):
        used = self.sxx > 1e-12
        return {"dates": int(used.sum()), "codas": int(self.size[used].sum())}

    def score(self, idx):
        """idx: (chains, codas), the coda whose other gaps each coda holds."""
        cross = np.add.reduceat(self.y[idx] * self.dx, self.start, axis=1)
        cross[:, self.size < 2] = 0
        m, mx, my = self.size, self.mx, self.my
        paired = m >= 2
        e0 = np.zeros(len(m))
        e1 = np.zeros((len(idx), len(m)))
        for d in range(len(m)):
            train = np.arange(len(m)) != d
            count = m[train].sum()
            sxx = self.sxx[train & paired].sum()
            if count < 2 or sxx <= 1e-12:
                continue
            ax = (m[train] * mx[train]).sum() / count
            ay = (m[train] * my[train]).sum() / count
            b = cross[:, train].sum(axis=1) / sxx
            own_sxx = np.add.reduceat(self.dx ** 2, self.start)[d]
            e0[d] = self.syy[d] + m[d] * (my[d] - ay) ** 2
            sxy = cross[:, d] + m[d] * (my[d] - ay) * (mx[d] - ax)
            e1[:, d] = e0[d] - 2 * b * sxy + b * b * (own_sxx + m[d] * (mx[d] - ax) ** 2)
        r2 = 1 - e1.sum(axis=1) / e0.sum()
        r = cross.sum(axis=1) / math.sqrt(self.sxx.sum() * self.syy[paired].sum())
        return r2, r, e0, e1, cross

    def sweeps(self, idx, n, rng):
        """n sweeps of admissible swaps on every chain, in place. Returns (made, offered)."""
        pairs = [(s + k, s + k + 1) for s, m in zip(self.start, self.size) for k in range(0, m - 1, 2)]
        p0, p1 = (np.array(v) for v in zip(*pairs))
        made = offered = 0
        for _ in range(n):
            order = np.argsort(rng.random(idx.shape) + self.cell, axis=1)
            i, j = order[:, p0], order[:, p1]
            ti = np.take_along_axis(idx, i, axis=1)
            tj = np.take_along_axis(idx, j, axis=1)
            offer = rng.random(i.shape) < 0.5
            ok = offer & self.inside(i, tj) & self.inside(j, ti)
            np.put_along_axis(idx, i, np.where(ok, tj, ti), axis=1)
            np.put_along_axis(idx, j, np.where(ok, ti, tj), axis=1)
            made += int(ok.sum())
            offered += int(offer.sum())
        return made, offered


def test(band, rng, sweeps, n_null):
    observed = np.arange(len(band.x))[None, :]
    r2, r, e0, e1, cross = band.score(observed)
    z = observed.copy()
    band.sweeps(z, sweeps, rng)
    chains = np.repeat(z, n_null, axis=0)
    made, offered = band.sweeps(chains, sweeps, rng)
    n2, nr, _, ne1, ncross = band.score(chains)
    out = {"r2": float(r2[0]), "r": float(r[0]),
           "p": float((1 + (n2 >= r2[0] - 1e-12).sum()) / (n_null + 1)),
           "null_r2_median": float(np.median(n2)), "null_r2_p95": float(np.percentile(n2, 95)),
           "null_r_median": float(np.median(nr)), "null_r_p95": float(np.percentile(nr, 95)),
           "r2_minus_null_median": float(r2[0] - np.median(n2)),
           "swaps_made_of_offered": made / offered,
           "share_of_codas_with_other_gaps_moved": float((chains != observed).mean())}
    return out, (e0, e1[0], ne1.mean(axis=0), cross[0], np.median(ncross, axis=0))


def percentile(values, q):
    values = sorted(values)
    i = q * (len(values) - 1)
    lo = int(i)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (i - lo)


def intervals(band, e0, e1, null_e1, cross):
    rng = random.Random(SEED_BOOT)
    D = len(band.dates)
    syy = np.where(band.size >= 2, band.syy, 0)
    r2, gain, r = [], [], []
    for _ in range(B_BOOT):
        pick = [rng.randrange(D) for _ in range(D)]
        a = e0[pick].sum()
        r2.append(float(1 - e1[pick].sum() / a))
        gain.append(float((null_e1[pick].sum() - e1[pick].sum()) / a))
        r.append(float(cross[pick].sum() / math.sqrt(band.sxx[pick].sum() * syy[pick].sum())))
    return {k: [percentile(v, 0.025), percentile(v, 0.975)]
            for k, v in (("r2_ci95", r2), ("r2_minus_null_ci95", gain), ("r_ci95", r))}


def per_date(band, e0, e1, cross, null_cross):
    out = []
    for d, day in enumerate(band.dates):
        m = int(band.size[d])
        syy = band.syy[d]
        den = math.sqrt(band.sxx[d] * syy) if m >= 3 else 0
        out.append({"date": day, "codas": m,
                    "r": float(cross[d] / den) if den else None,
                    "null_r_median": float(null_cross[d] / den) if den else None,
                    "r2_held_out": float(1 - e1[d] / e0[d]) if e0[d] else None})
    return out


def verdict(result, power):
    holds = result["p"] <= BAR_P and result["r2"] >= BAR_R2
    if power["0.0"]["holds"] > 0.10:
        return "CANNOT_TELL"
    if holds:
        return "HOLDS"
    if result["p"] > BAR_P and power["0.055"]["holds"] >= 0.80:
        return "ONLY_RHYTHM"
    return "CANNOT_TELL"


def band_data(codas, name, without=None):
    rows = [c for c in codas if c[2] == name and c[0] != without]
    return Band(name, [c[0] for c in rows], [c[3] for c in rows])


def band_alone(codas):
    """Held-date R^2 on all codas against one training mean."""
    dates = sorted({c[0] for c in codas})
    data = [(c[0], c[2], math.log(c[3][0]), math.log(sum(float(v) for v in c[3][1:]))) for c in codas]
    sse = Counter()
    for held in dates:
        train = [c for c in data if c[0] != held]
        test_rows = [c for c in data if c[0] == held]
        for label, key in (("one", lambda c: ""), ("band", lambda c: c[1])):
            groups = defaultdict(list)
            cells = defaultdict(list)
            for c in train:
                groups[key(c)].append(c)
                cells[c[0], key(c)].append(c)
            means = {g: (sum(c[2] for c in v) / len(v), sum(c[3] for c in v) / len(v)) for g, v in groups.items()}
            sxx = sxy = 0.0
            for v in cells.values():
                mx, my = sum(c[2] for c in v) / len(v), sum(c[3] for c in v) / len(v)
                sxx += sum((c[2] - mx) ** 2 for c in v)
                sxy += sum((c[2] - mx) * (c[3] - my) for c in v)
            b = sxy / sxx
            for c in test_rows:
                mx, my = means[key(c)]
                sse[label] += (c[3] - my) ** 2
                sse[label + "+gap"] += (c[3] - my - b * (c[2] - mx)) ** 2
    r2 = {"first_gap": 1 - sse["one+gap"] / sse["one"], "band_mean": 1 - sse["band"] / sse["one"],
          "band_mean_plus_first_gap": 1 - sse["band+gap"] / sse["one"]}
    r2["first_gap_over_band_mean"] = 1 - sse["band+gap"] / sse["band"]
    return r2


def qualifying(codas):
    out = {}
    for name in BANDS:
        dates = [c[0] for c in codas if c[2] == name]
        rows = [c for c in codas if c[2] == name]
        cells = defaultdict(set)
        size = Counter(dates)
        for c in rows:
            cells[c[0]].add(c[3][0])
        used = [d for d in cells if len(cells[d]) >= 2]
        got = {"dates": len(used), "codas": sum(size[d] for d in used)}
        out[name] = {**got, "qualifies": got["dates"] >= MIN_DATES and got["codas"] >= MIN_CODAS}
    return out


def made_up(band, s, rng):
    """Gaps for the codas of `band` with a planted coda tempo SD s. Dates and counts only are kept."""
    mu = np.array(WORLD_MU[band.name])
    dates, gaps = [], []
    for day, m in zip(band.dates, band.size):
        tempo = rng.normal(0, 0.10)
        have = []
        while len(have) < m:
            g = mu * np.exp(tempo + rng.normal(0, s) + rng.normal(0, 0.10, 4))
            if band.lo <= (g[0] + g[1]) / (g[2] + g[3]) < band.hi:
                have.append(g)
        gaps += have
        dates += [day] * int(m)
    return Band(band.name, dates, gaps)


def worlds(codas):
    rng = np.random.default_rng(WORLD_SEED)
    out = {}
    for name, q in qualifying(codas).items():
        if not q["qualifies"]:
            continue
        real = band_data(codas, name)
        out[name] = {}
        for s in WORLD_S:
            got = [test(made_up(real, s, rng), rng, SWEEPS, WORLD_N)[0] for _ in range(WORLDS)]
            out[name][str(s)] = {
                "holds": sum(g["p"] <= BAR_P and g["r2"] >= BAR_R2 for g in got) / WORLDS,
                "p_at_most_0.05": sum(g["p"] <= BAR_P for g in got) / WORLDS,
                "median_r": float(np.median([g["r"] for g in got])),
                "median_null_r": float(np.median([g["null_r_median"] for g in got])),
                "median_r2": float(np.median([g["r2"] for g in got])),
                "median_null_r2": float(np.median([g["null_r2_median"] for g in got]))}
            print(name, s, out[name][str(s)], file=sys.stderr, flush=True)
    return out


def score(codas, power):
    out = {"intake": intake(codas), "qualifying": qualifying(codas), "bands": {}}
    for name, q in out["qualifying"].items():
        if not q["qualifies"]:
            out["bands"][name] = {"verdict": "NO_VERDICT"}
            continue
        band = band_data(codas, name)
        res, (e0, e1, null_e1, cross, null_cross) = test(band, np.random.default_rng(SEEDS[name]), SWEEPS, N_NULL)
        res["verdict"] = verdict(res, power[name])
        res.update(intervals(band, e0, e1, null_e1, cross))
        res["dates"] = per_date(band, e0, e1, cross, null_cross)
        long, _ = test(band, np.random.default_rng(SEEDS[name]), 4 * SWEEPS, N_NULL)
        res["sweeps_200"] = {k: long[k] for k in ("p", "null_r2_median", "null_r_median")}
        res["sweeps_200"]["verdict"] = verdict(long, power[name])
        day = min(band.dates, key=lambda d: (-int(band.size[band.dates.index(d)]), d))
        less = band_data(codas, name, without=day)
        left, _ = test(less, np.random.default_rng(SEEDS[name]), SWEEPS, N_NULL)
        res["without_largest_date"] = {"date": day, "codas": int(band.size[band.dates.index(day)]),
                                       **{k: left[k] for k in ("r2", "r", "p", "null_r2_median")},
                                       "verdict": verdict(left, power[name])}
        # post hoc, added after the results were seen: leave out each date in turn
        res["post_hoc_without_each_date"] = []
        for other in band.dates:
            one, _ = test(band_data(codas, name, without=other), np.random.default_rng(SEEDS[name]), SWEEPS, N_NULL)
            res["post_hoc_without_each_date"].append(
                {"date": other, **{k: one[k] for k in ("r2", "p", "null_r2_median")},
                 "verdict": verdict(one, power[name])})
        out["bands"][name] = res
    got = {v["verdict"] for v in out["bands"].values()} - {"NO_VERDICT"}
    out["answer"] = got.pop() if len(got) == 1 else "BAND_BY_BAND"
    out["band_alone"] = band_alone(codas)
    return out


def rounded(v):
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, dict):
        return {k: rounded(x) for k, x in v.items()}
    return [rounded(x) for x in v] if isinstance(v, list) else v


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("worlds", "score"))
    ap.add_argument("table", help="IDcallR_SpermWhaleCodas.csv of S19, version 2")
    ap.add_argument("--worlds", help="worlds.json, read by score")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    with open(args.table, "rb") as f:
        data = f.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("wrong S19 digest")
    codas = load(data.decode("utf-8-sig"))
    if intake(codas) != EXPECTED:
        sys.exit(f"intake differs from the plan, nothing scored: {intake(codas)}")
    if args.mode == "worlds":
        result = worlds(codas)
    else:
        with open(args.worlds, encoding="utf-8") as f:
            result = score(codas, json.load(f))
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(json.dumps(rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
