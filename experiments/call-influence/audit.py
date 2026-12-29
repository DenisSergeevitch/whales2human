"""Run with python -I audit.py PATH/paired_rowreset.py INPUT_DIR OUTPUT_DIR."""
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
PINS = {
    'paired_rowreset.py': 'd148c4cb76109d30a19847409f78e7b9f3539c651a3ae762ea9ea67138023f26',
    'paired_context.py': '8bad37a8550c3d3516df9ecf05f5209c45f8dab86a826e9af0aca0b0a8040526',
    'paired_quiet.py': 'c2f4124e1e051f0c7866f5a283dceb7f3e42527831cc56fb216327dd0cde6246',
    'paired_swing.py': 'f94d699e579600cd42e593bc060cf3ea8466818a574f9b2bc390f61d2319bcf5',
    '../tools/s06.py': '7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139',
}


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


def lines(key):
    return tuple(int(part.split(':')[1]) for part in key.split('/'))


def inventory(cases, dates):
    roles = [(lines(c['key']), lines(c['reference_key']), c['intervening']) for c in cases]
    for pair in sorted({p for a, b, _ in roles for p in (a, b)}):
        current = [i for i, (a, _, _) in enumerate(roles) if a == pair]
        reference = [i for i, (_, b, _) in enumerate(roles) if b == pair]
        between = [i for i, (_, _, marks) in enumerate(roles) if set(pair).intersection(marks)]
        removed = tuple(sorted(set(current + reference + between)))
        available = set(np.delete(dates, removed)) == set(dates)

        def keys(indices):
            return ' '.join(cases[i]['key'] for i in indices)

        yield removed, dict(pair='%d/%d' % pair, current=keys(current), reference=keys(reference),
                            intervening=keys(between), removed=keys(removed), available=available)


def summarize(values, pairs, original):
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite gains')
    minimum = values.min(axis=0)
    first = np.argmax(values <= minimum + EPS, axis=0)
    counts = (values <= EPS).sum(axis=0)
    status = np.where(original <= EPS, 'nonpositive', np.where(counts, 'fragile', 'survives'))
    return minimum, np.asarray(pairs)[first], counts, status


def write(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def diagnostic(parent, dates, z, projection, y, fixed, refit):
    # Batch 2, zero-based column 728 = predictor 36 and response 8.
    log = StringIO()
    with redirect_stdout(log):
        parent['fit'](dates, z[:, 36:37], projection, y, label='2729')
    result = {}
    for fold in map(json.loads, log.getvalue().splitlines()):
        day = fold['held']
        mask = dates == day
        result.update({f'n_{day}': int(mask.sum()), f'beta_{day}': fold['beta'][8],
                       f'fixed_{day}': fixed[mask, 728].mean(),
                       f'refit_{day}': refit[mask, 728].mean()})
    return result


def batch(parent, data, number, deletions, table, out):
    _, dates, x, m, signs, _, projection, _, y, *_ = data
    sign = signs[number-1]
    z = parent['products'](x, m)*sign[:, None]
    fit, balanced, mae = (parent[k] for k in ('fit', 'balanced', 'mae'))
    pred, _, unsupported = fit(dates, z, projection, y, x=x)
    unsupported |= not parent['sign_support'](dates, sign)[1]
    base = np.tile(mae(projection, y), (1, 100))
    errors = mae(pred, y)
    gains = base-errors
    original = balanced(gains, dates)
    with table.open(newline='') as stream:
        records = list(csv.DictReader(stream))
    if len(records) != 2000:
        raise ValueError(table.name)
    for key, values in [('mae_baseline', base), ('mae_model', errors)]:
        for r, score in zip(records, balanced(values, dates)):
            if float(r[key]) != float(format(score, '.5g')):
                raise ValueError((r['global_id'], key, score, r[key]))

    cache, pairs, scores, details = {}, [], [], []
    if number == 2:
        details.append(dict(pair='original', removed='', fixed_gain=original[728],
                            refit_gain=original[728],
                            **diagnostic(parent, dates, z, projection, y, gains, gains)))
    for removed, info in deletions:
        if not info['available']:
            if number == 2:
                details.append(dict(pair=info['pair'], removed=info['removed']))
            continue
        if removed not in cache:
            keep = np.delete(np.arange(len(dates)), removed)
            d, predictors, j, target = (v[keep] for v in (dates, z, projection, y))
            new_pred = fit(d, predictors, j, target)[0]
            fixed = gains[keep]
            refit = base[keep]-mae(new_pred, target)
            extra = diagnostic(parent, d, predictors, j, target, fixed, refit) if number == 2 else {}
            cache[removed] = (balanced(fixed, d), balanced(refit, d)), extra
        score, extra = cache[removed]
        pairs.append(info['pair'])
        scores.append(score)
        if number == 2:
            details.append(dict(pair=info['pair'], removed=info['removed'],
                                fixed_gain=score[0][728], refit_gain=score[1][728], **extra))
    if details:
        write(out/'2729.csv', details)
    rows = []
    for i, r in enumerate(records):
        gid = 2000*(number-1)+i+1
        if int(r['global_id']) != gid or (r['verdict'] == 'insufficient') != unsupported[i]:
            raise ValueError(gid)
        rows.append(dict(global_id=gid, original_gain=original[i], verdict=r['verdict'],
                         supported=not unsupported[i]))
    for mode, values in zip(('fixed', 'refit'), np.stack(scores, axis=1)):
        for row, fields in zip(rows, zip(*summarize(values, pairs, original))):
            row.update({mode+'_'+k: v for k, v in zip(('min', 'pair', 'n', 'status'), fields)})
    write(out/table.name, rows)
    counts = Counter((r['fixed_status'], r['refit_status']) for r in rows)
    both = sum(r['supported'] and r['fixed_status'] == r['refit_status'] == 'survives' for r in rows)
    print(number, counts, 'supported survivors', both)
    return counts, both


def main(code, root, out):
    parent = load(code)
    cases, data = recover(parent, root)
    dates = data[1]
    deletions = list(inventory(cases, dates))
    print(Counter(dates.tolist()), len(deletions), 'pairs', len({k for k, _ in deletions}),
          'distinct sets', sum(not r['available'] for _, r in deletions), 'unavailable')
    out.mkdir(exist_ok=True)
    write(out/'deletions.csv', [r for _, r in deletions])
    totals, survivors = Counter(), 0
    for n in range(1, 11):
        table = code.parent/'paired-rowreset-results'/f'batch-{n:02d}.csv'
        counts, both = batch(parent, data, n, deletions, table, out)
        totals.update(counts)
        survivors += both
    print(totals, 'supported survivors', survivors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('code', 'root', 'out'):
        parser.add_argument(argument, type=Path)
    main(**vars(parser.parse_args()))
