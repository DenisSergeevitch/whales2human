"""Integer interval sweep and exact directed/undirected choice counts."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import mean

HERE = Path(__file__).parent
P = 100000


def rank(x,y):
    # At phase p, x minus y minus p modulo P is in either accepted arc.
    events = Counter({0:0,P:0})
    counts = 0
    right = defaultdict(list)
    for t in y.tolist():
        right[t//P].append(t)
    for t in x.tolist():
        for u in right[t//P]:
            gap = (t-u)%P
            counts += int(600<=min(gap,P-gap)<=2500)
            for start in ((gap-2500)%P,(gap+600)%P):
                stop = start+1901
                events[start] += 1
                if stop>P:
                    events[P] -= 1
                    events[0] += 1
                    stop -= P
                events[stop] -= 1
    score = active = last = 0
    for p in sorted(events):
        score += (p-last)*((active>=counts)+(active>counts))
        active += events[p]
        last = p
    assert active==0
    return score


def load():
    m = runpy.run_path(str(HERE/'split-timing/anchor.py'))
    trains = m['sample'](HERE/'who-clicks')
    nodes = {a.line:a for a in trains}
    edges = {}
    for a,b in m['paired'](trains):
        if a.clicks is None or b.clicks is None or abs(a.voice-b.voice)>=100:
            continue
        if not m['exposed'](a.clicks,b.clicks):
            continue
        key = tuple(sorted((a.line,b.line)))
        assert key not in edges and key[0]!=key[1]
        edges[key] = rank(a.clicks,b.clicks),-abs(a.voice-b.voice)
    circle = runpy.run_path(str(HERE/'split-timing/check.py'))['circle']
    for (i,j),(s,_) in edges.items():
        assert s == 2*P*circle(nodes[i].clicks.tolist(),nodes[j].clicks.tolist(),P)[0]
    adj = defaultdict(dict)
    digest = sha256()
    for (i,j),(s,g) in sorted(edges.items()):
        labels = tuple(m['label'](nodes[i],nodes[j],skip=k) for k in (False,True))
        digest.update(f'{i},{j},{s},{labels[0]},{labels[1]}\n'.encode('ascii'))
        adj[i][j] = adj[j][i] = (s,g,*labels)
    print(len(edges),'edges',len(adj),'nodes',digest.hexdigest())
    return nodes,adj


def best(options,k):
    highest = max(v[k] for v in options.values())
    top = [j for j,v in options.items() if v[k]==highest]
    return top[0] if len(top)==1 else None


def credit(nodes,adj,ids,label,k):
    sites = defaultdict(list)
    for i in ids:
        plus = [v[k] for v in adj[i].values() if v[label]=='+']
        minus = [v[k] for v in adj[i].values() if v[label]=='-']
        scores = [(x>y)+(x>=y) for x in plus for y in minus]
        sites[nodes[i].night,nodes[i].site].append(Fraction(sum(scores),2*len(scores)))
    nights = defaultdict(list)
    for (night,_),values in sites.items():
        nights[night].append(mean(values))
    return {night:mean(v) for night,v in nights.items()}


def audit(nodes,adj):
    many = {i for i in adj if len(adj[i])>=2}
    top = {i:best(v,0) for i,v in adj.items()}
    ipi = {i:best(v,1) for i,v in adj.items()}
    strong = {i:j for i,j in top.items() if j is not None and adj[i][j][0]>=180000}
    mutual = {i:j for i,j in strong.items() if top[j]==i}
    for k in (2,3):
        print('both multi mutual flags', Counter(adj[i][j][k] for i,j in mutual.items()
                                                if i<j and i in many and j in many))
        mixed = {i for i in many if {'+','-'} <= {v[k] for v in adj[i].values()}}
        for name,ids in [('single',set(adj)-many),('multi',many),('mixed',mixed)]:
            for rule,picks in [('S',top),('IPI',ipi),('threshold',strong),('mutual',mutual)]:
                raw = [(i,picks[i]) for i in ids if picks.get(i) is not None]
                flags = {tuple(sorted(pair)) for pair in raw}
                for unit,choices in [('directed',raw),('flags',flags)]:
                    c = Counter(adj[i][j][k] for i,j in choices)
                    yield ['original' if k==2 else 'skip', name, rule, unit, len(ids),
                           len({nodes[i].night for i in ids}),len(choices),
                           len({nodes[i].night for i,j in choices}),
                           sum(i in many and j in many for i,j in choices),
                           *(c[l] for l in ('+','-','?','few'))]
        a,b = (credit(nodes,adj,mixed,k,s) for s in (0,1))
        print('label',k,'mixed nights',len(a))
        if a:
            print('S, IPI',float(mean(a.values())),float(mean(b.values())))
        if len(a)>1:
            gains = [mean(a[t]-b[t] for t in a if t!=d) for d in a]
            print('omission range',float(min(gains)),float(max(gains)))


if __name__ == '__main__':
    rows = list(audit(*load()))
    with (HERE/'id-splitind.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('label focal method unit focal_count nights issued issued_nights both_multi '
                      'similar separated unresolved few').split())
        out.writerows(rows)
