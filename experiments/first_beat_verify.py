"""Cross-check a separately generated opportunity table against recount.py outputs."""
import csv,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
def keyed(path):
    with path.open() as f:
        rows=list(csv.DictReader(f));index={r['uid']:r for r in rows}
        assert len(rows)==len(index)
        return index
a=keyed(src/'records.csv')
b=keyed(dst/'opportunities.csv')
assert a.keys()==b.keys()
why={'credit_or_cutoff':'role or release','first_collision':'other mark at decision','no_candidate':'no target',
     'short_history':'short history','history_timing':'pace or age','absent_or_late':'no return within horizon',
     'target_credit':'ambiguous return','target_collision':'ambiguous return','scored':'scored'}
count=0
for k,u in a.items():
    v=b[k]
    assert all(u[x]==v[x] for x in ('tag','day','rec'))
    assert v['direction']==('in' if u['mode']=='to_wearer' else 'out')
    assert v['status']==why[u['status']],(k,u['status'],v['status'])
    if u['status']!='scored':
        continue
    for i,j in [('candidate','target'),('prior1','b2'),('prior2','b1'),('period_s','period'),
                ('target','next_id'),('before_second','before2'),('wait_s','wait'),('repeat_s','repeat'),
                ('within250','soon')]:
        assert abs(float(u[i])-float(v[j]))<1e-8,(k,i,u[i],j,v[j])
    assert abs(float(u['age_s'])+.010-float(v['elapsed']))<1e-8
    count+=1
print('Verified',len(a),'starts, including',count,'scored forecasts.')
