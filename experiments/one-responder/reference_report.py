"""Evaluate the frozen, shifted and planted references without re-fitting the clock."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

import numpy as np
from report import trial, DATES, CHOICES, rank, gates


def scaled(primary, reference):
    """Apply control moments to each simulated direction."""
    location = reference.mean(axis=-1)
    scale = reference.std(axis=-1)
    with np.errstate(divide='ignore', invalid='ignore'):
        candidate = (primary['one'] - location) / scale
        controls = (reference - location[..., None]) / scale[..., None]
    return candidate, controls


def readout(subsets, x, refs):
    results = {}
    ix = np.arange(2)
    both = x[:, :, ix, ix].mean(axis=-1)
    baseline = refs[:, :, ix, ix].mean(axis=-2)
    results['two'] = rank(subsets, both, baseline)
    for name in ('known', 'mean', 'max'):
        rows = []
        for flags in CHOICES:
            if name == 'known':
                observation = x[DATES, :, flags, flags]
                control = refs[DATES, :, flags, flags, :]
            else:
                func = np.mean if name == 'mean' else np.max
                observation = func(x[DATES, :, flags, :], axis=2)
                control = func(refs[DATES, :, flags, :, :], axis=2)
            rows.append(rank(subsets, observation, control))
        results[name] = np.stack(rows)
    return results


def moved_null(primary, moved):
    center = moved.mean(axis=-1)
    dev = moved.std(axis=-1)
    with np.errstate(divide='ignore', invalid='ignore'):
        z = (primary['null'][:, :40] - center) / dev
        h = (moved - center[..., None]) / dev[..., None]
    return np.repeat(z[:, :, None], 2, axis=2), np.repeat(h[:, :, None], 2, axis=2)


def tabulate(title, entries, null=False):
    for method, ranks in entries.items():
        if null and method == 'two':
            continue
        if null and method != 'known' and ranks.ndim == 3:
            assert (ranks == ranks[0]).all()
            ranks = ranks[0]
        all_arms = []
        for n in (0, 8):
            sub = ranks[..., n:, :]
            stages = gates(sub).reshape(-1, 3)
            failed = np.any(sub == 218, axis=-1).sum()
            text = '/'.join(map(str, stages.sum(axis=0)))
            all_arms.append(f"{text} of {len(stages)}, {failed} abstentions")
        print(f"{title} {method}: " + " | ".join(all_arms))


def estimate(private):
    data = np.load(private / "primary.npz")
    original = np.load(private / "ranks.npz")
    controls = np.load(private / "controls.npz")
    moved, planted = controls['moved'], controls['planted']
    sets = trial(data)[0]
    frozen = {key: original[key] for key in ('two', 'mean', 'known', 'max')}
    moved2 = np.repeat(moved[:, :, None], 2, axis=2)
    centre = readout(sets, *scaled(data, moved2))
    revised = readout(sets, *scaled(data, planted))
    for k in ('mean', 'known'):
        assert np.array_equal(revised[k][:, :8], original['re_' + k])
    nulls = {m: original['null_' + m][..., :40, :] for m in ('mean', 'known', 'max')}
    null_c = readout(sets, *moved_null(data, moved))
    print("Three cumulative gates. First all 40 draws, then the 32 added draws.")
    passed = {}
    saved = {}
    for key, stats in (('F', frozen), ('C', centre), ('P', revised),
                       ('null_F', nulls), ('null_C', null_c)):
        tabulate(key, stats, key.startswith("null"))
        saved.update({key + '_' + k: v for k, v in stats.items() if not
                      (key == 'null_C' and k == 'two')})
        if key in ('F', 'C', 'P'):
            passed[key] = gates(stats['mean'][:, 8:])[:, :, 2].mean(axis=0)
    np.savez(private / "extended.npz", **saved)
    f, c, p = [passed[k] for k in ('F', 'C', 'P')]
    idx = np.random.default_rng(4228).integers(0, 32, size=(10000, 32))
    result = {}
    for name, vec in (('F-C', f-c), ('C-P', c-p), ('F-P', f-p),
                      ('(F-C)-(C-P)', (f-c)-(c-p))):
        low, high = np.quantile(vec[idx].mean(axis=1), [.025, .975], method='linear')
        result[name] = (vec.mean(), low, high)
        print(f"{name}, pp on last 32: {100*vec.mean():+.4f} [{100*low:+.4f}, {100*high:+.4f}]")
    loss, lower, _ = result['F-P']
    _, lo, hi = result['(F-C)-(C-P)']
    verdict = "unresolved"
    if loss >= .1 and lower > 0:
        if lo > 0:
            verdict = "centre"
        if hi < 0:
            verdict = "intervention"
    print("larger contributor:", verdict)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('private', type=Path)
    estimate(cli.parse_args().private)
