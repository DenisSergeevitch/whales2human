"""Descriptive selection and missing-sham sensitivity; no recipient-identity claim."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

BLOB = '31cada600acc2dfb33a0ee170ddeb39fe3980ef8'
SCALE = 100000
DAYS = ('sw18_140','sw19_241','sw03_253','sw19_255','sw19_259','pm13_061')
REASONS = {'A-history','B-history','B-rapid','A-rapid','missing'}

def f(x):
    return None if x is None else round(float(x), 9)

def mean_int(xs):
    return Fraction(sum(xs), SCALE * len(xs)) if xs else None

def subset(rows):
    return dict(n=len(rows), wins=sum(r['gain']>0 for r in rows),
                ties=sum(r['gain']==0 for r in rows),
                losses=sum(r['gain']<0 for r in rows),
                mean=f(mean_int([r['gain'] for r in rows])))

def summarize(rows):
    eligible = [r for r in rows if r['real']=='ok']
    paired = [r for r in eligible if r['sham']=='ok']
    unpaired = [r for r in eligible if r['sham']!='ok']
    n,m,u = len(eligible),len(paired),len(unpaired)
    p = mean_int([r['gain'] for r in paired])
    q = mean_int([r['gain'] for r in unpaired])
    h = mean_int([r['sham_gain'] for r in paired])
    result = dict(total=len(rows), real_status=dict(sorted(Counter(r['real'] for r in rows).items())),
                  all=subset(eligible), paired=subset(paired), unpaired=subset(unpaired),
                  paired_earlier=f(h), paired_contrast=f(p-h) if m else None,
                  selection_D=f(q-p) if m and u else None,
                  missing_by_reason={reason:subset([r for r in unpaired if r['sham']==reason])
                                     for reason in sorted(REASONS)})
    if m and u:
        R = Fraction(sum(r['gain'] for r in eligible), SCALE)
        H = Fraction(sum(r['sham_gain'] for r in paired), SCALE)
        C = lambda value: (R-H-u*value)/n
        tip = (R-H)/u
        low, high = max(-30,h-1), min(30,h+1)
        result['sensitivity'] = dict(zero_tip=f(tip), plus1_tip=f(tip-Fraction(n,u)),
             difference_from_matched_to_zero=f(tip-h),
             difference_from_matched_to_plus1=f(tip-Fraction(n,u)-h),
             full_range=[f(C(Fraction(30))),f(C(Fraction(-30)))],
             matched_mean_assumption=f(C(h)), band=[f(C(high)),f(C(low))],
             negative_through_band=C(low)<0)
    else:
        result['sensitivity']=None
    return result

def load(path):
    raw=Path(path).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==BLOB, 'wrong case table'
    rows = list(csv.DictReader(raw.decode('ascii').splitlines()))
    seen=set()
    groups=defaultdict(list)
    for r in rows:
        key=(r['tag'],r['pair'],int(r['run']))
        assert key not in seen
        seen.add(key)
        assert r['tag'][-1] in r['pair'] and len(r['pair'])==2
        d=r['tag'][:-1]
        assert d in DAYS
        if r['real']=='ok':
            for k in ('base','cue','gain'): r[k]=int(r[k])
            assert r['gain']==r['base']-r['cue']
            assert abs(r['gain'])<=30*SCALE
            if r['sham']=='ok':
                r['sham_gain']=int(r['sham_gain'])
                assert abs(r['sham_gain'])<=30*SCALE
            else:
                assert r['sham'] in REASONS and r['sham_gain']==''
        else:
            assert r['sham']=='' and all(r[k]=='' for k in ('base','cue','gain','sham_gain'))
        groups[d].append(r)
    assert set(groups)==set(DAYS)
    return groups

def main(path):
    groups=load(path)
    out={}
    for d in DAYS:
        rows=groups[d]
        s=summarize(rows)
        dirs=sorted(set((r['pair'],r['tag']) for r in rows))
        s['directions']={pair+':'+tag:summarize([r for r in rows if (r['pair'],r['tag'])==(pair,tag)])
                         for pair,tag in dirs}
        out[d]=s
    d=[out[k]['selection_D'] for k in DAYS[:2]]
    out['primary']={'selection_equal_date_mean':round(sum(d)/2,9) if None not in d else None,
                    'leave_one_date_range':sorted(d) if None not in d else None,
                    'directional_pass':all(x is not None and x>0 for x in d),
                    'practical_pass':all(x is not None and x>=1 for x in d)}
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':
    main(sys.argv[1])
