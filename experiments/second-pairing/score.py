"""Shared stereo-line error for two second-click assignments."""
from collections import Counter
from math import ceil
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings


EPS = 1e-6
FREQ = 1000*np.arange(3, 36)
CHOICES = (((0, 2), (1, 3)), ((0, 3), (1, 2)))


def normalized(v):
    scale = np.linalg.norm(v, axis=(-2, -1), keepdims=True)
    if np.any(scale == 0):
        raise ValueError('Zero energy in analyzed band')
    return v/scale


def spectrum(cut):
    return np.fft.rfft(cut*np.hanning(120)[:, None], axis=0)[3:36]


def distance(u, v):
    """Minimum worst relative error after normalization, vectorized over leading axes."""
    a, b = (np.sum(abs(x)**2, axis=-1) for x in (u, v))
    dot = abs((u.conj()*v).sum(axis=-1))**2
    cross = abs(u[..., 0]*v[..., 1]-u[..., 1]*v[..., 0])**2
    lo = np.zeros_like(a[..., :1])
    hi = np.ones_like(lo)
    for _ in range(52):
        p = (lo+hi)/2
        diff = p*a-(1-p)*b
        gap = np.sqrt(diff**2+4*p*(1-p)*dot)
        # Any supergradient suffices at repeated eigenvalues.
        slope = np.divide(diff*(a+b)+2*(1-2*p)*dot, gap,
                          out=np.zeros_like(gap), where=gap > 0)
        increasing = (a-b-slope).sum(axis=-1, keepdims=True) > 0
        lo, hi = np.where(increasing, p, lo), np.where(increasing, hi, p)
    p = (lo+hi)/2
    gap = np.sqrt((p*a-(1-p)*b)**2+4*p*(1-p)*dot)
    twice_upper = p*a+(1-p)*b+gap
    small = np.divide(2*p*(1-p)*cross, twice_upper,
                      out=np.zeros_like(gap), where=twice_upper > 0)
    return np.sqrt(small.sum(axis=-1))


def scores(raw):
    levels = 20*np.log10(np.linalg.norm(raw, axis=(1, 2)))
    uv = normalized(raw)
    magnitude = np.linalg.norm(uv, axis=-1)
    first, second = zip(*(edge for order in CHOICES for edge in order))
    first, second = list(first), list(second)
    stereo = distance(uv[first], uv[second])
    mono = normalized(np.repeat(raw[..., :1], 2, axis=-1))
    assert np.max(distance(mono[first], mono[second])) < EPS
    return {'order': np.array([0., 1.]),
            'level': abs(levels[first]-levels[second]).reshape(2, 2).max(axis=1),
            'spectrum': np.linalg.norm(magnitude[first]-magnitude[second], axis=-1).reshape(2, 2).max(axis=1),
            'stereo': stereo.reshape(2, 2).max(axis=1)}


def thresholds(refs, allowed):
    if not refs:
        return {key: None for key in allowed}
    uv = normalized(np.array([[spectrum(w) for w in ref.cuts] for ref in refs]))
    values = distance(uv[:, 0], uv[:, 1])
    out = {}
    for key, ids in allowed.items():
        out[key] = (np.sort(values[ids])[ceil(9*len(ids)/10)-1]
                    if len(ids) >= 12 and len({refs[i].group for i in ids}) >= 2 else None)
    return out


def evaluate(costs, key, threshold):
    if threshold is None:
        return 'no_ref'
    a, b = costs[key]-threshold, costs[1-key]-threshold
    if min(abs(a), abs(b)) <= EPS:
        return 'edge'
    if a < 0:
        return 'listed' if b > 0 else 'both'
    return 'reversed' if b < 0 else 'neither'


def votes(groups, gains):
    keys = sorted(set(groups))
    unit = np.array([np.mean([s for h, s in zip(groups, gains) if g == h]) for g in keys])
    info = f'mean {unit.mean():.6f}'
    if len(unit) > 1:
        leave = (unit.sum()-unit)/(len(unit)-1)
        info += f' omission {leave.min():.6f} {leave.max():.6f}'
    return info


def report(keep, values, limits):
    if not keep:
        print('no retained pairs')
        return
    groups = [x.group for x in keep]
    all_gains = {}
    for name in values[0]:
        gains = []
        for example, costs in zip(keep, values):
            key = example.answers[0]
            advantage = costs[name][1-key]-costs[name][key]
            gains.append(.5 if abs(advantage) <= EPS else float(advantage > 0))
        print(name, 'credit', sum(gains), 'ties', gains.count(.5), votes(groups, gains))
        all_gains[name] = np.array(gains)
    for name in ('order', 'level', 'spectrum'):
        gain = all_gains['stereo']-all_gains[name]
        print('stereo better / worse than', name, int((gain > 0).sum()), int((gain < 0).sum()))
    print('duplicated first channel, all pair radii below tolerance')
    finite = [x for x in limits.values() if x is not None]
    if finite:
        print('calibration range', f'{min(finite):.8f}', f'{max(finite):.8f}')
    decisions = [evaluate(data['stereo'], x.answers[0], limits[x.group])
                 for x, data in zip(keep, values)]
    counts = Counter(decisions)
    print('calibrated', *(f'{k}={counts[k]}' for k in
                          ('listed', 'reversed', 'both', 'neither', 'edge', 'no_ref')))
    print('listed only', votes(groups, [d == 'listed' for d in decisions]))
    support = len(keep) >= 8 and len(set(groups)) >= 2
    passed = counts['listed']*2 >= len(keep) and counts['reversed'] <= 1
    print('decision', ('met' if passed else 'failed') if support else 'unresolved')


def main():
    keep, refs, allowed = recordings.assemble(recordings.arguments())
    limits = thresholds(refs, allowed)
    values = [scores(np.array([spectrum(w) for w in e.cuts])) for e in keep]
    report(keep, values, limits)


if __name__ == '__main__':
    main()
