"""Conditional fine-shape forecasts and a shared-mark stress test. See plan.md."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SEC = 10**9
BASIS = np.array([[1, -1, -1, 1], [1, -3, 3, -1]]) / np.sqrt([[4], [20]])
GRID = np.arange(33) / 64
EPS = 1e-12


def rows(path, digest):
    src = Path(path).read_bytes()
    if hashlib.sha256(src).hexdigest() != digest:
        raise ValueError(f"unexpected SHA-256 for {path}")
    return csv.DictReader(src.decode("utf-8-sig").splitlines())


def ns(value):
    return round(Decimal(value or 0) * SEC)


@dataclass
class Call:
    line: int
    start: int
    end: int
    gaps: tuple
    why: str
    overlap: bool = False


def load(source):
    bounds = {}
    for r in rows(ROOT / "experiments/behaviour-labels/deployments.csv",
                  "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"):
        tag = r["tag"]
        suffix = "sw" + tag[5:]
        day = date(2000 + int(tag[2:4]), 1, 1) + timedelta(days=int(tag[5:8]) - 1)
        assert suffix not in bounds
        bounds[suffix] = (day, ns(r["on_whale_s"]), ns(r["off_whale_s"]))

    # Unite through non-focal lines too, even if two views disagree on count.
    table = dict(enumerate(rows(source,
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2))
    groups = {i: {i} for i in table}
    for r in rows(ROOT / "tools/coda-pairs.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if r["table"] == "S19A":
            joined = groups[int(r["line"])] | groups[int(r["other_line"])]
            for i in joined:
                groups[i] = joined

    focal = {i for i, r in table.items() if float(r["Focal"] or -1) == 1}
    calls, others, flow = defaultdict(list), defaultdict(list), Counter()
    for i, r in table.items():
        tag = r["Tag"]
        day, on, off = bounds[tag]
        g = tuple(ns(r[f"ICI{k}"]) for k in range(1, 41))
        start = ns(r["TsTo"])
        end = start + max(ns(r["Duration"]), sum(g))
        if i not in focal:
            if r["Focal"]:
                others[tag].append((start, end))
                flow["nonfocal"] += 1
            else:
                flow["unassigned"] += 1
            continue
        cutoff = {"sw091a": 6432, "sw078c": 16346}.get(tag, float("inf"))
        why = "eligible"
        if r["guy_coda_type"] != "1+1+3" or float(r["nClicks"]) != 5:
            why = "kind"
        elif min(g[:4]) < 15_000_000 or any(g[4:]):
            why = "gaps"
        elif start < on or end > off or end >= cutoff * SEC:
            why = "clock/attachment"
        elif len(groups[i] & focal) > 1:
            why = "conflict"
        flow[why] += 1
        calls[day, tag].append(Call(i, start, end, g[:4], why))
    print("All rows", len(table), "focal", len(focal), "flow", dict(flow))
    return calls, others


def runs(source):
    calls, others = load(source)
    chains = defaultdict(list)
    outcomes = Counter()
    for (day, tag), series in sorted(calls.items()):
        series.sort(key=lambda c: (c.start, c.line))
        run = []
        for i, b in enumerate(series):
            if b.why != "eligible":
                run = []
                continue
            b.overlap = any(s <= b.end and e >= b.start for s, e in others[tag])
            if run and not 0 < b.start - run[-1].end <= 30 * SEC:
                run = []
            run.append(b)
            if len(run) == 3:
                chains[day].append(run)  # this reference grows until the break
            if len(run) < 2:
                continue
            if i + 1 == len(series):
                outcomes["last"] += 1
            else:
                c = series[i+1]
                if c.why != "eligible":
                    outcomes[c.why] += 1
                elif not 0 < c.start - b.end <= 30 * SEC:
                    outcomes["pause"] += 1
                else:
                    outcomes["qualifies"] += 1
        print(day, tag, "focal", len(series), "eligible",
              sum(c.why == "eligible" for c in series), "groups",
              [len(r) for r in chains[day] if r[0] in series])
    print("Issues", outcomes.total(), dict(outcomes))
    return {day: rs for day, rs in chains.items() if rs}


def triples(chains, mode):
    for day, rs in chains.items():
        for run in rs:
            for i in range(0, len(run)-2, 3 if mode == "disjoint" else 1):
                triple = run[i:i+3]
                if mode != "no_overlap" or not any(c.overlap for c in triple):
                    yield day, triple


def scores(chains, mode="primary"):
    by_date = defaultdict(list)
    examples = []
    for day, triple in triples(chains, mode):
        z = np.log(np.array([c.gaps for c in triple]) / SEC)
        a, b, c = z.mean(axis=1, keepdims=True) if mode == "pace" else z @ BASIS.T
        d, e = b-a, c-(a+b)/2
        l, D, q = e @ e, 2 * (e @ d), d @ d
        by_date[day].append((l, D, q))
        examples.append((D/4-q/16, day, tuple(c.line for c in triple)))
    print("\n"+mode, len(examples), "triples", len(by_date), "dates")
    if not examples:
        return
    date_rows = []
    for day, records in by_date.items():
        l, D, q = np.mean(records, axis=0)
        date_rows.append([l, D, q])
        if mode == "primary":
            print(day, len(records), "L, L75, L100",
                  "%.9f %.9f %.9f" % (l, l-D/4+q/16, l-D/2+q/4))
    l, D, q = np.mean(date_rows, axis=0)
    opt = np.clip(D/(2*q), 0, 0.5) if q > 0 else 0
    print("L D Q", "%.10f %.10f %.10f" % (l, D, q))
    for t in [-.25, .25, .5, opt]:
        gain = t*D - t*t*q
        print("weight=%.7f error=%.10f saved=%+.5f%%" %
              (t+.5, l-gain, 100*gain/l if l else np.nan))
    if mode != "primary":
        return
    print("W T L", [sum(int(f(x)) for x, *_ in examples) for f in
                     [lambda x: x > EPS, lambda x: abs(x) <= EPS, lambda x: x < -EPS]])
    for name, (gain, day, ids) in [("best", max(examples)), ("worst", min(examples))]:
        print(name, "%.8f" % gain, day, ids)
    for i, day in enumerate(by_date):
        l, D, q = np.mean(np.delete(date_rows, i, axis=0), axis=0)
        t = np.clip(D/(2*q), 0, .5) if q > 0 else 0
        print("omit", day, "saved75, ceiling pct", "%+.5f %.5f" %
              (100*(D/4-q/16)/l, 100*t*(D-t*q)/l))


def shapes(gaps, pace=False):
    choices = [np.array(gaps)]
    for i in range(3):
        for shift in [-2_000_000, 2_000_000]:
            g = np.array(gaps)
            g[i] += shift
            g[i+1] -= shift
            choices.append(g)
    z = np.log(np.array(choices) / SEC)
    return z.mean(axis=1, keepdims=True) if pace else z @ BASIS.T


def coefficients(a, b, c):
    """Errors indexed by A choice, B choice and C choice."""
    a, b, c = a[:, None, None], b[None, :, None], c[None, None, :]
    e, d = c-(a+b)/2, b-a
    L, D, Q = ((u*v).sum(axis=-1) for u, v in [(e,e), (2*e,d), (d,d)])
    return L, D, Q


def objective(a, b, c):
    L, D, Q = coefficients(a, b, c)
    t = GRID[:, None, None, None]
    cost = np.concatenate([t*(D-t*Q)-.05*L, D[None], -D[None]])
    return cost, Q.max()


def stress_day(sequences):
    """Maximize every criterion separately with the same edit for each use."""
    k = len(GRID)+2
    one, none, free, loose = np.zeros((4, k))
    bound = 0
    n = 0
    for seq in sequences:
        m = len(seq[0])
        # dp[k,a,b] is the best prefix ending at edits a,b.
        dp = np.zeros((k, m, m))
        limited = np.full_like(dp, -np.inf)
        limited[:, 0, 0] = one
        limited[:, 0, 1:] = limited[:, 1:, 0] = none[:, None]
        for i in range(len(seq)-2):
            values, curvature = objective(*seq[i:i+3])
            dp = (dp[:, :, :, None]+values).max(axis=1)
            # At most one edited call in the date. An edit now needs an
            # entirely clean prefix. With no edit now, use any valid prefix.
            new = np.full_like(limited, -np.inf)
            new[:, :, 0] = (limited + values[:, :, :, 0]).max(axis=1)
            new[:, 0, 1:] = none[:, None] + values[:, 0, 0, 1:]
            limited = new
            none += values[:, 0, 0, 0]
            loose += values.max(axis=(1, 2, 3))
            bound += curvature
            n += 1
        one = limited.max(axis=(1, 2))
        free += dp.max(axis=(1, 2))
    return np.array([one, free, loose, none])/n, bound/n


def stress(chains):
    tests = [stress_day([[shapes(c.gaps) for c in r] for r in rs])
             for rs in chains.values()]
    avg = np.mean([t[0] for t in tests], axis=0)
    error = np.mean([t[1] for t in tests])/(4*64**2)
    print("\nstress, maximizing saving minus 5% of each assignment's own baseline")
    for name, row in zip(["one/date", "unlimited", "unlinked", "none"], avg):
        j = row[:-2].argmax()
        print(name, "D %.9f to %.9f, t=%.6f, grid %.10f, upper %.10f" %
              (-row[-1], row[-2], GRID[j], row[j], row[j]+error))


if __name__ == "__main__":
    chains = runs(sys.argv[1])
    for mode in ["primary", "disjoint", "no_overlap", "pace"]:
        scores(chains, mode)
    stress(chains)
