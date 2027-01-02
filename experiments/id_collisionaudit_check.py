"""Recompute both nominations and weighted call comparisons."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import sys


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


here = Path(__file__).parent
root = Path(sys.argv[1])
raw = {r['station_day']:r for r in read(root/'adeon-wideband-ipi-days.csv')}
prior = {(r['panel'],r['day']):r for r in read(root/'id-ipiprospect-decisions.csv')}
data = read(here/'id-collisionaudit-decisions.csv')
groups = defaultdict(list)
for r in data:
    q = raw[r['day']]
    ref = prior[r['panel'],r['day']]
    assert r['joint']==ref[r['rule']]
    ds = {c:abs(F(q['aft_cep_ipi_ms'])-F(raw[c]['bef_cep_ipi_ms'])) for c in ref['candidates'].split()}
    valid = [k for k in ds if ds[k]<=F(1,4) and (r['rule']=='single' or ds[k]==min(ds.values()))]
    assert r['cep']==(valid[0] if len(valid)==1 else '')
    gate = r['joint'] if r['joint']==r['cep'] else ''
    assert gate==r['gate']
    ok = gate and F(q['aft_z_cep_h'])>=F(9,2) and F(raw[gate]['bef_z_cep_h'])>=F(9,2)
    assert r['strict']==(gate if ok else '')
    groups[r['panel'],r['rule'],r['amar']].append(r)
for group in groups.values():
    for method in ('gate','strict'):
        n = sum(bool(r[method]) for r in group)
        for key in ('joint','cep'):
            eligible = [r for r in group if r[key]]
            ds = sorted(F(r[key+'_gap']) for r in eligible)
            selected = ds[:n]
            for r in eligible:
                d = F(r[key+'_gap'])
                assert float(r[method+'_'+key])==selected.count(d)/ds.count(d)
            for suffix in (key,'uniform'):
                assert abs(sum(float(r[method+'_'+suffix]) for r in group)-n)<1e-10
print(len(data),'nominations and',len(groups)*2,'matched budgets verified')
