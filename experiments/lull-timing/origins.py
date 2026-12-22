"""T-931. Integrate the frozen timing rule over every shared grid origin."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from math import floor, gcd
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

T = 20_000  # per second. Even indices are 0.1 ms boundaries, odd ones are midpoints.
END = 2*T


def boundaries(marks, fs):
    # An integer-second endpoint can change sensor index every .10 or .04 s.
    cuts = set(range(0, END, gcd(T, round(T/fs))))
    for mark in marks:
        tick = int(mark.time*T)
        if tick % 2 or tick != mark.time*T:
            raise ValueError("Need finer time units")
        # Modulo two seconds, +2.5 and +12.5 have the same residue as +.5.
        for delay in (0, T//2, 3*T//2):
            b = (tick+delay) % END
            cuts.update([b, b+1])  # allow different answers at and just after a tie
    return sorted(cuts | {END})


def changes(root, tags, calls):
    updates = defaultdict(dict)
    lines, fixed, flow = set(), set(), Counter()
    for tag in tags:
        sensor = score.sensors(root, tag)
        cuts = boundaries(calls[tag], sensor[0])
        angles, counts, seen = {}, [], set()
        common = {r.line for r in calls[tag]}
        early = Counter()
        previous = None
        for a, b in zip(cuts, cuts[1:]):
            excluded = Counter()
            day = score.trials(tag, calls, sensor, {}, Decimal(a)/T,
                               angle_cache=angles, flow=excluded)
            if excluded["unknown"]:
                raise ValueError(f"Missing follow-up on {tag} at offset {a}/{T}")
            # Count midpoints in [a,b). Exact boundaries have zero duration.
            for reason, n in excluded.items():
                flow[reason] += n*(b//2-a//2)
            counts.append(len(day))
            seen.update(r.call.line for r in day)
            common.intersection_update(r.call.line for r in day)
            for r in day:
                if r.sign == 1:
                    early[r.call.line] += b//2-a//2
            # Include both the earlier control and the forecast even at exact ties.
            key = [(r.call.line, r.sign, r.features, r.net[0], r.net[2], r.net[6], r.net[8])
                   for r in day]
            if key != previous:
                updates[a][tag] = day
                previous = key
        if any(early[i] != T//2 for i in common):
            raise ValueError("Unequal time in the two classes")
        print(tag, "scored", min(counts), max(counts), "unique", len(seen), "fixed", len(common),
              sorted(seen) if tag == "103a" else "")
        lines.update(seen)
        fixed.update(common)
    print("distinct lines", len(lines), "fixed", len(fixed), "mean exclusions",
          {k: n/T for k, n in flow.items()})
    return updates, fixed


def exact_interval(gains):
    """Equal probability for every ordered date resample (6**6 here)."""
    totals = np.array([0.])
    for _ in gains:
        totals = (totals[:, None]+gains).ravel()
    return np.quantile(totals/len(gains), [.025, .975])


def shift_bound(rows, y, p):
    """Lower bound the share of joint rotations strictly better than the observed signs."""
    counts = Counter(r.tag for r in rows)
    blocks = defaultdict(list)
    for r, label, forecast in zip(rows, y, p, strict=True):
        # Difference in saving = .1 times change in sign times weighted residual.
        # Use exact ratios for the stored forecasts, in units of 1e-5 saving.
        e = Fraction(float(label))-Fraction(float(forecast))
        blocks[r.call.rec].append((r.sign, 10_000*e/(len(counts)*counts[r.tag])))
    low, hist = 0, np.ones(1, dtype=np.int64)
    for block in blocks.values():
        signs, scaled = zip(*block)
        if len(set(signs)) == 1:  # all rotations contribute exactly zero
            continue
        if int(hist.sum()) > np.iinfo(np.int64).max // len(block):
            raise OverflowError("Too many joint shifts to count")
        steps = Counter(floor(sum((signs[i-k]-signs[i])*v for i, v in enumerate(scaled)))
                        for k in range(len(block)))
        # Add each possible rounded-down contribution to the preceding histogram.
        start = min(steps)
        updated = np.zeros(len(hist)+max(steps)-start, dtype=np.int64)
        for value, n in steps.items():
            j = value-start
            updated[j:j+len(hist)] += n*hist
        low, hist = low+start, updated
    return int(hist[max(0, 1-low):].sum()) / int(hist.sum())


def metrics(train, rows, tags, fixed):
    dates = np.array([r.tag for r in rows])
    w = score.weights(dates)
    y = score.outcome(rows)
    s = np.array([r.sign for r in rows])
    # All later dates have exactly the same training set.
    fit = score.predict if tags == score.DEV else score.ridge
    p, motion = (fit(train, rows, width) for width in (15, 10))
    e = y-p
    gain = e**2-(e-.05*s)**2
    history = w @ (e**2)
    simple = w @ ((y-motion)**2)
    coin = w @ ((y-.5)**2)
    rec = np.unique([r.call.rec for r in rows], return_inverse=True)[1]
    rotated = np.bincount(rec, weights=s)/np.bincount(rec)
    best = 0.
    for sign in (-1, 1):
        mask = s == sign
        mass = w[mask].sum()
        if mass:
            best += mass*score.ceiling(sign*(w[mask] @ e[mask])/mass)
    daily = {t: gain[dates == t].mean() for t in tags if t in dates}
    omit = {t: (sum(daily.values())-daily[t])/(len(daily)-1) for t in daily}
    gains = list(daily.values())
    boot = np.random.default_rng(931).choice(gains, size=(20_000, len(gains))).mean(axis=1)
    _, tail = score.rotations(rows, s, .1*w*e)
    early = (s == 1).sum()
    mixed = len(set(dates[s == 1]) & set(dates[s == -1]))
    result = dict(n=len(y), early=early, late=len(y)-early, mixed=mixed,
                  history=history, timed=history-w@gain, gain=w@gain,
                  motion=simple, coin=coin, shifted=.1*w@(rotated[rec]*e)-.0025,
                  on_motion=.1*w@(s*(y-motion))-.0025, best=best, tail=tail,
                  bootstrap=np.quantile(boot, .025), exact=exact_interval(gains)[0],
                  **{"omit_"+t: v for t, v in omit.items()})
    # Evaluate the same lines everywhere without ever filtering the training set.
    keep = np.array([r.call.line in fixed for r in rows])
    weights = score.weights(dates[keep])
    before = np.array([score.vote(r.net[0], r.net[2]) for r in rows])
    result["fixed_gain"] = weights @ gain[keep]
    for name, outcome in [("fixed_right", y), ("fixed_before", before)]:
        result[name] = weights @ np.where(s[keep] == 1, outcome[keep], 1-outcome[keep])
    if tags == score.LATER:
        other = keep & (dates != "103a")
        result["fixed_omit_103a"] = score.weights(dates[other]) @ gain[other]
        result["shift_bound"] = shift_bound(rows, y, p)
    return result


def report(panel, results, table):
    values = {k: np.empty(END) for k in next(iter(results.values()))}
    edges = [*results, END]
    for a, b in zip(edges, edges[1:]):
        row = results[a]
        if row.keys() != values.keys():
            raise ValueError("Scored dates change with the offset")
        if table:
            table.writerow(dict(panel=panel, start_tick=a, stop_tick=b, **row))
        for k, v in row.items():
            values[k][a:b] = v
    print(panel, "mean over time, min and max including boundaries, even, odd")
    for k, x in values.items():
        print(k, *(f"{v:.9f}" for v in (x[1::2].mean(), x.min(), x.max(), x[0], x[T])))
    good = ((values["n"] >= 80) & (values["early"] >= 25)
            & (values["late"] >= 25) & (values["mixed"] >= 4))
    target = values["gain"] >= .002
    cheaper = np.minimum(values["motion"], values["coin"])
    beats = values["timed"] < cheaper
    omissions = [v for k, v in values.items() if k.startswith("omit_")]
    stable = np.minimum.reduce(omissions) > 0
    # Recover each date's mean saving from its deletion and the full mean.
    n = len(omissions)
    daily = [n*values["gain"][1::2].mean()-(n-1)*v[1::2].mean() for v in omissions]
    print("exact interval on the phase average", exact_interval(daily))
    margin = cheaper - (values["history"]-values["best"])
    possible = (values["best"] >= .002) & (margin > 0)
    print("best margin over simpler controls", margin.max())
    if panel == "later":
        still = target & (values["omit_103a"] >= .002)
        print("target with and without 103a, midpoints and boundaries",
              still[1::2].sum(), still[::2].sum())
    through_deletion = good & target & beats & stable
    boot = values["bootstrap"] > 0
    shift = values["tail"]/999 <= .05
    return dict(support=good, positive=good & (values["gain"] > 0),
                target=good & target, controls=good & target & beats,
                stable=through_deletion, bootstrap=through_deletion & boot,
                shifts=through_deletion & shift, passed=through_deletion & boot & shift,
                exact=through_deletion & (values["exact"] > 0) & shift, oracle=good & possible)


def main(root, output):
    groups = {"dev": score.DEV, "later": score.LATER}
    calls = score.read_calls(root, score.DEV+score.LATER)
    events, fixed = {}, {}
    for k, tags in groups.items():
        events[k], fixed[k] = changes(root, tags, calls)
    current, results = {}, {"dev": {}, "later": {}}
    for a in sorted(events["dev"].keys() | events["later"].keys()):
        for updates in events.values():
            current.update(updates.get(a, {}))
        train = [r for t in score.DEV for r in current[t]]
        if a in events["dev"]:
            results["dev"][a] = metrics(train, train, score.DEV, fixed["dev"])
        later = [r for t in score.LATER for r in current[t]]
        results["later"][a] = metrics(train, later, score.LATER, fixed["later"])
    table = None
    if output:
        columns = list(results["dev"][0] | results["later"][0])
        table = csv.DictWriter(output, ["panel", "start_tick", "stop_tick", *columns])
        table.writeheader()
    dev, later = (report(k, results[k], table) for k in groups)
    print("out of", T, "midpoints and", T, "boundaries, dev / later / both")
    for key in dev:
        print(key, *((x[1::2].sum().item(), x[::2].sum().item())
                     for x in (dev[key], later[key], dev[key] & later[key])))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--table", type=Path)
    args = ap.parse_args()
    if args.table:
        with args.table.open("w", encoding="utf-8", newline="") as out:
            main(args.root, out)
    else:
        main(args.root, None)
