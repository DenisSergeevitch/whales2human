"""Audit transfer links and compare the two pre-existing disjoint IPI masks."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import csv
import runpy
import sys

BREAK = {'sw091a':6432, 'sw078c':16346}
EPS = Decimal('.001')


def check(root, loader, groups):
    view = loader['views']
    rows = dict(enumerate(view['table'](root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
    links = view['table'](root/'coda-pairs-62225543.csv',
        '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    raw = defaultdict(list)
    dates = defaultdict(set)
    freq = Counter()
    for r in links:
        if r['table'] != 'S19A':
            continue
        i,j = int(r['line']),int(r['other_line'])
        assert (rows[i]['Tag'],rows[j]['Tag'])==(r['tag'],r['other_tag'])
        freq.update([i,j])
        day = r['tag'][:-1]
        assert day==r['other_tag'][:-1]
        if day!='sw090':
            raw[day].append(tuple(sorted([i,j],key=lambda k:rows[k]['Tag'])))
            dates[day].update([rows[i]['Date'],rows[j]['Date']])
    marks = {i:list(view['marks'](r)) for i,r in rows.items() if r['Tag'][:-1] in raw}
    tagged = defaultdict(list)
    for i,seq in marks.items():
        tagged[rows[i]['Tag']].extend((t,i) for t,_ in seq)
    bad = set()
    for ticks in tagged.values():
        ticks.sort()
        times = [t for t,i in ticks]
        for t,i in ticks:
            lo,hi = bisect_left(times,t-EPS),bisect_right(times,t+EPS)
            if any(j!=i for _,j in ticks[lo:hi]):
                bad.add((i,t))
    faults,affected,truncated = {},set(),set()
    for d,all_pairs in sorted(raw.items()):
        dates_iso = {datetime.strptime(s.replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date() for s in dates[d]}
        assert len(dates_iso)==1 and next(iter(dates_iso)).strftime('%j')==d[2:]
        chosen = {(a,b) for a,b in all_pairs if freq[a]==freq[b]==1}
        bouts = [bout for _,day,_,bout in groups if d==day]
        assert Counter((s.a,s.b) for bout in bouts for s in bout)==Counter(chosen)
        repeated = {i for p in all_pairs for i in p if freq[i]>1}
        c = dict(date=d,iso=next(iter(dates_iso)),spellings=len(dates[d]),groups=len(bouts),
                 empty=bouts.count([]),raw=len(all_pairs),duplicates=len(all_pairs)-len(set(all_pairs)),
                 reused_lines=len(repeated),lost=len(all_pairs)-len(chosen),kept=len(chosen))
        counts = Counter()
        for bout in bouts:
            for s in bout:
                for i in (s.a,s.b):
                    if len(marks[i])<int(rows[i]['nClicks']):
                        counts['truncated'] += 1
                        truncated.add(s.a)
                    limit = BREAK.get(rows[i]['Tag'])
                    if limit is not None:
                        kind = 'before' if marks[i][-1][0]<limit else 'after' if marks[i][0][0]>=limit else 'cross'
                        counts[kind]+=1
                        if kind!='before':
                            affected.add(s.a)
                a,b = marks[s.a],marks[s.b]
                candidates = [(u,v) for u in a for v in b if abs(u[0]-v[0]-a[0][0]+b[0][0])<=EPS]
                good = [(u,v) for u,v in candidates if sum(p==u or q==v for p,q in candidates)==1]
                clean = [(u,v) for u,v in good if (s.a,u[0]) not in bad and (s.b,v[0]) not in bad]
                assert clean==s.clicks
                counts.update(collisions=len(good)-len(clean),matched=len(clean))
        faults[d] = {**c,**{k:counts[k] for k in ('truncated','collisions','matched','before','cross','after')}}
    return faults, affected, truncated


def summarize(loader,groups,d,affected,truncated):
    models = loader['models']
    for parity in (None,0,1):
        scored = {}
        complete = exposed = shortened = 0
        for _,day,_,bout in groups:
            if day!=d or not bout:
                continue
            n,records = models['evaluate'](bout,parity=parity)
            complete += n
            for (s,_,_,_),q in zip(records,loader['score'](bout,parity),strict=True):
                prior = [r for r in bout if r.values(parity) is not None and models['earlier'](r.end,s.start)]
                exposed += int(s.a in affected or any(r.a in affected for r in prior))
                shortened += int(s.a in truncated or any(r.a in truncated for r in prior))
                scored[s.a] = q
        chosen = {k for k,q in scored.items() if q['a2'] and q['b2']}
        errors = {k for k,q in scored.items() if q['a']!=q['b']}
        if parity is None:
            base, keep, miss = scored, chosen, errors
        common, both = base.keys() & scored.keys(), keep & chosen
        yield dict(date=d,mask='full' if parity is None else parity,complete=complete,
                   scored=len(scored),post_or_cross=exposed,truncated_exposure=shortened,errors=len(errors),retained=len(chosen),
                   high_a=sum(scored[k]['a'] for k in chosen),high_b=sum(scored[k]['b'] for k in chosen),
                   retained_errors=len(chosen & errors),common=len(common),
                   full_errors_common=len(common & miss),mask_errors_common=len(common & errors),
                   common_retained=len(both),full_errors_both=len(both & miss),mask_errors_both=len(both & errors))


def save(name, rows):
    with Path(__file__).with_name(name).open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    path = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('id_ranktransfer.py')
    loader = runpy.run_path(str(path))
    groups = list(loader['groups'](root))
    faults, affected, truncated = check(root,loader,groups)
    save('id-rankmask-faults.csv',list(faults.values()))
    save('id-rankmask.csv',[row for d in faults for row in summarize(loader,groups,d,affected,truncated)])
