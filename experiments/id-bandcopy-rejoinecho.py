"""Common-delay negative control. Run with #3398 helpers, without any field data."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
DELAY = .0155
EPS = 1e-12


def tolerant(c, cut):
    r = c <= c.min(axis=1, keepdims=True) + EPS
    k = c <= c.min(axis=0, keepdims=True) + EPS
    mutual = r & k & (r.sum(axis=1)[:, None] == 1) & (k.sum(axis=0) == 1)
    good = mutual & (c <= cut)
    return np.where(good.any(axis=1), good.argmax(axis=1), -1)


def outcome(v, d, s):
    early = np.arange(5)
    survived = early != d
    ok = v == early
    held = v == -1
    extra = v == 5
    return dict(correct=ok, wrong=(~held & ~ok), held=held,
                survivor_wrong=survived & ~ok & ~held, survivor_held=survived & held,
                departed_held=~survived & held, departed_issued=~survived & ~held,
                departed_extra=~survived & extra, survivor_extra=survived & extra,
                source_s_extra=(early == s) & extra)


def count(v, base, literal, d, s):
    now, ref = outcome(v, d, s), outcome(base, d, s)
    stats = Counter({k: int(mask.sum()) for k, mask in now.items()})
    stats['changed_vs_literal'] = int(sum(v != literal))
    for k in ('wrong', 'held', 'departed_issued'):
        stats[k+'_new'] = int(sum(now[k] & ~ref[k]))
        stats[k+'_lost'] = int(sum(ref[k] & ~now[k]))
    return stats


def fit(x):
    t = x[:, 0]
    return np.linalg.lstsq(np.column_stack((np.ones(len(t)), t)),
                           x[:, 1:]-t[:, None], rcond=None)[0]


def verify_shift(pre, source, costs):
    """Check time dependence independently using least squares on unshifted data."""
    t = source[:, 0]
    z = source[:, 1:]-t[:, None]
    b = fit(source)
    for i, x in pre.items():
        a = fit(x)
        late = a[0]+(t[:, None]+DELAY)*a[1]-z
        mid = a[0]+5*a[1]-(b[0]+(5-DELAY)*b[1])
        for method, difference in [('late', late), ('mid', mid)]:
            assert abs(np.sqrt(np.mean(difference**2))-costs[method][i, 5]) <= EPS


def replay(folder, helper):
    driver = runpy.run_path(str(helper))
    noise, turn, g, mid = driver['load'](folder)
    cuts = noise['cutoffs'](turn, g, mid)
    total = defaultdict(Counter)
    maxima = defaultdict(float)
    seen = set()
    for run, index, pre, post, images in driver['scenes'](g, kind='bottom_image'):
        assert (run, index) not in seen
        seen.add((run, index))
        baseline = mid['costs'](turn, pre, post)
        for d in range(5):
            s = (d+1) % 5
            ids = np.array([i for i in range(6) if i != d])
            tr = driver['trajectory'](run, index, s)
            clean = tr['direct']
            mask = clean[:, 0] >= 6
            noise_draw = np.random.default_rng([3398, run, index, s, 1]).uniform(
                -.0005, .0005, size=clean.shape)
            assert np.allclose(images[s], (tr['bottom_image'] + noise_draw)[mask],
                               atol=EPS, rtol=0)
            copies = {'independent': (clean[mask] + DELAY) + noise_draw[mask],
                      'shared': post[s] + DELAY}
            costs = {'entrant': baseline,
                     'bottom': mid['costs'](turn, pre, {**post, 5: images[s]})}
            for name, copy in copies.items():
                costs[name] = mid['costs'](turn, pre, {**post, 5: copy})
                costs[name+'_aligned'] = mid['costs'](turn, pre, {**post, 5: copy-DELAY})
            verify_shift(pre, post[s], costs['shared'])
            direct = post[s][:, 1:]-post[s][:, :1]
            copied = copies['shared'][:, 1:]-copies['shared'][:, :1]
            err = abs(direct-copied).max()
            assert err <= EPS
            maxima['tdoa'] = max(maxima['tdoa'], err)
            for method, cut in cuts.items():
                for arm in ('shared', 'shared_aligned'):
                    discrepancy = abs(costs[arm][method][:, 5]-baseline[method][:, s]).max()
                    maxima[arm, method] = max(maxima[arm, method], discrepancy)
                    if arm == 'shared_aligned':
                        assert discrepancy <= EPS
                bases = {}
                for arm, matrices in costs.items():
                    c = matrices[method][:, ids]
                    exact = turn['choose'](c, cut)['both']
                    for rule, chosen in [('literal', exact), ('tolerant', tolerant(c, cut))]:
                        v = np.where(chosen < 0, -1, ids[chosen])
                        if rule == 'literal':
                            literal = v
                        if arm == 'entrant':
                            bases[rule] = v
                        if arm == 'shared_aligned' and rule == 'tolerant':
                            assert not np.isin(v, [s, 5]).any()
                        stats = count(v, bases[rule], literal, d, s)
                        stats['duplicate_pair_issued'] = int(np.isin(v, [s, 5]).sum()) if arm not in ('entrant', 'bottom') else 0
                        for panel in ('all', str(run)):
                            total[panel, method, arm, rule].update(stats)
    assert seen == {(r, i) for r in (7, 8, 9) for i in range(31)}
    print('Maximum absolute differences (seconds)', dict(maxima))
    for (panel, method, arm, rule), stats in total.items():
        n = 465 if panel == 'all' else 155
        assert stats['correct'] + stats['wrong'] + stats['held'] == n*5
        assert stats['departed_issued'] + stats['departed_held'] == n
        assert stats['wrong'] == stats['departed_issued']+stats['survivor_wrong']
        yield dict(run=panel, method=method, arm=arm, tie=rule, cutoff=cuts[method],
                   replacements=n, **stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, nargs='?', default=HERE)
    parser.add_argument('helper', type=Path, nargs='?', default=HERE/'id-centre-rejoinecho.py')
    args = parser.parse_args()
    rows = list(replay(args.folder, args.helper))
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
