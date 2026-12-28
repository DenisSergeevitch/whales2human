"""One fixed pace roster, both directions in each of two bands."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE/'retrieve.py'))
band = run_path(str(HERE/'band.py'))


def picks(a,b):
    def one(s):
        return next(iter(s)) if len(s)==1 else None
    return dict(primary=one(a),alternate=one(b),agree=one(a) if a==b else None,
                intersection=one(a & b))


def compare(path):
    groups = defaultdict(list)
    replayed = set()
    for block,rows in base['read'](path).items():
        assert len({r['file_sha256'] for r in rows.values()})==1
        for i,q in rows.items():
            pool = {j:r for j,r in rows.items()
                    if abs(q['med_ici_s']-r['med_ici_s'])<=band['LIMIT']}
            if len(pool)<2:
                continue
            hits = [{j for j,r in pool.items() if all(
                abs(Decimal(q[x+s])-Decimal(r[y+s]))<=band['LIMIT'] for x,y in base['PATHS'])}
                    for s in band['BANDS']]
            full = picks(*hits)
            hidden = picks(*(h-{i} for h in hits))
            panels = ['all']
            if q['file_sha256'] in band['REPLAY']:
                replayed.add(q['file_sha256'])
            else:
                panels.append('omit3556')
            for panel in panels:
                for ocean in (q['ocean'],'pooled'):
                    for rule,j in full.items():
                        groups[panel,ocean,rule].append((q['ocean'],q['iso_week'],block,
                                                        i==j,j is not None,hidden[rule] is not None))
    assert replayed==band['REPLAY'] and len(groups['all','pooled','primary'])==232
    with (HERE/'four.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('panel ocean rule weeks blocks queries correct wrong issued removed precision coverage removal_rate'.split())
        for key,data in sorted(groups.items()):
            out.writerow([*key,*base['summarize'](data)])


if __name__ == '__main__':
    compare(Path(sys.argv[1]))
