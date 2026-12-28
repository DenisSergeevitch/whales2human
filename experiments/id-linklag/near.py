"""Fixed external clocks and order-preserving four-mark matches."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
from itertools import accumulate, combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path('experiments/coda-sequence-links').resolve()))
import panel

# Printed parameters in T-3643 results.txt, A minus B in elapsed seconds.
clock = {'sw119': ('4692.779', '1870.173133', '-1.181'),
         'sw090': ('5987.938', '1449.802221', '-5.789'),
         'sw091': ('8222.427', '2011.473146', '-6.208')}


def catalog(path):
    with redirect_stdout(None):
        rows, refs, _, _ = panel.rebuild(path)
    assert len(refs) == 366
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r['REC'].strip()[:6]
            if tag not in panel.parent.TAG_DATE:
                continue
            try:
                n = int(r['nClicks'])
                if n not in (4, 6):
                    continue
                start = D(r['TsTo'])
                gaps = tuple(D(r[f'ICI{k}']) for k in range(1, n))
            except (TypeError, InvalidOperation, ValueError):
                continue
            if start.is_finite() and all(x.is_finite() and x > 0 for x in gaps):
                row = panel.parent.Row(i, tag, start, gaps)
                if panel.safe(row):
                    rows[i] = row
    return rows, refs


def elapsed(row):
    return row.start + (D('11.23') if row.tag == 'sw091a' and row.start > 6432 else 0)


def timing(a, b):
    t0, offset, rate = map(D, clock[a.tag[:-1]])
    x = elapsed(a)
    return abs(x-elapsed(b)-offset-rate*(x-t0)/1000000) <= D('.100')


def rhythm(a, b):
    seq = [combinations(accumulate(r.gaps, initial=D(0)), 4) for r in (a, b)]
    for x, y in product(*seq):
        offsets = [t-s for t, s in zip(x, y)]
        if max(offsets)-min(offsets) <= D('.001'):
            return True
    return False


def main(path):
    rows, refs = catalog(path)
    print('day side rule n own_in close multi correct other abstain absent_other | close_correct other abstain absent_other')
    for day in clock:
        tags = [[i for i, r in rows.items() if r.tag == day+s] for s in 'ab']
        edges = [(i, j) for i, j in product(*tags) if timing(rows[i], rows[j])]
        for side in (0, 1):
            queries = [(e[side], e[1-side]) for e in refs if e[0] in tags[0]]
            for rule in ('time', 'four'):
                totals = Counter()
                for q, partner in queries:
                    offers = [e for e in edges if e[side] == q]
                    rivals = sum(e[1-side] != partner for e in offers)
                    matched = {e[1-side] for e in offers if rule == 'time' or rhythm(*(rows[k] for k in e))}
                    outcomes = (matched == {partner}, len(matched) == 1 and partner not in matched,
                                len(matched) != 1, len(matched-{partner}) == 1)
                    counts = (1, partner in matched, rivals > 0, rivals > 1, *outcomes,
                              *(x and rivals > 0 for x in outcomes))
                    totals.update(dict(enumerate(counts)))
                print(day, 'AB'[side], rule, *(totals[i] for i in range(8)), '|',
                      *(totals[i] for i in range(8, 12)))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
