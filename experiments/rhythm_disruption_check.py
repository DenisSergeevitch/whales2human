"""T-874 second implementation, written by OpenAI Codex (gpt-6.3-astra) from
rhythm-disruption-plan.md at 10daa623 only, without reading rhythm_disruption.py.

Run from the repository root: python -I -B experiments/rhythm_disruption_check.py INPUT_ROOT [--half 50|25]
--half 50 (default) follows the erratum: #18 posture halves of the 10 s before first-10.
--half 25 is the literal frozen wording (halves of the last 5 s); the other split is
reported as the alternative line. No fitting before identification.
"""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import pairwise
from math import log
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from acceleration import DEPLOYMENTS, measurements, possible_copy, read_calls, verified

ROOT = None  # set from the command line
HALF = 50
TAGS = tuple(DEPLOYMENTS)
DATES = tuple(DEPLOYMENTS[t][0] for t in TAGS)
FOLD = (0, 1, 2, 3, 4, 4, 5)
MIN_GAP, CONFLICT, STABLE = map(Decimal, (".015", ".005", ".010"))


@dataclass(frozen=True)
class Opening:
    row: int
    rec: str
    role: int
    times: tuple
    contour: tuple

    @property
    def first(self):
        return self.times[0]

    @property
    def fifth(self):
        return self.times[-1]


def contour(times):
    gaps = [b - a for a, b in pairwise(times)]
    return tuple(int(b - a > STABLE) - int(b - a < -STABLE) for a, b in pairwise(gaps))


def metadata():
    # read_calls supplies exact click times but discards the full REC and role.
    with verified(ROOT, "S01/sperm-whale-dialogues.csv").open(
            encoding="utf-8-sig", newline="") as stream:
        return {i: (r["REC"], int(r["Whale"])) for i, r in enumerate(csv.DictReader(stream), 2)
                if r["REC"][:6] in DEPLOYMENTS}


def openings(calls, meta, counts):
    marks = sorted((t, c.row) for c in calls for t in c.clicks)
    counts.update(rows=len(calls), clicks=len(marks), wearer=sum(c.wearer for c in calls),
                  short=sum(not c.wearer and len(c.clicks) < 5 for c in calls))
    complete = sorted((c.clicks[4], c.row, c.clicks[:5], c.wearer)
                      for c in calls if len(c.clicks) >= 5)
    prior = []
    for fifth, row, times, wearer in complete:
        # #18 screens against ALL earlier complete openings, even excluded ones.
        prior.append(times)
        if wearer:
            continue
        if any(b - a < MIN_GAP for a, b in pairwise(times)):
            counts["gap"] += 1
            continue
        lo = bisect_left(marks, (times[0] - Decimal(".5"),))
        hi = bisect_right(marks, (fifth, float("inf")))
        if any(abs(t - click) <= CONFLICT for t, other in marks[lo:hi]
               if other != row for click in times):
            counts["conflict"] += 1
            continue
        if any(possible_copy(old, times) for old in prior[:-1]):
            counts["copy"] += 1
            continue
        counts["clean"] += 1
        yield Opening(row, *meta[row], times, contour(times))


def match(clean, same_role=False, raw=None):
    if raw is not None:
        # Alternative suggested by the scout counts. Select latest, then screen.
        passed = {c.row for c in clean}
        for cur in clean:
            prev = max((o for o in raw if o.rec == cur.rec and o.fifth < cur.first
                        and (not same_role or o.role == cur.role)),
                       key=lambda o: (o.fifth, o.row), default=None)
            if (prev and prev.row in passed and cur.first - prev.fifth <= 10
                    and not possible_copy(prev.times, cur.times)):
                yield cur, prev
        return
    by_rec = defaultdict(list)
    for cur in clean:
        candidates = by_rec[cur.rec]
        for prev in reversed(candidates):
            gap = cur.first - prev.fifth
            if gap > 10:
                break
            if gap <= 0 or (same_role and cur.role != prev.role):
                continue
            if not possible_copy(prev.times, cur.times):
                yield cur, prev
                break
        candidates.append(cur)


def disruption(cur, prev):
    return sum(a != b for a, b in zip(cur.contour, prev.contour))


def acoustic(scout=False):
    meta, calls = metadata(), read_calls(ROOT)
    for i, tag in enumerate(TAGS):
        counts = Counter()
        clean = list(openings(calls[tag], meta, counts))
        raw = None
        if scout:
            raw = [Opening(c.row, *meta[c.row], c.clicks[:5], contour(c.clicks[:5]))
                   for c in calls[tag] if not c.wearer and len(c.clicks) >= 5]
        pairs = list(match(clean, raw=raw))
        counts["pairs"] = len(pairs)
        counts["none"] = len(clean) - len(pairs)
        counts["changed"] = sum(disruption(c, p) > 0 for c, p in pairs)
        assert counts["rows"] == sum(counts[k] for k in
                                     ("wearer", "short", "gap", "conflict", "copy", "clean"))
        starts = [sorted(c.clicks[0] for c in calls[tag] if c.wearer == w) for w in (True, False)]
        yield i, counts, starts, pairs, list(match(clean, True, raw))


def movement(samples, first, fifth, half):
    if first < 210 or fifth + 110 > len(samples):
        return "bounds"
    if fifth - (first - 10) < 5:
        return "brief"
    acc = samples[:, 0]
    segments = (acc[first-210:first-110], acc[first-110:first-10],
                acc[first-10:fifth], acc[fifth+10:fifth+110])
    sd = np.array([a.std(ddof=0) for a in segments])
    end = first - 10
    posture = samples[end-2*half:end, 1:].reshape(2, half, 2).mean(axis=1).ravel()
    if not (np.isfinite(sd).all() and np.all(sd > 0) and np.isfinite(posture).all()):
        return "invalid"
    return (*np.log(sd[:2]), *posture, log(sd[2])), log(sd[3])


@dataclass(frozen=True)
class Forecast:
    day: int
    current: Opening
    previous: Opening
    context: tuple
    real: tuple
    placebo: tuple | None

    @property
    def changed_role(self):
        return int(self.current.role != self.previous.role)

    @property
    def cue(self):
        return disruption(self.current, self.previous)


def forecasts(i, pairs, starts, samples, half, counts):
    for cur, prev in pairs:
        first, fifth = int(cur.first * 10), int(cur.fifth * 10)
        real = movement(samples, first, fifth, half)
        if isinstance(real, str):
            counts[real] += 1
            continue
        s = fifth - first + 120
        placebo = movement(samples, first-s, fifth-s, half)
        if isinstance(placebo, str):
            counts["noP"] += 1
            placebo = None
        else:
            assert np.isclose(placebo[1], real[0][1], atol=1e-14, rtol=0)
        history = tuple(bisect_left(times, cur.first - 1) - bisect_left(times, cur.first - 21)
                        for times in starts)
        context = (*history, *prev.contour, log(cur.fifth - cur.first),
                   log(prev.fifth - prev.first), log(cur.first - prev.fifth),
                   int(cur.role != prev.role))
        yield Forecast(i, cur, prev, context, real, placebo)


def cohort(scout=False, half=25):
    ledger, main, same, spaced = [], [], [], []
    for i, ct, starts, pairs, same_pairs in acoustic(scout):
        samples = measurements(ROOT, TAGS[i])
        events = list(forecasts(i, pairs, starts, samples, half, ct))
        main.extend(events)
        last = None
        for e in events:
            if last is None or e.current.fifth - last >= 11:
                spaced.append(e)
                last = e.current.fifth
                ct["spaced"] += 1
            ct[str(e.cue)] += 1
        role_events = list(forecasts(i, same_pairs, starts, samples, half, Counter()))
        same.extend(role_events)
        ct["same"] = len(role_events)
        ct["n"] = len(events)
        ct["pos"] = sum(e.cue > 0 for e in events)
        ct["both"] = ct["n"] - ct["noP"]
        assert ct["pairs"] == ct["n"] + ct["bounds"] + ct["brief"] + ct["invalid"]
        ledger.append(ct)
    return ledger, main, same, spaced


def arrays(events, placebo):
    movement_data = [e.placebo if placebo else e.real for e in events]
    x = np.array([m[0] + e.context for m, e in zip(movement_data, events)], dtype=float)
    y = np.array([m[1] for m in movement_data], dtype=float)
    assert x.shape == (len(events), 16)
    return x, y, np.array([e.day for e in events]), np.array([e.cue for e in events])


def ridge(x, y, days):
    folds = np.take(FOLD, days)
    pred = np.empty_like(y)
    slopes = []
    for fold in np.unique(folds):
        train = folds != fold
        mean = x[train].mean(axis=0)
        sd = x[train].std(axis=0)
        # Same-role analysis has a constant zero role-change indicator.
        keep = sd > 0
        z = (x[:, keep] - mean[keep]) / sd[keep]
        ztrain = z[train]
        intercept = y[train].mean()
        b = np.linalg.solve(ztrain.T @ ztrain + 10 * np.eye(ztrain.shape[1]),
                            ztrain.T @ (y[train] - intercept))
        pred[~train] = intercept + z[~train] @ b
        slopes.append(b[-1] / sd[-1] if keep[-1] else 0.)
    loss = (y - pred) ** 2
    return np.array([loss[days == d].mean() for d in np.unique(days)]), np.array(slopes)


@dataclass(frozen=True)
class Result:
    h: np.ndarray
    d: np.ndarray
    slopes: np.ndarray

    @property
    def gain(self):
        return self.h.mean() - self.d.mean()

    @property
    def rel(self):
        return self.gain / self.h.mean()


def score(events, placebo=False):
    x, y, days, cue = arrays(events, placebo)
    h, _ = ridge(x, y, days)
    d, slopes = ridge(np.column_stack((x, cue)), y, days)
    return Result(h, d, slopes)


def rotation(events, result):
    x, y, days, cue = arrays(events, False)
    prev = np.array([e.previous.contour for e in events])
    cur = np.array([e.current.contour for e in events])
    bins = defaultdict(list)
    for i, e in enumerate(events):
        bins[e.day, e.previous.contour, e.changed_role].append(i)
    order = lambda j: (events[j].current.fifth, events[j].current.row)
    blocks = [sorted(bins[k], key=order) for k in sorted(bins)]
    sizes = np.array(list(map(len, blocks)))
    rng = np.random.default_rng(0)
    shifts = rng.integers(sizes, size=(999, len(blocks)))
    # Map each destination to the source of a positive circular roll.
    src = np.empty((999, len(events)), dtype=int)
    for j, block in enumerate(blocks):
        src[:, block] = np.take(block, (np.arange(len(block)) - shifts[:, j, None]) % len(block))
    assert np.array_equal(cue, (prev != cur).sum(axis=1))
    shuffled = (cur[src] != prev).sum(axis=2)
    gains = np.empty(999)
    for i, cues in enumerate(shuffled):
        loss, _ = ridge(np.column_stack((x, cues)), y, days)
        gains[i] = result.h.mean() - loss.mean()
    exceed = np.count_nonzero(gains >= result.gain)
    return exceed, (1 + exceed) / 1000


def decide(real, tail, omit, placebo, paired):
    if real.gain <= 0 or np.sum(real.slopes < 0) > 3:
        return "FAILED"
    if (real.rel >= .02 and np.sum(real.slopes > 0) >= 5 and tail <= .05
            and omit.gain > 0 and placebo.rel < min(.02, paired.rel)):
        return "SUPPORTED (exploratory candidate)"
    return "INCONCLUSIVE"


def table(out, header, rows):
    data = [header.split()] + [list(map(str, row)) for row in rows]
    widths = [max(map(len, col)) for col in zip(*data, strict=True)]
    for label, *values in data:
        out.append(" ".join([label.ljust(widths[0])] +
                            [v.rjust(w) for v, w in zip(values, widths[1:])]))


def counts_table(out, ledger, fields):
    keys = fields.split()
    table(out, "date " + fields,
          [[date, *(ct[k] for k in keys)] for date, ct in
           zip((*DATES, "total"), [*ledger, sum(ledger, Counter())])])


def report(out, scout=False):
    ledger, main, same, spaced = cohort(scout, half=HALF)
    if not scout:
        counts_table(out, ledger, "rows clicks wearer short gap conflict copy clean")
    else:
        assert sum(c["pairs"] for c in ledger) == 870
        assert [c["changed"] for c in ledger] == [23, 11, 25, 322, 63, 103, 79]
    num = sum(c["pos"] >= 40 for c in ledger)
    counts_table(out, ledger, "none pairs changed bounds brief invalid n 0 1 2 3 pos noP same spaced")
    out.append(f"Identification: {num}/7 dates with >=40 disrupted forecasts. " +
               ("PASS" if num >= 4 else "IDENTIFICATION GAP"))
    if num < 4:
        return
    real = score(main)
    both = [e for e in main if e.placebo is not None]
    paired, placebo = score(both), score(both, True)
    omit_set = [e for e in main if DATES[e.day] != "2015-03-02"]
    omit = score(omit_set)
    exceed, tail = rotation(main, real)
    rows = [[date, len([e for e in main if e.day == i]), f"{h:.8f}", f"{d:.8f}",
             f"{h-d:+.8f}", "-"] for i, (date, h, d) in enumerate(zip(DATES, real.h, real.d))]
    def line(label, events, result):
        rows.append([label, len(events), f"{result.h.mean():.8f}", f"{result.d.mean():.8f}",
                     f"{result.gain:+.8f}", f"{result.rel:+.5%}"])
    line("real", main, real)
    line("omit-2015-03-02", omit_set, omit)
    line("real-both", both, paired)
    line("placebo-both", both, placebo)
    line("same-role", same, score(same))
    line("spaced", spaced, score(spaced))
    other = 75 - HALF
    _, alt, _, _ = cohort(scout, half=other)
    line(f"posture-{other}", alt, score(alt))
    table(out, "date/fit n MSE_H MSE_D G relative", rows)
    out.append("Slopes " + " ".join(f"{label} {v:+.8f}" for label, v in
               zip(("106a", "114b", "119a", "061b", "078a+085a", "090a"), real.slopes)))
    out.append(f"Positive {sum(real.slopes>0)}/6. Rotations >= G {exceed}/999, tail {tail:.3f}.")
    out.append("Verdict: " + decide(real, tail, omit, placebo, paired))


def main():
    out = ["Rhythm disruption | 10daa623 | exploratory | S01 + 7 S06 verified",
           "PRIMARY: latest qualifying completed opening"]
    report(out)
    out.extend(["", "SCOUT CHECK: screen only the latest completed opening (matches scout counts)"])
    report(out, True)
    out.extend(["", "Choices and keys",
        "Tag-wide #18 marks and copy pool. Exclusions in table order. Clean minus none = pairs.",
        "Same full REC. Latest by fifth click, then CSV row. Changed = disrupted pairs before coverage.",
        "Bounds, brief (<5 issue samples), invalid (nonfinite or zero SD) remove real rows. Pos = n minus bin 0.",
        "NoP counts missing placebo among real rows. Identification requires >=40 per date on >=4 dates.",
        f"Posture uses two {HALF}-sample halves ending at first-10; posture-{75-HALF} checks the other split.",
        "Start counts use [t1-21,t1-1) across tag. Exact times for spans, delays and spacing. Population SD.",
        "Fit all listed predictors, weight training rows equally and score dates equally. Refit each subset.",
        "Same-role reselects prior and drops constant indicator. Spaced keeps covered rows >=11 s apart per tag.",
        "Slopes per disruption unit by held-out tag. Compare placebo to real on both-covered rows.",
        "Rotations use default_rng(0), draw-major sorted strata, fifth-click order, positive rolls including zero."])
    print("\n".join(out))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--half", type=int, choices=(25, 50), default=50)
    args = parser.parse_args()
    ROOT, HALF = args.root, args.half
    main()
