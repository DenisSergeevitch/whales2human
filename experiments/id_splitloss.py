"""Audit alternatives lost before ranking S09 trains by phase."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'split-timing'))
import anchor
import phase


def exports(root, trains):
    receivers = defaultdict(set)
    for site in 'AB':
        for row in anchor.content(root, 'decisive-'+site):
            receivers[anchor.key(row)].add(row['hydrophone'])
    states = {}
    for i, row in enumerate(anchor.content(root, 'voices'), 2):
        if i not in trains:
            continue
        t = trains[i]
        sites = receivers[anchor.key(row)]
        if t.site+'1' not in sites:
            assert t.clicks is None
            states[i] = 'other_only' if sites else 'absent'
        else:
            states[i] = 'outside' if t.clicks is None else 'usable'
    return states


def save(name, records):
    with (HERE/name).open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        out.writeheader()
        out.writerows(records)


def main():
    root = HERE/'who-clicks'
    sample = anchor.sample(root)
    train = {r.line:r for r in sample}
    states = exports(root,train)
    edges, scores = {}, {}
    adj = defaultdict(dict)
    lost = defaultdict(Counter)
    for x,y in anchor.paired(sample):
        if abs(x.voice-y.voice)>=100:
            continue
        i,j = x.line,y.line
        group = {states[i],states[j]}
        if group & {'other_only','absent'}:
            reason = 'missing'
        elif 'outside' in group:
            reason = 'outside'
        elif not anchor.exposed(x.clicks,y.clicks):
            reason = 'exposure'
        else:
            reason = 'kept'
            score = phase.rank(phase.counts(x.clicks,y.clicks)[0])
            scores[i,j] = adj[i][j] = adj[j][i] = score
        edges[i,j] = reason
        if reason!='kept':
            lost[i][reason] += 1
            lost[j][reason] += 1
    def top(i):
        best = max(adj[i].values())
        winners = [j for j,s in adj[i].items() if s==best]
        return winners[0] if len(winners)==1 else None
    flags = [(i,j) for (i,j),s in scores.items()
             if s>=Fraction(9,10) and top(i)==j and top(j)==i]
    nights = sorted({t.night for t in sample})
    coverage, results = [], []
    for night in ['all',*nights]:
        ids = {i for i,t in train.items() if night=='all' or t.night==night}
        n = Counter(states[i] for i in ids)
        links = Counter(r for (i,j),r in edges.items() if i in ids)
        coverage.append(dict(night=night,trains=len(ids),absent=n['absent'],other_only=n['other_only'],
                             outside=n['outside'],usable=n['usable'],potential=sum(links.values()),
                             missing_edges=links['missing'],outside_edges=links['outside'],
                             exposure_edges=links['exposure'],kept=links['kept'],
                             endpoints=sum(bool(adj[i] or lost[i]) for i in ids),
                             lost_all=sum(bool(lost[i] and not adj[i]) for i in ids),
                             multi_to_one=sum(bool(lost[i]) and len(adj[i])==1 for i in ids),
                             multi_kept=sum(len(adj[i])>=2 for i in ids)))
        for section in ('all','multi','single'):
            for complete in (True,False):
                subset = [(i,j) for i,j in flags if i in ids and
                          (not (lost[i] or lost[j]))==complete and
                          section in ('all','multi' if max(len(adj[i]),len(adj[j]))>=2 else 'single')]
                summary = dict(night=night,section=section,complete=int(complete),flags=len(subset),
                               nights=len({train[i].night for i,j in subset}),
                               both_partial=sum(bool(lost[i] and lost[j]) for i,j in subset))
                for reason in ('missing','outside','exposure'):
                    summary[reason] = sum(lost[i][reason]+lost[j][reason]>0 for i,j in subset)
                for skip in (False,True):
                    counts = Counter(anchor.label(train[i],train[j],skip=skip) for i,j in subset)
                    for key,label in zip(('+','-','?','few'),('similar','separated','unresolved','few')):
                        summary[('skip_' if skip else '')+label] = counts[key]
                results.append(summary)
    save('id-splitloss.csv',coverage)
    save('id-splitloss-flags.csv',results)


if __name__ == '__main__':
    main()
