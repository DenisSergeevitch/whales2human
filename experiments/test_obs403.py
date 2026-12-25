"""Synthetic edges, plus an independent decimal recount of the derived tables."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obs403 import evidence, parts, length, DIALOGUE, sr, HERE, INDEX
from obs403_bounds import cells
from obs403_views import unique


def test_edges():
    ok = {k:[(1, 8), (8, 15)] for k in ('samples','quality','review')}
    assert evidence(6, 9, ok)['certified']
    assert not evidence(6, 9, {})['certified']
    for key in ok:
        assert not evidence(6, 9, dict(ok, **{key:[(1, 9)]}))['certified']
    for k in ('dropout','poor','unreviewed','ends'):
        assert not evidence(6, 9, dict(ok, **{k:[9] if k=='ends' else [(9,10)]}))['certified']
    assert evidence(6, 9, dict(ok, poor=[(2,6)]))['certified']
    assert length([(1,4),(2,4),(4,6)]) == 5
    assert list(parts(0,3,[(0,1,1),(2,5,2)]))[1] == (1,2,[])
    rs = [dict(tag='A',rec='r',t=i,end=i+3,cue=i) for i in [0,1,4]]
    assert [set(c[-1]) for c in cells(rs)] == [{0},{0,1},{1},{4}]
    assert unique([(1,2),(1,3),(2,3),(3,5)]) == {3:5}


def read(path):
    with path.open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def mh(rs, yes):
    num, den = 0, 0
    for tag in set(r['tag'] for r in rs):
        hi, lo = [[r['cue'] for r in rs if r['tag']==tag and r['arm']==a] for a in 'HL']
        a,b = len(hi),len(lo)
        num += Fraction(b*len(yes.intersection(hi))-a*len(yes.intersection(lo)),a+b)
        den += Fraction(a*b,a+b)
    return float(num/den)


def verify(root, out):
    s19 = dict(enumerate(read(root/sr.S19A),2))
    s01 = read(root/DIALOGUE)
    by_rec = defaultdict(list)
    for i,r in s19.items():
        by_rec[r['REC']].append((i,D(r['TsTo']),r['Focal']))
    rows = read(out/'windows.csv')
    assert len(rows) == len(set(r['cue'] for r in rows)) == 272
    for r in rows:
        x = s19[int(r['cue'])]
        t = D(x['TsTo']) + sum(D(x['ICI'+str(i)]) for i in range(1,int(x['nClicks'])))
        assert abs(t-D(r['t'])) < D('1e-9')
        lo,hi = D(r['t']),D(r['end'])
        assert hi-lo==3
        marked = [str(i) for i,u,f in by_rec[x['REC']] if lo<u<=hi and f=='1.0']
        later = [i for i,u,f in by_rec[x['REC']] if hi<u<=hi+30]
        assert r['y']==('1' if marked else '0' if later else 'U')
        assert marked==r['focal'].split()
        assert {s['REC'] for s in s01 if s['REC'].startswith(r['tag'])
                and D(s['TsTo'])==D(x['TsTo'])} == {r['section']}
        assert r['S01_status']==r['y'] and r['certified']=='0'
    assert Counter(r['y'] for r in rows)=={'0':162,'1':105,'U':5}
    assert sum(r['after_buffer']=='1' for r in rows) == 11
    assert len({r['section'] for r in rows}) == 36
    # Independent endpoint sweep on the 47-file table. Count a time only once.
    files = read(HERE/INDEX)
    total = D(0)
    hit = []
    for r in rows:
        if r['y']!='0':
            continue
        a,b = D(r['t']),D(r['end'])
        points = Counter()
        for z in files:
            if 'sw'+z['tag']!=r['tag']:
                continue
            u,v = max(a,D(z['start_s'])),min(b,D(z['end_s']))
            if u<v:
                points[u]+=1
                points[v]-=1
        depth, width, prev = 0,D(0),a
        for t in sorted(points):
            if depth:
                width += t-prev
            depth += points[t]
            prev = t
        assert width==D(r['indexed_s']) and width < 3
        if width:
            hit.append(int(r['cue']))
        total += width
    assert total==D('2.4104312') and sorted(hit)==[74,203,212]
    assert not any(int(r['nominal_full']) for r in rows)
    pairs = read(out/'paired_onsets.csv')
    assert len(pairs)==549 and sum(bool(r['strict_row']) for r in pairs)==398
    assert sum(bool(r['near_rows']) for r in pairs)==532
    unsupported = read(out/'paired_targets.csv')
    assert len({r['cue'] for r in unsupported})==41 and not any(int(r['bracket']) for r in unsupported)
    # Rebuild both arm extremes, all hypothetical event sets and the sign test.
    for result in read(out/'mh.csv'):
        group = result['sample']
        rs = [r for r in rows if group=='all' or (r['y']!='U' and
              (group=='published' or r['after_buffer']!='1'))]
        known = {r['cue'] for r in rs if r['y']=='1'}
        for arm,key in [('L','mh_min'), ('H','mh_max')]:
            extra = {r['cue'] for r in rs if r['arm']==arm}
            assert abs(mh(rs,known|extra)-float(result[key]))<1e-12
        added = set()
        for w in read(out/'witness.csv'):
            if w['sample']!=group:
                continue
            t = D(w['example_s'])
            changed = {r['cue'] for r in rs if r['tag']==w['tag'] and D(r['t'])<t<=D(r['end'])}
            assert changed==set(w['changed_unresolved'].split()) and not added.intersection(changed)
            assert mh(rs,known|added)<0
            added |= changed
        assert mh(rs,known|added)>=0
        priorities = [r for r in read(out/'priority.csv') if r['sample']==group]
        high = {r['cue'] for r in rs if r['arm']=='H' and r['y']!='1'}
        for step in priorities:
            high.remove(step['cue'])
            assert abs(mh(rs,known|high)-float(step['ceiling_if_all_pass']))<1e-12
        assert not high
    print('Decimal recount, onset sharing, clips, paired support, MH and priorities passed')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    test_edges()
    print('Synthetic coverage and boundary tests passed')
    if len(sys.argv)>1:
        verify(Path(sys.argv[1]),Path(sys.argv[2]))
