"""T-1010 post hoc timing audit. Run after the caller-first CSV check."""

import argparse
import csv
import itertools
import math
import runpy
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import numpy as np


model = runpy.run_path(str(Path(__file__).with_name("buzz_vertical_retreat.py")))
W = model["CUE_WEIGHT"]
MINUTE = model["MINUTE"]
TIE = 1e-14


def cases(tags, groups):
    return [case for group, pair in groups.items()
            for a, b in itertools.permutations(pair, 2)
            for case in model["select_direction"](group, a, b, tags[a], tags[b])[0]]


def key(case):
    return case.caller, case.cue.tick


def histories(tags, test):
    # Join by clock, cross-check by source row, including appearances as B.
    by_time = {(name, r.tick): r for name, rows in tags.items() for r in rows}
    out = []
    for c in test:
        pair = []
        for name, r, col in [(c.recipient, c.decision, 8), (c.caller, c.cue, 13)]:
            window = [(name, r.tick - i * MINUTE) for i in (3, 2, 1)]
            rows = [by_time[k] for k in window]
            if [x.row for x in rows] != list(range(r.row - 3, r.row)):
                raise ValueError("Clock and row history disagree")
            if (rows[-1].mark, sum(x.mark for x in rows)) != c.features[col:col+2]:
                raise ValueError("History does not reproduce original features")
            pair.append(window)
        out.append(pair)
    return out, {k: v.mark for k, v in by_time.items()}


def forced_flags(windows, flags):
    # Last is fixed. The older two have fixed sum. Equal bits are forced,
    # and fixing one member of a mixed pair forces the other.
    forced = {z for x, y, z in windows}
    while True:
        before = len(forced)
        for x, y, z in windows:
            if x in forced or y in forced or flags[x] == flags[y]:
                forced.update((x, y))
        if len(forced) == before:
            return forced


def cells(test, phase=0):
    groups = defaultdict(list)
    for i, c in enumerate(test):
        hour = (c.decision.tick - phase * MINUTE) // (60 * MINUTE)
        groups[c.group, c.caller, c.recipient, hour, c.side].append(i)
    return [np.asarray(ids) for ids in groups.values()]


def shifts(values):
    return np.stack([np.roll(values, k) for k in range(len(values))])


def tail(parts, tolerance=TIE):
    # Exact counts without storing all products. Each array contains one
    # stratum's changes in score relative to its observed offset.
    left = right = np.zeros(1)
    for values in sorted(parts, key=len, reverse=True):
        if left.size > right.size:
            left, right = right, left
        left = np.add.outer(left, values).ravel()
    below = np.searchsorted(np.sort(right), -tolerance - left).sum()
    total = left.size * right.size
    return int(total - below), total


def compare(test, logits, q, locked, phase=0, verbose=True):
    m = np.array([c.cue.mark for c in test])
    y = np.array([c.outcome for c in test])
    sets = model["group_indices"](test)
    weights = np.array([1 / (len(sets) * len(sets[c.group])) for c in test])
    residual = m - q
    observed = model["loss"](y, logits + W * residual)
    gain = weights @ (model["loss"](y, logits) - observed)
    strata = cells(test, phase)
    mixed = [i for i in strata if np.ptp(m[i])]
    variable = [i for i in strata if np.ptp(y[i])]
    both = [i for i in mixed if np.ptp(y[i])]
    fixed = np.array([key(c) in locked for c in test])
    marks, joint, strict, residuals = [], [], [], []
    movable = 0
    for i in strata:
        if len(i) < 2:
            continue
        def diff(r):
            return (observed[i] - model["loss"](y[i], logits[i] + W * r)) @ weights[i]

        residuals.append(diff(shifts(residual[i])))
        if not np.ptp(m[i]):
            continue  # all offsets have the same flags, common factor cancels
        moved = shifts(m[i])
        marks.append(diff(moved - q[i]))
        joint.append(W * (moved - m[i]) @ (weights[i] * y[i]))
        allowed = np.all((moved == m[i]) | ~fixed[i], axis=1)
        strict.append(marks[-1][allowed])
        movable += np.any(moved[allowed] != m[i], axis=0).sum()

    r, a, j, s = map(tail, (residuals, marks, joint, strict))
    if verbose:
        if set(sets) == set(model["LATE"]):
            for tol in (0., TIE, 1e-11, 1e-9):
                print("tie tolerance", tol, "residual", tail(residuals, tol),
                      "mark", tail(marks, tol))
        print("cells/minutes (all, mixed marks, mixed outcomes, both)",
              *[(len(g), sum(map(len, g))) for g in (strata, mixed, variable, both)])
        print(f"gain {gain:+.9f}, residual {r}, mark {a}, joint {j}, "
              f"strict {s}, strict movable {movable}")
        advantage = -sum(map(np.mean, marks))
        paired = -sum(map(np.mean, joint))
        print(f"best mark gain {gain + sum(map(max, marks)):+.9f}, "
              f"observed over mean {advantage:+.9f} = "
              f"joint {paired:+.9f} + remainder {advantage-paired:+.9f}")
    return r, a, j, s, movable


def coherent(train, test, history, logits, q, forced):
    # Keep one flag per source minute. Rebuild changed inputs, including
    # histories across hour boundaries. Only training data enter fit().
    distribution = np.zeros(1)
    for group, ids in model["group_indices"](test).items():
        sample = [test[i] for i in ids]
        m = np.array([c.cue.mark for c in sample])
        y = np.array([c.outcome for c in sample])
        mixed = [i for i in cells(sample) if np.ptp(m[i])]
        offsets = list(itertools.product(*(range(len(i)) for i in mixed)))
        moved = np.tile(m, (len(offsets), 1))
        for j, i in enumerate(mixed):
            moved[:, i] = shifts(m[i])[[k[j] for k in offsets]]
        pinned = [key(c) in forced for c in sample]
        upper = np.all(moved[:, pinned] == m[pinned], axis=1).sum()
        if upper != 1:
            raise ValueError("Need to check remaining coupled pairs for feasibility")
        # Incidence of scored marks in each history. All other marks stay put.
        index = {key(c): j for j, c in enumerate(sample)}
        features = np.tile([c.features for c in sample], (len(offsets), 1, 1))
        for j, i in enumerate(ids):
            for col, window in zip((8, 13), history[i]):
                for k in window:
                    if k in index:
                        delta = moved[:, index[k]] - m[index[k]]
                        features[:, j, col+1] += delta
                        if k == window[-1]:
                            features[:, j, col] += delta
        batch = [replace(c, features=tuple(f)) for rows in features for c, f in zip(sample, rows)]
        z, expected = (v.reshape(moved.shape) for v in model["fit"](train, batch))
        np.testing.assert_allclose(z[0], logits[ids], atol=1e-12, rtol=0)
        np.testing.assert_allclose(expected[0], q[ids], atol=1e-12, rtol=0)
        gains = (model["loss"](y, z) - model["loss"](y, z + W * (moved - expected))).mean(axis=1)
        print(f"{group} schedules {len(gains)}, feature-compatible {upper}, "
              f"coherent as good {sum(gains >= gains[0]-TIE)}, positive {sum(gains > TIE)}")
        distribution = np.add.outer(distribution, gains).ravel()
    distribution /= len(model["group_indices"](test))
    print(f"coherent gain {distribution[0]:+.9f}, best {max(distribution):+.9f}, "
          f"as good {sum(distribution >= distribution[0]-TIE)}/{len(distribution)}, "
          f"positive {sum(distribution > TIE)}/{len(distribution)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    train = cases(model["load_tags"](args.inputs, False), model["EARLY"])
    tags = model["load_tags"](args.inputs, True)
    test = cases(tags, model["LATE"])
    logits, q = model["fit"](train, test)
    with args.cases.open() as csvfile:
        rows = list(csv.DictReader(csvfile))
    cues = set(map(key, test))
    if len(cues) != len(test) or len(rows) != len(test):
        raise ValueError("Expected one CSV row per distinct cue")
    for c, row, p, expected in zip(test, rows, model["sigmoid"](logits), q):
        if (row["caller"], int(row["cue_row"]), row["recipient"], int(row["decision_row"]),
            int(row["mark"]), int(row["retreat"])) != (
                c.caller, c.cue.row, c.recipient, c.decision.row, c.cue.mark, c.outcome):
            raise ValueError("CSV case mismatch")
        np.testing.assert_allclose([p, expected], [float(row["p"]), float(row["q"])],
                                   atol=1e-12, rtol=0)
    history, flags = histories(tags, test)
    # Review check. The original model already included both prior histories.
    recent = np.array([any(flags[t] for t in a) for b, a in history])
    marked = np.array([bool(c.cue.mark) for c in test])
    retreats = np.array([c.outcome for c in test])
    for level in (True, False):
        subset = marked == level
        print("cue", int(level), "prior A start", recent[subset].sum(), "/", subset.sum(),
              "mean history probability", model["sigmoid"](logits[subset]).mean())
        for prior in (True, False):
            keep = subset & (recent == prior)
            print("  prior", prior, "retreats", retreats[keep].sum(), "/", keep.sum())
    print("starts without prior A start", [(c.caller, c.cue.row)
          for c, fresh in zip(test, marked & ~recent) if fresh])
    windows = list(itertools.chain.from_iterable(history))
    locked = set(itertools.chain.from_iterable(windows))
    forced = forced_flags(windows, flags)
    print(f"cues {len(cues)}, in history {len(cues & locked)}, forced {len(cues & forced)}")
    compare(test, logits, q, locked)
    for group in model["LATE"]:
        print("omit", group)
        keep = [i for i, c in enumerate(test) if c.group != group]
        compare([test[i] for i in keep], logits[keep], q[keep], locked)
    checks = [compare(test, logits, q, locked, phase, False) for phase in range(60)]
    for label, results in zip(("residual", "mark", "joint", "strict"), zip(*checks)):
        values = [n / total for n, total in results]
        print(f"{label} range {min(values):.9f} to {max(values):.9f}, "
              f"≤.05 {sum(v <= .05 for v in values)}/60, max schedules {max(t for n,t in results)}")
    print("strict movable by phase", sorted(set(c[-1] for c in checks)))
    coherent(train, test, history, logits, q, forced)


if __name__ == "__main__":
    main()
