"""I3 · Do large changes in the first gap and the remaining rhythm persist together? See linked-changes-plan.md for the fixed comparison."""
import argparse
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

F = {'break_s': 10, 'min_dates': 3, 'shift': 1.25, 'tail': 0.15}
log, lp = math.log, math.log1p
CONTEXT = Path(__file__).resolve().parent / 'galapagos-ocean/extensions/dominica'
HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda",
    "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304",
)


def inputs(args):
    paths = [args.retagged, CONTEXT/'retag_context.csv', CONTEXT/'deployments.csv']
    tables = []
    for path, expected in zip(paths, HASHES, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Unexpected input version for {path.name}')
        with path.open(encoding='utf-8-sig') as stream:
            tables.append(list(csv.DictReader(stream)))
    calls, ctx, tags = tables[:3]
    assert len(calls) == len(ctx) == 3933 and len(tags) == 23
    assert len({t['tag'] for t in tags}) == 23
    for i, (x, c) in enumerate(zip(calls, ctx, strict=True), 2):
        assert int(c['row']) == i and x['Tag'] == c['tag']
        assert (x['Focal'] == '1.0') == (x['Whale'] == '1')
    return calls, ctx, {t['tag']:t for t in tags}, tables[-1] if len(tables)==4 else None


def segments(raw, ctx, tags, audit):
    groups = defaultdict(list)
    for i, (x, c) in enumerate(zip(raw, ctx, strict=True), 2):
        groups[x['Tag'], x['REC']].append((float(x['TsTo']), i, x, c))
    assert len(groups) == 233
    for (tag, rec), rows in groups.items():
        meta = tags[tag]
        counts = Counter(r[0] for r in rows)
        seg = []
        for t, i, x, c in sorted(rows):
            n = int(x['nClicks'])
            g = np.array([float(x[f'ICI{j}'] or 0) for j in range(1, min(n,41))])
            bad = next((k for k,b in [
                ('tie', counts[t] > 1), ('role', x['Focal'] not in ('0.0','1.0')),
                ('release', c['motion'] != 'ok'), ('dual', c['dual_credit'] != '0'),
                ('gap', not (2 <= n <= 41 and np.all(g > 0))),
                ('duration', abs(sum(g)-float(x['Duration'])) > .0001)] if b), None)
            if bad or (seg and t-seg[-1].t > F['break_s']):
                if seg:
                    yield seg
                seg = []
            if bad:
                audit[bad] += 1
                continue
            audit['kept'] += 1
            seg.append(NS(t=t,end=t+sum(g),g=g,n=n,d=sum(g),role=int(x['Whale']),
                          focal=x['Focal']=='1.0',day=meta['date'],tag=tag,key=i))
        if seg:
            yield seg


def changes(run):
    a = np.log([x.g[0] for x in run])
    b = np.array([x.g[1:]/sum(x.g[1:]) for x in run])
    def dist(v, w):
        return np.abs(v-w).sum(axis=1)
    def marks(z, cut):
        old,new = z[:-3],z[1:-2]
        changed = dist(new,old)>=cut
        survives = changed.copy()
        for post in [z[2:-1],z[3:]]:
            survives &= dist(post,new)<dist(post,old)
        return changed,survives
    ac,ap = marks(a[:,None],log(F['shift']))
    bc,bp = marks(b,F['tail'])
    # An isolated opportunity has no nonzero rotation. Its comparator is undefined.
    def compare(x,y):
        n = len(x)
        joint = int((x & y).sum())
        return joint, (int(x.sum())*int(y.sum())-joint)/(n-1) if n>1 else None
    return dict(day=run[0].day,tag=run[0].tag,key=run[0].key,n=len(ac),
                repeated=int((~ac & ~bc).sum()),opening=int(ac.sum()),tail=int(bc.sum()),
                joint=compare(ac,bc),persistent=compare(ap,bp))


def transitions(seg, runs):
    own = [x for x in seg if x.focal]
    run = []
    for x in own+[None]:
        if not x or x.n!=5 or (run and x.t-run[-1].t>10):
            if len(run)>=4:
                runs.append(changes(run))
            run = []
        if x and x.n==5:
            run.append(x)




class Scores:
    def __init__(self):
        self.daily,self.summary,self.support = [],[],[]
        self.details = []

    def compare(self,task,scope,label,rows):
        # rows are date, n, baseline loss, augmented loss (or expected/observed counts per trial).
        if len(rows)<F['min_dates']:
            return
        for d,n,a,b in rows:
            self.daily.append(dict(task=task,scope=scope,test=label,date=d,n=n,
                                   baseline=a,expanded=b,gain=a-b))
        a,b = np.array([r[2:] for r in rows]).T
        g = a-b
        n = len(g)
        deleted = (g.sum()-g)/(n-1)
        self.summary.append(dict(task=task,scope=scope,test=label,rows=sum(r[1] for r in rows),
            dates=n,baseline=a.mean(),expanded=b.mean(),gain=g.mean(),wins=int(sum(g>0)),
            delete_min=deleted.min(),delete_max=deleted.max(),
            consistent=bool(g.mean()>0 and sum(g>0)>n/2 and deleted.min()>0)))

    def states(self,scope,allruns):
        runs = [r for r in allruns if r['n']>1]
        days = sorted({r['day'] for r in runs})
        self.support.append(dict(task='I3',scope=scope,candidates=sum(r['n'] for r in allruns),
            eligible=sum(r['n'] for r in runs),days=len(days),folds='',positive='',
            status='scored' if len(days)>=3 else 'blocked'))
        comparisons = {'joint':[],'persistent':[]}
        for d in days:
            group = [r for r in runs if r['day']==d]
            totals = {k:sum(r[k] for r in group) for k in ['n','opening','tail','repeated']}
            n = totals['n']
            for key in comparisons:
                actual,expected = np.sum([r[key] for r in group],axis=0)
                totals[key],totals[key+'_expected'] = int(actual),expected
                # Use missing-joint probabilities as losses. Positive gain = observed excess.
                comparisons[key].append((d,n,1-expected/n,1-actual/n))
            self.details.append(dict(scope=scope,date=d,strings=len(group),**totals))
        for key, rows in comparisons.items():
            self.compare('I3',scope,key,rows)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--table", choices=("summary","daily","support","details"), default="summary")
    args = parser.parse_args()
    raw, ctx, tags, pacific = inputs(args)
    audit = Counter()
    data = defaultdict(list)
    scores = Scores()
    runs = []
    for seg in segments(raw, ctx, tags, audit):
        transitions(seg, runs)
    assert audit["kept"] == 3581
    scores.states("all", runs)
    scores.states("omit061", [r for r in runs if r["tag"] != "sw061b"])
    result = getattr(scores, args.table)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(result[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)


if __name__ == "__main__":
    main()
