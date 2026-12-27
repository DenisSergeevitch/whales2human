"""Prefix-only retrospective retrieval in a catalogue-supplied bout."""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import sys

getcontext().prec = 60
root = Path(sys.argv[1])


def read(name,expected):
    raw = (root/name).read_bytes()
    assert sha256(raw).hexdigest()==expected
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def prefix(r):
    n = int(D(r['nClicks']))-2
    if n<2:
        return 'short',()
    v = [D(0)]
    for j in range(1,n):
        g = D(r.get('ICI'+str(j)) or 'NaN')
        if not g.is_finite() or g<=0:
            return 'invalid',()
        v.append(v[-1]+1000*g)
    return 'usable',tuple(v)


def support(a,b):
    # For each possible lower endpoint use the earliest feasible ordered pairing.
    # Check independently by strict LIS on the pairs inside that lag interval.
    offsets = sorted((y-x,i,j) for i,x in enumerate(a) for j,y in enumerate(b))
    best = 0
    for pos,(lo,_,_) in enumerate(offsets):
        if pos and offsets[pos-1][0]==lo:
            continue
        hi = lo+2
        stop = pos
        while stop<len(offsets) and offsets[stop][0]<=hi:
            stop+=1
        if stop-pos<=best:
            continue
        i = j = k = 0
        while i<len(a) and j<len(b):
            diff = b[j]-a[i]
            if diff<lo:
                j+=1
            elif diff>hi:
                i+=1
            else:
                i+=1
                j+=1
                k+=1
        tails = []
        for _,rev in sorted((u,-v) for _,u,v in offsets[pos:stop]):
            idx = bisect_left(tails,-rev)
            if idx==len(tails):
                tails.append(-rev)
            else:
                tails[idx] = -rev
        assert k==len(tails)
        best = max(best,k)
    return best


def key(r):
    return r['Tag'],r['REC'],r['Bout']


def date(r):
    return r['Date'].replace('מרץ','03').replace('מאי','05')


def winner(score,ceiling=None):
    if not score:
        return None,'unavailable'
    best = min(score.values())
    top = [k for k,v in score.items() if v==best]
    if ceiling is not None and best>ceiling:
        return None,'weak'
    if len(top)>1:
        return None,'tie'
    return top[0],'issued'


rows = dict(enumerate(read('S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read('coda-pairs-62225543.csv','61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
inventory = defaultdict(list)
for i,r in rows.items():
    inventory[key(r)].append(i)
linked = defaultdict(list)
for r in pairs:
    if r['table']=='S19A':
        a,b = sorted(((r['tag'],int(r['line'])),(r['other_tag'],int(r['other_line']))))
        assert rows[a[1]]['Tag']==a[0] and rows[b[1]]['Tag']==b[0] and a[0]!=b[0]
        linked[a[0],b[0]].append((a[1],b[1]))
ledger = defaultdict(Counter)
output = defaultdict(Counter)
for records in linked.values():
    use = Counter(j for pair in records for j in pair)
    for i,j in records:
        if use[i]!=1 or use[j]!=1:
            continue
        day = date(rows[i])
        assert day==date(rows[j])
        roster = inventory[key(rows[j])]
        a_status,a = prefix(rows[i])
        candidates = {k:prefix(rows[k]) for k in roster}
        b_status = candidates[j][0]
        choices = {k:b for k,(_,b) in candidates.items() if b}
        n = len(choices)
        valid = bool(a) and n>=2
        ranks,base = {},{}
        if valid:
            for k,b in choices.items():
                ranks[k] = -support(a,b)
                base[k] = (abs(len(a)-len(b)),abs(a[-1]-b[-1]))
        left,ls = winner(ranks,-2)
        right,rs = winner(base)
        usable = valid and j in choices
        rival = min((v for k,v in ranks.items() if k!=j),default=0)<=-2
        prob = Fraction(int(usable),n) if valid else Fraction()
        z = Counter(queries=1,choices=n,usable_reference=int(usable),rival_supported=int(rival),
                    reference_supported=int(ranks.get(j,0)<=-2),
                    aligned_hit=int(left==j),aligned_disagree=int(left is not None and left!=j),
                    aligned_chance=prob*int(left is not None),
                    baseline_hit=int(right==j),baseline_disagree=int(right is not None and right!=j),
                    baseline_chance=prob*int(right is not None),chance_all=prob)
        for name,status in [('aligned',ls),('baseline',rs)]:
            for reason in ('issued','unavailable','weak','tie'):
                z[name+'_'+reason] = int(status==reason)
        # Post-score check of whether ties actually include the catalogue row.
        z.update(tied_reference=int(ls=='tie' and ranks.get(j)==min(ranks.values())))
        joint = left is not None and right is not None
        z.update(joint=int(joint),both_hit=int(joint and left==right==j),
                 aligned_only=int(joint and left==j!=right),baseline_only=int(joint and right==j!=left),
                 both_disagree=int(joint and left!=j and right!=j))
        for panel in [day,'all']+(['omit_March31'] if day!='31-03-2015' else []):
            c = ledger[panel]
            c.update(queries=1,roster_slots=len(roster),usable_slots=n,
                     short_slots=sum(st=='short' for st,b in candidates.values()),
                     invalid_slots=sum(st=='invalid' for st,b in candidates.values()),
                     target_short=int(b_status=='short'),target_invalid=int(b_status=='invalid'),
                     a_short=int(a_status=='short'),a_invalid=int(a_status=='invalid'),
                     no_competition=int(n<2),valid_query=int(valid),primary=int(usable))
            output[panel,'ledger'].update(z)
            if usable:
                output[panel,'primary'].update(z)
                if rival:
                    output[panel,'supported_rival'].update(z)
        if (i,j)==(2678,2748):
            example = dict(a_prefix=len(a),b_prefix=len(choices.get(j,())),choices=n,
                           catalogue_score=-ranks.get(j,0),best=-min(ranks.values(),default=0),
                           top_count=sum(v==min(ranks.values()) for v in ranks.values()),
                           aligned=ls,aligned_hit=int(left==j),baseline=rs,baseline_hit=int(right==j))
assert ledger['all']['queries']==455
for key,z in output.items():
    for method in ('aligned','baseline'):
        assert z['queries']==sum(z[method+'_'+k] for k in ('issued','unavailable','weak','tie'))
        assert z[method+'_issued']==z[method+'_hit']+z[method+'_disagree']
    assert z['joint']==sum(z[k] for k in ('both_hit','aligned_only','baseline_only','both_disagree'))
for panel,c in ledger.items():
    assert c['roster_slots']==c['usable_slots']+c['short_slots']+c['invalid_slots']
    assert c['primary']==output[panel,'primary']['queries']
for suffix,table in [('-support',[dict(date=k,**c) for k,c in sorted(ledger.items())]),
                     ('',[dict(date=k,panel=p,**{f:round(float(v),6) if isinstance(v,Fraction) else v
                                                  for f,v in z.items()}) for (k,p),z in sorted(output.items())]),
                     ('-example',[example])]:
    with Path(__file__).with_name('id-bandcopy-pathcandidate'+suffix+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=table[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
