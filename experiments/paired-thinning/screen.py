"""When previous activity decides which unrelated histories are compared."""
import argparse
import ast
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path

import numpy as np

DATA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
SOURCE = '9cca54f5d35c43a79c3dd57bc6a02ce73247be7945b3bd5a0dd55d582fcf090c'
T = 10**13
TOL = 15*T//100


def panels(path):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != SOURCE:
        raise ValueError('Check the published pair-table version')
    tables = [ast.literal_eval(node.value) for node in ast.parse(data).body
              if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'PAIRS']
    if len(tables) != 1:
        raise ValueError('Ambiguous pair table')
    out, last = [], None
    for a, b, _, x in tables[0]:
        day = date.fromisoformat(x)
        if last and day < last:
            raise ValueError('Pair order changed')
        if last is None or (day-last).days > 1:
            out.append((a, b, day.year==2019))
        last = day
    assert len(out) == 7 and sum(item[2] for item in out) == 1
    return out


def read(path, tags):
    wanted = {b'"'+x.encode()+b'"': x for x in tags}
    data = {x:{} for x in tags}
    ties, h = 0, sha256()
    with path.open('rb') as src:
        h.update(next(src))
        for line in src:
            h.update(line)
            _, secs, key, z = line.split()
            if key not in wanted:
                continue
            tick = Decimal(secs.decode())*T
            if tick != int(tick):
                raise ValueError('Unexpected decimal precision in the input')
            seen = data[wanted[key]]
            if int(tick) in seen:
                ties += 1
            else:
                seen[int(tick)] = float(z) if z != b'NA' else np.nan
    if h.hexdigest() != DATA:
        raise ValueError('Check the original clall.txt digest')
    print('unique raw times', sum(map(len, data.values())), 'ties', ties)
    return data


def eligible(gaps):
    return (gaps >= T//4) & (gaps <= 5*T//2)


def features(t, z):
    if len(t) < 8 or not np.isfinite(z).all():
        return None
    gaps = np.diff(t)
    gaps = gaps[eligible(gaps)]
    if len(gaps) < 6:
        return None
    q, med, u = np.quantile(np.log(gaps/T), (.25, .5, .75))
    return (u-q, med, np.median(z), (z[-1]-z[0])*T/(t[-1]-t[0]))


@dataclass
class Block:
    times: np.ndarray
    state: tuple
    y: float = 0.


def pool(raw, receiver):
    times = np.array(sorted(raw), dtype=np.int64)
    depth = np.array([raw[t] for t in times])
    found = []
    length = 60*T
    for k in range(-(-int(times[0])//length), int(times[-1])//length):
        begin = k*length
        i, j, l, end = times.searchsorted(begin+np.array([0, 30*T, 30*T+TOL, length]))
        state = features(times[i:j], depth[i:j])
        if state is None:
            continue
        y = 0.
        if receiver:
            future = features(times[l:end], depth[l:end])
            if future is None:
                continue
            y = future[0]/log(10)
            assert 0 <= y <= 1+1e-14
        found.append(Block(times[i:j]-begin, state, y))
    n = len(found)
    if n > 64:
        found = [found[i*(n-1)//63] for i in range(64)]
    return found, n


def passes(t, other):
    # With originally consecutive gaps required, the joined-gap check is implied.
    # All depths are finite because the complete raw history has already passed.
    keep = other.searchsorted(t-TOL) == other.searchsorted(t+TOL, side='right')
    if keep.sum() < 8:
        return False
    good = eligible(np.diff(t)) & keep[:-1] & keep[1:]
    return good.sum() >= 6


def screen(a, b):
    return passes(a, b) and passes(b, a)


def gain(h, y, weights):
    """Finite-population change in optimal risk. Each row is a B block."""
    if weights.sum() == 0:
        return np.nan
    numerator = 0.
    for level in np.unique(h):
        use = h == level
        count = weights[use].sum(axis=0)
        if np.all(count>0):
            means = y[use] @ weights[use] / count
            numerator += count.prod()/count.sum() * (means[1]-means[0])**2
    return numerator/weights.sum()


def grouped_bound(h, counts, n):
    cap = 0
    for level in np.unique(h):
        mask = h==level
        accepted = counts[mask].sum()
        cap += min(accepted, n*mask.sum()-accepted)
    return cap/(4*counts.sum())


def evaluate(h, y, x, selected):
    n = np.bincount(x, minlength=2)
    raw = np.tile(n, (len(h), 1))
    assert abs(gain(h,y,raw)) < 1e-12
    counts = np.stack([selected[:,x==v].sum(1) for v in (0,1)], axis=1)
    accepted = int(counts.sum())
    if not accepted:
        return None
    g = gain(h, y, counts)
    cap = grouped_bound(h, counts, len(x))
    full_bound = min(.25, (selected.size-accepted)/(4*accepted))
    assert -1e-12 <= g <= cap+1e-12 <= full_bound+2e-12
    # Both X levels must have at least one match for this particular B block.
    use = (counts>0).all(axis=1)
    reduced = gain(h[use],y[use],counts[use])
    corrected = biggest = np.nan
    if use.any():
        p = counts[use]/n
        biggest = np.max(1/p)
        restored = counts[use]/p
        corrected = gain(h[use], y[use], restored)
        assert abs(corrected)<1e-12
    # Coarsening each B block to H only. Empty cells receive no mass.
    coarse = np.zeros_like(counts, dtype=float)
    for level in np.unique(h):
        which = h==level
        cells = counts[which].sum(axis=0)
        scale = np.divide(n*which.sum(), cells, out=np.zeros(2), where=cells>0)
        coarse[which] = counts[which]*scale
    return dict(g=g, cap=cap, full_bound=full_bound, coarse=gain(h,y,coarse),
                lost=int((~use).sum()), limited=reduced, adjusted=corrected, peak=biggest)


def design(a, b):
    w = np.array([e.state[0] for e in a])
    x = (w > np.median(w)).astype(int)
    z = np.array([e.state for e in b])
    h = (z > np.median(z,axis=0)) @ np.array([1,2,4,8])
    y = np.array([e.y for e in b])
    matrix = np.array([[screen(i.times,j.times) for i in a] for j in b], dtype=bool)
    return h, y, x, matrix


def compare(a, b):
    h, y, x, matrix = design(a,b)
    field = evaluate(h,y,x,matrix)
    flat = evaluate(h*0,y,x,matrix)
    row = dict(n=matrix.size, kept=int(matrix.sum()), s=matrix.mean(),
               binary=bool(x.any() and (1-x).any()))
    if field is not None:
        row.update(field)
        row.update({name+'_flat':flat[name] for name in ('g','limited','adjusted','coarse')})
    return row


def report(rows):
    print('panels',len(rows),'product sizes total',sum(r['n'] for r in rows),
          'passing',sum(r['kept'] for r in rows),'nonempty',sum(r['kept']>0 for r in rows))
    scored = [r for r in rows if r['kept']]
    if not scored:
        return
    qualified = [r for r in scored if r['s']<1 and r['binary']]
    print('both X, partial retention',len(qualified),'G > 1e-10',
          sum(r['g']>1e-10 for r in qualified))
    print('max share of global bound',
          format(max((r['g']/r['full_bound'] for r in qualified), default=np.nan),'.9g'))
    print('lost B blocks over panel uses',sum(r['lost'] for r in scored))
    print('quantity  scored   mean   min   max')
    for field in ('s','g','g_flat','full_bound','cap','peak','lost','limited','limited_flat',
                  'adjusted','adjusted_flat','coarse','coarse_flat'):
        values = [r[field] for r in scored if np.isfinite(r[field])]
        print(field, len(values), *([format(v,'.9g') for v in
                                    (np.mean(values),min(values),max(values))] if values else []))


def inputs():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', type=Path)
    parser.add_argument('--pairs', type=Path, default=Path(__file__).resolve().parents[1]/
                        'search-irregularity-coupling'/'score.py')
    args = parser.parse_args()
    roster = panels(args.pairs)
    raw = read(args.table,[t for a,b,_ in roster for t in (a,b)])
    left, right, omit = [], [], set()
    for index,(a,b,sonar) in enumerate(roster):
        p, na = pool(raw[a],False)
        q, nb = pool(raw[b],True)
        left.append(p)
        right.append(q)
        print('group',index+1,'A B available', na,nb, 'used',len(p),len(q))
        if sonar:
            omit.add(index)
    return left,right,omit


def main():
    left,right,omit = inputs()
    rows, subset = [], []
    print('panel A B n kept G bound adjusted peak lost')
    for i,j in product(range(len(left)), repeat=2):
        if i==j:
            continue
        if not (left[i] and right[j]):
            print('empty pool',i+1,j+1)
            continue
        r = compare(left[i],right[j])
        rows.append(r)
        if not ({i,j} & omit):
            subset.append(r)
        print('panel',i+1,j+1,r['n'],r['kept'],
              *(format(r.get(x,np.nan),'.9g') for x in ('g','cap','adjusted','peak','lost')))
    print('all')
    report(rows)
    print('excluding the sonar group')
    report(subset)


if __name__ == '__main__':
    main()
