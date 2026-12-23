"""Can timing columns in S299R be reconstructed with an incoming interval?"""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path
from statistics import median
import sys


NS = 10**9
RATE = 120000


def ns(s):
    return round(Decimal(s)*NS)


def verify(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path.name)


def load(a,b):
    verify(a,'6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d')
    verify(b,'266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2')
    rows,seen = defaultdict(list),set()
    counts,grid,tagrows = Counter(),Counter(),Counter()
    firsts = []
    example = None
    with a.open(newline='') as f:
        for raw in csv.DictReader(f):
            counts['all']+=1
            tag = raw['ind']
            keys = ['ClickN','ICI_first','ICI_med']
            if any(raw[k] in ('','NA') for k in keys) or int(raw['ClickN'])<2:
                counts['missing or sparse']+=1
                continue
            n = int(raw['ClickN'])
            first,mid = [Decimal(raw[k]) for k in keys[1:]]
            year = tag[:4]
            if year=='sw16':
                firsts.append(first)
            f0,m0 = first*RATE,mid*(2*RATE)
            if abs(f0-round(f0))>=Decimal('0.00001') or abs(m0-round(m0))>=Decimal('0.00001'):
                raise ValueError('Unexpected grid')
            grid[year,n%2,round(m0)%2]+=1
            if year=='sw17' and not n%2 and round(m0)%2 and example is None:
                example = (raw[''],tag,n,first,mid,m0)
            start,dur = ns(raw['sfromtot']),ns(raw['duration'])
            if start<0 or dur<=0:
                counts['bounds']+=1
                continue
            key = (tag,start,dur,raw['label'],n,first,mid)
            if key in seen:
                counts['repeat']+=1
                continue
            seen.add(key)
            rows[tag].append((int(raw['']),*key[1:]))
    rates = [100,200,500,1000,2000,4000,8000,10000,12000,15000,16000,20000,
             24000,30000,32000,40000,48000,60000,96000,120000,192000]
    def misses(rate):
        return sum(abs(t*rate-round(t*rate))>=Decimal('0.00001') for t in firsts)
    print('rate',min(rates,key=misses),len(firsts))
    print('grid',sorted(grid.items()))
    print('example',*example)
    print('rows',dict(counts),len(seen))
    by_tag = {k.encode():k for k in rows}
    times = defaultdict(set)
    with b.open('rb') as f:
        next(f)
        for line in f:
            _,t,animal,_ = line.split()
            tag = by_tag.get(animal.strip(b'"'))
            if tag:
                times[tag].add(ns(t.decode()))
                tagrows[tag]+=1
    for tag,v in sorted(rows.items()):
        print('support',tag,len(v),tagrows[tag],len(times[tag]))
        if times[tag]:
            yield tag,v,sorted(times[tag])


def report(mode,group,values):
    for tol in (1,.1,120):
        hits = [sum(d<=tol for d in col) for col in zip(*values)]
        print('score',mode,group,tol,len(values),*hits)


def run(a,b):
    data = list(load(a,b))
    for mode,pad,move in [('closed',0,0),('padded',NS//10,0),
                          ('half-open',0,0),('shift',0,5*NS)]:
        tables,counts = defaultdict(list),defaultdict(Counter)
        by_tag = defaultdict(list)
        # Added diagnostics after the joint score: which field disagreed,
        # and did the five-second shift actually change the selected times?
        fields = Counter()
        edges = Counter()
        for tag,rows,z in data:
            day = tag[:8]
            for row,s,d,kind,n,first,mid in rows:
                i = bisect_left(z,s+move-pad)
                j = (bisect_left if mode=='half-open' else bisect_right)(z,s+d+move+pad)
                if j-i!=n:
                    counts[day]['more' if j-i>n else 'fewer']+=1
                    continue
                if not i or j==len(z):
                    counts[day]['edge']+=1
                    continue
                counts[day]['match']+=1
                gaps = [y-x for x,y in pairwise(z[i-1:j+1])]
                def err(v):
                    delta = max(abs(Decimal(v[0])/NS-first),abs(Decimal(median(v))/NS-mid))
                    return float(delta*RATE)
                scores = err(gaps[:-1]),err(gaps[1:-1]),err(gaps[1:])
                unchanged = (i==bisect_left(z,s) and j==bisect_right(z,s+d))
                if mode=='shift':
                    tables['same' if unchanged else 'changed'].append(scores)
                if mode=='closed':
                    terms = (abs(Decimal(gaps[1])/NS-first)*RATE<=1,
                             abs(Decimal(median(gaps[1:-1]))/NS-mid)*RATE<=1,
                             abs(Decimal(median(gaps[1:]))/NS-mid)*RATE<=1)
                    fields[terms]+=1
                    # A median can ignore the exact value of the final gap.
                    low = err(gaps[1:-1]+[0])<=1
                    high = err(gaps[1:-1]+[max(gaps[1:-1])+10*NS])<=1
                    edges[scores[2]<=1,low,high]+=1
                    if tag=='sw16_126a' and row in (43100,66100):
                        print('locator',row,n,first,mid,gaps[1],gaps[-1],
                              median(gaps[1:-1]),median(gaps[1:]),z[j]-(s+d))
                by_tag[tag].append(scores)
                for k in ('all',day,kind,day+'-'+kind,tag):
                    tables[k].append(scores)
                if kind=='RC' and n>=5 and n*NS<=5*d:
                    tables['RC5'].append(scores)
                    tables[day+'-RC5'].append(scores)
                if mode=='closed':
                    print('case',tag,row,n,kind,*[int(x<=1) for x in scores])
        for day,c in sorted(counts.items()):
            print('counts',mode,day,dict(c))
        for group,values in sorted(tables.items()):
            report(mode,group,values)
        if mode=='closed':
            print('fields',sorted(fields.items()))
            print('replacement',sorted(edges.items()))
            for skip in sorted(by_tag):
                v = [item for tag in by_tag if tag!=skip for item in by_tag[tag]]
                report(mode,'omit-'+skip,v)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
