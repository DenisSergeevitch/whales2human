"""Audit the order and timing ledgers and exercise boundary cases."""
from collections import Counter
import csv
from itertools import permutations
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from coordination import runs, windows, difference


def test_windows():
    orders = sorted(set(permutations([1,1,2,2,3,3])))
    labels = np.array(orders)
    t = np.tile(np.arange(6)*1_000_000,(len(orders),1))
    rec,n = np.ones_like(t),np.full_like(t,4)
    ok,repeat,close = windows(t,labels,rec,n)
    assert (ok.sum(),repeat.sum(),close.sum())==(90,6,6)
    assert set(map(tuple,labels[repeat[:,0]]))=={p+p for p in permutations([1,2,3])}
    assert runs(np.array([1,1,1,0,0,1,0,0,0,0,0,1]))==(2,8)
    assert difference((.1,.2,.3),(.4,.1,.2,.3))==0
    seq = np.array([[1,2,3,1,2,3,1]])
    steady = np.ones_like(seq)
    assert windows(np.arange(7)[None,:],seq,steady,4*steady)[1].all()
    for times in ([0,0,1,2,3,4,5],[0,1,2,3,4,5,5],[0,1,2,2,4,5,6]):
        assert not windows(np.array([times]),seq,steady,4*steady)[0].any()
    assert not windows(np.arange(7)[None,:],seq,seq,4*steady)[0].any()


def audit(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    cases = read('motifs')
    a = [r for r in cases if r['source']=='S19A']
    assert len(a)==49 and len(cases)==104
    assert all(int(r['overlap_pairs'])>=1 for r in a)
    assert len(set(i for r in a for i in r['lines'].split()))==138
    assert Counter(r['tag'] for r in a)=={'sw061b':44,'sw078a':5}
    assert sum(int(r['close']) for r in a)==13
    assert sum(int(r['click_conflict']) for r in a)==21
    assert all(r['ipi_pass']=='0' for r in a if r['close']=='1')
    assert [sum(float(r['order_margin_m'])>m for r in a) for m in (15,75,300)]==[49,42,15]
    def keys(source):
        return {(r['tag'],r['roles'],r['starts_s']) for r in cases if r['source']==source}
    assert keys('S19A')<keys('S01')
    other = [r for r in read('receivers') if r['match']=='1']
    assert len(other)==5 and all(r['tag']=='c' for r in other)
    assert sum(len(r['gap_changes_ms'].split()) for r in other)==21
    assert all(float(v)>0 for r in other for v in r['gap_changes_ms'].split())
    controls = {(r['tag'],r['control'],r['statistic']):r for r in read('controls')}
    for tag in ('sw061b','sw078a'):
        control=controls[tag,'pace','repeat']
        assert int(control['lo']) <= int(control['observed']) <= int(control['hi'])
        assert float(control['tail']) > .05
    print('Passed order, boundary, overlap, pace and receiver checks')


if __name__=='__main__':
    test_windows()
    audit(Path(sys.argv[1]))
