"""Finite conditional allocations. Only aggregate outputs are printed."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import fsum
from pathlib import Path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[2]
for line in Path(__file__).with_name('input.sha256').read_text().splitlines():
    digest, filename = line.split()
    if sha256((ROOT/filename).read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
sys.path.insert(0, str(ROOT/'experiments/norway-clock-decomp'))
import analyze as parent


def allocations(entries):
    """Triples of stratum, real update indicator and weighted possible gain."""
    groups = defaultdict(list)
    for k, switched, gain in entries:
        groups[k].append((switched, gain))
    choices = []
    movable = 0
    for group in groups.values():
        n = sum(flag for flag,_ in group)
        if 0 < n < len(group):
            movable += len(group)
        choices.append([fsum(x) for x in combinations([g for _,g in group], n)])
    observed = fsum(g for _,flag,g in entries if flag)
    scores = [fsum(x) for x in product(*choices)]
    return dict(rows=len(entries), mutable=movable, masks=len(scores),
                ge=sum(g >= observed-1e-12 for g in scores), actual=observed,
                low=min(scores), mean=mean(scores), high=max(scores))


def compare(ev, level):
    weights = parent.row_weights(ev)
    entries = []
    for z in ev:
        b = z['row']['h']
        key = (z['b'], z['direction'], parent.sign(b[1]), int(b[4]))[:level]
        change = weights[z['key']]*(z['losses']['C']-z['losses']['U'])
        entries.append((key, z['sound']=='restart', change))
    return allocations(entries)


def show(label, result):
    print(label, ' '.join(f'{k}={v:.9f}' if isinstance(v,float) else f'{k}={v}'
                          for k,v in result.items()))


def index(ev):
    return {e['key']:(e['sound'],e['direction']) for e in ev}


def audit(raw):
    assert allocations([(0, True, 1), (1, False, 2)])['masks']==1
    trial = allocations([(0, True, 1), (0, False, -1)])
    assert trial['masks']==2 and trial['ge']==1 and trial['mean']==0
    parent.run_synthetic_controls()
    source, _ = parent.load_sources(raw)
    train = []
    checks = 0
    for group in ('182','186','259'):
        selected = parent.collect_group(source,group,0,True)
        train.extend(selected['scored'])
        checks += selected['prefix_checked']

    scores = {}
    anchors = (-200,-10,-1,0,1,10,200)
    for step in range(-200,201):
        # The parent multiplies by 1000 once and uses millisecond times.
        assert Fraction(step,10)*1000 == 100*step
        rows = parent.collect_group(source,'241',Fraction(step,10),step==0)
        checks += rows['prefix_checked']
        ev = parent.score_rows(rows['scored'],train)
        if not ev:
            raise ValueError('unsupported setting')
        scores[step] = ev
    base = scores[0]
    assert len(base)==11 and sum(z['sound']=='restart' for z in base)==7
    assert checks==47
    print('prefix checks',checks,'training rows',len(train))
    for step in anchors:
        ev = scores[step]
        losses = parent.weighted_losses(ev)
        conflicts = sum((z['p']['C']>=.5)!=(z['p']['F']>=.5) for z in ev)
        print(f'shift {step/10:+.1f}s restart={sum(z["sound"]=="restart" for z in ev)}',
              f'conflicts={conflicts}', ' '.join(f'{k}={losses[k]:.9f}' for k in ('C','F','U')))
        if step==0:
            assert conflicts==0
        show('  both signs', compare(ev,3))
    gains = {s:parent.weighted_losses(v)['C']-parent.weighted_losses(v)['F']
             for s,v in scores.items()}
    assert round(gains[0],6)==.024421 and round(gains[200],6)==-.011429
    for level in (1,2,3,4):
        show(f'nominal strata={level}',compare(base,level))
    observed = compare(base,3)
    passes = (observed['masks']>=20 and observed['mutable']>=5 and
              observed['actual']>0 and observed['ge']/observed['masks']<=.05)
    blocks = [z['row']['issue_ms']//1800000 for z in base]
    for ordinal,drop in enumerate(sorted(set(blocks)),1):
        kept = [v for v,k in zip(base,blocks) if k!=drop]
        dirs = len({v['b'] for v in kept})
        r = compare(kept,3)
        show(f'drop={ordinal} directions={dirs}',r)
        passes &= dirs==2 and r['actual']>r['mean']
    print('specificity candidate',passes)
    ref = index(base)
    for sign in (-1,1):
        first = {}
        for step in range(1,201):
            s = step*sign
            match = index(scores[s])
            common = ref.keys() & match.keys()
            conditions = dict(membership=ref.keys()!=match.keys(),
                              restart=any(ref[k][0]!=match[k][0] for k in common),
                              direction=any(ref[k][1]!=match[k][1] for k in common),
                              nonpositive=gains[s]<=0)
            for feature, condition in conditions.items():
                if condition:
                    first.setdefault(feature,s/10)
        print('first tested',sign,[(k,first.get(k)) for k in conditions])
    for radius in (10,200):
        vals = [v for s,v in gains.items() if abs(s)<=radius]
        print(f'radius={radius/10:g}s n={len(vals)} range={min(vals):+.9f}..{max(vals):+.9f}',
              'nonpositive',sum(v<=0 for v in vals))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    audit(Path(sys.argv[1]))
