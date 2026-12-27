"""Independent input reader. Decimal sums, sorted neighborhoods, mutual degrees."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import accumulate, product


def table(folder):
    tags = ('sw090a', 'sw090b')
    with (folder/'pairs.csv').open() as f:
        pairs = []
        for r in csv.DictReader(f):
            if r['table'] == 'S19A' and {r['tag'], r['other_tag']} == set(tags):
                p = int(r['line']), int(r['other_line'])
                pairs.append(p if r['tag'] == tags[0] else p[::-1])
    rows, stamps = {}, {}
    pools = [[], []]
    with (folder/'s19a.csv').open() as f, localcontext() as ctx:
        ctx.prec = 60
        for line, r in enumerate(csv.DictReader(f), 2):
            if r['Tag'] not in tags:
                continue
            s = tags.index(r['Tag'])
            rows[line] = (s, r['REC'], r['Bout'])
            seq = [D(r['TsTo'])]
            for j in range(1, int(r['nClicks'])):
                try:
                    dt = D(r.get('ICI'+str(j)) or 0)
                except ArithmeticError:
                    break
                if not dt.is_finite() or dt <= 0:
                    break
                seq.append(dt)
            stamps[line] = [F(x*1000) for x in accumulate(seq)]
            pools[s].extend((t,line,j) for j,t in enumerate(stamps[line]))
    veto = set()
    for p in pools:
        p.sort()
        for i,(t,k,j) in enumerate(p):
            h = i+1
            while h < len(p) and p[h][0]-t <= 1:
                if p[h][1] != k:
                    veto.update([(k,j), p[h][1:]])
                h += 1
    for a,b in ((2092,2377),(2173,2460)):
        kept = []
        for i,j in pairs:
            if rows[i] != rows[a] or rows[j] != rows[b]:
                continue
            if sum(x == i or y == j for x,y in pairs) != 1:
                continue
            x,y = stamps[i], stamps[j]
            edges = {(k,l) for k,l in product(range(len(x)),range(len(y)))
                     if abs((x[k]-y[l])-(x[0]-y[0])) <= 1}
            for k,l in edges:
                if (i,k) in veto or (j,l) in veto:
                    continue
                if sum(u == k or w == l for u,w in edges) == 1:
                    kept.append(((i,k,j,l),x[k],y[l]))
        yield sorted(kept),pools
