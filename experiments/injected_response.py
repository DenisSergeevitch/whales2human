"""T-891. How large a listener response could our designs have detected?

See listener-sensitivity-plan.md. Inject synthetic responses into the real
movement records after each cue, recompute every predictor and target, and
rerun the #13, #18 and T-874 decision rules unchanged.
"""
import os
for _name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
              "OMP_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # one thread per worker process
import argparse
import contextlib
import importlib.util
import io
import multiprocessing as mp
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rt = _load("recipient_turn", "recipient_turn.py")
acc = _load("acceleration", "acceleration.py")
rd = _load("rhythm_disruption", "rhythm_disruption.py")

GRID = {13: (0, 2, 5, 10, 20, 40), 18: (0, .10, .25, .50, 1.00),
        874: (0, .05, .10, .20, .40)}
ROOT = None
RAW = {}  # design inputs loaded once, before workers fork


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return function(*args, **kwargs)


# ---------------------------------------------------------------- #13 turn
def turn_inputs(root):
    calls = rt.dialogues(root)
    tags = {}
    for tag, day in rt.PRIMARY.items():
        path = rt.checked(root, f"S06/sw{day[2:4]}_{tag}prh10.mat")
        data = loadmat(path, variable_names=["fs", "p", "pitch", "head"], squeeze_me=True)
        stop = 10 * (rt.RELEASE[tag] - 30) if tag in rt.RELEASE else None
        depth, pitch, head = (data[k][:stop] for k in ("p", "pitch", "head"))
        forward = np.column_stack((np.cos(pitch)*np.cos(head), np.cos(pitch)*np.sin(head),
                                   np.sin(pitch)))
        tags[tag] = (depth, pitch, forward)
    return calls, tags


def rotate(vectors, axis, theta):
    """Rodrigues rotation of each row about the unit axis by its angle."""
    c, s = np.cos(theta)[:, None], np.sin(theta)[:, None]
    return vectors*c + np.cross(axis, vectors)*s + np.outer(vectors @ axis, axis)*(1 - c)


def perpendicular(f, phi):
    f = f / np.linalg.norm(f)
    ref = np.array([0., 0., 1.]) if abs(f[2]) < .9 else np.array([1., 0., 0.])
    e1 = np.cross(f, ref)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(f, e1)
    return np.cos(phi)*e1 + np.sin(phi)*e2


RAMP = (1 - np.cos(np.pi*np.arange(1, 31)/30)) / 2


def turn_series(forward, cues, delta, draws):
    """cues: sample indices of slow fifth clicks in time order; draws: (L, phi)."""
    forward = forward.copy()
    record = []
    for i, (latency, phi) in zip(cues, draws):
        start = i + 1 + int(round(10*latency))
        if start >= len(forward) or delta == 0:
            continue
        u = perpendicular(forward[i], phi)
        theta = np.full(len(forward) - start, np.radians(delta))
        k = min(30, len(theta))
        theta[:k] = np.radians(delta) * RAMP[:k]
        forward[start:] = rotate(forward[start:], u, theta)
    return forward


def turn_select(calls, tags, override=None):
    """Run rt.select with sensors built from (possibly injected) forward vectors."""
    events = []
    for tag, day in rt.PRIMARY.items():
        depth, pitch, forward = tags[tag]
        if override is not None:
            forward = override[tag]
            pitch = np.arcsin(np.clip(forward[:, 2] / np.linalg.norm(forward, axis=1), -1, 1))

        def sensors(root, tag_, day_, depth=depth, pitch=pitch, forward=forward):
            def axis(i):
                v = forward[i-9:i+1].mean(axis=0)
                return v / np.linalg.norm(v)
            return depth, pitch, axis

        original = rt.sensors
        rt.sensors = sensors
        try:
            found, _ = rt.select(None, tag, day, calls[tag])
        finally:
            rt.sensors = original
        events.extend(found)
    return events


def turn_score(events):
    days = np.array([e.day for e in events])
    slow = np.array([e.slow for e in events])
    x = np.array([e.history for e in events])
    y = np.array([e.turn for e in events])
    groups = [np.flatnonzero(days == d) for d in np.unique(days)]
    base, _ = rt.predict(x, y, days)
    cue, slopes = rt.predict(np.column_stack((x, slow)), y, days)

    def saving_of(pred):
        return np.mean([np.abs(base[g] - y[g]).mean() for g in groups]) - \
            np.mean([np.abs(pred[g] - y[g]).mean() for g in groups])

    saving = saving_of(cue)
    rng = np.random.default_rng(0)
    null = []
    for _ in range(999):
        shifted = slow.copy()
        for g in groups:
            shifted[g] = np.roll(slow[g], rng.integers(len(g)))
        pred, _ = rt.predict(np.column_stack((x, shifted)), y, days)
        null.append(saving_of(pred))
    tail = (1 + sum(s >= saving - 1e-10 for s in null)) / 1000
    both = sum(slow[g].any() and (~slow[g]).any() for g in groups)
    deletions = [rt.compare([e for e in events if e.day != d]) for d in np.unique(days)]
    settled = rt.compare([e for e in events if e.settled])
    checks = {"support": slow.sum() >= 20 and (~slow).sum() >= 20 and both >= 4,
              "saving >= 1 deg": saving >= 1,
              "slopes all positive": all(v > 0 for v in slopes.values()),
              "date deletions positive": min(deletions) > 0,
              "shift tail <= .05": tail <= .05,
              "settled positive": settled > 0}
    return saving, checks


# ------------------------------------------------------- activity designs
def activity_inputs(root):
    samples = {tag: quiet(acc.measurements, root, tag) for tag in acc.DEPLOYMENTS}
    return samples


def scale_series(column, cues, draws):
    """cues: (sample index v of click five, factor f) in time order; draws: latencies."""
    column = column.copy()
    negatives = 0
    for (v, f), latency in zip(cues, draws):
        start = v + 10 + int(round(10*latency))
        piece = column[start:start+100]
        if len(piece) == 0 or f == 1:
            continue
        mean = piece.mean()
        new = mean + f*(piece - mean)
        negatives += int((new < 0).sum())
        column[start:start+100] = new
    return column, negatives


def patched_measurements(store):
    def measurements(root, tag):
        return store[tag]
    return measurements


def acc_events(samples):
    original = acc.measurements
    acc.measurements = patched_measurements(samples)
    try:
        return quiet(acc.events, ROOT)
    finally:
        acc.measurements = original


def acc_tail(sample, residuals, observed):
    """acceleration.rotations, returning the tail."""
    blocks = defaultdict(list)
    counts = Counter(event.date for event in sample if event.fast)
    for index, event in enumerate(sample):
        blocks[event.date, event.block].append(index)
    generator = np.random.default_rng(20261220)
    simulations = np.zeros(9999)
    for (date, _), indices in sorted(blocks.items()):
        labels = np.array([sample[index].fast for index in indices])
        if not labels.any():
            continue
        gains = residuals[indices] ** 2 - (residuals[indices] - acc.LOG_INCREASE) ** 2
        alternatives = [np.roll(labels, shift) @ gains for shift in range(len(indices))]
        simulations += generator.choice(alternatives, len(simulations)) / counts[date] / len(counts)
    return (1 + np.count_nonzero(simulations >= observed - 1e-12)) / (1 + len(simulations))


def acc_score(groups):
    sample = groups[0]
    dates = np.array([e.date for e in sample])
    fast = np.array([e.fast for e in sample])
    targets = np.array([e.target for e in sample])
    everyone = np.ones(len(sample), dtype=bool)
    baseline = acc.predict(sample)
    residuals = targets - baseline
    gains = residuals ** 2 - (residuals - acc.LOG_INCREASE) ** 2
    gain = acc.date_means(dates, gains, fast).mean()
    isolated = np.array([e.isolated for e in sample])
    stable = np.array([e.features[1] - e.features[0] <= acc.LOG_INCREASE for e in sample])
    spaced = np.array([e.spaced for e in sample])
    subsets = [acc.date_means(dates, gains, fast & m).mean() for m in (isolated, stable, spaced)]
    drops = [acc.fixed_gain([e for e in sample if e.date != d], everyone[dates != d])
             for d in sorted(set(dates))]
    shifted = [acc.fixed_gain(groups[s], np.ones(len(groups[s]), dtype=bool)) for s in (-5, 5)]
    fast_dates = len(set(dates[fast]))
    tail = acc_tail(sample, residuals, gain)
    checks = {"support": fast.sum() >= 20 and fast_dates >= 4 and (~fast).sum() >= 20,
              "gain >= .01": gain >= .01,
              "date deletions positive": min(drops) > 0,
              "rotation tail <= .05": tail <= .05,
              "subsets positive": min(subsets) > 0,
              "shifts positive": min(shifted) > 0}
    return gain, checks


def rd_events(samples):
    original = rd.acc.measurements
    rd.acc.measurements = patched_measurements(samples)
    try:
        return rd.build(ROOT)
    finally:
        rd.acc.measurements = original


def rd_score(events):
    cues = np.array([rd.disruption(e["cur"], e["prev"]) for e in events])
    dates = sorted(set(e["date"] for e in events))
    support = sum(sum(1 for i, e in enumerate(events) if e["date"] == d and cues[i] > 0) >= 40
                  for d in dates)
    h, d, g, slopes = rd.score(events, cues)
    rel = g / h
    _, tail = quiet(rd.rotations, events, g)
    keep = [e for e in events if e["date"] != "2015-03-02"]
    g_omit = rd.score(keep, np.array([rd.disruption(e["cur"], e["prev"]) for e in keep]))[2]
    both = [e for e in events if e["px"] is not None and e["py"] is not None]
    bc = np.array([rd.disruption(e["cur"], e["prev"]) for e in both])
    hb, _, gb, _ = rd.score(both, bc)
    hp, _, gp, _ = rd.score(both, bc, target="py", features="px")
    checks = {"support": support >= 4,
              "relative gain >= 2%": rel >= .02,
              "slopes >= 5/6": sum(v > 0 for v in slopes.values()) >= 5,
              "rotation tail <= .05": tail <= .05,
              "positive without 2015-03-02": g_omit > 0,
              "placebo below": gp/hp < .02 and gp/hp < gb/hb}
    return rel, checks


# --------------------------------------------------------- one replicate
def cue_lists():
    """Cue rows per design in deployment, fifth-click, CSV-row order."""
    calls, tags = RAW[13]
    base13 = turn_select(calls, tags)
    cues13 = defaultdict(list)
    for e in sorted(base13, key=lambda e: (list(rt.PRIMARY.values()).index(e.day), e.fifth, e.row)):
        if e.slow:
            tag = [t for t, d in rt.PRIMARY.items() if d == e.day][0]
            cues13[tag].append(int(10*e.fifth))
    groups18 = acc_events(RAW["samples"])
    clicks = {c.row: c.clicks for tag_calls in acc.read_calls(ROOT).values() for c in tag_calls}
    tag_of = {d: t for t, (d, _) in acc.DEPLOYMENTS.items()}
    cues18 = defaultdict(list)
    for e in sorted(groups18[0], key=lambda e: (list(tag_of).index(e.date), clicks[e.row][4], e.row)):
        if e.fast:
            cues18[tag_of[e.date]].append(int(10*clicks[e.row][4]))
    base874 = rd_events(RAW["samples"])
    order = list(acc.DEPLOYMENTS)
    cues874 = defaultdict(list)
    for e in sorted(base874, key=lambda e: (order.index(e["tag"]), e["fifth"], e["row"])):
        cues874[e["tag"]].append((int(10*e["fifth"]), rd.disruption(e["cur"], e["prev"])))
    return {13: (base13, cues13), 18: (groups18, cues18), 874: (base874, cues874)}


def flat(per_tag, order):
    return [(tag, c) for tag in order for c in per_tag.get(tag, [])]


def replicate(job):
    design, size, r = job
    rng = np.random.default_rng([design, r])
    base, cues = CUES[design]
    if design == 13:
        order = list(rt.PRIMARY)
        listing = flat(cues, order)
        draws = [(rng.uniform(0, 5), rng.uniform(0, 2*np.pi)) for _ in listing]
        calls, tags = RAW[13]
        injected = {}
        for tag in order:
            mine = [(c, d) for (t, c), d in zip(listing, draws) if t == tag]
            injected[tag] = turn_series(tags[tag][2], [c for c, _ in mine], size,
                                        [d for _, d in mine])
        events = turn_select(calls, tags, injected)
        assert [e.row for e in events] == [e.row for e in base]
        stat, checks = turn_score(events)
        cue = np.array([e.slow for e in base])
        change = np.array([e.turn for e in events]) - np.array([e.turn for e in base])
        realized = {"cue": change[cue].mean(), "other": change[~cue].mean()}
        return design, size, r, stat, checks, realized, 0
    order = list(acc.DEPLOYMENTS)
    listing = flat(cues, order)
    draws = [rng.uniform(0, 2) for _ in listing]
    samples, negatives = {}, 0
    for tag in order:
        mine = [(c, d) for (t, c), d in zip(listing, draws) if t == tag]
        if design == 18:
            factors = [(c, 1 + size) for c, _ in mine]
        else:
            factors = [(c[0], 1 + size*c[1]) for c, _ in mine]
        column, neg = scale_series(RAW["samples"][tag][:, 0], factors, [d for _, d in mine])
        negatives += neg
        samples[tag] = np.column_stack((column, RAW["samples"][tag][:, 1:]))
    if design == 18:
        groups = acc_events(samples)
        assert [e.row for e in groups[0]] == [e.row for e in base[0]]
        stat, checks = acc_score(groups)
        cue = np.array([e.fast for e in base[0]])
        change = np.array([e.target for e in groups[0]]) - np.array([e.target for e in base[0]])
        realized = {"cue": change[cue].mean(), "other": change[~cue].mean()}
    else:
        events = rd_events(samples)
        assert [e["row"] for e in events] == [e["row"] for e in base]
        stat, checks = rd_score(events)
        d = np.array([rd.disruption(e["cur"], e["prev"]) for e in base])
        change = np.array([e["y"] for e in events]) - np.array([e["y"] for e in base])
        realized = {f"d={k}": change[d == k].mean() for k in range(4)}
        realized["per step"] = np.polyfit(d, change, 1)[0]
        # Forecast targets touched by another forecast's response interval.
        spans = defaultdict(list)
        for (tag, (v, k)), latency in zip(listing, draws):
            if k > 0:
                start = v + 10 + int(round(10*latency))
                spans[tag].append((v, start, start + 100))
        realized["overlapped"] = sum(
            any(a < v + 110 and v + 10 < b and other != v for other, a, b in spans[tag])
            for tag, (v, _) in listing)
    return design, size, r, stat, checks, realized, negatives


def wilson(k, n):
    if n == 0:
        return (np.nan, np.nan)
    p, z = k/n, 1.96
    centre = (p + z*z/(2*n)) / (1 + z*z/n)
    half = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return centre - half, centre + half


def scales():
    base13 = CUES[13][0]
    turn = np.median([e.turn for e in base13])
    clicks = {c.row: c.clicks for v in acc.read_calls(ROOT).values() for c in v}
    by = defaultdict(list)
    for e in CUES[18][0][0]:
        by[e.date].append((clicks[e.row][4], e.target))
    d18 = [abs(b[1]-a[1]) for v in by.values() for a, b in zip(sorted(v), sorted(v)[1:])]
    spaced, last = defaultdict(list), {}
    for e in sorted(CUES[874][0], key=lambda e: (e["tag"], e["fifth"])):
        if e["tag"] not in last or e["fifth"] - last[e["tag"]] >= 11:
            spaced[e["tag"]].append(e["y"])
            last[e["tag"]] = e["fifth"]
    d874 = [abs(b-a) for v in spaced.values() for a, b in zip(v, v[1:])]
    return {13: turn, 18: float(np.median(d18)), 874: float(np.median(d874))}


CUES = {}


def main(root, reps, workers, designs):
    global ROOT
    ROOT = root
    RAW[13] = turn_inputs(root)
    RAW["samples"] = activity_inputs(root)
    CUES.update(cue_lists())
    scale = scales()
    jobs = [(d, 0, 0) for d in designs]
    jobs += [(d, s, r) for d in designs for s in GRID[d][1:] for r in range(1, reps + 1)]
    context = mp.get_context("fork")
    with context.Pool(workers) as pool:
        results = pool.map(replicate, jobs, chunksize=1)
    names = {13: "#13 turn (slow -> larger 10 s turn), size in degrees",
             18: "#18 activity (fast -> +25% fixed), size = fractional SD rise",
             874: "T-874 disruption (per step), size = fractional SD rise per step"}
    for design in designs:
        rows = [x for x in results if x[0] == design]
        unit = "deg" if design == 13 else "log"
        print(f"\n{names[design]}")
        print(f"Scale: {scale[design]:.4f} {unit} "
              f"({'median 10 s turn' if design == 13 else 'median |consecutive target difference|'})")
        zero = [x for x in rows if x[1] == 0][0]
        print(f"Size 0 (unaltered): statistic {zero[3]:+.6f}; checks "
              + ", ".join(f"{k}={'Y' if v else 'n'}" for k, v in zero[4].items()))
        keys = list(zero[4])
        print("size   n  pass  rate  wilson95     " + "  ".join(f"[{k}]" for k in keys)
              + "  realized change (mean)  negatives")
        de80 = None
        for size in GRID[design][1:]:
            here = [x for x in rows if x[1] == size]
            passed = sum(all(x[4].values()) for x in here)
            lo, hi = wilson(passed, len(here))
            per = "  ".join(f"{np.mean([x[4][k] for x in here]):.3f}".rjust(len(k) + 2)
                            for k in keys)
            realized = ", ".join(f"{k} {np.mean([x[5][k] for x in here]):+.4f}"
                                 for k in here[0][5])
            negatives = sum(x[6] for x in here)
            print(f"{size:<5} {len(here):3} {passed:5} {passed/len(here):.3f} "
                  f"[{lo:.3f},{hi:.3f}]  {per}  {realized}  {negatives}")
            if de80 is None and passed / len(here) >= .8:
                key = "per step" if design == 874 else "cue"
                contrast = [x[5][key] - (x[5]["other"] if design != 874 else 0) for x in here]
                de80 = (size, np.mean(contrast))
        if de80 is None:
            label = "blind on these data (DE80 not reached)"
            print(f"DE80: not reached. Interpretation: {label}")
        else:
            ratio = abs(de80[1]) / scale[design]
            label = ("blind on these data" if ratio > 1 else
                     "sensitive" if ratio <= .5 else "moderately sensitive")
            print(f"DE80: {de80[0]}; realized change at DE80 {de80[1]:+.4f} {unit} "
                  f"({'cue minus other' if design != 874 else 'slope per step'}) = {ratio:.2f} x scale. Interpretation: {label}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of the S01 and S06 directories")
    parser.add_argument("--reps", type=int, default=200)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--designs", default="13,18,874")
    args = parser.parse_args()
    main(args.root, args.reps, args.workers, [int(d) for d in args.designs.split(",")])
