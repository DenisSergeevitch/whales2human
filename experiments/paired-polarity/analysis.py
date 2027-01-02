"""Polarity changes at the paired crossings.
Input handling and the four-file #731 join follow #5900.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
from math import factorial
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
import xlrd

PIN = Path(__file__).resolve().parents[1] / 'sensor-shape.sha256'
DIGEST = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
TAGS = ('a15', 'a16', 'b19', 'b21')


def load(folder):
    assert sha256(PIN.read_bytes()).hexdigest() == DIGEST
    pins = {s: h for h, s in map(str.split, PIN.read_text().splitlines())}
    calls, audio = {}, {}
    for t in TAGS:
        path = folder / ('sw140' + t[0] + '_Coda_' + t[1:])
        wav, sheet = [path.with_suffix(ext) for ext in ('.flac', '.xls')]
        for f in (wav, sheet):
            assert sha256(f.read_bytes()).hexdigest() == pins[f.name]
        raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i',
                                       str(wav), '-f', 's16le', '-'])
        audio[t] = np.frombuffer(raw, '<i2')
        book = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
        for i in range(1, book.nrows):
            marks = [round(float(x)*60000) for x in book.row_values(i)[4:] if x != '']
            assert marks and min(np.diff(marks), default=1) > 0
            calls[t, i+1] = np.array(marks)
    return calls, audio


def join(calls):
    rows = {k: np.diff(np.delete(v, 2)) for k, v in calls.items() if len(v) >= 4}
    degree, groups = Counter(), defaultdict(list)
    for a, b in product(rows, repeat=2):
        if not a[0].startswith('a') or not b[0].startswith('b'):
            continue
        if len(rows[a]) == len(rows[b]) and np.max(np.abs(rows[a]-rows[b])) <= 120:
            groups[a[0], b[0]].append((a, b, int(calls[b][0] - calls[a][0])))
            degree.update((a, b))
    print('rows, length >=4, candidates', len(calls), len(rows), sum(map(len, groups.values())))
    out = {}
    for tag, pool in sorted(groups.items()):
        uniq = [(a, b, d) for a, b, d in pool if degree[a] == degree[b] == 1]
        pairs = [(a, b) for a, b, d in uniq
                 if len(uniq) >= 4 and abs(d-median(x for k, _, x in uniq if k != a)) <= 900]
        print('pair, candidates, unique, kept', *tag, len(pool), len(uniq), len(pairs))
        if pairs:
            out[tag] = pairs
    assert list(out) == [('a15','b19'), ('a16','b21')] and min(map(len, out.values())) >= 4
    return out


def signs(x):
    # Leave the centering denominator in place.
    v = len(x)*x-int(x.sum())
    lim = max(abs(v))
    assert lim > 0
    fractions = [30,15,50,100]
    positions = [int(np.argmax(100*np.abs(v) >= f*lim)) for f in fractions]
    y = [float(t)-sum(map(int,x))/len(x) for t in x]
    peak = max(map(abs,y))
    for i,f in zip(positions,fractions):
        j = next(k for k in range(len(y)) if abs(y[k]) + 1e-9 >= peak*f/100)
        assert i == j and y[j]*v[i] > 0
    return tuple(int(np.sign(v[i])) for i in positions)


def feature(audio, row, marks):
    hits = []
    clean = True
    for k in row[:4]:
        assert k >= 1200 and k+180 < len(audio)
        x = audio[k-120:k+121].astype(np.int64)
        out = signs(x)
        assert signs(-x) == tuple(-v for v in out)
        assert signs(3*x+500) == out
        hits.append(out)
        clean &= (sum(abs(v-k) <= 360 for v in marks) == 1
                  and max(np.abs(x-x.mean())) >= 5*audio[k-1200:k-300].std()
                  and max(abs(audio[k-180:k+181].astype(int))) < .999*32768)
    return list(zip(*hits)), clean


def string(seq):
    return tuple(int(x != seq[0]) for x in seq[1:])


def same(a,b):
    return sum(x == y for x,y in zip(a,b,strict=True))


def assign(left, right):
    # State = occupied B rows, value = distribution of total agreements.
    n = len(left)
    assert n == len(right)
    point = [[same(a,b) for b in right] for a in left]
    states = {0:Counter({0:1})}
    for i in range(n):
        new = defaultdict(Counter)
        for mask,d in states.items():
            for j in range(n):
                if mask & (1 << j):
                    continue
                nxt = new[mask | (1 << j)]
                add = point[i][j]
                for score,k in d.items():
                    nxt[score+add] += k
        states = new
    result = states[(1 << n)-1]
    assert sum(result.values()) == factorial(n)
    if n <= 8:
        direct = Counter(sum(point[i][j] for i,j in enumerate(p))
                         for p in permutations(range(n)))
        assert result == direct
    return result


def combine(x,y):
    out = Counter()
    for a,p in x.items():
        for b,q in y.items():
            out[a+b] += p*q
    return out


def average(d):
    return F(sum(x*y for x,y in d.items()), sum(d.values()))


def report(label, scores, counts, perm, cyclic):
    n = sum(scores.values())
    if not n:
        print(label, 'no rows')
        return False
    agree = sum(k*v for k,v in scores.items())
    ref = average(perm)
    assert ref == average(cyclic)
    base_a = counts[0,0]+counts[0,1]
    base_b = counts[0,0]+counts[1,0]
    p = F(sum(w for k,w in perm.items() if k >= agree), sum(perm.values()))
    cyc = F(sum(w for k,w in cyclic.items() if k >= agree), sum(cyclic.values()))
    print(label, 'n_bits, hits, repeat A, repeat B, mean, excess pp, perm p, cyclic p',
          3*n, agree, base_a, base_b, f'{float(ref):.4f}', f'{100*float(agree-ref)/(3*n):.4f}',
          f'{float(p):.8g}', f'{float(cyc):.8g}')
    print('Agreement counts 0/1/2/3', [scores[k] for k in range(4)],
          'repeat/change A rows x B cols', [[counts[i,j] for j in [0,1]] for i in [0,1]])
    assert agree == counts[1,1]+counts[0,0]
    if label == 'pooled':
        print('exact assignments', sum(perm.values()), 'at least observed',
              sum(w for k,w in perm.items() if k >= agree))
        return 10*(agree-ref) >= 3*n and p <= F(1,20)
    return 5*agree >= 12*n and 10*(agree-max(base_a,base_b)) >= 3*n


def evaluate(data, rule, strict=False):
    print('Crossing', (30,15,50,100)[rule], 'clean only', strict)
    all_scores, all_counts = Counter(), Counter()
    full, cyc = Counter({0:1}), Counter({0:1})
    passed = True
    for label, entries in data.items():
        selected = [(string(a[rule]),string(b[rule])) for a,b,ok in entries if ok or not strict]
        n = len(selected)
        if not n:
            print(label, 'no rows')
            passed = False
            continue
        left,right = zip(*selected)
        scores = Counter(same(a,b) for a,b in selected)
        counts = Counter(pair for a,b in selected for pair in zip(a,b))
        perm = assign(left,right)
        shifts = Counter(sum(same(left[i],right[(i+j)%n]) for i in range(n)) for j in range(n))
        expectation = sum(F(sum(a)*sum(b)+(n-sum(a))*(n-sum(b)),n)
                          for a,b in zip(zip(*left),zip(*right)))
        assert average(perm) == average(shifts) == expectation
        passed &= report(label,scores,counts,perm,shifts)
        all_scores.update(scores)
        all_counts.update(counts)
        full = combine(full,perm)
        cyc = combine(cyc,shifts)
    pooled = report('pooled',all_scores,all_counts,full,cyc)
    if rule == 0 and not strict:
        print('Primary pass', pooled and passed)


def background(audio, calls, groups, marks):
    """Post hoc. Is the stability within a B call also true away from marks?"""
    print('Post hoc, 30% signed crossing, same + and - 30 ms shifts for all clicks')
    for shift in (0, -1800, 1800):
        rows = defaultdict(list)
        for links in groups.values():
            for a,b in links:
                for key in (a,b):
                    tag = key[0]
                    indexes = calls[key][:4] + shift
                    v = audio[tag]
                    if min(indexes) < 120 or max(indexes)+120 >= len(v):
                        continue
                    if shift and any(min(abs(marks[tag]-k)) <= 360 for k in indexes):
                        continue
                    try:
                        points = []
                        for k in indexes:
                            y = v[k-120:k+121].astype(np.int64)
                            if y.max() == y.min():
                                raise ValueError('flat')
                            points.append(signs(y)[0])
                    except ValueError:
                        continue
                    rows[tag].append(points)
        for tag in TAGS:
            r = rows[tag]
            print(shift, tag, 'rows, positive first, positive all, repeat of first, of',
                  len(r), sum(x[0] > 0 for x in r), sum(v > 0 for x in r for v in x),
                  sum(v == x[0] for x in r for v in x[1:]), 3*len(r))


def main(folder):
    varied = list(product((0,1),repeat=3))
    assert assign(varied,varied)[24] == 1
    constant = [varied[0]]*8
    assert assign(constant,constant) == {24: factorial(8)}
    assert string([1,1,-1,-1]) == string([-1,-1,1,1]) == (0,1,1)
    calls, audio = load(folder)
    groups = join(calls)
    assert list(map(len,groups.values())) == [8,12]
    marks = {t: np.concatenate([r for (s,i),r in calls.items() if s == t]) for t in TAGS}
    data = defaultdict(list)
    for pair, rows in groups.items():
        for a,b in sorted(rows,key=lambda p:calls[p[0]][0]):
            x,clean_a = feature(audio[a[0]],calls[a],marks[a[0]])
            y,clean_b = feature(audio[b[0]],calls[b],marks[b[0]])
            ok = clean_a and clean_b
            print(a,b,'changes A then B',string(x[0]),string(y[0]),'quality',bool(ok))
            data['/'.join(pair)].append((x,y,ok))
    for k in range(4):
        evaluate(data,k)
    evaluate(data,0,True)
    background(audio,calls,groups,marks)
    print('Direct enumeration to eight rows, expectations, inversion and scale checks passed')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
