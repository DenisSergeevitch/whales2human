"""Candidate independent-date source: ID and calendar provenance, not acoustic outcomes."""
import csv, hashlib, json, sys
from pathlib import Path
from datetime import date
from decimal import Decimal
from collections import Counter,defaultdict
import sqlite3
F='focal-coarticulation-metadata.csv'
T='dswp-2014-2016-retagged-maor-2025.csv'
HASH={F:'2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22',
      T:'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'}
def read(root,f):
    p=Path(root,f)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==HASH[f], f
    with p.open(newline='') as s:return list(csv.DictReader(s))
def sec(s):
    h,m,x=s.split(':')
    return int(h)*3600+int(m)*60+Decimal(x)
def signature(xs):
    # Independent use of putative tag-clock name in S19A (swNNN*) to check
    # interpreting its date string as day-month-year.
    d,m,y=map(int,xs['Date'].replace('מרץ','03').split('-'));dt=date(y,m,d)
    if dt.timetuple().tm_yday!=int(xs['Tag'][2:5]): raise AssertionError('not tag day of year')
    return dt
def screen(root):
    aux=read(root,F); raw=read(root,T); orig={v['codaNUM2018']:v for v in raw}
    assert len(orig)==len(raw); ids=defaultdict(set); examples=Counter()
    tagged=defaultdict(set); dateset=defaultdict(set)
    for v in aux:
        pair=[]
        for pre in ('prev',''):
            k=v[pre+'codanum']; who=v['whale']; deploy=v[pre+'tagondt']; mark=v[pre+'codadt']
            ids[k].add((who,deploy,mark));pair.append(k)
        examples[sum(k in orig for k in pair)]+=1
    counts=Counter(); literal=defaultdict(Counter); deltas=[]
    for k,views in ids.items():
        if len(views)!=1:counts['inconsistent auxiliary time/name']+=1;continue
        who,deploy,mark=next(iter(views)); tag_date=date.fromisoformat(deploy.split()[0])
        if k not in orig:counts['not-found']+=1;continue
        src=orig[k]
        dt=signature(src); tag=src['Tag']; literal[tag][str(tag_date)]+=1
        tagged[str(dt)].add(tag);dateset[str(dt)].add(who)
        counts['joined']+=1;counts['same named wearer']+=who==src['Name'] and src['Focal']=='1.0'
        if src['TagOnTime']:
            counts['joined, known tag-on time']+=1
            counts['tag clock alignment within 1 ms']+=abs(sec(deploy.split()[1])-sec(src['TagOnTime']))<=Decimal('.001')
            delta=sec(mark.split()[1])-sec(src['TagOnTime'])-Decimal(src['TsTo'])
            deltas.append(min(abs(delta+d) for d in (-86400,0,86400)))
        same=(dt==tag_date);swap=(dt.year,dt.month,dt.day)==(tag_date.year,tag_date.day,tag_date.month)
        counts['date identical, also swap' if same and swap else 'date identical only' if same else
               'date swapped only' if swap else 'other date']+=1
    # A second engine counts IDs / endpoint presence / day-month swaps as strings,
    # without calling the preceding source parser or trusting its date conversions.
    db=sqlite3.connect(':memory:')
    db.execute('create table A(k text,d text)');db.execute('create table B(k text,d text)')
    cols=[(v[pre+'codanum'],v[pre+'tagondt'][:10]) for v in aux for pre in ('','prev')]
    db.executemany('insert into A values(?,?)',cols)
    db.executemany('insert into B values(?,?)',[(v['codaNUM2018'],v['Date']) for v in raw])
    c=db.execute("""WITH X AS (SELECT DISTINCT k,d FROM A), BB AS (SELECT k,replace(d,'מרץ','03') d FROM B)
       SELECT COUNT(*), COUNT(B.k), SUM(X.d=substr(B.d,7,4)||'-'||substr(B.d,4,2)||'-'||substr(B.d,1,2)),
       SUM(X.d=substr(B.d,7,4)||'-'||substr(B.d,1,2)||'-'||substr(B.d,4,2))
       FROM X LEFT JOIN BB AS B USING(k)""").fetchone()
    assert c==(len(ids),counts['joined'],counts['date identical only']+counts['date identical, also swap'],
             counts['date swapped only']+counts['date identical, also swap']),c
    return {'rows':len(aux),'unique_endpoint_ids':len(ids),'pair_endpoints_joined':dict(sorted(examples.items())),
       'endpoint_checks':dict(sorted(counts.items())),'date_count':len(tagged),
       'within_tag_split':{k:dict(v) for k,v in literal.items() if len(v)>1},
       'tags_per_true_date':{k:len(v) for k,v in sorted(tagged.items())},
       'multiple_named_wearers_and_tags':sorted(k for k,v in tagged.items() if len(v)>1 and len(dateset[k])>1),
       'joined_start_clock_within_1ms':sum(d<=Decimal('.001') for d in deltas),
       'joined_start_clock_within_1s':sum(d<=1 for d in deltas),
       'sql_check':list(c)}
if __name__=='__main__':print(json.dumps(screen(sys.argv[1]),indent=2,sort_keys=True))
