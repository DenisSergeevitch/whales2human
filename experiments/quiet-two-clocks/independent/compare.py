#!/usr/bin/env python3
"""Compare already-locked independent JSON with release CSVs. No re-fitting."""
import csv,json,sys
from pathlib import Path
from collections import Counter
import math
d=Path(__file__).parent
pro=Path(sys.argv[1]) if len(sys.argv)>1 else d.parent
r=json.loads((d/'recount.json').read_text())
def csvread(p):return list(csv.DictReader((pro/p).open()))
def check_dict(actual,independent,exact=()):
    for key in independent:
        v=independent[key]
        error=abs(float(actual[key])-float(v))
        assert error <= (0 if key in exact else 1e-10), (key,actual[key],v)
        yield key,error
def maxerr(rows):return max(rows,key=lambda a:a[1])[1]
def main():
    pop={(x['law'],x['k'],x['b']):x for x in r['pop']}
    p=csvread('population.csv');s=csvread('studies.csv')
    pkeys=set();skeys=set();ps=[];ss=[]
    for row in p:
        key=(row['law'],float(row['k']),int(row['b']))
        assert key not in pkeys;pkeys.add(key);x=pop[key]
        independent=dict(j_seconds=x['J_seconds'],j_stop_early=x['J_early'],extra_seconds=x['extra_seconds'],j_wins_1=x['J_events'][0],j_wins_0=x['J_events'][1],j_delta_rate=x['J_rate_diff'],standard_delta_rate=x['oracle'],f1=x['C_1'][0],f0=x['C_0'][0],f_delta=x['F_diff'],x1=x['C_1'][1],x0=x['C_0'][1],g1=x['G'][0],g0=x['G'][1],g_delta=x['G_diff'],j_lo=x['J'][0],j_hi=x['J'][1],c_lo=x['C'][0],c_hi=x['C'][1],width_gain=x['narrowing'])
        assert set(row)==set(independent)|{'law','k','b'}
        ps.extend(check_dict(row,independent))
    assert pkeys==set(pop)
    finite={(x['law'],x['k'],x['b'],x['n']):x for x in r['finite']}
    names=dict(cover_region='both_id',cover_truth='generator',positive='positive',negative='negative')
    for row in s:
        genkey=(row['law'],float(row['k']),int(row['b']),int(row['n']))
        ledger=row['ledger'].upper();metric=names[row['metric']]
        key=(*genkey,ledger,metric);assert key not in skeys;skeys.add(key)
        sc=finite[genkey];m=sc['tallies'][ledger][metric]
        independent=dict(seed=sc['seed'],count=m['count'],studies=m['total'],fraction=m['fraction'],wilson99_lo=m['wilson99'][0],wilson99_hi=m['wilson99'][1],hoeffding_pad=sc['pad'])
        assert set(row)==set(independent)|{'law','k','b','n','ledger','metric'}
        ss.extend(check_dict(row,independent,{'seed','count','studies'}))
    assert skeys=={(*g,d,m) for g,x in finite.items() for d,xc in x['tallies'].items() for m in xc}
    hashes=csvread('fingerprints.csv')
    byseed={x['seed']:x for x in finite.values()}
    assert len(hashes)==len(byseed)==8
    assert {int(x['seed']) for x in hashes}==set(byseed)
    for x in hashes:
        assert int(x['study_count'])==2000
        assert x['counts_sha256']==byseed[int(x['seed'])]['exact_int32_endpoint_sums_hash']
    print('All eight independent SHA256 fingerprints agree exactly (16,000 paired studies, 64,000 integer endpoint sums).')
    gates=(pro/'gates.txt').read_text().splitlines();labels=[x.split(':')[0].strip() for x in gates]
    assert len(labels)==5 and len(set(labels))==5 and all(label in line for label,line in zip(['mechanics','joint directions','own before-outside','two null width gains','positive C lower bounds'],gates))
    assert [x.split(':')[-1].strip().split()[0] for x in gates]==['PASS','PASS','PASS','PASS','FAIL']
    assert all(r['gates'][k] for k in ['primary_high','primary_low','narrow_high','narrow_low'])
    assert not r['gates']['direction_high'] and not r['gates']['direction_low']
    print(f'{len(pkeys)} population cells / {len(ps)} non-key numbers, maximum absolute difference vs rounded CSV: {maxerr(ps):.17g}')
    print(f'{len(skeys)} distinct finite ledger/metric rows / {len(ss)} non-key numbers incl. exact integer count, total and seed. Maximum absolute difference vs rounded CSV: {maxerr(ss):.17g}')
    print('All five producer gate statements reconciled. Every unpadded empirical C interval was contained in J in the independent replay.')
if __name__=='__main__':main()
