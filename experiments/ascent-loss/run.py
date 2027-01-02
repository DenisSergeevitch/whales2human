"""Run with python -I run.py PATH/paired_rowreset.py INPUT_DIR OUTPUT_DIR."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import json
from math import lcm
from pathlib import Path
import runpy

import numpy as np

EPS = 1e-10
# Pins, load, recover and CSV writer adapted from @loglapa, local call-influence audit of #3636.
PINS = {
    'paired_rowreset.py': 'd148c4cb76109d30a19847409f78e7b9f3539c651a3ae762ea9ea67138023f26',
    'paired_context.py': '8bad37a8550c3d3516df9ecf05f5209c45f8dab86a826e9af0aca0b0a8040526',
    'paired_quiet.py': 'c2f4124e1e051f0c7866f5a283dceb7f3e42527831cc56fb216327dd0cde6246',
    'paired_swing.py': 'f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5',
    '../tools/s06.py': '7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139',
}
PINS['inputs.sha256'] = 'dab192fd1443e1a41176ff4dabc7b92cec9c0d8bc9ca98e846005a1542174747'
PINS['recipient-pace.sha256'] = '2f1ea3183e6a29eb35749841dbe4b6a85c52c405e36ef77b83efd2d5da542713'
PINS['paired-rowreset-results/batch-01.csv'] = 'ec6c35ef0c35c2b3cb7ac3569a4244311cb81fecf60c8dda36b3ebbe8f582dfe'
PINS['paired-rowreset-results/batch-02.csv'] = '39c0f1c29fa3effcefbe5146233ba4513beb56457b238c0204ed050a5837ee88'
PINS['paired-rowreset-results/batch-03.csv'] = '01a6f016e5695f7fe36652e3655dac9335703defe0d960009b261699191c828c'
PINS['paired-rowreset-results/batch-04.csv'] = 'e14b0e7a272601a8065f60effba4f55b183afdc81b84aae7e04f91e957e64be3'
PINS['paired-rowreset-results/batch-05.csv'] = '15152d35d934229fb9e0f6b419a0824d97a8c3b8e12aae6d2024125de79b2e1b'
PINS['paired-rowreset-results/batch-06.csv'] = 'b5605f383a95f335e5ac34d11439b00c2f64c5a720a0aab70b5c15dfbf52d428'
PINS['paired-rowreset-results/batch-07.csv'] = 'eb87dd1ff56ddb92e61f411688febaa973460531d0e6c758f9d47e12164d00e2'
PINS['paired-rowreset-results/batch-08.csv'] = '2918a066429f3e3511f86608dc83b554a59f1c60693927a4532c171acfd14f91'
PINS['paired-rowreset-results/batch-09.csv'] = '23d9f0479eddcc48645ccc2b76df89bd937236fad03d9c251c17937e98ff3446'
PINS['paired-rowreset-results/batch-10.csv'] = 'ed93cf7060815f235a1e147b06f32b183b8eb67e1b1805fb4885405f4ddd4748'


def load(code):
    if code.name != 'paired_rowreset.py':
        raise ValueError(code.name)
    for name, digest in PINS.items():
        if sha256((code.parent/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Unexpected version of {name}')
    return runpy.run_path(str(code))


def recover(parent, root):
    ctx = parent['ctx']
    calls = ctx['markers'](root)
    depths = {tag: ctx['sensors'](root, tag) for tag in calls}
    log = StringIO()
    with redirect_stdout(log):
        rows = parent['cohort'](calls, depths, 'main')
    cases = [r for r in map(json.loads, log.getvalue().splitlines()) if r['kind'] == 'case']
    if len(rows) != 68 or list(rows) != [r['key'] for r in cases]:
        raise ValueError('Unexpected case panel')
    with redirect_stdout(StringIO()):
        parent['planted'](rows)
    print('Passed planted and held outcome checks')
    return cases, parent['inputs'](rows)


def write(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def slopes(dates, z, residual):
    """One predictor, many targets. Integer masses preserve exact half ties."""
    counts = Counter(dates)
    keep = z != 0
    if not keep.any():
        return np.zeros(residual.shape[1])
    ratios = residual[keep] / z[keep, None]
    parts = [abs(float(v)).as_integer_ratio() for v in z[keep]]
    scale = max(d for _, d in parts)
    common = lcm(*counts.values())
    mass = np.array([n * (scale // d) * (common // counts[day])
                     for (n, d), day in zip(parts, dates[keep])], dtype=object)
    order = ratios.argsort(axis=0)
    cumulative = mass[order].cumsum(axis=0)
    idx = (2 * cumulative >= mass.sum()).argmax(axis=0)
    cols = np.arange(len(idx))
    beta = ratios[order[idx, cols], cols]
    # Subgradient condition for the unshrunk absolute-loss minimum.
    for side in (ratios < beta, ratios > beta):
        if (2 * (mass[:, None] * side).sum(axis=0) > mass.sum()).any():
            raise ArithmeticError('Nonoptimal LAD slope')
    return beta


def lad(dates, z, j, y, clip=True):
    pred = np.empty((len(y), z.shape[1], y.shape[1]))
    for day in np.unique(dates):
        test = dates == day
        train = ~test
        residual = y[train] - j[train]
        beta = np.array([slopes(dates[train], col, residual) for col in z[train].T])
        pred[test] = j[test, None] + z[test, :, None] * (.8 * beta)
    if clip:
        pred[:, :, :15] = pred[:, :, :15].clip(min=0)
    return pred.reshape(len(y), -1)


def plants(dates, z):
    for col in z.T:
        y = col[:, None] * np.arange(-10., 10.)
        j = np.zeros_like(y)
        x = col[:, None]
        pred = lad(dates, x, j, y, clip=False)
        for day in np.unique(dates):
            held = dates == day
            expected = .8 * y[held] if col[~held].any() else j[held]
            np.testing.assert_allclose(pred[held], expected, atol=EPS, rtol=0)
            changed = y.copy()
            changed[held] += 1000
            altered = lad(dates, x, j, changed, clip=False)
            np.testing.assert_array_equal(pred[held], altered[held])


def batch(parent, data, number, table):
    _, dates, x, m, signs, _, j, _, y, *_ = data
    sign = signs[number-1]
    z = parent['products'](x, m) * sign[:, None]
    plants(dates, z)
    shifted = parent['roll'](x, dates)[0]
    decoy = parent['products'](shifted, m) * sign[:, None]
    pred, _, unsupported = parent['fit'](dates, z, j, y, x=x)
    unsupported |= not parent['sign_support'](dates, sign)[1]
    mae = parent['mae']
    base = np.tile(mae(j, y), (1, z.shape[1]))
    errors = mae(pred, y)
    days = parent['groups'](dates)

    def daily(values):
        return np.array([values[idx].mean(axis=0) for idx in days.values()])

    old = daily(base - errors)
    original = old.mean(axis=0)
    baseline = daily(base).mean(axis=0)
    model = daily(errors).mean(axis=0)
    with table.open(newline='') as stream:
        records = list(csv.DictReader(stream))
    if len(records) != 2000:
        raise ValueError(table.name)
    checks = dict(mae_baseline=baseline, mae_model=model, gain=original)
    checks.update(zip(('dates_' + day for day in days), old))
    for i, record in enumerate(records):
        gid = 2000*(number-1)+i+1
        if int(record['global_id']) != gid or (record['verdict'] == 'insufficient') != unsupported[i]:
            raise ValueError(gid)
        for key, scores in checks.items():
            if float(record[key]) != float(format(scores[i], '.5g')):
                raise ValueError((gid, key, scores[i], record[key]))

    gains = daily(base - mae(lad(dates, z, j, y), y))
    control = daily(base - mae(lad(dates, decoy, j, y), y))
    if not np.isfinite([gains, control]).all():
        raise ValueError('Nonfinite gains')
    average = gains.mean(axis=0)
    shifted_gain = control.mean(axis=0)
    worst = np.sort(gains, axis=0)[:2].mean(axis=0)
    rows = []
    for i, record in enumerate(records):
        row = dict(global_id=int(record['global_id']), original_gain=original[i],
                   lad_gain=average[i], decoy_gain=shifted_gain[i],
                   worst_two_gain=worst[i], parent_verdict=record['verdict'],
                   supported=not unsupported[i], baseline=baseline[i],
                   improved=average[i] > original[i]+EPS,
                   consistent=bool(np.all(gains[:, i] > np.maximum(0, old[:, i])+EPS)))
        for prefix, scores in [('lad', gains), ('original', old), ('decoy', control)]:
            row.update({f'{prefix}_{day}': value for day, value in zip(days, scores[:, i])})
        rows.append(row)
    return rows


def main(code, root, out):
    parent = load(code)
    _, data = recover(parent, root)
    print(Counter(data[1]))
    # Post-score explanation of ID 2729. Column 36, second sign, target 8.
    _, dates, x, m, signs, _, j, _, y, *_ = data
    z = parent['products'](x, m)[:, 36] * signs[1]
    counts = Counter(dates)
    weights = np.array([abs(v)/counts[d] for v, d in zip(z, dates)])
    train = dates != '078'
    exact = y[:, 8] == j[:, 8]
    print('Zero residual weight for 078', weights[train & exact].sum()/weights[train].sum())
    out.mkdir(exist_ok=True)
    totals = Counter()
    for n in range(1, 11):
        table = code.parent/'paired-rowreset-results'/f'batch-{n:02d}.csv'
        rows = batch(parent, data, n, table)
        write(out/table.name, rows)
        if n == 2:
            print(rows[728])
        for row in rows:
            totals.update(k for k in ('supported', 'improved', 'consistent') if row[k])
        print(n, totals, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('code', 'root', 'out'):
        parser.add_argument(argument, type=Path)
    main(**vars(parser.parse_args()))
