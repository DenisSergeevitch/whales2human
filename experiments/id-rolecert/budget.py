"""Global exchange and verification budgets over coherent scene maps."""
from collections import Counter
from pathlib import Path
import runpy
import sys
import numpy as np


def local(values, confirm):
    size = len(values)
    bits = size.bit_length()-1
    assert 1 << bits == size
    scores = values.copy()
    if confirm:
        # At each stage allow turning off any of the processed swap bits.
        for bit in range(bits):
            blocks = scores.reshape(-1, 2, 1 << bit)
            blocks[:, 1] = np.maximum(blocks[:, 1], blocks[:, 0])
    curve = {}
    for allowed, score in enumerate(scores):
        cost = bits-allowed.bit_count() if confirm else allowed.bit_count()
        if cost not in curve or (score < curve[cost] if confirm else score > curve[cost]):
            curve[cost] = score
    return curve


def combine(scenes, confirm):
    totals = Counter()
    for day, n, _ in scenes:
        totals[day] += n
    states = {0: (0., ())}
    for day, _, values in scenes:
        options = local(values/(totals[day]*len(totals)), confirm)
        updated = {}
        for used, (score, path) in states.items():
            for extra, contribution in options.items():
                key = used+extra
                candidate = score+contribution, path+(extra,)
                if key not in updated or (candidate < updated[key] if confirm else candidate > updated[key]):
                    updated[key] = candidate
        states = updated
    return states


def main(table):
    scenes = runpy.run_path(str(Path(__file__).with_name('maps.py')))['load'](table)
    for confirm in (False, True):
        states = combine(scenes, confirm)
        assert sorted(states) == list(range(66))
        factor = -1 if confirm else 1
        passed = min(k for k, (v, _) in states.items() if factor*v > 1e-10)
        assert all(factor*states[k][0] < -1e-10 for k in range(passed))
        print('confirm' if confirm else 'swap', 'minimum', passed)
        for k in range(passed+1):
            print(k, f'{states[k][0]:+.12f}')
        counts = Counter()
        for (day, _, _), cost in zip(scenes, states[passed][1]):
            counts[day] += cost
        print('one optimum by sorted date', *(counts[d] for d in sorted(counts)))
        print('all 65', f'{states[65][0]:+.12f}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
