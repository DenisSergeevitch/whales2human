"""Full binary enumeration and independent QR joined from #5652."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'norway-clock-decomp'))
import recount as qr


def gain(rows, flags, signs=None):
    if signs is None:
        signs = [z['direction'] for z in rows]
    values = {}
    for flag,sign,z in zip(flags, signs, rows, strict=True):
        p = z['p']['C']
        odds = p/(1-p)
        if flag:
            odds *= 2**sign
        q = odds/(1+odds)
        values.setdefault(z['b'],[]).append((p-z['y'])**2-(q-z['y'])**2)
    return mean(mean(v) for v in values.values())


def actual(rows, signs=None):
    return gain(rows, [v['sound']=='restart' for v in rows], signs)


def check_masks(ev, line, level=3):
    keys = [(z['b'],z['direction'],(z['row']['h'][1]>0)-(z['row']['h'][1]<0),
             z['row']['h'][4])[:level] for z in ev]
    needed = Counter(k for k,z in zip(keys,ev) if z['sound']=='restart')
    masks = [bits for bits in product((False,True),repeat=len(ev))
             if Counter(k for k,f in zip(keys,bits) if f)==needed]
    scores = [gain(ev,bits) for bits in masks]
    obs = actual(ev)
    got = dict(rows=len(ev), mutable=sum(any(bits) and not all(bits) for bits in zip(*masks)),
               masks=len(masks), ge=sum(x>=obs-1e-12 for x in scores), actual=obs,
               low=min(scores), mean=mean(scores), high=max(scores))
    want = dict(k.split('=') for k in line.split() if '=' in k)
    for k,v in got.items():
        assert abs(float(want[k])-v)<5.1e-10,(k,v,want[k])


def check(path):
    data,_ = qr.load_all_inputs(path)
    def rows(group, ms=0):
        return qr.scan_collect_group(data,group,dict(qr.PAIRS)[group],
                                     Fraction(ms,1000),ms==0)[1]
    pool = [r for g in qr.COMP_IDS for r in rows(g)]
    def at(ms):
        return qr.eval_with_qr(rows('241',ms),pool)

    txt = (HERE/'results.txt').read_text().splitlines()
    ref = at(0)
    for i,line in enumerate(txt):
        if line.startswith('shift '):
            ms = round(1000*float(line.split()[1][:-1]))
            check_masks(at(ms),txt[i+1])
        if line.startswith('nominal'):
            check_masks(ref,line,int(line.split()[1][-1]))
    blocks = [r['row']['issue_ms']//1800000 for r in ref]
    for k,block in enumerate(sorted(set(blocks)),1):
        keep = [r for r,x in zip(ref,blocks) if x!=block]
        check_masks(keep,next(l for l in txt if l.startswith(f'drop={k} ')))
    print('Independent join, QR and all binary masks agree on anchors and deletions')

    left, right = at(15000),at(15001)
    assert len(left)==13 and len(right)==14
    common = {z['key'] for z in left} & {z['key'] for z in right}
    assert len(common)==13
    lookup = {z['key']:z for z in left}
    same = [z for z in right if z['key'] in common]
    assert all(lookup[z['key']]['sound']==z['sound'] and
               lookup[z['key']]['y']==z['y'] for z in same)
    assert sum(lookup[z['key']]['direction']!=z['direction'] for z in same)==1
    assert sum(lookup[z['key']]['row']['a_depth_row']!=z['row']['a_depth_row']
               for z in same)==4
    alt = actual(same,[lookup[z['key']]['direction'] for z in same])
    for g,v in zip([actual(left),actual(right),actual(same),alt],
                   [.020099340,-.017657403,-.020267142,.024129118]):
        assert abs(g-v)<5.1e-10
    print('Both adjacent settings and the common-issue diagnostic agree')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    check(Path(sys.argv[1]))
