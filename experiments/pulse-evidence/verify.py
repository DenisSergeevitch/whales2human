"""Independent tally and omission/ablation table. No detector imports."""
import csv
from itertools import product
from collections import Counter
import sys

CELLS = ('C-8', 'C+8', 'I-8', 'I+8')
PANELS = ('overlap', 'double', 'delete', 'refdrop')
BATCH = ('white', 'colour', 'stress')


def validate(path):
    index = {}
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            b, i, c, p = r['batch'], int(r['block']), r['cell'], r['panel']
            key = b, i, c, p
            assert key not in index and r['group'] == 'XYZ'[i//12]
            m = r['mask']
            assert len(m) == 8 and not set(m)-set('01')
            hits = m.count('1')
            assert hits == int(r['hits']) and int(r['six']) == (hits >= 6)
            assert (hits == 8) == (r['call'] == 'complete')
            assert (6 <= hits < 8) == (r['call'] == 'partial')
            assert r['call'] in ('complete', 'partial', 'abstain', 'reject')
            if p == 'overlap':
                errors = [int(r[k]) for k in ('early', 'late', 'wide')]
                assert min(errors) >= 0
                label = ('C' if max(errors) <= 24 else 'M') if hits == 8 else (
                    'W' if r['call'] == 'reject' else 'A')
            else:
                bad = hits >= (8 if p in ('delete', 'refdrop') else 6)
                bad |= p == 'bare' and r['call'] == 'reject'
                label = 'W' if bad else 'C' if r['call'] == 'reject' else 'A'
            assert label == r['score']
            index[key] = r
    assert len(index) == 1944
    for b, i, c in product(BATCH, range(36), CELLS):
        left, right = (index[b, i, c, p] for p in ('overlap', 'delete'))
        assert all(left[k] == right[k] for k in ('ref8', 'raw8'))
    return index


def paired(rows):
    return (sum(bool(a) for a, b in rows), sum(bool(b) for a, b in rows),
            sum(bool(a and not b) for a, b in rows), sum(bool(b and not a) for a, b in rows))


def tables(data):
    for b, omit in product(BATCH, '-XYZ'):
        ids = [i for i in range(36) if 'XYZ'[i//12] != omit]
        for p in (*PANELS, 'bare', 'single'):
            for c in CELLS if p in PANELS else ('all',):
                s = [data[b, i, c, p] for i in ids]
                q = Counter(r['score'] for r in s)
                passed = (q['C'] >= (29 if omit == '-' else 20) and q['W'] <= 1
                          if p == 'overlap' else q['W'] == 0)
                erased = p in ('delete', 'refdrop')
                missing = sum(int(r['mask'][i % 8]) for i, r in zip(ids, s)) if erased else ''
                partial = sum(r['call'] == 'partial' for r in s)
                yield [b, omit, c, p, len(s), *(q[k] for k in 'CWMA'), partial, missing, int(passed)]


def contrasts(data):
    for b, omit in product(BATCH, '-XYZ'):
        ids = [i for i in range(36) if 'XYZ'[i//12] != omit]
        def rows(p):
            for i in ids:
                for c in (('all',) if p == 'single' else CELLS):
                    yield data[b, i, c, p]
        def reference(r, raw=False):
            return int(r['raw8' if raw else 'ref8']) and max(
                int(r['early']), int(r['raw_error' if raw else 'late'])) <= 24
        def full(r):
            return r['call'] == 'complete'
        tests = {
            'H1_single_extra': [(int(r['ref8']), int(r['raw8'])) for r in rows('single')],
            'H1_overlap_aligned': [(reference(r), reference(r, True)) for r in rows('overlap')],
            'H2_ref_false': [(full(r), int(r['six'])) for r in rows('refdrop')],
            'H3_double_false': [(r['score'] == 'W', int(r['ref8'])) for r in rows('double')],
            'H4_wide_false': [(full(r), int(r['six'])) for r in rows('delete')]}
        for p in ('delete', 'refdrop'):
            tests[p+'_ordinary_vs_erased'] = [(full(x), full(y)) for x, y in
                                              zip(rows('overlap'), rows(p), strict=True)]
        for name, values in tests.items():
            yield [b, omit, name, len(values), *paired(values)]


if __name__ == '__main__':
    if not __debug__:
        sys.exit('verification requires assertions')
    data = validate(sys.argv[1])
    for name, header, rows in (
        ('scores', 'batch omit cell panel n C W M A partial erased_slot_supported passed', tables),
        ('pairs', 'batch omit contrast n left right left_only right_only', contrasts)):
        with open(name+'.csv', 'w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(header.split())
            w.writerows(rows(data))
