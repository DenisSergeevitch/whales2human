"""Recompute the reverse contest after deleting the matching late column."""
from decimal import Decimal
from pathlib import Path
import csv
import runpy
import sys

HERE = Path(__file__).resolve().parent
core = runpy.run_path(str(HERE/'retrieve.py'))
limit = Decimal('.15')


def trials(blocks,mode):
    for key,block in blocks.items():
        neighbors = {i:{j for j,b in block.items() if abs(a['med_ici_s']-b['med_ici_s'])<=limit}
                     for i,a in block.items()}
        edges = {i:{j for j in pool if all(abs(block[i][x+'_ipi_ms']-block[j][y+'_ipi_ms'])<=limit
                                          for x,y in core['PATHS'])} for i,pool in neighbors.items()}
        incoming = {j:{i for i in block if j in edges[i]} for j in block}
        for i,a in block.items():
            if len(neighbors[i])<2:
                continue
            def pick(hidden):
                hits = edges[i]-{i} if hidden else edges[i]
                if len(hits)!=1:
                    return None
                j, = hits
                competing = incoming[j]-{i}
                if hidden and mode=='drop':
                    competing = competing-{j}
                return j if mode=='plain' or not competing else None
            answer = pick(False)
            yield a['ocean'],a['iso_week'],key,answer==i,answer is not None,pick(True) is not None


def main(path):
    blocks = core['read'](path)
    with (HERE/'joint.csv').open() as f:
        baseline = [row[1:] for row in csv.reader(f) if row[0]=='cross']
    with (HERE/'mutual.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('rule ocean omitted_ordinal weeks blocks queries correct wrong issued removed_issued precision coverage removed_rate'.split())
        for mode in ('plain','mutual','drop'):
            data = list(trials(blocks,mode))
            check = []
            for ocean in ('all','Atlantic','Pacific'):
                rows = [r for r in data if ocean in ('all',r[0])]
                weeks = sorted({r[:2] for r in rows})
                for k,omit in enumerate([None]+weeks):
                    row = [ocean,k or 'none',*core['summarize']([r for r in rows if r[:2]!=omit])]
                    check.append(list(map(str,row)))
                    out.writerow([mode,*row])
            if mode=='plain':
                assert check==baseline


if __name__ == '__main__':
    main(sys.argv[1])
