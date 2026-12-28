"""Recount timing on every confirmed overlap, including incomplete pulse data."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import csv
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
s = runpy.run_path(str(HERE/'split.py'))


def run(path):
    counts = defaultdict(Counter)
    sample = s['sample']
    # Preserve missingness as a marker so the view generator keeps incomplete rows.
    def mark(value):
        return sample(value) or 0
    with patch.dict(s['views'].__globals__, sample=mark):
        for v in s['views'](path):
            c = counts[v['role'],v['tag'][:5],'missing' if 0 in v['p'] else 'complete']
            t = v['t']
            def cost(group):
                return sum(abs(t[i]-2*t[j]+t[k]) for i,j,k in zip(group,group[1:],group[2:]))
            scores = sorted((cost(a)+cost(b),a) for a,b in s['parts'](len(t)))
            c['views'] += 1
            if scores[0][0] == scores[1][0]:
                c['hold'] += 1
            else:
                c['right' if scores[0][1] == v['truth'] else 'wrong'] += 1
            c['tracker'] += int(v['tracker'])
    cols = 'views right wrong hold tracker'.split()
    with (HERE/'missing.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['role','date_code','pulse',*cols])
        for key,c in sorted(counts.items()):
            out.writerow([*key,*(c[k] for k in cols)])


if __name__ == '__main__':
    run(sys.argv[1])
