"""Recount through separate interval detection, prefix scans and QR fitting."""
from collections import Counter
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from inputs import load, OFF, PAIRS, TAGS
import recount as qr


def segments(ts):
    # Connected runs in the indicator of qualifying intervals.
    gap = np.diff(ts)
    regular = (gap >= 200) & (gap <= 2000)
    edges = np.diff(np.r_[0, regular, 0])
    return [(int(ts[i]),int(ts[j]),int(i)) for i,j in
            zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)) if j-i>=4]


def windows(ts, t):
    ix = np.searchsorted(ts, [t-180000,t+1])
    v = ts[ix[0]:ix[1]]
    if len(v)<5:
        return np.empty((0,5), dtype=int)
    block = np.lib.stride_tricks.sliding_window_view(v,5)
    delta = np.diff(block)
    return block[((delta>=200)&(delta<=2000)).all(axis=1)]


def copies(a, b, t):
    x, y = windows(a,t), windows(b,t)
    if not len(x) or not len(y):
        return []
    i, j = np.nonzero(np.abs(x[:,0,None]-y[:,0])<=3000)
    keep = (np.abs(np.diff(x[i])-np.diff(y[j]))<=1).all(axis=1)
    return [(w[0],w[-1]) for w in x[i[keep]]]


def count(group, pair, times, depths, censors, study=False):
    marks = {k: segments(v) for k,v in times.items()}
    raw = (marks,depths,censors)
    issued, measured, _, _ = qr.scan_collect_group(raw,group,pair,0,True)
    kinds = Counter()
    keep = []
    for r in measured:
        b = r['b']
        a = next(k for k in pair if k!=b)
        t = r['issue_ms']
        match = copies(times[a],times[b],t)
        if not match:
            keep.append(r)
        elif study:
            ranges = qr.union_components(marks[a],0)
            cue, prev, nxt = qr.scan_cue(ranges,t-80000)
            assert cue == r['sound']
            if nxt and any(left==nxt[0] for left,right in match):
                kinds['restart opening']+=1
            elif nxt and any(nxt[0]<=left and right<=nxt[1] for left,right in match):
                kinds['inside restart']+=1
            elif any(prev[0]<=left and right<=prev[1] for left,right in match):
                kinds['prior span']+=1
            else:
                kinds['other']+=1
    if study:
        print('Veto location, first applicable:',sorted(kinds.items()))
    return keep, measured, (len(issued),len(issued)-len(measured),len(measured)-len(keep))


def metric(ev, model):
    # The group name encodes the unordered pair. B fixes its direction.
    def key(z):
        return z['b'][:-1], z['key'][0], z['b']
    days = []
    for _,day in groupby(sorted(ev,key=key),lambda z:key(z)[0]):
        dirs = [np.mean([z['losses'][model] for z in subset])
                for _,subset in groupby(day,key)]
        days.append(np.mean(dirs))
    return np.mean(days)


def verify(lines, label, rows, train, stats=None):
    if stats is not None:
        assert label+' issued/missing/veto '+' '.join(map(str,stats)) in lines
    expected, = [l for l in lines if l.startswith(label+' dates/dirs ')]
    ev = qr.eval_with_qr(rows,train)
    fields = expected[len(label):].split()
    n = len({(z['key'][0],z['b']) for z in ev})
    restarts = sum(z['sound']=='restart' for z in ev)
    flips = sum((z['p']['F']>=.5)!=(z['p']['C']>=.5) for z in ev)
    assert list(map(int,fields[1:3])) == [len({z['b'][:-1] for z in ev}), n]
    assert list(map(int,fields[4:7])) == [restarts,len(ev)-restarts,flips]
    scores = {m:metric(ev,m) for m in ['H','C','F','U','mirror','persistence']}
    scores['gain'] = scores['C'] - scores['F']
    for entry in fields[7:]:
        name, val = entry.split('=')
        assert abs(float(val)-scores[name])<5.01e-9, (name,val,scores[name])


def cross(annotated, auto, train, times, manual):
    # Post-score: swap labels only on the common rows before shared-click removal.
    views = [{r['key']:r for r in v} for v in (annotated,auto)]
    keys = sorted(views[0].keys() & views[1].keys())
    print('Common before veto', len(keys), 'labels different',
          sum(views[0][k]['sound']!=views[1][k]['sound'] for k in keys))
    # Secondary attribution audit. Read each opening on its own list clock.
    coverage = Counter()
    for k,right in views[1].items():
        if right['sound'] != 'restart':
            continue
        a = next(w for w in TAGS if w != right['b'])
        b, t = right['b'], right['issue_ms']
        _, _, nxt = qr.scan_cue(qr.union_components(segments(times[a]),0), t-80000)
        first = windows(times[a], t)
        opening, = first[first[:,0]==nxt[0]]
        options = windows(times[b], t)
        hit = options[(np.abs(options[:,0]-nxt[0])<=3000) &
                      (np.abs(np.diff(options)-np.diff(opening))<=1).all(axis=1)]
        def inside(tag, at):
            return any(lo<=at<=hi for lo,hi,_ in manual[tag])
        state = views[0][k]['sound'] if k in views[0] else 'unmatched'
        if len(hit)!=1:
            coverage[state,'no unique match',len(hit)]+=1
            continue
        def status(dx):
            return (int(inside(a,nxt[0]+dx)),int(inside(b,hit[0,0]+dx)))
        coverage[state,'single match',status(0),all(status(dx)==status(0)
                                                    for dx in (-1000,1000))]+=1
    print('Reference class, match, (RC on A,B), stable +/-1s:',sorted(coverage.items()))
    for feat, raw in zip(('RC','list'), views):
        for cue, marks in zip(('RC','list'), views):
            rows = [dict(raw[k],sound=marks[k]['sound']) for k in keys]
            ev = qr.eval_with_qr(rows,train)
            print('features',feat,'gate',cue,'gain',f"{metric(ev,'C')-metric(ev,'F'):+.8f}")


def main(folder):
    lines = (HERE/'results.txt').read_text().splitlines()
    data,_ = qr.load_all_inputs(folder/'Supplementary_data.Rdata')
    def target(g):
        return qr.scan_collect_group(data,g,dict(qr.PAIRS)[g],0,True)[1]
    train = [r for g in qr.COMP_IDS for r in target(g)]
    reference = target('241')
    verify(lines,'annotated',reference,train)
    p, ts = load(folder)
    origin = round(datetime(2019,8,29,tzinfo=timezone.utc).timestamp()*1000)
    for shift in (0,-1,1):
        times = {k:np.array(ts[k])+origin+int((sec+shift)*1000)
                 for k,sec in zip(TAGS,[30765.4,34995.4])}
        screened, all_rows, stats = count('241',TAGS,times,*data[1:],study=shift==0)
        if shift == 0:
            cross(reference,all_rows,train,times,data[0])
        for veto in ([True,False] if not shift else [True]):
            rows = screened if veto else all_rows
            label = f'241 shift={shift} veto={veto}'
            verify(lines,label,rows,train,stats if veto else (*stats[:2],0))
            keys = [{r['key']:r['sound'] for r in seq} for seq in (reference,rows)]
            tab = Counter((keys[0].get(k),keys[1].get(k)) for k in set(keys[0])|set(keys[1]))
            states = ('restart','continued',None)
            want = [tab[i,j] for i in states for j in states]
            line, = [i for i,l in enumerate(lines) if l.startswith(label+' dates/dirs')]
            assert list(map(int,lines[line+1].split('R/P/-')[1].replace('|',' ').split()))==want
    for phase, shift in [(0,0),(15,0),(30,0),(45,0),(0,-1),(0,1)]:
        keep, full, stats = [],[],[]
        for group, pair in PAIRS.items():
            times, depths = {},{}
            for tag in pair:
                off = OFF[tag]+(1000*shift if tag==max(pair) else 0)
                times[tag] = np.asarray(ts[tag])+off
                depths[tag] = [(off+ms,off+ms,float(p[tag][ms//100]),ms//100,True)
                               for ms in range(phase*1000,len(p[tag])*100,60000)]
            live, before, flow = count(group,pair,times,depths,{k:[] for k in pair})
            keep.extend(live)
            full.extend(before)
            stats.append(flow)
        totals = tuple(map(sum,zip(*stats)))
        if phase or shift:
            verify(lines,f'phase={phase} shift={shift}',keep,train,totals)
        else:
            verify(lines,'Dominica',keep,train,totals)
            verify(lines,'no veto',full,train,(*totals[:2],0))
            for day in sorted({tag[:-1] for tag in OFF}):
                verify(lines,day,[r for r in keep if r['b'].startswith(day)],train)
                verify(lines,'drop '+day,[r for r in keep if not r['b'].startswith(day)],train)
            verify(lines,'omit suspect tags',[r for r in keep if '119b' not in r['group']
                                              and '078c' not in r['group']],train)
    assert sum(' dates/dirs ' in l for l in lines) == 21
    print('Four agreement tables and 21 forecast summaries verified by scan joins and QR.')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
