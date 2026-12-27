"""Cross-recording clock transfer and prefix confirmation on unfiltered A queries."""
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from hashlib import sha256
from pathlib import Path
from statistics import median
import csv
import sys

getcontext().prec = 60
root = Path(sys.argv[1])


def read(name,expected):
    raw = (root/name).read_bytes()
    assert sha256(raw).hexdigest()==expected
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def times(r,omit):
    n = int(D(r['nClicks']))-omit
    if n<2:
        return ()
    seq = [D(0)]
    for j in range(1,n):
        gap = D(r.get('ICI'+str(j)) or 'NaN')
        if not gap.is_finite() or gap<=0:
            return ()
        seq.append(seq[-1]+gap*1000)
    return tuple(seq)


def chains(a,b):
    # Enumerate maximal increasing matchings by lower lag endpoint.
    lag = {(i,j):y-x for i,x in enumerate(a) for j,y in enumerate(b)}
    best = {()}
    length = 0
    for low in set(lag.values()):
        paths = {()}
        for (i,j),v in lag.items():
            if low<=v<=low+2:
                add = {p+((i,j),) for p in paths if not p or (p[-1][0]<i and p[-1][1]<j)}
                size = max(map(len,add))
                paths.update(p for p in add if len(p)==size)
        size = max(map(len,paths))
        if size>length:
            length = size
            best.clear()
        if size==length:
            best.update(p for p in paths if len(p)==length)
    return length,best


def prefix(a,pool):
    if not pre[a]:
        return None,None,'bad_A'
    scored = {b:chains(pre[a],pre[b]) for b in pool if pre[b]}
    if not scored:
        return None,None,'bad_B'
    top = max(s for s,_ in scored.values())
    if top<2:
        return None,None,'weak'
    winners = [b for b,(s,_) in scored.items() if s==top]
    if len(winners)>1:
        return None,None,'candidate_tie'
    b, = winners
    paths = scored[b][1]
    if len(paths)!=1:
        return None,None,'alignment_tie'
    lags = [pre[b][j]-pre[a][i] for i,j in next(iter(paths))]
    lag = (max(lags)+min(lags))/2
    x,y = times(rows[a],0),times(rows[b],0)
    if not x or not y:
        return b,None,'missing_suffix'
    assert x[:-2]==pre[a] and y[:-2]==pre[b]
    if max(abs(y[i]-x[i]-lag) for i in (-2,-1))>1:
        return b,None,'veto'
    return b,b,'confirmed'


rows = dict(enumerate(read('S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read('coda-pairs-62225543.csv','61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
starts = {i:D(r['TsTo'])*1000 for i,r in rows.items()}
pre = {i:times(r,2) for i,r in rows.items()}
recs = {i:r['REC'] for i,r in rows.items()}
tags = defaultdict(list)
for i,r in rows.items():
    tags[r['Tag']].append(i)
    r['Date'] = r['Date'].replace('מרץ','03').replace('מאי','05')
links = defaultdict(list)
for r in pairs:
    if r['table']=='S19A':
        a,b = int(r['line']),int(r['other_line'])
        key = r['tag'],r['other_tag']
        assert key[0]<key[1] and key==(rows[a]['Tag'],rows[b]['Tag'])
        links[key].append((a,b))
assert len(links)==7 and sum(map(len,links.values()))==461
out = defaultdict(Counter)
for (tag,other),pairs in links.items():
    day, = {rows[i]['Date'] for i in tags[tag]+tags[other]}
    freq = Counter(k for pair in pairs for k in pair)
    unique = {a:b for a,b in pairs if freq[a]==freq[b]==1}
    listed = {a for a,_ in pairs}
    for a in tags[tag]:
        ref = unique.get(a)
        status = 'unique' if ref else 'ambiguous' if a in listed else 'unlisted'
        anchors = [(i,j) for i,j in unique.items() if recs[i]!=recs[a]]
        z = Counter(queries=1)
        subsets = ['all']
        if len(anchors)<3:
            z['few_anchors'] = 1
        else:
            offset = median(starts[j]-starts[i] for i,j in anchors)
            bs = {j for _,j in anchors}
            br = {recs[b] for b in bs}
            residual = {b:abs(starts[b]-starts[a]-offset) for b in tags[other]}
            pool = [b for b,diff in residual.items() if diff<=1000]
            shared = any(recs[b] in br for b in pool)
            z.update(calibrated=1,slots=len(pool),shared_REC=int(shared),
                     shared_line=int(bool(bs.intersection(pool))),target_in=int(ref in pool),
                     target_REC=int(ref is not None and recs[ref] in br),target_line=int(ref in bs))
            assert ref not in bs
            if not shared:
                subsets.append('no_candidate_REC_overlap')
            if ref and recs[ref] not in br:
                subsets.append('no_target_REC_overlap')
            if pool:
                label = 'single' if len(pool)==1 else 'multiple'
                z[label] = 1
                subsets.append(label)
                best = min(residual.values())
                winners = [b for b in pool if residual[b]==best]
                assert set(winners)=={b for b in pool if min(residual[j] for j in pool)==residual[b]}
                nearest = winners[0] if len(winners)==1 else None
                z['clock_tie'] = int(nearest is None)
                pick,confirm,reason = prefix(a,pool)
                z['stage_'+reason] = 1
                for arm,choice in [('nearest',nearest),('prefix',pick),('suffix',confirm)]:
                    z[arm] = int(choice is not None)
                    if ref:
                        z[arm+'_hit'] = int(choice==ref)
                        z[arm+'_disagree'] = int(choice is not None and choice!=ref)
                if ref:
                    z['clock_hit_lost'] = int(nearest==ref and confirm!=ref)
                    z['clock_hit_added'] = int(nearest!=ref and confirm==ref)
            else:
                z['empty'] = 1
        for panel in [day,tag+'_'+other,'all']+(['omit_March31'] if day!='31-03-2015' else []):
            for subset in subsets:
                out[panel,status,subset].update(z)

assert out['all','unique','all']['queries']==455
columns = ['queries','few_anchors','calibrated','empty','single','multiple','slots','target_in',
           'shared_REC','shared_line','target_REC','target_line','clock_tie']
stages = ['stage_'+r for r in ('bad_A','bad_B','weak','candidate_tie','alignment_tie','missing_suffix','veto','confirmed')]
for arm in ('nearest','prefix','suffix'):
    columns.extend([arm,arm+'_hit',arm+'_disagree'])
columns += ['clock_hit_lost','clock_hit_added']+stages
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['panel','status','subset',*columns])
    for key,c in sorted(out.items()):
        assert c['queries']==c['few_anchors']+c['calibrated']
        assert c['calibrated']==c['empty']+c['single']+c['multiple']
        assert c['nearest']+c['clock_tie']==sum(c[k] for k in stages)==c['single']+c['multiple']
        assert c['prefix']==c['stage_missing_suffix']+c['stage_veto']+c['suffix']
        if key[1]=='unique':
            assert c['suffix_hit']==c['nearest_hit']-c['clock_hit_lost']+c['clock_hit_added']
            for arm in ('nearest','prefix','suffix'):
                assert c[arm]==c[arm+'_hit']+c[arm+'_disagree']
        w.writerow([*key,*[c[k] if key[1]=='unique' or not k.startswith(('target_','clock_hit')) and
                          not k.endswith(('_hit','_disagree')) else '' for k in columns]])
