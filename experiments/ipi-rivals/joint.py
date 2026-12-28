"""One complete early vector per track, with and without its later vector."""
import csv
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE/'retrieve.py'))


def choose(hits,rule):
    if rule=='independent' and any(len(x)!=1 for x in hits):
        return None
    joint = set.intersection(*hits)
    return next(iter(joint)) if len(joint)==1 else None


def trials(blocks,rule):
    paths = [('d1','d2'),('e1','e2')] if rule=='same' else r['PATHS']
    for key,block in blocks.items():
        for i,a in block.items():
            peers = {j:b for j,b in block.items() if abs(a['med_ici_s']-b['med_ici_s'])<=D('.15')}
            if len(peers)<2:
                continue
            hits = [{j for j,b in peers.items() if abs(a[x+'_ipi_ms']-b[y+'_ipi_ms'])<=D('.15')}
                    for x,y in paths]
            selected = choose(hits,rule)
            missing = choose([h-{i} for h in hits],rule)
            yield (a['ocean'],a['iso_week'],key,selected==i,selected is not None,missing is not None)


def main(path):
    blocks = r['read'](path)
    with (HERE/'joint.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('rule ocean omitted_ordinal weeks blocks queries correct wrong issued removed_issued precision coverage removed_rate'.split())
        for rule in ('cross','independent','same'):
            data = list(trials(blocks,rule))
            assert len(data)==232
            for ocean in ('all','Atlantic','Pacific'):
                rows = [row for row in data if ocean in ('all',row[0])]
                weeks = sorted({row[:2] for row in rows})
                for k,omit in enumerate([None]+weeks):
                    out.writerow([rule,ocean,k or 'none',*r['summarize']([row for row in rows if row[:2]!=omit])])


if __name__ == '__main__':
    main(sys.argv[1])
