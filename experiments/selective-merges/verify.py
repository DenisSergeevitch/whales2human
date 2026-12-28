"""Separate implementation of the catalogue, bounds and partition test."""
from collections import Counter, defaultdict
from bisect import bisect_left,bisect_right
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from math import log, inf
import csv
import sys
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location


spec = spec_from_file_location('coverage',Path(__file__).with_name('coverage.py'))
coverage = module_from_spec(spec)
spec.loader.exec_module(coverage)


@dataclass
class Entry:
    d: int
    rec: str
    x: tuple
    components: frozenset
    who: str

    def gaps(self):
        return [v-u for u,v in zip(self.x,self.x[1:])]

    def sharp(self):
        return self.eligible() and self.x[2]-self.x[0]>6*(self.x[3]-self.x[2])

    def eligible(self):
        if len(self.x)<4:
            return False
        a,b,c = self.gaps()[:3]
        return a>=2200000 and b>=2200000 and 150000<=c<1600000

    def donor(self):
        return len(self.x)<7 or not self.eligible()


def records(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)


def read(path,pairs,name):
    graph = defaultdict(set)
    remove = set()
    for r in records(pairs):
        if r['table']==name:
            i,j = int(r['line']),int(r['other_line'])
            graph[i].add(j)
            graph[j].add(i)
            remove.add(int(r['click_twice']) if r['click_twice'] else max(i,j))
    def component(v):
        seen,stack = {v},[v]
        while stack:
            a = stack.pop()
            for b in graph[a]-seen:
                stack.append(b)
                seen.add(b)
        return frozenset([min(seen)])
    grouped = defaultdict(list)
    old,new = [],[]
    for idx,r in enumerate(records(path),2):
        rec = r['REC'].strip()
        n = int(float(r['nClicks']))
        day = int(rec[2:5])
        if n<2 or day not in coverage.dates:
            continue
        stamps = [r['TsTo']]+[r.get('ICI%d'%k,'') for k in range(1,n)]
        if any(s.strip() in ('','NA','#N/A') for s in stamps):
            continue
        vals = [int((Decimal(s)*10**7).to_integral_value()) for s in stamps]
        if min(vals[1:])<=0:
            continue
        times = tuple(sum(vals[:k]) for k in range(1,n+1))
        v = Entry(day,rec,times,component(idx),r['Whale'].strip())
        grouped[rec].append(v)
        if idx not in remove:
            new.append(v)
        if len(times)>=4 and not any(u.d==day and u.rec[:6]!=rec[:6] and len(u.x)==n and
            max(abs(a-b) for a,b in zip(u.gaps(),v.gaps()))<20000 for u in old):
            old.append(v)
    all_mergers,filtered = [],[]
    for items in grouped.values():
        sub = sorted([u for u in items if u.donor()],key=lambda u:u.x[0])
        for a,b in combinations(sub,2):
            if a.who==b.who or b.x[0]>=a.x[-1]+3000000 or not a.who or not b.who:
                continue
            z = Entry(a.d,a.rec,tuple(sorted(a.x+b.x)),a.components|b.components,'')
            if len(z.x)>=7 and z.sharp() and min(z.gaps()[:6])>=150000:
                all_mergers.append(z)
                if not any(t.d==z.d and max(abs(i-j) for i,j in zip(t.gaps(),z.gaps()))<20000
                           for t in filtered):
                    filtered.append(z)
    def cases(rows):
        return ([r for r in rows if not r.donor() and r.sharp()],
                [r for r in rows if not r.donor() and not r.sharp()])
    if name=='dialogues':
        assert cases(old)==cases(new)
    return sum(grouped.values(),[]),cases(new),all_mergers,filtered


def pairwise(items,mode='actual'):
    d = [[inf for _ in items] for _ in items]
    for i,j in combinations(range(len(items)),2):
        a,b = items[i],items[j]
        if mode!='free':
            if a.d==b.d and (a.rec[:6]!=b.rec[:6] or abs(a.x[0]-b.x[0])<3000000000):
                continue
            if mode=='exclusive' and a.components&b.components:
                continue
        d[i][j] = d[j][i] = max(Fraction(x,y) if x>=y else Fraction(y,x)
            for x,y in zip(a.gaps()[3:6],b.gaps()[3:6]))
    return d


def product(seq,n):
    z = sorted(seq)
    return z[n//2]*z[n-1-n//2]


def interval_bounds(target,candidates):
    n = len(target)
    observed = product(map(min,pairwise(target)),n)
    print(n,len(candidates),'observed and two lower bounds',*(f'{log(x)/2:.8f}' for x in
          [observed,product(map(min,pairwise(candidates,'free')),n),
                    product(map(min,pairwise(candidates,'exclusive')),n)]))
    return observed


def exclude_smaller(target,candidates,goal,minimums):
    # Enumerate sets of original rows, without searching donor subsets.
    # Competing selected rows can only have worse nearest ratios than
    # when all eligible candidate rows are available simultaneously.
    n = len(target)
    pool = target+candidates
    d = pairwise(pool,'exclusive')
    graph = [sorted((value,j) for j,value in enumerate(row) if value<=goal) for row in d]
    def best(i,allowed):
        return next((v for v,j in graph[i] if j in allowed),inf)

    def verify(group,limit):
        originals,mergers = defaultdict(list),defaultdict(list)
        for i,v in enumerate(pool):
            a = originals if i<n else mergers
            a[group(v)].append(i)
        keys = sorted(originals)
        base = {k:max(0,len(originals[k])-len(mergers[k])) for k in keys}
        checked = 0

        def test(indices):
            nonlocal checked
            checked += 1
            by_key = Counter(group(pool[j]) for j in indices)
            left = {k:len(originals[k])-by_key[k] for k in keys}
            allowed = set(indices)
            for k in keys:
                if left[k]:
                    allowed.update(mergers[k])
            lower = [best(i,allowed) for i in indices]
            for k in keys:
                if left[k]:
                    nearest = sorted(best(i,allowed) for i in mergers[k])
                    lower.extend(nearest[:left[k]])
            assert len(lower)==n
            assert product(lower,n)>goal

        def walk(idx,budget,take):
            if budget<0:
                return
            if idx==len(keys):
                test(take)
                return
            k = keys[idx]
            for added in range(min(budget,len(originals[k])-base[k])+1):
                for part in combinations(originals[k],base[k]+added):
                    walk(idx+1,budget-added,take+part)
        walk(0,limit-1-sum(base.values()),())
        return checked
    rules = [lambda x:0,lambda x:x.d,lambda x:(x.d,len(x.x)==7),lambda x:(x.d,len(x.x))]
    print('strictly smaller original sets tested',
          *[verify(g,k) for g,k in zip(rules,minimums,strict=True)])


class Index:
    """Filter donors by intersecting bitsets of admissible single gaps."""
    def __init__(self,rows):
        self.all = (1<<len(rows))-1
        self.days = defaultdict(int)
        self.lengths = defaultdict(int)
        self.own = defaultdict(int)
        self.group = []
        self.short = 0
        by_position = [[] for _ in range(6)]
        for i,r in enumerate(rows):
            self.days[r.d] |= 1<<i
            self.lengths[len(r.x)] |= 1<<i
            self.own[r.components] |= 1<<i
            self.group.append(r.components)
            if r.donor():
                self.short |= 1<<i
            for j,gap in enumerate(r.gaps()[:6]):
                by_position[j].append((gap,i))
        self.ordered = []
        for position in by_position:
            values = []
            bits = [0]
            for gap,i in sorted(position):
                values.append(gap)
                bits.append(bits[-1] | 1<<i)
            self.ordered.append((values,bits))

    def fit(self,marks,f,choices,strict):
        if strict:
            choices &= self.lengths[len(marks)]
        for k in range(len(marks)-1):
            values,bits = self.ordered[k]
            t = marks[k+1]-marks[k]
            i = bisect_left(values,(t*100+f-1)//f)
            j = bisect_right(values,t*f//100)
            choices &= bits[j]^bits[i]
            if choices==0:
                break
        return choices

    def two(self,r,f,strict=False):
        if strict and len(r.x)!=7:
            return False
        for mask in range(1,63):
            left = [r.x[i] for i in range(6) if (mask>>i)&1]
            right = [r.x[i] for i in range(6) if (mask>>i)&1==0]+[r.x[6]]
            if len(left)<2 or len(right)<2:
                continue
            usable = self.short & ~self.days[r.d]
            a = self.fit(left,f,usable,strict)
            if a:
                b = self.fit(right,f,usable,strict)
                if b:
                    same = self.own[self.group[a.bit_length()-1]]
                    if (a|b)&~same:
                        return True
        return False

    def tally(self,rows):
        totals = []
        for factor in (100,102,105,110,115,120):
            totals.append(sum(self.two(r,factor) for r in rows))
        strict = sum(self.two(r,105,True) for r in rows)
        miss = sum(any(self.fit(r.x[:j]+r.x[j+1:7],105,self.short&~self.days[r.d],False)
                       for j in range(7)) for r in rows)
        one = sum(bool(self.fit(r.x[:7],105,self.all&~self.days[r.d],False)) for r in rows)
        print('two',totals,'strict/missing/whole at 1.05',strict,miss,one)
        return totals[2]


def main():
    for path,table in zip(sys.argv[1:3],('dialogues','S19A'),strict=True):
        records,(sharp,mild),all_mergers,filtered = read(path,sys.argv[3],table)
        for omit in (None,coverage.affected):
            def strip(rows):
                return [v for v in rows if v.d!=omit]
            print(table,'drop affected date',bool(omit))
            focus = strip(sharp)
            observed = interval_bounds(focus,strip(filtered))
            interval_bounds(focus,strip(all_mergers))
            numbers = {30:(4,4,14,25),29:(4,4,13,23),12:(5,5,10,12)}
            exclude_smaller(focus,strip(all_mergers),observed,numbers[len(focus)])
            finder = Index(strip(records))
            counts = [finder.tally(r) for r in (focus,strip(mild),strip(filtered))]
            assert counts=={30:[20,12,57],29:[20,13,55],12:[3,5,26]}[len(focus)]
    print('independent counting and lower-bound checks passed')


if __name__=='__main__':
    main()
