"""Independent audit of the turn forecast in dialogue-unit-plan.md.

Python 3.12 + NumPy. Supply unmodified S01 and S19A, in that order.
Output contains source locators and is intended for local comparison only.
"""
from collections import Counter, defaultdict, namedtuple
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, groupby, product
import json
from pathlib import Path
import sys

import numpy as np

DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATE = 'sw091b sw097a sw100b sw115b sw133b sw134a sw103a'.split()
CUT = {'sw061b':26830, 'sw078a':35600, 'sw085a':34260, 'sw090b':32485,
       'sw106a':30655, 'sw106b':32175, 'sw114b':23390, 'sw119a':33470, 'sw119b':31620}
CHECKS = ('1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
          '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
Call = namedtuple('Call', 'rec t line who gaps tempo')
Trial = namedtuple('Trial', 'rec lines role gap past a b y')
HALF = D('0.500')


def read(s01, s19):
    rows, excluded = [], set()
    voices = defaultdict(list)
    for n, path in enumerate((Path(s01), Path(s19))):
        if sha256(path.read_bytes()).hexdigest() != CHECKS[n]:
            raise ValueError('Unexpected input file')
        with path.open(newline='', encoding='utf-8-sig') as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                rec = row['REC']
                tag = rec[:6]
                if n and tag != 'sw103a':
                    continue
                onset, role, size = D(row['TsTo']), int(row['Whale']), int(row['nClicks'])
                gaps = tuple(D(row['ICI%d' % j]) for j in range(1, size))
                # All rows in the selected source tables should satisfy these tests.
                if not (size > 0 and onset >= 0 and all(g > 0 for g in gaps)):
                    raise ValueError('Invalid source row %d' % i)
                early = sum(d <= HALF for d in accumulate(gaps))
                c = Call(rec, onset, i, role, gaps, min(early // 2, 2))
                if tag in DEV + LATE:
                    rows.append(c)
                if tag in CUT and onset + sum(gaps) >= CUT[tag] - 30:
                    excluded.add(c)
                elif role == 1:
                    voices[rec[:5], size].append(c)

    for same_day_count in voices.values():
        for c in same_day_count:
            for d in same_day_count:
                if c.rec[:6] != d.rec[:6] and all(abs(x-y) < D('.002') for x,y in zip(c.gaps, d.gaps)):
                    excluded.add(c)
                    break
    tied = Counter((c.rec, c.t) for c in rows)
    excluded.update(c for c in rows if tied[c.rec,c.t] > 1)
    return sorted(rows), excluded


def examples(data, exclude):
    for rec, group in groupby(data, key=lambda x:x.rec):
        calls = list(group)
        for j in range(len(calls)-2):
            a,b,c = calls[j:j+3]
            if exclude.intersection((a,b,c)):
                continue
            if a.who == b.who or 1 not in (a.who,b.who) or c.who not in (a.who,b.who):
                continue
            if not (0 < b.t - a.t <= 4 and HALF < c.t - b.t <= HALF+4):
                continue
            recent = Counter(x.who for x in calls[:j] if x not in exclude and a.t-8 <= x.t < a.t)
            count = [recent.pop(a.who,0), recent.pop(b.who,0), recent.total()]
            yield Trial(rec, [a.line,b.line,c.line], int(a.who == 1), float(b.t-a.t),
                        [min(4,v)/4 for v in count], a.tempo,b.tempo,int(c.who == a.who))


def disjoint(rows):
    used = set()
    for x in rows:
        keys = {(x.rec,i) for i in x.lines}
        if keys.isdisjoint(used):
            yield x
            used |= keys


def flexibility(rows):
    # Given all three two-way margins there is one integer degree of freedom.
    # Reconstruct all eight cells for every possible value of cell [0,0,0].
    tabs = defaultdict(lambda:np.zeros((2,2,2), int))
    for r in rows:
        tabs[r.rec,r.role][int(r.a == 2), int(r.b == 2), r.y] += 1
    counts = Counter()
    for m in tabs.values():
        ab, ay, by = m.sum(2), m.sum(1), m.sum(0)
        possible = 0
        for n in range(int(ab[0,0])+1):
            u = np.zeros_like(m)
            u[0,0,0] = n
            u[0,1,0] = ay[0,0] - n
            u[1,0,0] = by[0,0] - n
            u[1,1,0] = by[1,0] - u[0,1,0]
            u[:,:,1] = ab - u[:,:,0]
            possible += int(u.min() >= 0)
        assert possible > 0
        counts[possible] += 1
    return dict(groups=len(tabs), flexible=len(tabs)-counts[1], multiplicities=dict(counts))


def matrices(rows):
    # Orthonormal contrasts of a three-level factor. Their inner products are
    # 1(equal)-1/3. Each role order receives a dedicated sqrt(2)-scaled block
    # instead of coding pooled and signed copies. This keeps the penalty fixed.
    basis = np.array([[1,-1,0],[1,1,-2]],float).T / np.sqrt([2,6])
    order = np.array([r.role for r in rows])
    base = np.array([[1,r.role,r.gap/4,(r.gap/4)**2,*r.past] for r in rows])
    a = basis[[r.a for r in rows]]
    b = basis[[r.b for r in rows]]
    def split(z):
        return np.sqrt(2) * np.hstack([z*order[:,None],z*(1-order[:,None])])
    separate = np.column_stack([base,split(a),split(b)])
    def combine(a1):
        return np.column_stack([separate, split(np.einsum('ij,ik->ijk',a1,b).reshape(len(rows),4))])
    k = defaultdict(list)
    for i,r in enumerate(rows):
        k[r.rec,r.role].append(i)
    shifted = a.copy()
    for ii in k.values():
        shifted[ii] = a[np.roll(ii,1)]
    return {'separate':separate,'joint':combine(a),'decoy':combine(shifted),
            'context':base, 'A':np.column_stack([base,split(a)]),
            'B':np.column_stack([base,split(b)])}


def probabilities(x,y,fit,test):
    """Ridge logistic MLE via IRLS with a square root penalty block."""
    X, Y = x[fit], y[fit]
    reg = np.eye(X.shape[1])[1:]*2
    Z = np.zeros(len(reg))
    theta = np.zeros(X.shape[1])
    if len(set(Y)) != 2:
        raise ValueError('Both outcomes required for fitting')
    for _ in range(80):
        z = X@theta
        p = 1/(1+np.exp(-z))
        s = np.sqrt(p*(1-p))
        lhs = np.vstack((X*s[:,None],reg))
        rhs = np.r_[z*s+(Y-p)/s,Z]
        nxt = np.linalg.lstsq(lhs,rhs,rcond=None)[0]
        if abs(theta-nxt).max() < 1e-12:
            return 1/(1+np.exp(-x[test]@nxt))
        theta = nxt
    raise ValueError('IRLS did not converge')


def verify(trials, include_cases=True):
    tags = np.array([r.rec[:6] for r in trials])
    y = np.array([r.y for r in trials])
    x = matrices(trials)
    answer = {}
    for name, group in [('development',DEV),('later',LATE)]:
        bytag = {}
        sub = [t for t in trials if t.rec[:6] in group]
        for t in group:
            fit = np.isin(tags, DEV) & (tags != t)
            test = tags == t
            if not test.any():
                bytag[t] = {'n':0}
                continue
            pred = {k:probabilities(v,y,fit,test) for k,v in x.items()}
            yh = y[test]
            observed = {k:np.where(yh,v,1-v) for k,v in pred.items()}
            loss = {k:float(-np.log2(v).mean()) for k,v in observed.items()}
            out = dict(n=len(yh),returns=int(yh.sum()),loss=loss,gain=loss['separate']-loss['joint'])
            if include_cases:
                out['trials'] = [dict(r._asdict(), separate=float(a),joint=float(b)) for r,a,b in zip(
                    (r for r in sub if r.rec[:6]==t), pred['separate'], pred['joint'])]
            bytag[t] = out
        ok = [v for v in bytag.values() if v['n']]
        loss = {k:float(np.mean([v['loss'][k] for v in ok])) for k in x}
        gain = loss['separate']-loss['joint']
        answer[name] = dict(tags=bytag, n=len(sub), returns=sum(t.y for t in sub), loss=loss,
                            gain=gain, flexibility=flexibility(sub))
    return answer


def main():
    ts = list(examples(*read(*sys.argv[1:])))
    out = {'full':verify(ts), 'disjoint':verify(list(disjoint(ts)),False),
           'spaced':verify([r for r in ts if r.gap>=.5],False)}
    print(json.dumps(out,allow_nan=False,indent=1))

if __name__ == '__main__':
    main()
