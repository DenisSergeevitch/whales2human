"""T-4279. Score observed order, its blind forecast and the exact shuffle average."""

import argparse
import sys
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows  # noqa: E402

SIX = "older six"
OLDER = "older seven"
PREVIOUS = "position seven"
LATEST = "position eight"


def arrangements(bag):
    if not bag:
        yield ()
    for i, x in enumerate(bag):
        if i and bag[i-1] == x:
            continue
        for seq in arrangements(bag[:i] + bag[i+1:]):
            yield (x, *seq)


@lru_cache(None)
def alternatives(bag, mode):
    if mode in (OLDER, SIX):
        return np.array(tuple(arrangements(bag)), dtype=np.int8)
    # A single scored position takes each band with its bag multiplicity.
    return np.array(bag, dtype=np.int8)[:, None]


def key(hist, mode):
    if mode == SIX:
        return tuple(sorted(hist[:6])), hist[6:]
    if mode == LATEST:
        return tuple(sorted(hist)), None
    return tuple(sorted(hist[:7])), hist[7]


def feature(hist, mode):
    if mode == SIX:
        return hist[:6]
    if isinstance(mode, int):
        return (hist[mode],)
    if mode == OLDER:
        return hist[:7]
    return (hist[7] if mode == LATEST else hist[6],)


def forecast(x, y, weights, queries):
    """Aggregate training mass by target band and band at each position."""
    n = len(y)
    length = x.shape[1]
    total = weights.sum()
    base = np.bincount(y, weights=weights, minlength=4)
    joint = np.zeros((length, 4, 4))
    for j in range(length):
        joint[j] = np.bincount(4*x[:, j] + y, weights=weights, minlength=16).reshape(4, 4)
    assert np.isclose(total, round(total)) and len(x) == n
    # Weighted mass at agreements per target, and across all targets.
    agreed = joint[np.arange(length), queries].mean(axis=1)
    center = agreed.sum(axis=1, keepdims=True) / total
    ordered = ((1-center)*base + agreed + 0.5) / (total+2)
    blind = (base + 0.5) / (total+2)
    assert np.all(ordered > 0) and np.max(np.abs(ordered.sum(axis=1) - 1)) < 1e-11
    return blind, ordered


def direct(x, y, weights, queries):
    """Independently reweight every matching training window for each query."""
    sims = (queries[:, None, :] == x[None, :, :]).mean(axis=2)
    m = np.average(sims, axis=1, weights=weights)
    mass = (1+sims-m[:, None])*weights
    assert np.min(mass) >= -1e-12
    response = np.eye(4)[y]
    saved = np.vstack((weights, mass)) @ response + 0.5
    p = saved / saved.sum(axis=1, keepdims=True)
    return p[0], p[1:]


def predictions(data, mode, check=False, forecasts=None):
    """Rows contain observed gain, Jensen gap and mean-probability offset."""
    out = np.full((len(data), 3), np.nan)
    lookup = defaultdict(lambda: defaultdict(list))
    for i, row in enumerate(data):
        lookup[key(row.history, mode)][row.day].append(i)
    losses = Counter()
    drift = cross = 0
    for (bag, _), groups in lookup.items():
        if len(groups) < 3:
            losses["dates"] += sum(map(len, groups.values()))
            continue
        for held, tests in groups.items():
            train = [j for d, group in groups.items() if d != held for j in group]
            end = 6 if mode == SIX else 7
            values = {data[j].history[7] if mode == LATEST else data[j].history[:end] for j in train}
            if len(values) < 2:
                losses["variation"] += len(tests)
                continue
            assert all(data[j].day != held for j in train)
            x = np.array([feature(data[j].history, mode) for j in train], dtype=np.int8)
            y = np.array([data[j].goal for j in train])
            w = np.array([1/len(groups[data[j].day]) for j in train])
            q = np.array([feature(data[j].history, mode) for j in tests], dtype=np.int8)
            target = np.array([data[j].goal for j in tests])
            allq = alternatives(bag, mode)
            b, o = forecast(x, y, w, np.vstack((q, allq)))
            obs, perm = o[:len(q)], o[len(q):]
            avg = perm.mean(axis=0)
            if forecasts is not None:
                forecasts[tests] = obs
            if mode in (OLDER, SIX):
                expected = b
            else:
                # The training row matches one random position with probability
                # equal to the bag frequency of that row's value at this position.
                freq = np.bincount(bag, minlength=4)/len(bag)
                sims = freq[x[:, 0]]
                weights = w*(1+sims-np.average(sims, weights=w))
                expected = (np.bincount(y, weights=weights, minlength=4)+0.5)/(w.sum()+2)
            drift = max(drift, np.max(np.abs(avg - expected)))
            if check:
                b2, o2 = direct(x, y, w, q)
                cross = max(cross, np.max(abs(obs-o2)), np.max(abs(b-b2)))
            gain = np.log2(obs/b)
            loss = -np.log2(perm/avg).mean(axis=0)
            offset = np.log2(avg/b)
            out[tests, 0] = gain[np.arange(len(tests)), target]
            out[tests, 1] = loss[target]
            out[tests, 2] = offset[target]
            assert np.max(abs(loss-offset+np.log2(perm/b).mean(axis=0))) < 1e-11
    ok = np.isfinite(out[:, 0])
    assert np.array_equal(ok, np.isfinite(out[:, 1]))
    assert ok.sum() + losses.total() == len(data)
    assert drift < 1e-11 and cross < 1e-11 and np.all(out[ok, 1] > -1e-11)
    if check:
        print(mode, "excluded too few dates, no variation", losses["dates"], losses["variation"],
              "max identity and direct errors", f"{drift:.2g}", f"{cross:.2g}")
    return out


def describe(name, data, score, include=None):
    """All averages over test dates. Unsupported observations only enter 'all'."""
    ok = np.isfinite(score[:, 0])
    if include is not None:
        ok &= np.isfinite(include[:, 0])
    total = Counter(z.day for z in data)
    by_day = defaultdict(list)
    for i in np.flatnonzero(ok):
        by_day[data[i].day].append(score[i])
    if not by_day:
        print(name, "no support")
        return
    dates = sorted(by_day)
    n = np.array([len(by_day[d]) for d in dates])
    daily = np.array([np.mean(by_day[d], axis=0) for d in dates])
    gain, loss, offset = daily.mean(axis=0)
    zero = sum(v[0]*k/total[d] for v, k, d in zip(daily, n, dates, strict=True)) / len(total)
    print(name, f"windows={len(data)} days={len(total)} scored={n.sum()} days={len(n)}",
          f"gain={gain:+.8f} J={loss:.8f} T={offset:+.8f} observed_vs_shuffle={gain+loss-offset:+.8f}",
          f"zero_fill={zero:+.8f}")
    return dates, n, daily


def decision(data, dates, n, scores):
    v = scores[:, 0]
    rng = np.random.default_rng(4271)
    draws = rng.choice(v, size=(20000, len(v)), replace=True)
    interval = np.percentile(draws.mean(axis=1), [2.5, 97.5])
    drops = (v.sum()-v)/(len(v)-1)
    biggest = min(Counter(r.day for r in data).items(), key=lambda t: (-t[1], t[0]))
    print("days with >=5", sum(n >= 5), "largest eligible / scored shares",
          f"{biggest[1]/len(data):.6f} {max(n)/sum(n):.6f}")
    print("gain range, omissions, bootstrap", *(f"{g:+.8f}" for g in
          [min(v), max(v), min(drops), max(drops), *interval]))
    support = n.sum() >= 100 and len(n) >= 6 and sum(n >= 5) >= 6
    met = v.mean() >= 0.005 and interval[0] > 0 and min(drops) > 0
    print("support", support, "thresholds", met, "signs + 0 -",
          *(sum(z) for z in [v>1e-12, abs(v)<=1e-12, v < -1e-12]))
    print("date ordinal, scored, gain, shuffle loss, omission")
    for j, (k, row, omit) in enumerate(zip(n, scores, drops, strict=True), 1):
        print(j, k, *(f"{g:+.8f}" for g in [*row[:2], omit]))
    return biggest[0]


def panel(data):
    main = predictions(data, OLDER, check=True)
    latest = predictions(data, LATEST, check=True)
    previous = predictions(data, PREVIOUS, check=True)
    dates, n, scores = describe(OLDER, data, main)
    biggest = decision(data, dates, n, scores)
    describe(PREVIOUS, data, previous)
    describe(LATEST, data, latest)
    describe("common older", data, main, latest)
    describe("common latest", data, latest, main)
    tests = [("omit largest", [w for w in data if w.day != biggest]),
             ("strict", [w for w in data if w.strict]),
             ("omit flagged", [w for w in data if not w.flagged])]
    tests.extend((f"block {k}", [w for w in data if w.offset == k]) for k in range(9))
    for name, sub in tests:
        describe(name, sub, predictions(sub, OLDER))


def test():
    # Two orders of one histogram. The latest band is fixed.
    a = (0, 0, 0, 0, 0, 0, 1, 2)
    b = (1, 0, 0, 0, 0, 0, 0, 2)
    neutral = (0, 0, 1, 0, 0, 0, 0, 2)

    def history(day, h, value):
        return windows.Window(date(2000, 1, day), h, value, 0, True, False)

    rows = [history(i, h, value) for i in [1, 2] for h, value in [(a, 0), (b, 1)]]
    queries = [history(3, h, value) for h, value in [(a, 0), (b, 1), (a, 1), (neutral, 0)]]
    gain = predictions(rows + queries, OLDER, check=True)[-4:]
    assert gain[0, 0] > 0 and gain[1, 0] > 0 and gain[2, 0] < 0
    assert abs(gain[3, 0]) < 1e-12 and gain[3, 1] > 0
    independent = [history(i, h, y) for i in (1, 2) for h in (a, b) for y in (0, 1)]
    assert np.max(abs(predictions(independent + queries, OLDER)[-4:])) < 1e-12
    example = (gain[2] + 100*gain[3])/101
    assert example[0] < 0 < example[0]+example[1]-example[2]
    single = predictions(rows + queries, PREVIOUS, check=True)[-4:]
    assert abs(single[0, 2]) > 1e-3
    assert np.max(np.abs(gain[:, 2])) < 1e-12
    print("synthetic aligned reversed", gain[0, 0], gain[2, 0])
    print("synthetic misleading case, gain loss sum", *example[:2], example[0]+example[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s02", type=Path)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    test()
    panel(windows.pacific(args.s02))
    panel(windows.dominica(args.s19a))


if __name__ == "__main__":
    main()
