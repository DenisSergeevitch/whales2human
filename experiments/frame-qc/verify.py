"""Compare every independently recounted field and cross-check all tables."""
from pathlib import Path
import sys
import pandas as pd

folder = Path(sys.argv[1])
inventory = pd.read_csv(folder/'inventory.csv').set_index('file')
independent = pd.read_csv(folder/'independent.csv').set_index('tag')
files = pd.read_csv(folder/'files.csv')
tiles = pd.read_csv(folder/'tiles.csv')
copies = pd.read_csv(folder/'copies.csv')
paired = pd.read_csv(folder/'paired_totals.csv')
impact = pd.read_csv(folder/'impact.csv')
assert not tiles.duplicated(['file', 'start']).any()
assert not copies.duplicated(['file', 'start', 'axis', 'angle', 'form']).any()
assert len(tiles) == inventory.eligible.sum()
assert len(copies) == 3*(inventory.sharp.sum()+6*inventory.stable.sum())
recount = inventory[['plateaux','tiles','eligible','sharp','reversal','stable']].rename(
    columns={'plateaux':'C_steps'})
for prefix, group in [('all','eligible'), ('sharp','sharp'), ('rev','reversal'), ('stable','stable'),
                      ('x','stable_step20_x'), ('y','stable_step20_y'), ('z','stable_step20_z')]:
    sub = files[(files.cut == 15) & (files.group == group)].set_index('file')
    for score in ['J','P']:
        recount[prefix+'_'+score] = sub[score].reindex(recount.index, fill_value=0)
pd.testing.assert_frame_equal(independent, recount, check_names=False)
for r in paired.itertuples():
    assert r.original+r.added == r.inserted+r.lost
    if r.group in ['sharp','stable']:
        sub = files[(files.cut == r.cut) & (files.group == r.group+'_step20')]
        assert sub.n.sum() == r.n and sub[r.method].sum() == r.inserted
for lag, mult in [(10,3), (39,1)]:
    for group, field in [(True, 'map_varies'), (False, 'eligible')]:
        tab = impact[(impact.lag == lag) & (impact.varying == group)].set_index('file')
        assert (tab.n == inventory[field]*mult).all()
assert (tiles.P <= tiles.J+1e-8).all() and (copies.P <= copies.J+1e-8).all()
print(f'PASS {len(recount)} files x {len(recount.columns)} fields, {len(tiles)} controls, {len(copies)} copies')
