"""Descriptive cross-year check. See shortlist-history-plan.md."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
from math import dist, fsum, log2
from pathlib import Path
from statistics import median, fmean
from runpy import run_path

base = run_path(str(Path(__file__).with_name('shortlist.py')))
old = ('S01/DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')


def timing(r):
    n = int(r['nClicks'])
    if 3 <= n <= 10:
        gaps = [float(r[f'ICI{i}']) for i in range(1, n)]
        if min(gaps)>0:
            s = fsum(gaps)
            return (log2(n), log2(s), *(g/s for g in gaps), *([0.]*(10-n)))


def history(root):
    cat = base['csv_rows'](root, *old)
    ledger = defaultdict(lambda:defaultdict(list))
    stats = Counter()
    for r in cat:
        author = r['IDN']
        date = r['Date'].replace('-','/')
        if not 2005 <= int(date[-4:]) <= 2012:
            stats['outside years'] += 1
        elif not author.isdigit() or int(author) in (0,9999):
            stats['anonymous or ambiguous'] += 1
        elif (x := timing(r)) is None:
            stats['count or gaps'] += 1
        else:
            ledger[r['Unit'],author][date].append(x)
            stats['before support'] += 1
    refs = {}
    for key, days in ledger.items():
        if len(days)<2 or sum(map(len,days.values()))<10:
            continue
        refs[key] = [(x,1/(len(days)*len(v))) for v in days.values() for x in v]
    stats.update(qualified_codes=len(refs), qualified_calls=sum(map(len,refs.values())))
    assert stats['before support']+stats['outside years']+stats['anonymous or ambiguous']+stats['count or gaps']==len(cat)
    return refs,stats


def view(x, mode):
    if mode=='length':
        return x[:2]
    if mode=='sorted':
        return x[:2]+tuple(sorted(x[2:],reverse=True))
    return x


def main(root):
    refs,stats = history(root)
    names, tracks, src, _ = base['select'](root)
    calls = base['csv_rows'](root, *next(iter(base['INPUT'].items())))
    lookup = {}
    tests = {}
    for tag in sorted(tracks):
        if len(tracks[tag])<64:
            continue
        rows = [calls[i-2] for i in sorted({i for i,_,_ in src[tag]})]
        codes = {(r['Unit'],r['IDN']) for r in rows}
        assert len(codes)==1
        who = names[tag]
        code = codes.pop()
        assert lookup.setdefault(who, code)==code
        xs = [timing(r) for r in rows if timing(r)]
        if len(xs)>=10:
            tests[tag] = [(x,1/len(xs)) for x in xs]
    pairs=set()
    for t,pulses in tracks.items():
        who=names[t]
        if len(pulses)<128:
            continue
        gallery=defaultdict(list)
        for u,w in tracks.items():
            if t[2:5]!=u[2:5] and len(w)>=16:
                gallery[names[u]].append(median(w))
        if who in gallery:
            d=median(gallery[who])
            rival=min((k for k in gallery if k!=who), key=lambda k:(abs(median(gallery[k])-d),k))
            pairs.add(tuple(sorted((who,rival))))
    inside = {p for p in combinations(sorted(lookup),2) if lookup[p[0]][0]==lookup[p[1]][0]}
    groups={**tests, **refs}

    @lru_cache(None)
    def distance(a,b,mode):
        x=[(view(u,mode),w) for u,w in groups[a]]
        y=[(view(v,mode),w) for v,w in groups[b]]
        return fsum(w*z*dist(u,v) for u,w in x for v,z in y)

    def evaluate(pair,same):
        size=64 if same else 128
        directions={k:[t for t in tests if names[t]==k and len(tracks[t])>=size] for k in pair}
        if not all(directions.values()) or not all(lookup.get(k) in refs for k in pair):
            return {'excluded':True, 'history':[k for k in pair if lookup.get(k) in refs],
                    'tracks':directions}
        result={}
        for mode in ('full','length','sorted','peers'):
            if mode=='peers' and same:
                continue
            def reference(k):
                if mode!='peers':
                    return lookup[k]
                others=[c for c in refs if c[0]==lookup[k][0] and c not in [lookup[v] for v in pair]]
                if not others:
                    return None
                label=('peers',pair,k)
                groups[label]=[(x,w/len(others)) for c in others for x,w in refs[c]]
                return label
            targets={k:reference(k) for k in pair}
            if not all(targets.values()):
                continue
            def energy(t,k):
                y=targets[k]
                return 2*distance(t,y,mode)-distance(t,t,mode)-distance(y,y,mode)
            detail={}
            for who,tags in directions.items():
                rival=next(k for k in pair if k!=who)
                detail[who]={t:energy(t,rival)-energy(t,who) for t in tags}
            rate=fmean(fmean(1 if v>0 else 0 if v<0 else .5 for v in part.values()) for part in detail.values())
            result[mode]=dict(accuracy=rate,margin=detail)
        return result

    out=dict(archive=stats,test_series={t:len(v) for t,v in tests.items()})
    for key,roster in [('hard',pairs),('within_unit',inside)]:
        results={'/'.join(p):evaluate(p,key=='within_unit') for p in sorted(roster)}
        out[key]=results
        out[key+'_mean']={m:fmean(v[m]['accuracy'] for v in results.values() if m in v)
            for m in ['full','length','sorted','peers'] if any(m in v for v in results.values())}
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('data',type=Path)
    main(args.parse_args().data)
