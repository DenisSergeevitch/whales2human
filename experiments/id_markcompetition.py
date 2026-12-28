"""Trace search misses and link unmatched picks to full worksheets."""
import csv
import runpy
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import xlrd
from scipy.signal import butter, find_peaks, sosfiltfilt

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
tables = Path(sys.argv[2]) if len(sys.argv)>2 else here
helpers = Path(sys.argv[3]) if len(sys.argv)>3 else here
detector = runpy.run_path(str(helpers/'id_detecttransfer.py'))


def windows():
    table = helpers/'id-detecttransfer-decisions.csv'
    digest = '56cfe9de45ea270a8e0eb4566bf89eed27416df97bd82ff2762cb8ebe8370738'
    with detector['checked'](table, digest).open() as f:
        rows = [r for r in csv.DictReader(f) if r['stage']=='search']
    previous = None
    for args,r in zip(detector['corpora'](root,tables),rows,strict=True):
        panel,name,day,j,_,audio,fs,_,t = args
        assert (panel,name,day,str(j)) == tuple(r[k] for k in ('panel','file','day','start'))
        if previous != (panel,name):
            previous = panel,name
            remote = panel=='Remote'
            manifest = detector['manifest']
            rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.xls'.lower()]
            path = detector['checked'](root/rel,manifest[rel])
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            labels = {}
            for i in range(0 if remote else 1,sheet.nrows):
                times = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                              if isinstance(v,(int,float)))
                labels.setdefault(times,i+1)
            marks = [(v,row,k+1) for times,row in labels.items() for k,v in enumerate(times)]
        stages,counts = detector['search'](audio,fs,t)
        assert counts == [int(r[k]) for k in ('marks1','marks2','marks4')]
        yield audio,fs//1000,marks,t,r,stages['search']


def trace(audio,ms,marks,t,r,expected):
    grid = 50*ms
    start = t[0]//grid*grid-25*ms
    end = -(-t[-1]//grid)*grid+25*ms
    lo = start-20*ms
    hi = end+20*ms
    sos = butter(4,[3000,20000],fs=1000*ms,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,audio[lo:hi+1]))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=20*ms)&(peaks<len(z)-20*ms)]
    ranked = peaks[np.argsort(-z[peaks],kind='stable')]+lo
    # Earliest admitted suppressor of every later peak.
    blocker = np.zeros(len(z),int)
    picks = []
    for p in ranked:
        if not blocker[p-lo]:
            picks.append(int(p))
            a = blocker[p-lo-10*ms:p-lo+10*ms+1]
            a[a==0] = len(picks)
    assert np.array_equal(sorted(picks[:7]),expected)
    target_rows = {i for q,i,j in marks if q in t}
    assert len(target_rows)==int(r['tracks'])
    assert all(sum(abs(q-v)<=10*ms for q,i,j in marks)==1 for v in t)
    other = [(q,i,j) for q,i,j in marks if start-2*ms<=q<=end+2*ms and q not in t]
    key = {k:r[k] for k in ('panel','file','day','start')}
    misses,extras = [],[]
    for position,v in enumerate(t,1):
        if any(abs(q-v)<=2*ms for q in picks[:7]):
            continue
        candidates = ranked[abs(ranked-v)<=2*ms]
        hit = [j for j,q in enumerate(picks,1) if abs(q-v)<=2*ms]
        assert len(hit)<=1
        why = 'rank' if hit else ('suppressed' if len(candidates) else 'absent')
        first = ''
        if why=='suppressed':
            ids = blocker[candidates-lo]
            assert min(ids)>0
            blocks = np.array(picks)[ids-1]
            assert all(abs(blocks-candidates)<=10*ms)
            assert all(z[blocks-lo]>=z[candidates-lo])
            first = int(ids[0])
        misses.append(dict(**key,target_position=position,reason=why,candidates=len(candidates),
                           late_rank=hit[0] if hit else '',blocker_rank=first,
                           initial_blocker=int(first!='' and first<=7)))
    for rank,q in enumerate(picks[:7],1):
        if any(abs(q-v)<=2*ms for v in t):
            continue
        links = [(v,i,j) for v,i,j in other if abs(v-q)<=2*ms]
        if len(links)==1:
            kind = 'same' if links[0][1] in target_rows else 'other'
        else:
            kind = 'multiple' if links else 'unlinked'
        extras.append(dict(**key,pick_rank=rank,kind=kind,links=len(links)))
    assert len(misses)==len(extras)==7-int(r['marks2'])
    loss = Counter(a['reason'] for a in misses)
    link = Counter(a['kind'] for a in extras)
    counts = dict(n=1,incomplete=int(bool(misses)),extra_count=len(other),
                  inside_count=sum(start<=v<=end for v,i,j in other))
    for k in ['calls','correct','errors','original','retained','missing']:
        counts[k] = int(r[k])
    counts.update(rank=loss['rank'],suppressed=loss['suppressed'],absent=loss['absent'],
                  early=sum(a['initial_blocker'] for a in misses),
                  rank_only=int(set(loss)=={'rank'}),supp_only=int(set(loss)=={'suppressed'}),
                  mixed=int(set(loss)=={'rank','suppressed'}),no_peak=int(bool(loss['absent'])),
                  same=link['same'],other=link['other'],multiple=link['multiple'],unlinked=link['unlinked'],
                  any_unique=int(bool(link['same']+link['other'])),
                  ambiguous_only=int(bool(link['multiple']) and not (link['same']+link['other'])),
                  no_links=int(set(link)=={'unlinked'}))
    assert counts['incomplete']==sum(counts[k] for k in ('rank_only','supp_only','mixed','no_peak'))
    assert counts['incomplete']==sum(counts[k] for k in ('any_unique','ambiguous_only','no_links'))
    return dict(**key,**counts),misses,extras


def summarize(rows):
    fields = list(rows[0])[4:]
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,subset in subsets:
            for field in ('all','extra_count','inside_count'):
                for label in (['all'] if field=='all' else ['clean','extra']):
                    eligible = [r for r in subset if field=='all' or bool(r[field])==(label=='extra')]
                    for target,group in [('all',eligible),('lost',[r for r in eligible if r['missing']]),
                                         ('incomplete_calls',[r for r in eligible if r['incomplete'] and r['calls']])]:
                        totals = {k:sum(r[k] for r in group) for k in fields}
                        yield dict(panel=panel,scope=scope,key=key,field=field,label=label,target=target,**totals)


def save(kind,rows):
    with (here/f'id-markcompetition-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows,misses,extras = [],[],[]
for args in windows():
    row,m,e = trace(*args)
    rows.append(row)
    misses.extend(m)
    extras.extend(e)
assert len(rows)==537
save('windows',rows)
save('misses',misses)
save('extras',extras)
save('summary',list(summarize(rows)))
