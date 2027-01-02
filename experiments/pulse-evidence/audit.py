"""Third count from masks and errors via SQLite. No dependency on either scorer."""
import csv
import sqlite3
from pathlib import Path
from math import sqrt
import sys

if not __debug__:
    sys.exit('audit requires assertions')


def rows(name):
    with Path(name+'.csv').open(newline='') as f:
        return list(csv.DictReader(f))


db = sqlite3.connect(':memory:')
columns = list(rows('trials')[0])
db.execute('create table events (model, '+','.join('['+k+']' for k in columns)+', primary key(model,batch,block,cell,panel))')
for model in ('trials', 'adaptive', 'baseline', 'slot', 'common'):
    data = rows(model)
    assert len(data) == 1944
    db.executemany('insert into events values ('+','.join(['?']*(1+len(columns)))+')',
                   [[model, *r.values()] for r in data])

db.executescript("""
create view tally as
select *, mask='11111111' as full8, length(replace(mask,'0',''))>=6 as min6,
       max(cast(early as int),cast(late as int),cast(wide as int)) <= 24 as within24,
       substr(mask,block%8+1,1)='1' as erased
from events;
create view cases as
select *, case
 when panel='overlap' and full8 then case when within24 then 'C' else 'M' end
 when panel='overlap' and call='reject' then 'W'
 when panel='bare' and call!='abstain' then 'W'
 when panel in ('double','single') and min6 then 'W'
 when panel in ('refdrop','delete') and full8 then 'W'
 when call='reject' then 'C' else 'A' end as result
from tally;
""")
assert db.execute('select count(*) from cases where result!=score').fetchone()[0] == 0
checked = 0
for prefix in ('', 'gain_', 'local_'):
    for r in rows(prefix+'scores'):
        key = (r.get('model', 'trials'), r['batch'], r['cell'], r['panel'], r['omit'])
        n, c, w, m, a, part, erased = db.execute("""
            select count(*),sum(result='C'),sum(result='W'),sum(result='M'),sum(result='A'),
                   sum(min6-full8),sum(erased)
            from cases where model=? and batch=? and cell=? and panel=? and "group"!=?""", key).fetchone()
        assert [n, c, w, m, a, part] == [int(r[x]) for x in 'n C W M A partial'.split()]
        if r['panel'] in ('delete', 'refdrop'):
            assert erased == int(r['erased_slot_supported'])
        gate = (w == 0) if r['panel'] != 'overlap' else w <= 1 and c >= {36:29, 24:20}[n]
        assert gate == int(r['passed'])
        checked += 1
print('SQL count and omit checks', checked)
assert checked == 1080


def paired(a, b):
    return sum(a), sum(b), sum(x > y for x,y in zip(a,b)), sum(x < y for x,y in zip(a,b))


def block_interval(v):
    # Descriptive SE treating a block's four outcomes as a single bounded rate.
    n = len(v)
    avg = sum(v)/n
    return avg, sqrt(sum((x-avg)**2 for x in v)/(n*(n-1)))


for name, a, b in (('gain','adaptive','baseline'), ('local','slot','common')):
    for r in rows(name+'_delta'):
        metric = 'C' if r['panel'] == 'overlap' else 'W'
        assert r['metric'] == metric
        pairs = db.execute("""
          select u.result=?,v.result=? from cases u join cases v using(batch,cell,block,panel)
          where u.model=? and v.model=? and u.batch=? and u.panel=? and u."group"!=?
          and (u.cell=? or ?='all') order by cast(u.block as int),u.cell""",
          (metric,metric,a,b,r['batch'],r['panel'],r['omit'],r['cell'],r['cell'])).fetchall()
        assert len(pairs) == int(r['n'])
        assert paired(*zip(*pairs)) == tuple(int(r[x]) for x in ('left','right','left_only','right_only'))
        if r['omit']=='-' and r['cell']=='all' and metric=='C':
            v = [sum(x-y for x,y in pairs[i:i+4])/4 for i in range(0,144,4)]
            print(r['batch'], 'paired rate difference and block SE', *block_interval(v),
                  'blocks up/down', sum(x>0 for x in v), sum(x<0 for x in v))
