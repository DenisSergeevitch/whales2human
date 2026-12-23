"""Usage: python3 -I experiments/hidden_beat_check.py DATA_DIR [--worlds N] [--procs N]."""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import product
from pathlib import Path

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import miscredit_check as mc

SEED = 1315
HOLD = tuple(np.linspace(0, 0.8, 6))
VARIANTS = ("primary", "variant 0.80–1.25", "variant 0.67–1.50", "variant alone", "variant without sw061b")
LOW_NUM, LOW_DEN = np.array([3, 4, 67]), np.array([4, 5, 100])
HIGH_NUM, HIGH_DEN = np.array([4, 5, 3]), np.array([3, 4, 2])
EXPECTED = {"S19A": (672, 1128, 15, 525, 207), "S04": (92, 214, 3, 41, 38)}


@dataclass
class Tag:
    name: str
    tape: mc.Tape
    near_w: np.ndarray
    near_o: np.ndarray
    keep: np.ndarray
    risk: mc.Risk


def clocks(wearer, skip):
    """Twice the median interval around each pair (i, i+skip), or zero if unknown."""
    start, _, bout = wearer.T
    left = np.arange(max(0, len(start) - skip))
    if not len(left):
        return left
    ix = left[:, None] + np.array([-3, -2, -1, skip, skip + 1, skip + 2])
    index = np.clip(ix, 0, len(start) - 2)
    valid = (ix == index) & (bout[index] == bout[left, None]) & (bout[index + 1] == bout[left, None])
    counts = valid.sum(axis=1)
    gaps = np.sort(np.where(valid, np.diff(start)[index], 1 << 60), axis=1)
    median2 = gaps[left, (counts - 1) // 2] + gaps[left, counts // 2]
    return np.where((counts >= 3) & (bout[left] == bout[left + skip]), median2, 0)


def on_beat(before, after, period2):
    lo2 = 2 * np.minimum(before, after)[:, None]
    hi2 = 2 * np.maximum(before, after)[:, None]
    return (lo2 * LOW_DEN >= period2[:, None] * LOW_NUM) & (hi2 * HIGH_DEN <= period2[:, None] * HIGH_NUM)


def beat_counts(wearer, complete, other, is_near):
    """Near/far × (three windows, alone) × (on beat, clear)."""
    start, end, bout = wearer.T
    period = clocks(wearer, 1)
    if not len(period) or not len(other):
        return np.zeros((2, 4, 2), dtype=int)
    left = start.searchsorted(other[:, 0]) - 1
    i = left.clip(0, len(period) - 1)
    clear = (left == i) & (period[i] > 0) & complete[i] & (other[:, 2] == bout[i])
    clear &= (other[:, 0] > end[i]) & (other[:, 1] < start[i + 1])
    i = i[clear]
    a = other[clear, 0]
    hit = on_beat(a - start[i], start[i + 1] - a, period[i])
    alone = np.bincount(i, minlength=len(period))[i] == 1
    hits = np.column_stack((hit, hit[:, 0] & alone))
    cls = is_near[clear]
    out = np.empty((2, 4, 2), dtype=int)
    for k, select in enumerate((cls, ~cls)):
        out[k, :, 0] = hits[select].sum(axis=0)
        out[k, :3, 1] = select.sum()
        out[k, 3, 1] = (select & alone).sum()
    return out


def hidden_counts(wearer):
    period = clocks(wearer, 2)
    w = wearer[:, 0]
    good = period > 0
    hit = on_beat((w[1:-1] - w[:-2])[good], (w[2:] - w[1:-1])[good], period[good])
    return np.column_stack((hit.sum(axis=0), np.full(3, good.sum())))


def holding_near(tape, wearer_indices, near_ends, rng, rate, return_):
    """Withhold at most once per start, using the latest *near* end that precedes it."""
    w = tape.wearer
    keep = np.ones(len(w), dtype=bool)
    if not len(near_ends) or not len(wearer_indices):
        return w, keep
    ends = np.sort(near_ends)
    starts = w[wearer_indices, 0]
    i = ends.searchsorted(starts, side="right") - 1
    previous = ends[i]
    suppressed = (i >= 0) & (starts - previous < 2 * mc.S) & (rng.random(len(i)) < rate)
    removed = wearer_indices[suppressed]
    keep[removed] = False
    if not return_ or not len(removed):
        return w, keep
    delay_at = previous[suppressed] + rng.integers(2 * mc.S + 1, 4 * mc.S + 1, len(removed))
    end_at = delay_at + w[removed, 1] - w[removed, 0]
    retained = w[keep]
    overlap_end = np.r_[np.iinfo(np.int64).min, np.maximum.accumulate(retained[:, 1])]
    free = overlap_end[retained[:, 0].searchsorted(end_at, side="right")] < delay_at
    free &= end_at <= tape.stop[w[removed, 2]]
    w = w.copy()
    last_end = np.iinfo(np.int64).min
    for k in np.argsort(delay_at):
        if free[k] and delay_at[k] > last_end:
            j = removed[k]
            w[j, :2] = delay_at[k], end_at[k]
            last_end = end_at[k]
            keep[j] = True
    return w, keep


def measure(data, rng=None, labels=False, rate=0, joining=0, return_=False):
    # Index 0 is all tags; index 1 omits sw061b, sharing the same draws.
    beats = np.zeros((2, 2, 4, 2), dtype=int)
    label_counts = np.zeros((2, 2), dtype=int)
    parts, no_dominant = [], []
    for tag in data:
        t, w, keep, risk = tag.tape, tag.tape.wearer, tag.keep, tag.risk
        other = t.other
        wrong = 0
        if rng is not None:
            other, eligible, _ = mc.shift_and_join(t, rng, joining, False)
            if rate:
                if labels:
                    keep = mc.replace_labels(t, other, tag.near_o, tag.near_w, eligible, rng, rate, False, None)
                    wrong = (~keep).sum()
                else:
                    w, keep = holding_near(t, eligible, other[tag.near_o, 1], rng, rate, return_)
                if not keep.all() or w is not t.wearer:
                    risk, _ = mc.recorded_risk(t, w, keep)
        selected = np.flatnonzero(keep)
        if w is not t.wearer:
            selected = selected[np.argsort(w[selected, 0], kind="stable")]
        b = beat_counts(w[selected], t.complete_w[selected], other, tag.near_o)
        beats[0] += b
        label_counts[0] += wrong, len(other)
        if tag.name != "sw061b":
            beats[1] += b
            label_counts[1] += wrong, len(other)
        if len(risk.case):
            cov = (risk, mc.design(risk, other[:, 0], other[:, 1], tag.near_o))
            parts.append(cov)
            if tag.name != "sw061b":
                no_dominant.append(cov)
    main = mc.fit(parts, 3)[[0, 2]]
    omit = mc.fit(no_dominant, 3)[[0, 2]] if len(no_dominant) != len(parts) else main
    out = np.empty((5, 6))
    out[:4, :2] = beats[0, 0]
    out[4, :2] = beats[1, 0, 0]
    out[:4, 2:4] = main
    out[4, 2:4] = omit
    out[:, 4] = np.repeat(label_counts[:, 0] / label_counts[:, 1], [4, 1])
    out[:, 5] = rate
    return out, beats


def cell(job):
    data, cohort, label, ri, ji, rate, joining, count = job
    return np.array(
        [
            measure(
                data,
                np.random.default_rng([SEED, cohort, int(label), ri, ji, i]),
                label,
                rate,
                joining,
                bool((i + ri + ji) % 2),
            )[0]
            for i in range(count)
        ]
    )


def worlds(data, cohort, label, count, executor):
    rates = mc.LABELS if label else HOLD
    jobs = (
        (data, cohort, label, ri, ji, r, j, count)
        for (ri, r), (ji, j) in product(enumerate(rates), enumerate(mc.JOINS))
    )
    results = map(cell, jobs) if executor is None else executor.map(cell, jobs)
    return np.concatenate(list(results))


def match(real, simulations, label):
    sim = simulations[simulations[:, 1] > 0]
    n = len(sim)
    points = np.column_stack((sim[:, 0] / sim[:, 1], sim[:, 2:4]))
    target = np.r_[real[0] / real[1], real[2:4]]
    coords = [0 if label else 1, 2]
    scale = points[:, coords].std(axis=0)
    d = ((points[:, coords] - target[coords]) / np.where(scale > 0, scale, 1)) ** 2
    chosen = np.argsort(d.sum(axis=1), kind="stable")[: max(1, n // 40)]
    hit = points[chosen, 1] <= target[1] if label else points[chosen, 0] >= target[0]
    return (hit.sum() + 1) / (len(chosen) + 1), hit.sum(), len(chosen), n, sim[chosen, 4:6]


def reading(pl, ph):
    if pl > 0.05:
        return "not separable" if ph > 0.05 else "only wrong labels fit"
    return "only holding back fits" if ph > 0.05 else "neither fits: both together, or something else"


def frac(pair):
    return pair[0] / pair[1]


def explain(data, name):
    hidden = np.sum([hidden_counts(tag.tape.wearer) for tag in data], axis=0)
    clear = np.sum([beat_counts(t.tape.wearer, t.tape.complete_w, t.tape.other, t.near_o) for t in data], axis=0)
    got = (*hidden[0], *clear[1, 0], clear[0, 0, 1])
    expected = EXPECTED[name]
    print(
        f"Development: hidden {got[0]}/{got[1]}, clear far {got[2]}/{got[3]}, clear near {got[4]}; "
        f"{'matches plan' if got == expected else f'expected {expected}'}"
    )
    if got != expected:
        raise ValueError(f"{name} development counts differ")
    return hidden, np.sum([hidden_counts(t.tape.wearer) for t in data if t.name != "sw061b"], axis=0)


def analyze(data, cohort, name, count, executor):
    print(f"\n== {name} ==", flush=True)
    hidden = explain(data, name)
    actual, beats = measure(data)
    hold_count = (count + 1) // 2
    print(
        f"Worlds: labels {count}/cell (11 × 4 × {count}); holding {hold_count}/cell (6 × 4 × {hold_count})", flush=True
    )
    labels = worlds(data, cohort, True, count, executor)
    holding = worlds(data, cohort, False, hold_count, executor)
    for i, variant in enumerate(VARIANTS if name == "S19A" else VARIANTS[:-1]):
        r = actual[i]
        if r[1] == 0:
            print(f"{variant}: no clear near codas")
            continue
        pl, ll, nl, pool_l, mislabel_shares = match(r, labels[:, i], True)
        ph, lh, nh, pool_h, _ = match(r, holding[:, i], False)
        print(
            f"{variant}: on beat {int(r[0])}/{int(r[1])} ({frac(r):.2%}); "
            f"near HR {np.exp(r[2]):.6f}; joining HR {np.exp(r[3]):.6f}"
        )
        print(
            f"  p(labels)={pl:.5f} ({ll}/{nl} from {pool_l}), p(holding)={ph:.5f} ({lh}/{nh} from {pool_h}); "
            f"{reading(pl, ph)}"
        )
        omit = int(i == 4)
        base = i if i < 3 else 0
        wear_rate = frac(hidden[omit][base])
        far_rate = frac(beats[omit, 1, base])
        mix = (frac(r) - far_rate) / (wear_rate - far_rate)
        print(
            f"  simple wearer share {np.clip(mix, 0, 1):.2%} (raw {mix:.2%}; hidden {wear_rate:.2%}, far {far_rate:.2%}); "
            "matched wrong-label share achieved min/median/max "
            + "/".join(f"{x:.2%}" for x in np.quantile(mislabel_shares[:, 0], [0, 0.5, 1]))
            + f" (nominal {mislabel_shares[:, 1].min():.0%}–{mislabel_shares[:, 1].max():.0%})"
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data_dir", type=Path)
    p.add_argument(
        "--worlds", type=int, default=160, help="recordings per wrong-label cell; holding uses half rounded up"
    )
    p.add_argument("--procs", type=int, choices=range(1, 5), default=1)
    args = p.parse_args()
    if args.worlds < 1:
        p.error("--worlds must be positive")
    path = args.data_dir.expanduser()
    m, oc = mc.cu.load(path)
    groups, _, clip_of = mc.cu.cohorts(m, oc, path)
    signatures = mc.cu.signatures(groups, clip_of)
    todo = []
    for cohort, (name, (_, flags, _, _, ctx)) in enumerate(groups.items()):
        data = []
        for tag, tape in zip(ctx, mc.tapes(name, ctx, flags, clip_of, signatures, oc.U), strict=True):
            keep = np.ones(len(tape.wearer), dtype=bool)
            data.append(
                Tag(
                    tag,
                    tape,
                    mc.near(tape.ipi_w, tape.missing_w, 0.10, False),
                    mc.near(tape.ipi_o, tape.missing_o, 0.10, False),
                    keep,
                    mc.recorded_risk(tape, tape.wearer, keep)[0],
                )
            )
        todo.append((data, cohort, name, args.worlds))
    print(
        "Start-to-start local median; exclude the gap under test. Clear requires a known preceding end. "
        "Hidden-coda controls use only starts. Holding is after near ends only, with loss and return equally mixed. "
        "Match the closest 1/40 on standardized beat share and log hazards, using plus-one tails. "
        "Alone means the only complete, clear coda in the gap; it filters the beat statistic only. "
        "S19A is primary; S04 is descriptive.",
        flush=True,
    )
    if args.procs == 1:
        for run in todo:
            analyze(*run, None)
    else:
        with ProcessPoolExecutor(max_workers=args.procs) as executor:
            for run in todo:
                analyze(*run, executor)


if __name__ == "__main__":
    main()
