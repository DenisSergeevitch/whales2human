"""A focal train can choose only among alternatives present in its own minute."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys

HERE = Path(__file__).parent.resolve()
sys.path.insert(0,str(HERE/'split-timing'))
import anchor
import phase


def graph():
    trains = anchor.sample(HERE/'who-clicks')
    nodes = {a.line:a for a in trains}
    edges = defaultdict(dict)
    for a,b in anchor.paired(trains):
        gap = abs(a.voice-b.voice)
        if gap>=100 or a.clicks is None or b.clicks is None:
            continue
        if not anchor.exposed(a.clicks,b.clicks):
            continue
        s = phase.rank(phase.counts(a.clicks,b.clicks)[0])
        edges[a.line][b.line] = edges[b.line][a.line] = (s,-gap)
    return nodes,edges


def choices(edges):
    def pick(options,col):
        top = max(v[col] for v in options.values())
        ids = [k for k,v in options.items() if v[col]==top]
        return ids[0] if len(ids)==1 else None
    best = {i:pick(options,0) for i,options in edges.items()}
    picks = {}
    for i,options in edges.items():
        j = best[i]
        high = j if j is not None and options[j][0]>=F(9,10) else None
        picks[i] = dict(timing=j,ipi=pick(options,1),high=high,
                        reciprocal=high if best.get(high)==i else None)
    return picks


def credit(options,labels):
    pos = [v for k,v in options.items() if labels[k]=='+']
    neg = [v for k,v in options.items() if labels[k]=='-']
    if not pos or not neg:
        return None
    return tuple(mean(F(1+int(p[d]>n[d])-int(p[d]<n[d]),2)
                      for p in pos for n in neg) for d in (0,1))


def write(name,rows):
    with (HERE/f'id-split{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def run():
    nodes,edges = graph()
    picks = choices(edges)
    rows,ranking = [],[]
    digest = sha256()
    for i in sorted(edges):
        for j in sorted(edges[i]):
            if i>=j:
                continue
            s = edges[i][j][0]*200000
            assert s.denominator==1
            labels = [anchor.label(nodes[i],nodes[j],skip=v) for v in (False,True)]
            digest.update(f'{i},{j},{s},{labels[0]},{labels[1]}\n'.encode())
    print('digest',digest.hexdigest())
    for ref,skip in [('full',False),('omit',True)]:
        labels = {i:{j:anchor.label(nodes[i],nodes[j],skip=skip) for j in opt}
                  for i,opt in edges.items()}
        obs = {i:credit(opt,labels[i]) for i,opt in edges.items()}
        mixed = [i for i in edges if obs[i] is not None]
        flagged = Counter(labels[i][j] for i in edges for j,v in edges[i].items()
                          if i<j and v[0]>=F(9,10))
        print(ref,'raw flags',flagged,'mixed',len(mixed))
        for panel,ids in [('one',[i for i in edges if len(edges[i])==1]),
                          ('multi',[i for i in edges if len(edges[i])>1]),('mixed',mixed)]:
            for method in ('timing','ipi','high','reciprocal'):
                for unit in ('focal','edge'):
                    issued = [(i,picks[i][method]) for i in ids if picks[i][method] is not None]
                    if unit=='edge':
                        issued = sorted({tuple(sorted(pair)) for pair in issued})
                    counts = Counter(labels[i][j] for i,j in issued)
                    rows.append(dict(reference=ref,panel=panel,rule=method,unit=unit,
                                focal=len(ids),nights=len({nodes[i].night for i in ids}),
                                issued=len(issued),issued_nights=len({nodes[i].night for i,j in issued}),
                                similar=counts['+'],separated=counts['-'],unresolved=counts['?'],few=counts['few']))
        strata = defaultdict(list)
        for i in mixed:
            a = nodes[i]
            strata[a.night,a.site].append(obs[i])
        nights = sorted({d for d,s in strata})
        for kind,day in [('all','')]+[(k,d) for d in nights for k in ('only','omit')]:
            values = []
            for night in nights:
                if (kind=='omit' and night==day) or (kind=='only' and night!=day):
                    continue
                groups = [v for (d,s),v in strata.items() if d==night]
                values.append(tuple(mean(mean(x[c] for x in group) for group in groups) for c in (0,1)))
            scores = [float(mean(v[c] for v in values)) if values else None for c in (0,1)]
            ids = [i for i in mixed if kind=='all' or (nodes[i].night==day)==(kind=='only')]
            ranking.append(dict(reference=ref,scope=kind,day=day,nights=len(values),focal=len(ids),
                                minutes=len({(nodes[i].site,nodes[i].time) for i in ids}),
                                timing=scores[0],ipi=scores[1]))
    write('choice',rows)
    write('credit',ranking)


if __name__=='__main__':
    run()
