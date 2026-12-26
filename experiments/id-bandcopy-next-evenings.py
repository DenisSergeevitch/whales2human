"""Audit other-evening acceptance with integer distances and exact weights."""
from collections import Counter, defaultdict
from csv import DictReader, DictWriter
from decimal import Decimal
from fractions import Fraction
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from statistics import mean
from subprocess import check_output

HERE = Path(__file__).parent
REV = '8700deb52380335fe5b2c0203ea4231c409b580a'


def load(name, digest):
    path = HERE / name
    raw = path.read_bytes() if path.exists() else check_output(
        ['git', 'show', REV + ':experiments/' + name])
    assert sha256(raw).hexdigest() == digest
    if name.endswith('.gz'):
        raw = decompress(raw)
    return list(DictReader(raw.decode().splitlines()))


voices = dict(enumerate(load('who-clicks/voices.csv.gz',
    'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1'), 2))
choices = load('id-bandcopy-next-choices.csv',
    '2dfa161f262580e75e555b0f23046e2102d8a097adbe80521c54522cce0b9814')
galleries, slots, spacing, local = {}, {}, {}, {}
for row in choices:
    pair = int(row['first']), int(row['second'])
    q = int(row['query'])
    night, site = row['evening'], row['site']
    minute = int(row['minute'])
    assert q not in slots and galleries.setdefault(pair, (night,site,minute)) == (night,site,minute)
    slots[q] = (pair, row['status'].split('_')[0])
    for key in (*pair,q):
        v = voices[key]
        assert v['site']==site and int(v['time'])==minute+60*(key==q)
        value = Decimal(v['voice'])*1000
        assert value==int(value)
        spacing[key] = int(value)


def action(pair,q):
    a,b = (abs(spacing[k]-spacing[q]) for k in pair)
    return 'hold' if min(a,b)>100 else 'tie' if a==b else str(pair[int(b<a)])


for row in choices:
    q = int(row['query'])
    local[q] = action(slots[q][0],q)
    assert local[q]==row['action']
outside = [q for q,(_,label) in slots.items() if label=='outside']
present = [q for q,(_,label) in slots.items() if label=='present']
assert (len(slots),len(galleries),len(outside),len(present))==(294,167,116,114)
assert sum(local[q]!='hold' for q in outside)==53
assert sum(local[q]!='hold' for q in present)==100
assert not set(slots).intersection(k for pair in galleries for k in pair)
nights = sorted({d for d,s,m in galleries.values()})
sites = sorted({s for d,s,m in galleries.values()})
pairs = [slots[q][0] for q in outside]
designs = [('fixed_pair',list(slots)),('fixed_pair_outside',outside),
           ('fixed_query',list(galleries)),('fixed_query_outside',pairs)]


def score(mode, donors, site='all', remove='none', evening=''):
    fixed = mode.startswith('fixed_query')
    keep = lambda d, side: d!=evening or remove not in (side,'both')
    by_site = defaultdict(list)
    for x in donors:
        p = x if fixed else slots[x][0]
        d,s,_ = galleries[p]
        if keep(d,'donor'):
            by_site[s].append((d,x))
    requested = accepted = ties = total = original = 0
    anchors, used, unique, donor_nights = set(), set(), {}, set()
    daily = defaultdict(list)
    equal = []
    balanced = []
    for q in outside:
        p = slots[q][0]
        d,s,_ = galleries[p]
        if site not in ('all',s) or not keep(d,'anchor'):
            continue
        requested += 1
        hits = Counter()
        counts = Counter()
        for day,x in by_site[s]:
            if day==d:
                continue
            key = (x,q) if fixed else (p,x)
            result = action(*key)
            unique[key] = result
            used.add(x)
            donor_nights.add(day)
            hits[day] += result!='hold'
            counts[day] += 1
            ties += result=='tie'
        if not counts:
            continue
        anchors.add(p)
        original += local[q]!='hold'
        accepted += sum(hits.values())
        total += sum(counts.values())
        equal.append(Fraction(sum(hits.values()),sum(counts.values())))
        balanced.append(mean(Fraction(hits[k],n) for k,n in counts.items()))
        daily[d].append(equal[-1])
    return dict(mode=mode,site=site,remove=remove,evening=evening,requested=requested,
                anchors=len(equal),unsupported=requested-len(equal),anchor_pairs=len(anchors),
                anchor_nights=len(daily),donors=len(used),donor_nights=len(donor_nights),
                same_accepted=original,accepted=accepted,total=total,ties=ties,holds=total-accepted,
                unique_accepted=sum(v!='hold' for v in unique.values()),unique_total=len(unique),
                local=Fraction(original,len(equal)) if equal else '',
                pooled=Fraction(accepted,total) if total else '',
                equal_rows=mean(equal) if equal else '',equal_donor_nights=mean(balanced) if equal else '',
                equal_anchor_nights=mean(map(mean,daily.values())) if daily else '')


def write(name,rows):
    with (HERE/f'id-bandcopy-next-evenings-{name}.csv').open('w',newline='') as f:
        writer = DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(float(v),9) if isinstance(v,Fraction) else v for k,v in row.items()})


base = [score(m,t,s) for m,t in designs for s in ['all',*sites]]
loo = [score(m,t,'all',r,d) for m,t in designs for r in ['anchor','donor','both'] for d in nights]
for s in ['all',*sites]:
    x,y = [r for r in base if r['site']==s and r['mode'].endswith('_outside')]
    for k in ('accepted','total','ties','unique_accepted','unique_total'):
        assert x[k]==y[k]
# Check the gallery-weighted mean independently using distinct gallery counts.
for s in ['all',*sites]:
    multiplicity = Counter(p for p in pairs if s=='all' or galleries[p][1]==s)
    weighted = Fraction()
    for p,n in multiplicity.items():
        d,site,_ = galleries[p]
        pool = [q for q,(g,_) in slots.items() if galleries[g][0]!=d and galleries[g][1]==site]
        hits = sum(any(spacing[i]-100<=spacing[q]<=spacing[i]+100 for i in p) for q in pool)
        weighted += Fraction(n*hits,len(pool))
    assert weighted/sum(multiplicity.values())==next(
        r['equal_rows'] for r in base if r['site']==s and r['mode']=='fixed_pair')
write('support',base)
write('omissions',loo)
