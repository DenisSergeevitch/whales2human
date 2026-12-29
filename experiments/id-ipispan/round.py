"""Audit printed spacing boundaries without exposing track keys."""
from collections import defaultdict
from decimal import Decimal as D
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path

OLD = Path(__file__).resolve().parents[1]/'recheck-company-identity-conflicts'
m = run_path(str(OLD/'analyze.py'))


def candidates(groups):
    peak, eligible, incompatible = {},set(),set()
    for g in groups:
        station,prefix = m['GROUPS'][g]
        heard = defaultdict(set)
        for row in m['rows'](f'aeon/{prefix}tracks.csv.gz'):
            if row['station_day'][:-8]==station and row['tilt']=='0':
                heard[row['recording']].add(int(row['whale']))
        for row in m['rows'](f'who/{g}-peaks.csv'):
            key = g,row['recording'],row['whale']
            x = m['peaks'][key]
            if x is not None:
                p = next(v.split('/')[0] for v in row['peaks'].split() if float(v.split('/')[0])==x)
                assert D(p).as_tuple().exponent==-3
                peak[key] = D(p)
        records = defaultdict(list)
        for key in m['tracks']:
            if key[0]==g:
                records[key[1]].append(key)
        company,alone = set(),set()
        for rec,keys in records.items():
            if len(keys)==len(heard[rec])==1:
                alone.update(keys)
            for x,y in combinations(sorted(keys),2):
                angle,overlap = m['geometry'](x,y)
                if angle>=15 and overlap>=60:
                    company.update((x,y))
                    incompatible.add((x,y))
        hours = {k:float(m['tracks'][k]['hour']) for k in (alone|company)&peak.keys()}
        for x in company & hours.keys():
            for y in alone & hours.keys():
                if x[1]!=y[1] and .2<abs(hours[x]-hours[y])<3:
                    eligible.add((x,y))
    return peak,eligible,incompatible


def undisputed(edges,bans):
    rows = defaultdict(set)
    for x,y in edges:
        rows[y].add(x)
    bad = set()
    for y,keys in rows.items():
        for x,z in combinations(sorted(keys),2):
            if (x,z) in bans:
                bad.update(((x,y),(z,y)))
    return edges-bad


def summarize(edges,peak):
    parts = list(m['components'](edges))
    for cutoff in (D('.100'),D('.200')):
        spans = []
        bad = []
        for part in parts:
            nodes = set().union(*part)
            span = max(map(peak.get,nodes))-min(map(peak.get,nodes))
            spans.append(span)
            if span>=cutoff:
                adj = m['graph'](part)
                paths = [(abs(peak[x]-peak[y]),len(m['path'](adj,x,y)))
                         for x,y in combinations(nodes,2) if abs(peak[x]-peak[y])>=cutoff]
                bad.append((span,min(n for s,n in paths),min(n for s,n in paths if s==span)))
        print('threshold components certain printed possible',cutoff,len(spans),
              sum(s-D('.001')>=cutoff for s in spans),len(bad),sum(s+D('.001')>=cutoff for s in spans))
        if bad:
            for label,values in zip(('span','shortest','extreme'),zip(*bad)):
                print(label,min(values),max(values))


if __name__ == '__main__':
    groups = sorted(set(m['GROUPS'])-{'2022'})
    m['load'](['2022'])
    raw,cases,_ = m['load'](groups)
    fixed = raw-set().union(*cases)
    peak,eligible,bans = candidates(groups)
    assert m['hashes']==json.loads((OLD/'summary.json').read_text())['inputs']
    assert raw=={(x,y) for x,y in eligible if abs(float(peak[x])-float(peak[y]))<.1}
    assert fixed==undisputed(raw,bans)
    gaps = {(x,y):abs(peak[x]-peak[y]) for x,y in eligible}
    decimal = {k for k,v in gaps.items() if v<D('.100')}
    exact = undisputed(decimal,bans)
    print('eligible boundary admitted_float',len(eligible),sum(v==D('.100') for v in gaps.values()),
          sum(gaps[k]==D('.100') for k in raw))
    for name,left,right in [('raw',raw,decimal),('fixed',fixed,exact)]:
        print(name,'float decimal lost added',len(left),len(right),len(left-right),len(right-left))
    print('fixed largest gap, possibly failing edges',max(gaps[k] for k in fixed),
          sum(gaps[k]+D('.001')>=D('.100') for k in fixed))
    summarize(fixed,peak)
    if fixed!=exact:
        print('decimal graph')
        summarize(exact,peak)
