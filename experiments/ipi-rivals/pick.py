"""One query direction per eligible track, held fixed through reference hiding."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys


def tracks(m, path):
    for key, block in m['read'](path).items():
        for i, a in block.items():
            pool = {j:b for j,b in block.items()
                    if abs(a['med_ici_s']-b['med_ici_s']) <= Decimal('.15')}
            if len(pool) < 2:
                continue
            first, joint, decisions = [], [], []
            for x, y in m['PATHS']:
                first.append(a[x+'_q'])
                joint.append(min(first[-1], a[y+'_q']))
                dist = {j:abs(a[x+'_ipi_ms']-b[y+'_ipi_ms']) for j,b in pool.items()}
                pick = m['choose'](dist, 'unique')
                del dist[i]
                hidden = m['choose'](dist, 'unique')
                decisions.append((pick == i, pick is not None, hidden is not None))
            f, o = int(first[1] > first[0]), int(joint[1] > joint[0])
            yield (a['ocean'], a['iso_week'], key, f, o, first[f] >= 2,
                   joint[o] >= 2, decisions)


def main(path, helper):
    m = runpy.run_path(str(helper))
    rows = list(tracks(m, path))
    assert len(rows) == 232 and all(not r[6] or r[5] for r in rows)
    with Path(__file__).with_suffix('.csv').open('w', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow('ocean rule eligible retained direction_changes weeks blocks correct wrong issued removed_issued precision coverage removed_rate'.split())
        for ocean in ['all', *sorted({r[0] for r in rows})]:
            data = [r for r in rows if ocean in ('all', r[0])]
            for rule, direction, requirement in [('oracle',4,None), ('first',3,None),
                    ('oracle_first2',4,5), ('first2',3,5), ('oracle_clear',4,6)]:
                kept = [r for r in data if requirement is None or r[requirement]]
                summary = m['summarize']([(*r[:3], *r[7][r[direction]]) for r in kept])
                weeks, blocks, _, ok, wrong, issued, hidden, precision, _, _ = summary
                out.writerow([ocean,rule,len(data),len(kept),sum(r[3]!=r[4] for r in kept),
                              weeks,blocks,ok,wrong,issued,hidden,precision,
                              f'{issued/len(data):.6f}',f'{hidden/len(data):.6f}'])


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('retrieve.py')
    main(sys.argv[1], driver)
