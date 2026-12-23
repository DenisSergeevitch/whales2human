"""Can restoration of local pace recognize an extra detection at a restart?"""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
import csv
from hashlib import file_digest
from pathlib import Path
import sys

PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
MS = 10**6
TAGS = ('sw16_126a sw16_130a sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a '
        'sw17_180a sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a')


def load(path):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=PIN:
            raise ValueError('Check S429C revision')
    groups = {tag:[] for tag in TAGS.split()}
    lookup = {f'"{tag}"'.encode():v for tag,v in groups.items()}
    with path.open('rb') as f:
        next(f)
        for line in f:
            _,t,token,_ = line.split()
            if token in lookup:
                lookup[token].append(round(Decimal(t.decode())*10**9))
    for tag,v in groups.items():
        if not v:
            raise ValueError(tag)
        yield tag,len(v),sorted(set(v))


def votes(d,x,y):
    # x is the unmodified pair and y the planted one.
    # All times doubled to keep median comparisons exact.
    g,m = x
    h,n = y
    plain = (abs(g-m)-abs(g+d-m), -abs(g+d-m)*n, -abs(g-m)*n)
    fake = (abs(h-n)-abs(h+d-n), -abs(h+d-n)*m, -abs(h-n)*m)
    return tuple(2 if a>b else int(a==b) for a,b in zip(fake,plain))


def run(tag,raw,t):
    gaps = [2*(b-a) for a,b in zip(t,t[1:])]
    banks = defaultdict(list)
    originals = []
    total = Counter()
    for i in range(4,len(gaps)):
        recent = sorted(gaps[i-4:i])
        if recent[0]<400*MS or recent[-1]>3000*MS:
            total['past']+=1
            continue
        m = (recent[1]+recent[2])//2
        d = gaps[i]
        if d>=400*MS:
            banks[m//(100*MS)].append((t[i],i,d,m))
            total['donor']+=1
        elif d<4*MS:
            total['short']+=1
        elif i+1==len(gaps):
            total['edge']+=1
        else:
            originals.append((i,m,d,gaps[i+1]))
    used = set()
    for i,m,d,g in originals:
        bank = banks[m//(100*MS)]
        k = bisect_left(bank,(t[i]+60*10**9,))
        if k==len(bank):
            total['unmatched']+=1
            continue
        _,j,p,n = bank[k]
        h = p-d
        v = votes(d,(g,m),(h,n))
        # One pseudo-random phase shared by both candidates, in doubled ns.
        phase = 1+(48271*(i+1))%(d-1)
        assert 0<phase<d and h>0
        print('case',tag,i,j,int(j not in used),int(d<100*MS),*v)
        if v[0]==0 and not total['loss']:
            print('miss',tag,i,j,m,g,d,n,h)
        total['loss']+=v[0]==0
        used.add(j)
        yield i,j,d,v
    total['match'] = len(originals)-total['unmatched']
    keys = ['past','donor','short','edge','unmatched','match']
    assert sum(total[x] for x in keys)==len(t)-5
    print('flow',tag,raw,len(t),*(total[x] for x in keys))


def summarize(kind,day,rows):
    score = [sum(col)/2/len(rows) for col in zip(*rows)]
    print('score',kind,day,len(rows),sum(v[0]==1 for v in rows),
          *(f'{v:.7f}' for v in score))
    return score


def boundaries(path):
    # Added after scoring. First protocol train on the tag's own elapsed clock.
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!='6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d':
            raise ValueError('Check S299R version')
    first = {}
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            if r['ExposureType'] in ('HPS','MPS','CAS','NS'):
                t = round(Decimal(r['sfromtot'])*10**9)
                tag = r['ind']
                first[tag] = min(first.get(tag,t),t)
    print('flagged',*(tag for tag in TAGS.split() if tag in first))
    return first


if __name__=='__main__':
    first = boundaries(Path(sys.argv[2])) if len(sys.argv)>2 else {}
    dates = defaultdict(lambda:defaultdict(list))
    for tag,raw,t in load(Path(sys.argv[1])):
        by = dates[tag[:-1]]
        used = set()
        for i,j,d,v in run(tag,raw,t):
            by['all'].append(v)
            if tag in first and t[j+1]<first[tag]:
                by['early'].append(v)
            if j not in used:
                by['once'].append(v)
            used.add(j)
            by['under50' if d<100*MS else 'rest'].append(v)
    retained = {}
    for day,by in sorted(dates.items()):
        for mode in ('all','once','under50','rest','early'):
            if mode=='early' and not first:
                continue
            rows = by[mode]
            if not rows:
                print('empty',mode,day)
                continue
            score = summarize(mode,day,rows)
            if mode=='all' and day.startswith('sw17') and len(rows)>=20:
                retained[day] = score
    if len(retained)>1:
        for day in ['none',*retained]:
            kept = [v for name,v in retained.items() if name!=day]
            print('omit',day,*(f'{sum(c)/len(c):.7f}' for c in zip(*kept)))
