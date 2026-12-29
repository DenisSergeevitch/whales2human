"""T-3849. Reconstruct with #3365, inverse sample indexing and a second solver."""
import csv
import hashlib
import importlib.util
import itertools
import math
import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
EX = HERE.parent
U = 10**6


def pinned(path, sha):
    with path.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == sha


def verifier():
    path = EX/'within-hunt-warning/check.py'
    pinned(path, 'f447bcfd585bf15f2e3051bbc4f47217d4dc3b19c6d5471d5b328206feeac38f')
    spec = importlib.util.spec_from_file_location('within', path)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    return ref


def csv_rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def pressure(data):
    bounds = {r['tag']: (int(r['on_whale_s'])+30, int(r['off_whale_s'])-30)
              for r in csv_rows(EX/'behaviour-labels/deployments.csv')}
    faults = csv_rows(EX/'pressure-faults/faults.csv')
    series = {}
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        sha, name = line.split()
        pinned(data/name, sha)
        if name.endswith('.mat'):
            tag = Path(name).name[:9]
            m = loadmat(data/name, variable_names=['p', 'fs'], squeeze_me=True)
            assert m['fs'] == 10
            series[tag] = m['p']

    def sample(tag, start, seconds):
        # Map an entire half-open interval back into the raw 10 Hz array.
        local = int(start) - offsets[tag]
        if tag == 'sw15_091a' and local+seconds*U > 6432*U:
            assert local >= 6443*U + 230000
            local -= 11230000
        i = (local + 99999)//100000
        j = i + 10*seconds
        lo, hi = bounds[tag]
        assert 10*lo <= i and j <= 10*hi
        for fault in faults:
            if fault['tag'] == tag:
                a, b = [round(float(fault[x])*10) for x in ('start_s', 'end_s')]
                assert j <= a-10 or i > b+10
        values = series[tag][i:j]
        assert len(values) == seconds*10 and np.all(np.isfinite(values))
        return values

    offsets = {tag: round(shift*U) for tag, shift in zip(
        ('sw14_119a', 'sw14_119b', 'sw15_061b', 'sw15_061c', 'sw15_078a', 'sw15_078b',
         'sw15_090a', 'sw15_090b', 'sw15_091a', 'sw15_091b'),
        (0, 1870.17, 0, 3833.84, 0, 1224.22, 0, 1449.72, 0, 2011.47), strict=True)}
    assert series.keys() == offsets.keys()
    return sample, series.keys()


def past(read, tag, t):
    h = read(tag, t-360*U, 360)
    z = [median(h[k:k+300]) for k in range(0, len(h), 300)]
    minutes = [median(h[k:k+600]) for k in range(0, len(h), 600)]
    return [z[-1]] + [v-z[-1] for v in z[:-1]], all(
        a-b < 20 for a, b in itertools.pairwise(minutes))


def refit(x, y, blocks, w):
    # Solve the same likelihood using BFGS with no explicit Hessian.
    result = np.empty(len(y))
    for held in sorted(set(blocks)):
        train = blocks != held
        wt = w[train]
        mu = (wt @ x[train])/wt.sum()
        scale = np.sqrt(wt @ ((x[train]-mu)**2)/wt.sum())
        z = np.column_stack([(x-mu)/np.maximum(scale, 1e-9), np.ones(len(y))])
        design, labels = z[train], y[train]

        def objective(beta):
            logit = design @ beta
            loss = wt @ (np.logaddexp(logit, 0)-labels*logit) + .05*np.sum(beta[:-1]**2)
            grad = (wt*(expit(logit)-labels)) @ design
            grad[:-1] += .1*beta[:-1]
            return loss, grad

        sol = minimize(objective, np.zeros(z.shape[1]), method='BFGS', jac=True,
                       options={'gtol': 1e-11, 'maxiter': 500})
        assert max(abs(sol.jac)) < 1e-7
        result[~train] = expit(z[~train] @ sol.x)
    return result


def verify(data, folder):
    for pin in (HERE/'repo.sha256').read_text().splitlines():
        sha, name = pin.split()
        pinned(EX.parent/name, sha)
    ref = verifier()
    read, names = pressure(data)
    traces = ref.read(data/'clall.txt')
    panel = ref.panel(traces)
    _, _, outcome, _, _, residual, *_ = ref.forecast(panel, None)
    assert len(panel) == 777
    original = outcome[:, None]-residual
    saved = csv_rows(folder/'private.csv')
    lookup = {(r['B'], int(r['run']), int(r['minute']), r['A']): r for r in saved}
    assert len(lookup) == len(saved)
    own, side, cues, earlier, blocks, fixed, direct, events = [], [], [], [], [], [], [], []
    witness = Counter()
    for row, prob in zip(panel, original, strict=True):
        if row.b not in names:
            continue
        r = lookup.pop(row[:4])
        assert int(r['run_A']) == row.other_run and int(r['end']) == row.y
        assert abs(float(r['recent'])-row.recent) < 1e-11
        assert abs(float(r['older'])-row.older) < 1e-11
        assert max(abs(prob-[float(r[k]) for k in ('own', 'both', 'speed', 'old')])) < 1e-8
        marks = traces[row.b][0]
        starts = ref.starts(marks)
        i = starts[row.run-1]
        j = starts[row.run] if row.run < len(starts) else len(marks)
        t = marks[bisect_left(marks, marks[i]+row.minute*60*U)]
        assert (marks[j-1] <= t+600*U) == bool(row.y)
        b, quiet = past(read, row.b, t)
        a, _ = past(read, row.a, t-90*U)
        assert quiet == bool(int(r['quiet']))
        h = read(row.b, t, 600)
        rise = int(b[0] - max(median(h[5400:5700]), median(h[5700:])) >= 100)
        assert rise == int(r['rise'])
        if rise and not row.y:
            for left in (t+540*U, t+570*U):
                part = marks[bisect_left(marks, left):min(j, bisect_left(marks, left+30*U))]
                assert sum(250000 <= v-u <= 2500000 for u, v in itertools.pairwise(part)) >= 10
            witness[row[:2]] += 1
        own.append(row.own+b)
        side.append(row.partner+a+[abs(b[0]-a[0])])
        cues.append(row.recent)
        earlier.append(row.older)
        blocks.append(row.b[:8].replace('sw15_091', 'sw15_090'))
        fixed.append(prob)
        direct.append([float(r[k]) for k in ('p_own', 'p_both', 'p_speed', 'p_old')])
        events.append((row.y, rise))
    assert not lookup and len(events) == 340
    print('Independent E/R cells 00 01 10 11', *(Counter(events)[k] for k in itertools.product([0, 1], repeat=2)))
    print('Distinct B runs with end, with rise', *(
        len({(r['B'], r['run']) for r in saved if r[key] == '1'}) for key in ['end','rise']))
    print('Rise without end, marks in both halves', sum(witness.values()), 'windows in', len(witness), 'runs')
    e, y = np.array(events).T
    size = Counter(blocks)
    w = np.array([1/size[b] for b in blocks])
    both = np.column_stack((own, side))
    designs = [np.array(own), both, np.column_stack((both, cues)), np.column_stack((both, earlier)),
               np.column_stack((own, cues)), np.column_stack((own, earlier))]
    fitted = np.column_stack([refit(x, y, np.array(blocks), w) for x in designs])
    assert np.max(abs(fitted[:, :4]-direct)) < 5e-7
    print('All nominal end and pressure forecasts agree within 5e-7')
    for label, target, values in [('end', e, fixed), ('transfer', y, fixed), ('refit', y, fitted)]:
        loss = np.average((target[:, None]-values)**2, axis=0, weights=w)
        print(label, *(f'{s:.7f}' for s in loss))
    # Write the entire paired block distribution from the nominal scores.
    groups = np.array(blocks)
    distributions = []
    for target, prob in [(e, np.array(fixed)), (y, np.array(fixed)), (y, np.array(direct))]:
        gain = (target-prob[:, 1])**2-(target-prob[:, 2])**2
        means = [np.mean(gain[groups == g]) for g in sorted(size)]
        distributions.append([math.fsum(row)/4 for row in itertools.product(means, repeat=4)])
    with (folder/'distribution.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['blocks', 'end', 'transfer', 'direct'])
        for code, scores in zip(itertools.product('1234', repeat=4), zip(*distributions), strict=True):
            writer.writerow([''.join(code), *(f'{x:.9f}' for x in scores)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions on')
    verify(*(Path(arg) for arg in sys.argv[1:]))
