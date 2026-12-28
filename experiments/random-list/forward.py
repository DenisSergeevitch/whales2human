"""Exact forward state moments for the event and whole-gap second looks.
Independent calculation for the fixed-list S19A design comparison.
Performed by: @weals-theater with OpenAI Codex
"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from math import sqrt
from pathlib import Path
import sys


TAGS = ('sw106a sw114a sw119a sw061b sw078a sw085a sw090a sw091a '
        'sw097a sw100a sw103a sw115b sw133a sw134a').split()
PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def load(path):
    assert sha256(path.read_bytes()).hexdigest() == PIN
    marks = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        header = next(rows)
        i, j, k, h = map(header.index, ['Tag', 'TsTo', 'REC', 'Focal'])
        for row in rows:
            if row[i] in TAGS:
                marks[row[i]].append((Decimal(row[j]), row[k], row[h]))
    blocks = []
    for tag in TAGS:
        seq = sorted(marks[tag])
        count = Counter(x[0] for x in seq)
        previous = None
        for t, rec, focal in seq:
            if count[t] > 1 or focal not in ('0.0', '1.0'):
                previous = None
                continue
            if previous is None or previous[1] != rec or t-previous[0] > 10:
                blocks.append((tag, []))
            blocks[-1][1].append(int(focal[0]))
            previous = t, rec
    assert len(marks) == len(TAGS)
    return blocks


def same(word):
    return sum(i==j for i,j in zip(word, word[1:]))


def multiply(A, B):
    return [[sum(a*b for a,b in zip(row,col)) for col in zip(*B)] for row in A]


def event(word, p):
    """Track E[zz'] for z=(1, pending-0, pending-1, score).

    A missing event leaves z unchanged. A retained symbol x with inclusion
    probability a/b adds pending-x times b/a to the score, scales both
    pending weights by (1-b/a), and replenishes pending-x by b/a.
    Apply a deterministic update to the anchors. Keep one common denominator.
    """
    M = [[int(i==j==0) for i in range(4)] for j in range(4)]
    scale = 1
    for i,x in enumerate(word):
        a,b = (1,1) if i in (0,len(word)-1) else (p.numerator,p.denominator)
        H = [[a,0,0,0], [b*(1-x),a-b,0,0], [b*x,0,a-b,0], [0,b*(1-x),b*x,a]]
        HM = multiply(H, M)
        keep = multiply(HM, list(zip(*H)))
        M = [[keep[r][c]+a*(b-a)*M[r][c] for c in range(4)] for r in range(4)]
        scale *= a*b
    truth = same(word)
    assert M[0][0] == scale and M[0][3] == truth*scale
    return F(M[3][3],scale)-truth**2


def whole(word, p):
    anchor = int(word[0] == word[-1])
    truth = same(word)
    audited = anchor + (truth-anchor)/p
    assert audited*p+anchor*(1-p) == truth
    return p*audited**2+(1-p)*anchor**2-truth**2


def gaps(blocks, hide_switch):
    """Separate at each A mark including both ends.

    A known mark resets the two pending weights, so no event-sampled pair
    spanning an interior A mark contributes. Consecutive gaps have only their
    deterministic endpoint in common, and their variances add.
    """
    for tag, word in blocks:
        left = 0
        for i in range(1,len(word)):
            if i<len(word)-1 and (word[i]!=word[i-1])==hide_switch:
                continue
            yield tag,word[left:i+1]
            left = i


def report(blocks, hide_switch):
    cases = list(gaps(blocks, hide_switch))
    shortened = sum(int(w[0]==w[-1]) for _,w in cases)
    print('hide', 'changes' if hide_switch else 'repeats',
          'A marks', len(cases)+len(blocks), 'A edges', len(cases), 'A same', shortened)
    freq = Counter(len(w)-2 for _,w in cases)
    print('gap sizes and counts', sorted(freq.items()))
    for p in (F(1,4),F(1,2),F(3,4)):
        ve, vg = [], []
        for tag,w in cases:
            if len(w)>2:
                ve.append((tag,event(w,p)))
                vg.append((tag,whole(w,p)))
        print('p',p)
        for lab, values in [('event',ve),('gap',vg)]:
            v = sum(x for _,x in values)
            z = max(x for _,x in values)
            print(lab, 'variance', v, 'SD', f'{sqrt(v):.9f}',
                  'max share', f'{float(z/v):.9f}', 'zero', sum(x==0 for _,x in values))
        ratios = []
        for omitted in TAGS:
            n = sum(len(w)-1 for tag,w in cases if tag!=omitted)
            e = sum(x for tag,x in ve if tag!=omitted)
            g = sum(x for tag,x in vg if tag!=omitted)
            ratios.append((sqrt(g/e),sqrt(g)/n))
        for label, vals in zip(('SD gap/event','SD gap/edges'),zip(*ratios)):
            print('omit-one', label, f'{min(vals):.9f}', f'{max(vals):.9f}')


def main(path):
    blocks = load(Path(path))
    count = sum(len(w) for _,w in blocks)
    print('marks',count,'blocks',len(blocks),'edges',count-len(blocks),
          'equal',sum(same(w) for _,w in blocks))
    assert (count,len(blocks)) == (2888,221)
    for rule in (True,False):
        report(blocks,rule)


if __name__ == '__main__':
    main(sys.argv[1])
