"""Recalibrate #3236's final template comparison one channel at a time."""
from collections import defaultdict
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
from math import ceil
from pathlib import Path
import runpy
from statistics import mean
import sys
from unittest.mock import patch

inputs, external, parent = map(Path,sys.argv[1:])
assert sha256(parent.read_bytes()).hexdigest()=='8a31712f38dc2b988604c11e8a5d773814d6ed394ed41348dcb90b6a1d129de0'
old_open = Path.open


def isolated_open(path,mode='r',*args,**kwargs):
    if mode=='w' and path.name in {'id-bandcopy-impostor-'+k+'.csv' for k in ('support','reuse','scores')}:
        return StringIO()
    if not mode.startswith('r') and mode!='wb':
        raise ValueError(path)
    return old_open(path,mode,*args,**kwargs)


with patch.object(sys,'argv',[str(parent),str(inputs),str(external)]),patch.object(Path,'open',isolated_open):
    base = runpy.run_path(str(parent))

m,np = base['up'],base['np']
cases = base['cases']
labels = base['labels']
paired = base['paired']
index = {v['clip']:i for i,v in enumerate(cases)}
assert len(index)==101
# Observe the parent's injections directly on a second deterministic selection.
injections = defaultdict(list)
previous = m['calibration_case']


def observe(y,removal,offsets,search,wave,template,match):
    if offsets==m['OFFSETS']:
        injections[idx].append(wave)
    return previous(y,removal,offsets,search,wave,template,match)


m['calibration_case'] = observe
for e in paired:
    idx = index[e['clip']]
    chosen = base['choose'](idx)
    assert e==chosen and len(injections[idx])==2
m['calibration_case'] = previous


def mono_match(x,centers,w):
    template = w[:,ch:ch+1]
    norm = np.linalg.norm(template)
    assert norm>0
    return m['best_match'](x[:,ch:ch+1],centers,template/norm)


def rate(row,key):
    return row[key]/(row['n'] if key.endswith('blank') else row['trials'])


detail,averages = [],[]
for ch,regime in product((None,0,1),('masked','clean')):
    channel = 'stereo' if ch is None else 'channel'+str(ch+1)
    match = m['best_match'] if ch is None else mono_match
    offsets = m['OFFSETS' if regime=='masked' else 'CLEAN_OFFSETS']
    search = m['MASKED_SEARCH' if regime=='masked' else 'CLEAN_SEARCH']
    blank = {}
    for i,(y,removal,w,_) in enumerate(base['captured']):
        for k,bg in enumerate((y,y-removal)):
            val,_ = match(bg,3600+search,w)
            blank[i,k] = val
            if ch is None:
                assert val==cases[i][regime][k][0]
    thresholds = {}
    for b,k in product(labels,range(2)):
        train = sorted(blank[i,k] for i,r in enumerate(cases) if r['block']!=b)
        assert len(train)>=20
        thresholds[b,k] = train[ceil(.95*len(train))-1]
    scored = {}
    for i,c in enumerate(cases):
        record = dict(clip=c['clip'],block=c['block'])
        for k in range(2):
            gate = thresholds[c['block'],k]
            if ch is None:
                assert gate==base['baseline'][regime][i]['scored'][k][3]
            record['before_blank' if k==0 else 'after_blank'] = int(blank[i,k]>gate)
        scored[i] = record
    for e in paired:
        i = index[e['clip']]
        y,removal,w,_ = base['captured'][i]
        for slot,wave in zip(('same','other'),injections[i]):
            measures = previous(y,removal,offsets,search,wave,w,match)
            for k,(negative,values) in enumerate(measures):
                assert negative==blank[i,k] and len(values)==4
                flags = [(s>thresholds[e['block'],k],error<=60) for s,error,_ in values]
                if ch is None:
                    assert flags==e['outcomes'][regime,slot,k]
                key = ('before_' if k==0 else 'after_')+slot
                scored[i][key] = sum(a and b for a,b in flags)
                scored[i][key+'_alerts'] = sum(a for a,b in flags)
    for panel,entries in [('original',cases),('paired',paired),('greedy',base['greedy'])]:
        rows = [scored[index[e['clip']]] for e in entries]
        metrics = ['before_blank','after_blank']
        if panel!='original':
            metrics += [mode+'_'+slot+suffix for mode,slot,suffix in
                        product(('before','after'),('same','other'),('','_alerts'))]
        block_rows = []
        for subset,b in [('all','all')]+list(product(('only','omit'),labels)):
            group = [v for v in rows if subset=='all' or (v['block']==b)==(subset=='only')]
            record = dict(channel=channel,search=regime,panel=panel,subset=subset,block=b,n=len(group),
                          trials=4*len(group) if panel!='original' else 0,
                          before_gate=thresholds[b,0] if subset=='only' else '',
                          after_gate=thresholds[b,1] if subset=='only' else '')
            record.update({k:sum(v[k] for v in group) for k in metrics})
            if panel!='original':
                for mode in ('before','after'):
                    record[mode+'_gap'] = record[mode+'_same']-record[mode+'_other']
                record['change'] = record['after_gap']-record['before_gap']
            detail.append(record)
            if subset=='only' and group:
                block_rows.append(record)
        if panel!='original':
            metrics += ['before_gap','after_gap','change']
        for omit in ['none']+labels:
            cells = [r for r in block_rows if r['block']!=omit]
            averages.append(dict(channel=channel,search=regime,panel=panel,omit=omit,
                                 blocks=len(cells),n=sum(v['n'] for v in cells),
                                 **{k:mean(rate(v,k) for v in cells) for k in metrics}))
    print(channel,regime,flush=True)
for suffix,rows in [('',detail),('-rates',averages)]:
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with Path(__file__).with_name('id-bandnull-monoimp'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=columns,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
