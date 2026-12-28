"""Rebuild the panel, clocks and the reference decision from pinned records."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
import csv
import io
import re
from clockmath import Point, project


HASH = {
    'S19A': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S429C': '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
    'coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'encounters.csv': '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21',
    'known-faults.csv': 'bf51fcded58fedd8fbe03d40b0628480685e44817da5c7deda8a7e6edbc75270',
}
UNIT = 10**18


@dataclass
class Entry:
    line: int
    time: Q
    file: str
    run: int
    valid: bool
    block: int | None
    role: int | None


@dataclass
class Pair:
    first: list
    second: list
    anchors: list
    linked: set
    cutoff: int | None
    train_a: list
    train_b: list


def rows(path, key):
    raw = Path(path).read_bytes()
    if key.endswith('.csv'):
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != HASH[key]:
        raise ValueError(f'Check version of {key}')
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def tags(raw, cutoff):
    result = []
    prev = None
    run = block = 0
    for time, batch in groupby(sorted(raw), key=lambda x:x[0]):
        tied = list(batch)
        for t, line, mark in tied:
            rec = mark['REC']
            if prev is None or rec != prev.file:
                run += 1
            single = len(tied)==1
            role = Q(mark['Focal']) if single and mark['Focal'] else None
            good_role = role in (0, 1)
            if good_role and (not prev or prev.block is None or prev.file!=rec or t-prev.time>10):
                block += 1
            n = Q(mark['nClicks'] or '0')
            valid = (single and (cutoff is None or t<cutoff) and n.denominator==1 and 3<=n<=41
                     and all(Q(mark[f'ICI{k}'] or '0') >= Q(15,1000) for k in range(1,int(n))))
            prev = Entry(line, t, rec, run, valid, block if good_role else None,
                         int(role) if good_role else None)
            result.append(prev)
    return result


def click_times(path, codes, limits):
    wanted = {b'"'+key.encode('ascii')+b'"':tag for tag,key in codes.items()}
    assert len(wanted)==len(codes)
    digest = sha256()
    times = defaultdict(set)
    with Path(path).open('rb') as f:
        digest.update(next(f))
        for row in f:
            digest.update(row)
            _, seconds, key, _ = row.split()
            if key not in wanted:
                continue
            tag = wanted[key]
            t = Decimal(seconds.decode('ascii'))*UNIT
            assert int(t) == t
            if tag not in limits or int(t)<limits[tag]*UNIT:
                times[tag].add(int(t))
    if digest.hexdigest()!=HASH['S429C']:
        raise ValueError('Check version of S429C')
    return {tag:sorted(values) for tag,values in times.items()}


def clean_links(A, B, links):
    pos_a = {x.line:i for i,x in enumerate(A)}
    pos_b = {x.line:j for j,x in enumerate(B)}
    degree = Counter(k for x,y,_ in links for k in (x,y))
    candidates = []
    for x,y,part in links:
        i,j = pos_a[x],pos_b[y]
        if (not part and degree[x]==degree[y]==1 and A[i].block
                and A[i].valid and B[j].valid):
            candidates.append((i,j))
    candidates.sort()
    keep = []
    for z, (i,j) in enumerate(candidates):
        if all(r<j for _,r in candidates[:z]) and all(r>j for _,r in candidates[z+1:]):
            keep.append((i,j))
    return keep


def point(A,B):
    return Point(B.time, A.time-B.time, B.run)


def reference(A,B,links,counts):
    for (i,j),(k,l) in pairwise(links):
        if A[i].block==A[k].block:
            continue
        left,right = point(A[i],B[j]),point(A[k],B[l])
        if abs(left.offset-right.offset)>Q(2,5)+(right.time-left.time)/50000:
            continue
        counts.update({'across':1,'records':l-j-1})
        for a,b in pairwise(A[i:k+1]):
            if not (a.block and b.block and a.file==b.file and b.time-a.time>10):
                continue
            counts['breaks'] += 1
            for mark in B[j+1:l]:
                if mark.valid:
                    lo,hi = project([left,right], mark.time, mark.run)
                    if A[i].time<lo<hi<A[k].time and b.time-10<=lo<=hi<=a.time+10:
                        yield mark, a.time, b.time, left, right


def load(path, source, tools):
    def read(name):
        return rows(Path(tools)/name,name)

    data = defaultdict(list)
    for i, row in enumerate(rows(path, 'S19A'), 2):
        data[row['Tag']].append((Q(row['TsTo']),i,row))

    def resolve(suffix):
        tag, = [t for t in data if t.endswith(suffix)]
        return tag

    limits, alias, excluded = {}, {}, set()
    for fault in read('known-faults.csv'):
        names = fault['recordings'].split()
        if fault['id']=='s06-skipped-seconds':
            times = re.findall(r'\bat ([\d,]+) s', fault['fault'])
            for key,t in zip(names,times,strict=True):
                limits[resolve(key[-4:])] = int(t.replace(',',''))
        elif fault['id'].startswith('clicks-') and 'male off Norway' in fault['fault']:
            alias[names[0]] = names[1]
        elif fault['id'].startswith('clicks-') and 'days older' in fault['fault']:
            excluded.update(names)
    assert len(limits)==2 and len(alias)==1 and len(excluded)==1
    catalogue = {t:tags(g,limits.get(t)) for t,g in data.items()}
    links = defaultdict(list)
    for row in read('coda-pairs.csv'):
        if row['table']=='S19A':
            a,b = row['tag'], row['other_tag']
            i,j,part = int(row['line']),int(row['other_line']),int(row['part'])
            links[a,b].append((i,j,part))
            links[b,a].append((j,i,part))
    counts = Counter()
    codes = {}
    groups = []
    dates = set()
    for day in read('encounters.csv'):
        views = [resolve(v[5:]) for v in day['views'].split() if v.startswith('S19A:')]
        if not views:
            continue
        assert day['date'] not in dates
        dates.add(day['date'])
        a = views[0]
        A = catalogue[a]
        kept = [v for v in A if v.block is not None]
        counts['kept'] += len(kept)
        counts['blocks'] += len(set(v.block for v in kept))
        counts['changes'] += sum(x.block==y.block and x.role!=y.role for x,y in pairwise(kept))
        if len(views)<2:
            continue
        b = min(views[1:],key=lambda t:(-len(links[a,t]),t))
        groups.append((a,b))
        for tag in (a,b):
            code = 'sw'+day['date'][2:4]+'_'+tag[-4:]
            if code not in excluded:
                codes[tag] = alias.get(code, code)
    assert len(dates)==14 and len(groups)==8
    clicks = click_times(source,codes,limits)
    pairs, cases = [], []
    for a,b in groups:
        A,B = catalogue[a],catalogue[b]
        ix = clean_links(A,B,links[a,b])
        anchors = [point(A[i],B[j]) for i,j in ix]
        counts['anchors'] += len(ix)
        cases.extend((len(pairs),case) for case in reference(A,B,ix,counts))
        pairs.append(Pair(A,B,anchors,{j for i,j,_ in links[a,b]},limits.get(a),
                          clicks.get(a,[]),clicks.get(b,[])))
    assert counts==Counter(kept=2888,blocks=221,changes=1278,anchors=362,
                           across=32,records=152,breaks=4)
    case, = cases
    print('Reference reconstructed', dict(counts), 'direct closures',len(cases))
    return pairs, case
