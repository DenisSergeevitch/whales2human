"""Blind short-coda recovery at equal elapsed times. See plan.md."""

import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.signal import find_peaks
from scipy.special import log_softmax, softmax

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import own_cycle as oc
import remote_shortage as rs

BLOCK = {
    "CETI22-027": "01",
    **{
        "CETI23-" + f: b
        for b, files in {
            "02": "037",
            "06": "109",
            "08": "157 164",
            "09": "184",
            "10": "203 203b 205 213 222 223 224 225",
            "11": "232 239",
        }.items()
        for f in files.split()
    },
}
U = oc.U


def inputs(data):
    hashes = rs.manifest("paired-opening.sha256")
    recs = {}
    line = 1
    for name in sorted(BLOCK):
        recs[name] = rs.recording(data, name, hashes, line)
        line += len(recs[name])
    return recs


def dedup(recs):
    seen = defaultdict(list)
    clean = {}
    for name, rows in recs.items():
        drop = set()
        for c in sorted(rows, key=lambda x: x["row"]):
            gaps = [b - a for a, b in pairwise(c["times"])]
            prev = seen[len(gaps)]
            if any(
                all(abs(a - b) <= Fraction(2, 1000) for a, b in zip(gaps, g))
                for g in prev
            ):
                drop.add(c["row"])
            prev.append(gaps)
        clean[name] = [c for c in rows if c["row"] not in drop]
    return clean


def pauses(recs):
    rows, dates, unknown, found = rs.timelines(oc, recs)
    iv, excluded, ctx, censored = rs.silences(oc, rows, dates, unknown)
    sets = oc.risk_sets(iv)
    a, b = rs.clocks(oc, ctx)
    design = oc.design(iv, sets, a, b)
    print(
        "rows, voices, A/B/unknown",
        sum(map(len, recs.values())),
        len(found),
        sum((f[-1] for f in found), Counter()),
    )
    print("origins", excluded, "censors", censored)
    print(
        "parent timing: returns, O, E",
        len(sets),
        oc.observed(design),
        round(oc.e_own(design), 6),
    )
    return iv, sets, a, b, {f[1]: f[2] for f in found}


def search(y, hz):
    """No sheet, target time, voice, level or condition is supplied."""
    env = np.abs(y)
    peaks = find_peaks(env, height=6 * np.median(env), distance=round(0.030 * hz))[0]
    return y, peaks


def match(result, target, m, hz):
    """Unique possible match. Score consecutive and oracle-separated runs together."""
    y, peaks = result
    index = np.searchsorted(peaks, target - 0.005 * hz)
    miss = (0, 0)
    if np.any(index == len(peaks)) or np.any(peaks[index] > target + 0.005 * hz):
        return miss, miss
    p = peaks[index]
    if p[-1] - p[0] > hz or max(np.diff(p)) > 0.7 * hz:
        return miss, miss
    c = rs.coda(y, hz, p / hz)
    hit = (1, int(rs.role(c, m, 0.05) == "own"))
    return (hit if index[-1] - index[0] == len(target) - 1 else miss), hit


def eligible(c):
    t = c["times"]
    return (
        len(t) in (4, 5)
        and t[-1] - t[0] <= 1
        and min(b - a for a, b in pairwise(t)) >= Fraction(4, 100)
    )


def samples(c, hz):
    return np.array([round(x * hz) for x in c["times"]])


def donor(y, hz, rows, m):
    choices = []
    for c in rows:
        if rs.role(c, m, 0.05) != "own" or not eligible(c):
            continue
        p = samples(c, hz)
        if p[0] < round(0.004 * hz) or p[-1] + round(0.012 * hz) >= len(y):
            continue
        level = np.median(
            [max(abs(y[j - round(0.002 * hz) : j + round(0.004 * hz) + 1])) for j in p]
        )
        choices.append((level, c["row"], p))
    if choices:
        return sorted(choices)[(len(choices) - 1) // 2][-1]


def plant(y, hz, p):
    rel = np.arange(-round(0.004 * hz), round(0.012 * hz))
    fade = np.minimum(
        1, np.minimum(rel - rel[0], rel[-1] + 1 - rel) / round(0.001 * hz)
    )
    offsets = p - p[0] + round(0.1 * hz)
    signal = np.zeros(round(0.1 * hz) + round(1.1 * hz))
    for src, dst in zip(p, offsets):
        signal[dst + rel] += y[src + rel] * fade
    return signal, offsets


def audit(data, recs, delay=20):
    iv, sets, a, b, centres = pauses(recs)
    targets = {c["line"]: c for rows in recs.values() for c in rows}
    funnel = Counter()
    events = []
    tests = []
    donors = set()
    current = None
    for i, indices, e in sets:
        tag = iv[i]["tag"]
        name = tag.split()[0]
        block = BLOCK[name]
        m = centres[tag]
        rows = recs[name]
        t = [iv[j]["E"] + e for j in indices]
        s = [x - delay * U // 1000 for x in t]
        features = np.array([oc.covariates(x, a[tag], b[tag]) for x in s])
        for x, feat, end in zip(s, features, t):
            # A row starting at t has a later ending. Even adding a mark
            # exactly at t must leave the primary (20 ms lagged) view alone.
            if delay:
                assert tuple(feat) == oc.covariates(
                    x, sorted([*a[tag], end]), sorted([*b[tag], end])
                )
            assert tuple(feat) == oc.covariates(
                x,
                [v for v in a[tag] if v <= x] + [x + 1, end + 1],
                [v for v in b[tag] if v <= x] + [x + 1, end + 1],
            )
        pos = indices.index(i)
        c = targets[iv[i]["target"]]
        events.append((block, name, features, pos, c["n"] in (4, 5)))
        if delay != 20:
            continue
        if current != name:
            y, hz = rs.prep(data / "Remote" / (name + ".WAV"))
            current = name
        left, right = round(0.1 * hz), round(1.1 * hz)

        labels = []
        for j, stamp in enumerate(t):
            x = Fraction(stamp, U)
            overlap = any(
                r["times"][0] <= x <= r["times"][-1] and rs.role(r, m, 0.05) == "cue"
                for r in rows
            )
            age = min((stamp - v for v in a[tag] if v <= stamp), default=U)
            early = U // 50 <= age <= U // 4
            labels.append((int(features[j, 0]), overlap, early))

        actual = samples(c, hz)
        k = actual[0]
        if eligible(c) and k >= left and k + right <= len(y):
            result = match(
                search(y[k - left : k + right], hz), actual - k + left, m, hz
            )
            tests.append((block, name, "real", *labels[pos], *result))
        p = donor(y, hz, rows, m)
        if p is None:
            funnel["no donor"] += 1
            continue
        slots = {}
        for j in sorted(range(len(indices)), key=t.__getitem__):
            if iv[indices[j]]["L"] <= e:
                continue
            k = round(Fraction(t[j] * hz, U))
            if k < left or k + right > len(y):
                funnel["crop edge (slots)"] += 1
                continue
            if k + right > p[0] - 0.02 * hz and k - left <= p[-1] + 0.02 * hz:
                funnel["donor overlap (slots)"] += 1
                continue
            slots.setdefault(int(features[j, 0]), (j, k))
        if len(slots) < 2:
            funnel["no contrast " + str(sorted(slots))] += 1
            continue
        donors.add((name, p[0]))
        funnel["paired"] += 1
        signal, offsets = plant(y, hz, p)
        for j, k in slots.values():
            for kind, gain in (("unit", 1), ("half", 0.5), ("plain", 0)):
                runs = search(y[k - left : k + right] + gain * signal, hz)
                tests.append(
                    (block, name, kind, *labels[j], *match(runs, offsets, m, hz))
                )
    if tests:
        print("pair selection", funnel, "donors", len(donors))
    return events, [[(*r[:-2], *r[i]) for r in tests] for i in (-2, -1)]


def score(events, coeff):
    ll = expected = 0.0
    for _, _, x, j, _ in events:
        ll += log_softmax(x @ coeff)[j]
        expected += softmax(x @ coeff) @ x[:, 0]
    return ll, expected


def fit(events, fixed=None):
    """Unit ridge, conditional on which pause of this voice ended."""
    start = int(fixed is not None)

    design = np.vstack([x - x[j] for _, _, x, j, _ in events])
    sizes = [len(x) for _, _, x, _, _ in events]
    starts = np.cumsum([0] + sizes[:-1])

    def objective(beta):
        w = np.r_[fixed, beta] if start else beta
        odds = np.exp(design @ w)
        denom = np.add.reduceat(odds, starts)
        loss = beta @ beta / 2 + np.log(denom).sum()
        grad = beta + ((odds / np.repeat(denom, sizes)) @ design)[start:]
        return loss, grad

    opt = minimize(objective, np.zeros(3 - start), jac=True, method="BFGS", tol=1e-8)
    assert np.max(abs(opt.jac)) < 1e-5
    return np.r_[fixed, opt.x] if start else opt.x


def recover(tests, kind, z):
    rows = [r for r in tests if r[2] == kind and r[3] == z]
    return len(rows), sum(r[-2] for r in rows), sum(r[-1] for r in rows)


def offset(tests, kind):
    a, b = [recover(tests, kind, z)[-1] for z in (0, 1)]
    return math.log((b + 0.5) / (a + 0.5)) if a else None


def describe(tests, events):
    hits = [[r[-1] for r in tests if r[2] == "unit" and r[3] == z] for z in (0, 1)]
    print("paired control/exposed", Counter(zip(*hits)))
    print("recovery: (n,timing,voice) unexposed then exposed")
    for group, part in [
        ("all", tests),
        ("overlap", [r for r in tests if r[4]]),
        ("early", [r for r in tests if r[5]]),
    ]:
        for kind in ("unit", "half", "plain", "real"):
            print(group, kind, *(recover(part, kind, z) for z in (0, 1)))
    print(
        "file, events, exposed, pairs, unit hits control/exposed, natural n/timing/hits control/exposed"
    )
    for f in sorted(BLOCK):
        sub = [r for r in tests if r[1] == f]
        ev = [r for r in events if r[1] == f]
        print(
            f,
            len(ev),
            sum(int(x[j, 0]) for _, _, x, j, _ in ev),
            recover(sub, "unit", 0)[0],
            *(recover(sub, "unit", z)[-1] for z in (0, 1)),
            *(recover(sub, "real", z) for z in (0, 1)),
        )


def compare(events, tests, year=False, verbose=False):
    key = lambda r: r[0] if not year or r[0] == "01" else "23"
    groups = sorted(set(map(key, events)))
    totals = Counter()
    print(
        "N,O,HR",
        len(events),
        sum(int(x[j, 0]) for _, _, x, j, _ in events),
        round(math.exp(fit(events)[0]), 5),
    )
    for block in groups:
        train = [r for r in events if key(r) != block]
        test = [r for r in events if key(r) == block]
        calibration = [r for r in tests if key(r) != block]
        trial = offset(calibration, "unit")
        half = offset(calibration, "half")
        if not train:
            print("unsupported", block)
            return
        models = {
            "history": 0,
            "free": None,
            "unit": trial,
            "reverse": -trial if trial is not None else None,
            "half": half,
        }
        report = []
        for model, value in models.items():
            if model != "free" and value is None:
                totals[model] = math.nan
                totals[model + " short"] = math.nan
                totals[model + " expected"] = math.nan
                report.append("unsupported")
                continue
            coef = fit(train, value)
            ll, expected = score(test, coef)
            short = score([r for r in test if r[-1]], coef)[0]
            if model == "history":
                base, small = ll, short
            report.append(round(float(ll - base) / len(test), 6))
            totals[model] += ll - base
            totals[model + " short"] += short - small
            totals[model + " expected"] += expected
        if verbose:
            print(
                "fold",
                block,
                len(test),
                "training r",
                round(math.exp(trial), 4) if trial is not None else None,
                "gains",
                report,
            )
    for label, denom in [
        ("", len(events)),
        (" short", sum(r[-1] for r in events)),
        (" expected", 1),
    ]:
        print(
            label or "all",
            denom,
            *[round(totals[m + label] / denom, 6) if denom else None for m in models],
        )


if __name__ == "__main__":
    data = Path(sys.argv[1])
    raw = inputs(data)
    iv, sets, a, b, voices = pauses(raw)
    design = oc.design(iv, sets, a, b)
    assert (
        len(voices),
        len(sets),
        oc.observed(design),
        round(oc.e_own(design), 2),
    ) == (27, 192, 20, 33.03)
    clean = dedup(raw)
    events, (original, tests) = audit(data, clean)
    print("consecutive")
    describe(original, events)
    print("history free unit reverse half")
    compare(events, original, verbose=True)
    print("perfect grouping")
    describe(tests, events)
    print("history free unit reverse half")
    compare(events, tests, verbose=True)
    for block in sorted({r[0] for r in events}):
        print("without", block)
        compare(
            [r for r in events if r[0] != block], [r for r in tests if r[0] != block]
        )
    print("two years")
    compare(events, tests, True, True)
    for delay in (0, 700):
        print("delay ms", delay, "primary calibration")
        compare(audit(data, clean, delay)[0], tests)
    for label, rows in [("raw", raw), ("dedup", clean)]:
        ev = audit(data, rows, 0)[0]
        print(label, "parent time, block gain then file-number gain")
        compare(ev, [])
        compare([(rs.encounter(f), f, *r) for _, f, *r in ev], [])
