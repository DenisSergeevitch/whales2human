"""Replay motion-donor with paired_rowreset.py, path-check results, inputs and output.

Loader, cohort recovery and strict projection adapted from @loglapa #3688.
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy

import numpy as np

EPS = 1e-10
# Pins, recovery, writer and parent score checks adapted from @loglapa #3676.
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
    # Signed speeds in parent row order, before absolute movement products.
    w, aw = (np.asarray([row[k] for row in rows.values()]) for k in (2, 3))
    speed = parent['speed']
    motion = np.column_stack([speed(block) for block in
                              (aw[:, 0], aw[:, 1], w[:, 2], w[:, 3])])
    return motion, parent['inputs'](rows)


def write(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def cumulative(down, up):
    return np.stack((down, up, down + up, down - up), axis=-2).cumsum(axis=-1)


def project(pred):
    """Preserve case and predictor axes. Each block is four five-second curves."""
    paths = pred.reshape(len(pred), -1, 4, 5)
    d, a, travel, net = np.diff(paths, axis=-1, prepend=0.).transpose(2, 0, 1, 3)
    # Equal squared ray lengths of three make larger coefficients closer.
    down = np.maximum(d + travel + net, 0.) / 3
    up = np.maximum(a + travel - net, 0.) / 3
    strict = cumulative(np.where(down >= up, down, 0.), np.where(up > down, up, 0.))
    return strict.reshape(pred.shape)


STRICT_PINS = (
    '7932afe4e02cbee5943225f8bcaf70d88be2daddcfb37d1cb7a595ba080a5d2c',
    '1b6d1c22f7f5771ffb523828e42aaec19b9f459964b6ce2e3f95ab72574b3c75',
    'e69bceef741585d2fa214ba18c13da027efb7be1648ff69ef1d97b6f2c491873',
    '3ba2f08d1cf7a8fc5965131115154e59f47abc720e5fbfc821223a003236072a',
    '20c24db2112b105b055848f966ca6c789a7cc947e9b77d9c5b24a1e9279e4de6',
    '54352bc46e4581a7d86e19b77d39e1098d30cae78e72c12d2fe32c897e1b76ba',
    'a3d477373797f4af0979cf99ab8e89e4f2c4f98fb6506d3d2e255cbf6eccd55b',
    'dd953438e630cd8f4d0252c8dd6e23d0b164440b251ceb1119e793565f84f8b3',
    '85950373a93249969f526d3957adacb3d5a129fdd8b302c075279df86e9fae3c',
    '2d1e3ea6c2da8c4e63afc9d734b43c5cd90e406ce864fd63a8e6eebf1cf5d4fa',
)


def donors(dates, motion, x):
    """Zero-based row numbers. Distances are squared, in (m/s)^2."""
    variants = {key: np.empty_like(x, dtype=float) for key in ('near', 'far', 'mean')}
    records = []
    for i, held in enumerate(dates):
        selected = {key: [] for key in variants}
        for day in np.unique(dates[dates != held]):
            source = np.flatnonzero(dates == day)
            dist = np.sum((motion[source] - motion[i])**2, axis=1)
            record = dict(index=i, held=held, source_date=day)
            for key, pos in [('near', dist.argmin()), ('far', dist.argmax())]:
                j = source[pos]
                record[key + '_index'] = j
                record[key + '_distance_sq'] = dist[pos]
                selected[key].append(x[j])
            selected['mean'].append(x[source].mean(axis=0))
            records.append(record)
        for key, values in selected.items():
            variants[key][i] = np.mean(values, axis=0)
    return variants, records


def forecast(parent, data, number, variants):
    _, dates, x, m, signs, _, j, _, y, *_ = data
    sign = signs[number-1]

    def design(timing):
        return parent['products'](timing, m) * sign[:, None]

    # #3636 logs each fold's full-precision slopes. Fit once on authentic rows.
    log = StringIO()
    with redirect_stdout(log):
        pred, _, unsupported = parent['fit'](dates, design(x), j, y, x=x, label='authentic')
    unsupported |= not parent['sign_support'](dates, sign)[1]
    slopes = {r['held']: np.asarray(r['beta']).reshape(-1, 20)
              for r in map(json.loads, log.getvalue().splitlines())}
    result = {'authentic': project(pred)}
    for key, timing in variants.items():
        z = design(timing)
        raw = np.empty_like(pred).reshape(len(y), -1, 20)
        for held, test in parent['groups'](dates).items():
            raw[test] = j[test, None] + z[test, :, None] * slopes[held]
        raw[:, :, :15] = raw[:, :, :15].clip(min=0)
        result[key] = project(raw.reshape(pred.shape))
    return result, unsupported


def batch(parent, data, number, variants, table):
    dates, j, y = data[1], data[6], data[8]
    days = parent['groups'](dates)
    predictions, unsupported = forecast(parent, data, number, variants)
    mae = parent['mae']

    def daily(values):
        return np.array([values[idx].mean(axis=0) for idx in days.values()])

    base = np.tile(mae(j, y), (1, 100))
    baseline = daily(base).mean(axis=0)
    gains = {key: daily(base - mae(pred, y)) for key, pred in predictions.items()}
    if not np.isfinite(list(gains.values())).all():
        raise ValueError('Nonfinite gain')
    advantage = gains['authentic'] - gains['near']
    if number == 2:
        # Post-score influence check for the frozen focal component.
        col = 728
        delta = (mae(predictions['near'], y) - mae(predictions['authentic'], y))[:, col]
        first = delta[days['078']]
        print('March 19 individual advantages (m)', first.tolist())
        print('Date baseline errors (m)', daily(base)[:, col].tolist())
        print('Date gains (m)', {k: v[:, col].tolist() for k, v in gains.items()})
        print('Omit largest March 19 advantage, fits fixed (m)',
              np.mean([np.delete(first, first.argmax()).mean(), *advantage[1:, col]]))
    worst = np.sort(advantage, axis=0)[:2].mean(axis=0)
    means = {key + '_gain': values.mean(axis=0) for key, values in gains.items()}
    means['advantage'] = advantage.mean(axis=0)

    with table.open(newline='') as stream:
        records = list(csv.DictReader(stream))
    if len(records) != 2000:
        raise ValueError(table.name)
    checks = dict(strict_gain=means['authentic_gain'], baseline=baseline)
    checks.update(zip(('strict_' + day for day in days), gains['authentic']))
    for key, expected in checks.items():
        np.testing.assert_allclose(expected, [float(r[key]) for r in records],
                                   atol=EPS, rtol=0, equal_nan=False, err_msg=key)
    rows = []
    for i, record in enumerate(records):
        gid = 2000*(number-1)+i+1
        if int(record['global_id']) != gid or record['support'] != str(not unsupported[i]):
            raise ValueError(gid)
        row = dict(global_id=gid)
        row.update({key: values[i] for key, values in means.items()})
        row.update(zip(('advantage_' + day for day in days), advantage[:, i]))
        row.update(worst_two=worst[i], support=not unsupported[i],
                   parent_verdict=record['parent_verdict'], baseline=baseline[i])
        rows.append(row)
    return rows


def main(code, results, root, out):
    parent = load(code)
    tables = [results/f'batch-{n:02d}.csv' for n in range(1, 11)]
    for table, digest in zip(tables, STRICT_PINS):
        if sha256(table.read_bytes()).hexdigest() != digest:
            raise ValueError(table.name)
    motion, data = recover(parent, root)
    if list(parent['groups'](data[1])) != ['078', '090', '091']:
        raise ValueError('Unexpected dates')
    print(Counter(data[1]))
    variants, records = donors(data[1], motion, data[2])
    out.mkdir(exist_ok=True)
    write(out/'donors.csv', records)
    for n, table in enumerate(tables, 1):
        rows = batch(parent, data, n, variants, table)
        write(out/table.name, rows)
        if n == 2:
            print(rows[728])
        print(n, len(rows), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('code', 'results', 'root', 'out'):
        parser.add_argument(argument, type=Path)
    main(**vars(parser.parse_args()))
