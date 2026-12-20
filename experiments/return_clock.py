"""Forecast a marked wearer's next start. See return-clock-plan.md."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import numpy as np
import xlrd
from scipy.optimize import minimize
from scipy.special import expit

DAYS = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
EXTRA = "dswp-2014-2016-retagged-maor-2025.csv"
S = 1_000_000_000
STEP = S//4
AGE = np.array([1, 2, 3, 4, 6, 8])*STEP


def ns(t):
    return round(float(t)*S)


def disputed_rows(stream, details):
    """Compare day-matched S01 focal series on all tags, before selecting a view."""
    tags = {tag[:3] for tag in DAYS}
    groups = defaultdict(list)
    flagged, links = set(), Counter()
    for j, r in enumerate(csv.DictReader(stream), 2):
        tag = r["REC"][2:6]
        n = int(r["nClicks"])
        if tag[:3] not in tags or n < 4 or r["Whale"] != "1":
            continue
        gaps = [ns(r[f"ICI{k}"]) for k in range(1, n)]
        group = groups[tag[:3], n]
        for other, i, prev in group:
            if other != tag and all(abs(x-y) <= 2_000_000 for x, y in zip(gaps, prev)):
                flagged.update((i, j))
                links[tag[:3]] += 1
                if details:
                    print("disputed", other, i, tag, j)
        group.append((tag, j, gaps))
    print("candidate links", dict(links), "rows", len(flagged))
    return flagged


def records(root, transfer, audit, details):
    files = {path: sha for sha, path in (line.split() for line in
             Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
    files[EXTRA] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    data = defaultdict(list)
    flagged = set()
    for name in sorted(files):
        if transfer and not (name == EXTRA or name.startswith("S04/")):
            continue
        if not transfer and not name.endswith("sperm-whale-dialogues.csv"):
            continue
        file = root / name
        if hashlib.sha256(file.read_bytes()).hexdigest() != files[name]:
            raise ValueError(f"Check release of {name}")
        if name.startswith("S04/"):
            sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
            if (file.stem in ("sw140b_Coda_27", "sw143a_Coda_8")
                    or not set(sheet.col_values(1)[1:]) <= {0, 1}):
                print("omit sheet", file.stem, sheet.nrows-1)
                continue
            day = "20180523" if file.stem.startswith("sw143") else "20180520"
            for j in range(1, sheet.nrows):
                r = sheet.row_values(j)
                times = [ns(t) for t in r[4:] if t != ""]
                data[day, file.stem].append((times[0], j+1, r[1] == 1, times))
        else:
            with file.open(newline="") as stream:
                if audit and not transfer:
                    flagged = disputed_rows(stream, details)
                    stream.seek(0)
                for j, r in enumerate(csv.DictReader(stream), 2):
                    if name == EXTRA:
                        if r["Tag"] != "sw103a":
                            continue
                        day, focal = "20160412", float(r["Focal"]) == 1
                    else:
                        tag = r["REC"][2:6]
                        if tag not in DAYS:
                            continue
                        day, focal = DAYS[tag], r["Whale"] == "1"
                    gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(float(r["nClicks"])))]
                    times = list(accumulate(gaps, initial=ns(r["TsTo"])))
                    if any(g <= 0 for g in gaps):
                        raise ValueError(f"Nonpositive gap {name} row {j}")
                    data[day, r["REC"]].append((times[0], j, focal, times))
    return data, flagged


@dataclass
class Trial:
    day: str
    rec: str
    anchor: int
    target: int
    delay: float
    near: bool
    close: bool


def trials(root, transfer, audit=False, details=False):
    events, ticks, shifts = [], [], []
    counts = defaultdict(Counter)
    data, flagged = records(root, transfer, audit, details)
    for (day, rec), calls in sorted(data.items()):
        count = counts[day]
        marks = sorted((t, j) for _, j, _, ts in calls for t in ts)
        count.update(records=1, calls=len(calls), clicks=len(marks))
        a, b = [], []
        for t, j, focal, ts in sorted(calls):
            left = bisect_left(marks, (t-2_000_000,))
            right = bisect_right(marks, (t+2_000_000, float("inf")))
            conflict = any(k != j for _, k in marks[left:right])
            if focal:
                b.append((t, j, ts, conflict))
            elif conflict:
                count["A_conflict"] += 1
            else:
                a.append(t)
        start = len(ticks)
        onsets = [w[0] for w in b]
        count["B"] += len(b)
        for i, (t, j, ts, bad) in enumerate(b):
            if bad or (i+1 < len(b) and b[i+1][3]):
                count["conflict"] += 1
            elif not i or t-onsets[i-1] > 8*S:
                count["no_history"] += 1
            elif i+1 == len(b) or onsets[i+1]-t > 6*S:
                count["no_return"] += 1
            elif onsets[i+1]-t <= 2*STEP:
                count["early"] += 1
            else:
                first = bisect_left(onsets, t-8*S)
                disputed = [row for _, row, _, _ in b[first:i+2] if row in flagged]
                if disputed:
                    reason = ("disputed_endpoints" if j in flagged or b[i+1][1] in flagged
                              else "disputed_history")
                    count[reason] += 1
                    if details:
                        print("abstain", day, rec, j, b[i+1][1], reason, *disputed)
                    continue
                period = t-onsets[i-1]
                end = onsets[i+1]
                near = any(0 <= end-x <= 100_000_000 for x in a)
                close = any(abs(end-x) <= STEP for x in a)
                events.append(Trial(day, rec, j, b[i+1][1], (end-t)/S, near, close))
                count["eligible"] += 1
                for m in range(2, 23):
                    now = t+m*STEP
                    if now >= end:
                        break
                    n = bisect_right(ts, now)
                    ticks.append((len(events)-1, m-2, t, now, period/S,
                                  min(m*STEP/period, 3), n, (now-ts[n-1])/S,
                                  i-first, int(end-now <= STEP)))
        if len(ticks) > start:
            shifts.append((slice(start, len(ticks)), np.array(a, dtype=np.int64),
                           onsets[0], onsets[-1]))
    for d, c in sorted(counts.items()):
        print(d, dict(c))
    return events, np.array(ticks), shifts


def design(ticks, shifts, rng=None, delay=0):
    """Integer timestamps are exact at these recording lengths even in float64."""
    x = np.zeros((len(ticks), 7+21+6))
    x[:, :5] = ticks[:, 4:9]
    x[np.arange(len(x)), 7+ticks[:, 1].astype(int)] = 1
    for part, a, lo, hi in shifts:
        if rng is not None:
            inside = (a >= lo) & (a < hi)
            a = a.copy()
            a[inside] = lo+(a[inside]-lo+rng.integers(hi-lo)) % (hi-lo)
            a.sort()
        t, now = ticks[part, 2:4].T
        prior = np.searchsorted(a, t)
        upto = np.searchsorted(a, now-delay, side="right")
        x[part, 5] = prior-np.searchsorted(a, t-8*S)
        x[part, 6] = upto-prior
        if len(a):
            ages = np.where(upto > prior, now-a[upto-1], 10*S)
            bins = np.searchsorted(AGE, ages, side="right")
            x[part, -6:] = bins[:, None] == np.arange(6)
    return x


def fit(x, y, extra):
    n = x.shape[1] if extra else x.shape[1]-6
    mu, sd = x[:, :7].mean(0), x[:, :7].std(0)
    z = np.column_stack((np.ones(len(x)), (x[:, :7]-mu)/np.where(sd > 0, sd, 1), x[:, 7:n]))

    def objective(w):
        logits = z @ w
        loss = np.logaddexp(0, logits).sum()-y @ logits+2.5*(w[1:] @ w[1:])
        grad = z.T @ (expit(logits)-y)
        grad[1:] += 5*w[1:]
        return loss, grad

    result = minimize(objective, np.zeros(n+1), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 500})
    if not result.success:
        raise RuntimeError(result.message)
    w = result.x
    w[1:8] /= np.where(sd > 0, sd, 1)
    w[0] -= mu @ w[1:8]
    return np.pad(w, (0, x.shape[1]-n))


def models(x, y):
    return np.column_stack([fit(x, y, mode) for mode in (False, True)])


def loss(ticks, logits):
    ids, y = ticks[:, 0].astype(int), ticks[:, -1:]
    bits = np.logaddexp(0, logits*(1-2*y))/np.log(2)
    return np.column_stack([np.bincount(ids, weights=v) for v in bits.T])


def phase_clock(ticks, shifts):
    """Repeat the previous B interval's A pattern, without using fresh A onsets."""
    phase = np.zeros((len(ticks), 6))
    for part, a, _, _ in shifts:
        for i in range(part.start, part.stop):
            t, now, period = ticks[i, 2:5]
            period = round(period*S)
            old = a[(a >= t-period) & (a < t)]
            if old.size:
                age = ((now-old) % period).min()
                k = np.searchsorted(AGE, age, side="right")
                if k < 6:
                    phase[i, k] = 1
    return phase


def evaluate(sample, details, trained=None, diagnostic=False, delay=0):
    events, ticks, shifts = sample
    days = np.array([e.day for e in events])
    groups = [days == d for d in np.unique(days)]
    x = design(ticks, shifts, delay=delay)
    if delay:
        print("affected ticks", np.any(x != design(ticks, shifts), axis=1).sum())
    if diagnostic:
        x = np.column_stack((x[:, :-6], phase_clock(ticks, shifts), x[:, -6:]))
    if trained is None:
        logits = np.zeros((len(x), 2))
        for g in groups:
            test = g[ticks[:, 0].astype(int)]
            w = models(x[~test], ticks[~test, -1])
            logits[test] = x[test] @ w[1:]+w[0]
    else:
        logits = x @ trained[1:]+trained[0]
    scores = loss(ticks, logits)
    brier = (expit(logits)-ticks[:, -1:])**2
    if details and not diagnostic:
        for e, (b, u) in zip(events, scores):
            print("trial", e.day, e.rec, e.anchor, e.target, f"{e.delay:.7f}", int(e.near),
                  f"{b:.7f} {u:.7f} {b-u:+.7f}")
    near = np.array([e.near for e in events])
    for g in groups:
        rows = g[ticks[:, 0].astype(int)]
        print(days[g][0], g.sum(), "returns", rows.sum(), "steps", "bits", scores[g].mean(0),
              "Brier", brier[rows].mean(0), "updated wins", (scores[g, 0] > scores[g, 1]).sum())
    weights = sum(g/g.sum() for g in groups)/len(groups)
    base, full = weights @ scores
    print(len(events), f"returns, bits {base:.7f} {full:.7f} gain {base-full:+.7f}")
    gains = scores[:, 0]-scores[:, 1]
    print("omit one test day", [round(float(gains[~g] @ weights[~g]/weights[~g].sum()), 6)
                                for g in groups])
    print("lead >100ms", (~near).sum(), np.mean([gains[g & ~near].mean() for g in groups]))
    if trained is None:
        return models(x, ticks[:, -1])
    if diagnostic or delay:
        return
    close = np.array([e.close for e in events])
    print("exclude ±250ms", (~close).sum(), np.mean([gains[g & ~close].mean() for g in groups]))
    recs = np.array([e.rec for e in events])
    for rec in np.unique(recs):
        print("record", rec, (recs == rec).sum(), round(float(gains[recs == rec].mean()), 6))
    for g in groups:
        active = g[ticks[:, 0].astype(int)] & (x[:, -6] == 1)
        print("fresh", days[g][0], int(ticks[active, -1].sum()), "of", active.sum(),
              "expected", expit(logits[active]).sum(0))
    rng = np.random.default_rng(19)
    null = []
    for _ in range(999):
        shuffled = design(ticks, shifts, rng)
        b, f = weights @ loss(ticks, shuffled @ trained[1:]+trained[0])
        null.append(b-f)
    print("shift mean", np.mean(null), "tail", (1+sum(v >= base-full-1e-12 for v in null))/1000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--development-only", action="store_true")
    parser.add_argument("--original", action="store_true", help="replay before cross-tag audit")
    args = parser.parse_args()
    dev = trials(args.root, False, not args.original, args.details)
    w = evaluate(dev, args.details)
    print("age log odds coefficients", w[-6:, 1])
    if not args.development_only:
        transfer = trials(args.root, True)
        evaluate(transfer, args.details, w)
        print("post hoc phase clock")
        phase_w = evaluate(dev, False, diagnostic=True)
        evaluate(transfer, False, phase_w, diagnostic=True)
        print("post hoc 2 ms delay")
        delayed = evaluate(dev, False, delay=2_000_000)
        evaluate(transfer, False, delayed, delay=2_000_000)
