"""Measure alignment gain on the frozen rise-steps forecasts."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np

sys.dont_write_bytecode = True
STEPS = '0879cdfdb7eb9f76c12f0685cb69c3b0b6236ece5a7505061cb3ee39c5d5100d'


def shuffled(paths, width):
    # Each fixed second receives each predicted step in 1/width of permutations.
    truth = paths[0][..., :width, None]

    def loss(pred):
        return np.abs(pred[..., None, :width] - truth).mean(axis=-1)

    speed, actual, near, far = map(loss, paths[1:])
    return np.stack((speed - actual, (near + far) / 2 - actual), axis=-1)


def summaries(values):
    # The fifth ID stores the all-five mean, never an isolated fifth second.
    return np.concatenate((values[..., :4, :], values.mean(axis=-2, keepdims=True)), axis=-2)


def expected(api, groups, paths):
    results = []
    for width in (4, 5):
        full, omit, daily = api['summarize'](shuffled(paths, width), groups)
        results.append((np.concatenate((full, omit), axis=-1), daily))
    return tuple(np.concatenate((four, five.mean(axis=-2, keepdims=True)), axis=-2)
                 for four, five in zip(*results))


def report(step, api, original, random, daily, support):
    delta = original - random
    print('Model 137 (m)', *step['KEYS'])
    for i, label in enumerate(('1', '2', '3', '4', 'mean 1–5')):
        print(label, 'original', *original[i], 'shuffled', *random[i],
              'difference', *delta[i], 'support', support[i])
    gains, passed = step['primary'](delta, support)
    print('Mean 1–4 original', *original[:4].mean(0), 'shuffled', *random[:4].mean(0),
          'difference', *gains, 'passes', passed)
    for day, rows in zip(api['DAYS'], daily):
        print(day, 'motion borrowed differences, mean 1–4', *rows[:4].mean(0),
              'mean 1–5', *rows[4])


def main(steps, rise, order, cue, motion, fit, root, out):
    if sha256(steps.read_bytes()).hexdigest() != STEPS:
        raise ValueError('Unexpected rise-steps script')
    step = runpy.run_path(str(steps))
    api = step['load'](rise, step['RISE'])
    source = step['load'](order, api['ORDER'])
    donor, parent, data, variants, _, _ = source['prepare'](cue, motion, fit, root)
    groups = parent['groups'](data[1])
    print('Cases', {day: len(groups[day]) for day in api['DAYS']})
    offsets = np.arange(2000).reshape(100, 20)[:, 5:10].ravel()
    out.mkdir(parents=True, exist_ok=True)
    for n in range(1, 11):
        pred, unsupported = donor['forecast'](parent, data, n, variants)
        raw = [data[8], data[6], pred['authentic'], pred['near'], pred['far']]
        paths = [step['steps'](api['targets'](p)[0], p) for p in raw]
        local, daily = step['scores'](api, groups, paths)
        ids = (n - 1) * 2000 + offsets + 1
        support = ~unsupported[offsets]
        name = f'batch-{n:02}.csv'
        records = source['read'](steps.parent / 'results' / name)
        # Compare all local gains to the steps CSV and first steps to net rise.
        net, _ = step['scores'](api, groups, [api['targets'](p)[1] for p in raw])
        step['verify'](records, ids, support, local, net)
        random, random_daily = expected(api, groups, paths)
        original = summaries(local)
        delta = original - random
        if api['PRIMARY'] in ids:
            i = np.flatnonzero(ids == api['PRIMARY'])[0] // 5
            # Post hoc influence check requested in review. No refit or change to the decision.
            ordered = np.stack(api['contrasts'](*paths), axis=-1)
            case = (ordered[:, i, :4] - shuffled(paths, 4)[:, i]).mean(axis=1)
            march = case[groups['078']]
            rest = np.stack([case[groups[d]].mean(0) for d in ('090', '091')])
            print('Post hoc omit March 19 scores 2 and 3 (m)', (march[0] + rest.sum(0)) / 3)
            print('Post hoc omit March 19 (m)', rest.mean(0))
            print('March 31 nonzero', (abs(case[groups['090']]) > 1e-10).sum(0))
            print('Speed step maximum range (m)', np.ptp(paths[1][..., :4], axis=-1).max())
            report(step, api, original[i], random[i],
                   summaries(daily[:, i]) - random_daily[:, i], support.reshape(100, 5)[i])
        rows = [dict(global_id=int(gid), **dict(zip(step['KEYS'], row.tolist())), support=bool(ok))
                for gid, row, ok in zip(ids, delta.reshape(500, 4), support)]
        donor['write'](out / name, rows)
    print('Verified four rise-steps gains and support for all 5000 ascent IDs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('steps', 'rise', 'order', 'cue', 'motion', 'fit', 'root', 'out'):
        parser.add_argument(arg, type=Path)
    main(**vars(parser.parse_args()))
