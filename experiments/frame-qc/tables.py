"""Build compact review tables from both panels. All times are file seconds."""
from pathlib import Path
from runpy import run_path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
a = run_path(str(HERE/'audit.py'))
src, root, out = map(Path, sys.argv[1:])
out.mkdir(exist_ok=True, parents=True)


def read(name):
    return pd.concat([pd.read_csv(root/p/(name+'.csv')).assign(panel=p)
                      for p in ['early','later']], ignore_index=True)


def save(table, name):
    table.to_csv(out/(name+'.csv'), index=False, float_format='%.8g')


inventory = read('inventory')
recount = read('independent').rename(columns={'tag':'file'})
per_file = inventory.merge(recount, on=['file','panel','tiles','eligible','sharp','stable','reversal'])
assert len(per_file) == 27
save(per_file, 'recordings')
save(read('drift_runs'), 'runs')
save(read('impact'), 'impact')
save(read('paired_totals'), 'paired')
dates = read('dates')
groups = ['stable_step20','sharp','reversal','stable_ramp20','sharp_step20']
save(dates[(dates.cut == 15) & dates.group.isin(groups)], 'dates')
save(read('thresholds'), 'thresholds')
tiles = read('tiles')
save(tiles[(tiles.kind.isin(['sharp','reversal']) & (tiles.P >= 15)) |
           ((tiles.kind == 'reversal') & (tiles.turn >= 95))], 'examples')
copies = read('copies')
save(copies[(copies.base == 'stable') & (copies.angle == 20) &
            (copies.form == 'step') & (copies.P < 15)], 'misses')

# Descriptive close-up of the longest later run with a >150 degree excursion.
runs = read('drift_runs')
r = runs[(runs.panel == 'later') & (runs.max_excursion > 150)].nlargest(1, 'seconds').iloc[0]
row = next(line.split() for line in (HERE/'files.tsv').read_text().splitlines()
           if line.startswith(r.file))
path = src/row[0]
assert a['sha256'](path.read_bytes()).hexdigest() == row[1]
d = a['loadmat'](path, squeeze_me=True)
s = np.arange(r.start_s, r.end_s+1)
ix = np.ceil(s*d['fs']).astype(int)
pairs = lambda x, y: np.stack([d[x][ix], d[y][ix]], axis=1)
C, good, err = a['mapping'](pairs('A','M'), pairs('Aw','Mw'))
assert good.all() and (err <= 1e-4).all()
dist = a['angle'](C, C[0])
assert abs(dist.max()-r.max_excursion) < 1e-4
take = np.unique(np.r_[np.arange(0, len(s), 30), dist.argmax(), len(s)-1])
save(pd.DataFrame(dict(file=r.file, seconds=s[take], map_from_start=dist[take])), 'example_path')
