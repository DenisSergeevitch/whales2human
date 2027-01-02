"""Paired comparison of joint retrieval on nominal and shifted cuts."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys

read = runpy.run_path(str(Path(__file__).with_name('retrieve.py')))['read']
limit = Decimal('.15')


def decide(query, pool, prefix):
    hits = []
    for j, candidate in pool.items():
        values = [Decimal(r[prefix + k + '_ipi_ms'] or 'NaN')
                  for r, k in [(query,'d1'), (candidate,'e2'), (query,'e1'), (candidate,'d2')]]
        if not all(v.is_finite() for v in values):
            return False, None
        a, b, c, d = values
        if max(abs(a-b), abs(c-d)) <= limit:
            hits.append(j)
    return True, hits[0] if len(hits) == 1 else None


def paired(path):
    for block in read(path).values():
        for i, query in block.items():
            pool = {j:r for j,r in block.items()
                    if abs(query['med_ici_s']-r['med_ici_s']) <= limit}
            if len(pool) < 2:
                continue
            for hidden in [False, True]:
                if hidden:
                    del pool[i]
                yield query['ocean'], hidden, i, *(decide(query, pool, p) for p in ('','noise_'))


def main(path):
    data = list(paired(path))
    assert len(data) == 2*232
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow('ocean hidden input eligible missing issued correct wrong common common_correct common_issued shared_correct shared_issued'.split())
        for ocean in ['all', 'Atlantic', 'Pacific']:
            for hidden in (False, True):
                pairs = [(i,a,b) for o,h,i,a,b in data if ocean in ('all',o) and h==hidden]
                for label in ('original','shifted'):
                    rows = [(i,a,b) if label=='original' else (i,b,a) for i,a,b in pairs]
                    common = [(i,a,b) for i,(ok,a),(other,b) in rows if ok and other]
                    issued = sum(a is not None for _,(_,a),_ in rows)
                    correct = sum(i==a for i,(_,a),_ in rows)
                    out.writerow([ocean,int(hidden),label,len(rows),sum(not ok for _,(ok,_),_ in rows),
                                  issued,correct,issued-correct,len(common),
                                  sum(i==a for i,a,b in common),sum(a is not None for i,a,b in common),
                                  sum(i==a==b for i,a,b in common),
                                  sum(None not in (a,b) for i,a,b in common)])


if __name__ == '__main__':
    main(sys.argv[1])
