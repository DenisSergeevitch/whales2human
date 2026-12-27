"""Crosscheck #3063 against the nine inputs specified in plan.md."""
import csv, gzip, hashlib, math, sys
from pathlib import Path
from datetime import datetime, timezone
from itertools import combinations
from collections import Counter, defaultdict
from bisect import bisect_left
import pyarrow.parquet as pq

root = Path(sys.argv[1])
pins = Path(__file__).with_name("plan.md").read_text().split("```text\n")[1].split("```")[0]
for entry in pins.strip().splitlines():
    digest, filename = entry.split()
    assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest
data = root / 'experiments/whale-minutes'
A = 'BLE2018-384'
B = 'BLE2019-705'
S = 1000000
ZERO = 60*S
L, R = '20191028', '20191117'
days = {(r['recorder'],r['day']):r['kind'] for r in csv.DictReader(open(data / 'days.csv'))}
def table(lander, name):
    with gzip.open(data / name / (lander+'.csv.gz'), 'rt') as f:
        for r in csv.DictReader(f):
            if L <= r['recording'] < R:
                yield r

def utc(r):
    return int(datetime.strptime(r,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc).timestamp())

def read(lander):
    recs, ids, clicks = {}, defaultdict(set), defaultdict(dict)
    for r in table(lander, 'recordings'):
        rec = r['recording']
        if float(r['fit'] or -1) < 70 or days.get((lander,rec[:8])) == 'other':
            continue
        start = utc(rec) - 51 * (lander == A)
        recs[rec] = (start, start+int(r['seconds']))
    for r in table(lander, 'whales'):
        if r['recording'] in recs and int(r['steady'] or 0) >= 60 and .5 <= float(r['uneven'] or 0) < 10:
            ids[r['recording']].add(int(r['whale']))
    parquet = pq.read_table(root / 'clicks' / (lander+'.parquet'),
            columns=['recording','whale','second','bearing','echo'],
            filters=[('recording','>=',L),('recording','<',R),('whale','>=',0),('echo','=',False)])
    duplicates = invalid = 0
    for rec, track, t, angle, echo in zip(*(col.to_pylist() for col in parquet.columns)):
        if track not in ids.get(rec,()): continue
        t = round(t*S)
        if t in clicks[rec,track]:
            duplicates += 1
        else:
            clicks[rec,track][t] = angle
            if angle is None or not math.isfinite(angle): invalid += 1
    print(lander, 'records',len(recs),'tracks',sum(map(len,ids.values())), 'duplicates',duplicates,'bad bearings',invalid)
    return recs, ids, clicks

def tracks(rec, offset, db):
    out = {}
    _, ids, clicks = db
    for track in ids[rec]:
        valid = [(t-offset, math.radians(a)) for t,a in clicks[rec,track].items()
                if offset <= t < offset+ZERO and a is not None and math.isfinite(a)]
        if len(valid) < 12: continue
        sx, sy = sum(math.cos(a) for _,a in valid), sum(math.sin(a) for _,a in valid)
        if math.hypot(sx,sy) < .5*len(valid): continue
        out[track] = math.degrees(math.atan2(sy, sx)), sorted(t for t,a in valid)
    return out

def distance(a,b):
    return abs(math.remainder(a-b,360.))

def match(a,b):
    delta = sorted(x-y for x in a for y in b if -2000000 < x-y < 2000000)
    if len(delta) < 12: return
    starts = set(delta)
    peaks = {t:bisect_left(delta,t+30000)-bisect_left(delta,t) for t in starts}
    d = min(peaks, key=lambda x:(-peaks[x],x))
    if peaks[d] < 12 or any(v*2 > peaks[d] for x,v in peaks.items() if abs(x-d) > 100000):
        return
    i,j = 0,0
    hits = []
    while i < len(a) and j < len(b):
        gap = a[i] - b[j]
        if gap < d: i += 1
        elif gap >= d+30000: j += 1
        else:
            hits.append(a[i])
            i += 1
            j += 1
    if len(hits)>=12: return {t//10000000 for t in hits}

def links(left, right, shift):
    good = {}
    for i,(_,a) in left.items():
        for j,(_,b) in right.items():
            overlap = match(a, sorted((v+S*shift)%ZERO for v in b))
            if overlap:
                good[i,j] = overlap
    ca = Counter(i for i,j in good)
    cb = Counter(j for i,j in good)
    return [(i,j,hits) for (i,j),hits in good.items() if ca[i] == 1 and cb[j] == 1]

def pairs(x, limit):
    return {frozenset((i,j)) for i,j in combinations(x,2) if distance(x[i][0],x[j][0])>=limit}

def results():
    left, right = read(A), read(B)
    counts = defaultdict(list)
    for r in table(A, 'minutes'):
        if int(r['whale']) in left[1].get(r['recording'],()):
            counts[r['recording'],int(r['minute'])].append(int(r['clicks']))
    for ra,(start,end) in left[0].items():
        for t in range(start,end-59,60):
            rs = [k for k,(b,e) in right[0].items() if b<=t and t+60<=e]
            if len(rs)!=1: continue
            rb, = rs
            m = (t-start)//60
            rows = counts[ra,m]
            aa = tracks(ra, (t-start)*S, left)
            bb = tracks(rb, (t-right[0][rb][0])*S, right)
            date = datetime.fromtimestamp(t,timezone.utc).strftime('%Y%m%d')
            for shift in [0,20,-20]:
                aligned = links(aa,bb,shift) if min(len(aa),len(bb)) >= 2 else []
                for limit in ([15,10,30] if shift==0 else [15]):
                    pa = pairs(aa,limit)
                    pb = pairs(bb,limit)
                    best = max((len(h & k) for (i,j,h),(p,q,k) in combinations(aligned,2)
                                if {i,p}.issubset(aa) and frozenset((i,p)) in pa and frozenset((j,q)) in pb), default=-1)
                    res = [True,len(rows)>=2,sum(u>=12 for u in rows)>=2,bool(pa),bool(pb),
                           bool(pa and pb),best>=0,best>=3]
                    yield (limit, shift, date, ra, m, rb), tuple(int(v) for v in res)

rows = list(results())
def report(rows):
    return [sum(c) for c in zip(*[x[1] for x in rows])]
print('limit shift : all, A2rows, A2x12table, A, B, AB, pre-bin, success')
for lim,rot in [(15,0),(15,20),(15,-20),(10,0),(30,0)]:
    panel = [r for r in rows if r[0][:2]==(lim,rot)]
    total = report(panel)
    print(lim,rot, total)
    fractions = []
    for day in sorted({r[0][2] for r in panel}):
        daycount = report([r for r in panel if r[0][2]==day])
        if lim==15 and rot==0: print('   ',day,daycount)
        if daycount[3] and total[3] > daycount[3]:
            a,b = total[7]-daycount[7],total[3]-daycount[3]
            fractions.append((a/b, day, a,b))
    if fractions:
        print('  leave-one-day-out',min(fractions),max(fractions),'positive dates',len({r[0][2] for r in panel if r[1][-1]}))
# Post-score dependence check. IDs remain inside the input directory.
primary = [(key, counts) for key, counts in rows if key[:2] == (15, 0)]
for j in (0, 3, 7):
    print("recording pairs for column", j, len({(k[3], k[5]) for k, v in primary if v[j]}))
print("A candidates outside twelve-click table screen", sum(v[3] and not v[2] for k,v in primary))
