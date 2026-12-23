"""Refit the dominant chronological test day after removing training evidence."""
import ast
from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import numpy as np
here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
with redirect_stdout(io.StringIO()):
    import id_coloration_transfer as run

daily = {}
for row in (here/'id-coloration-transfer.txt').read_text().splitlines():
    if row.startswith('2005-') and row.split()[1]=='1':
        counts = dict(ast.literal_eval(row.split(' ',2)[2]))
        daily[row[:10]] = np.array([counts.get('right',0),sum(counts.get(k,0) for k in ('right','wrong','withheld'))])
for key in daily:
    print('omit score',key,*sum(v for k,v in daily.items() if k!=key))

days = run.day.astype(str)
base = run.base
ids = np.array(base.idx)
test = days=='2005-02-18'
train = days<'2005-02-18'
shared = base.study.excluded(run.g,set(ids[train]))
test_shared = base.study.excluded(run.g,set(ids[test]))
print('shared train and test',len(shared),len(test_shared))
query = base.x[test,:9],base.bank[test],base.peaks[test]
print('fit training_n label test_n missing hits wrong withheld hits_without_shared_test n_without_shared_test')
for mode in ['full',*sorted(set(days[train])),'drop_shared']:
    use = train & (~np.isin(ids,list(shared)) if mode=='drop_shared' else days!=mode)
    labels = run.y[test]
    library = set(run.y[use])
    _,calls = run.assess(use,query)
    clean = ~np.isin(ids[test],list(test_shared))
    for label in sorted(set(labels)):
        group = labels==label
        correct = calls==label
        abstain = calls==None
        print(mode,use.sum(),label,group.sum(),int(label not in library)*group.sum(),
              (correct&group).sum(),(~correct&~abstain&group).sum(),(abstain&group).sum(),
              (correct&group&clean).sum(),(group&clean).sum())
