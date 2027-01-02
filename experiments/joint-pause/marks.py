"""Reconstruct the conditional grid from original, separately held tag lists."""
import ast
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from hashlib import sha256

import numpy as np

T = 1_000_000
TABLE = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
CLOCK = 'd2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42'


def pairs(source):
    """Read published clock literals as data. Take one pair per date."""
    data = source.read_bytes().replace(b'\r\n', b'\n')
    if sha256(data).hexdigest() != CLOCK:
        raise ValueError('Check the version of the clock table')
    targets = [n for n in ast.parse(data).body if isinstance(n, ast.Assign)
               and getattr(n.targets[0], 'id', '') == 'EXACT']
    if len(targets) != 1:
        raise ValueError('Ambiguous clock table')
    out = {}
    for (first, second), delta in ast.literal_eval(targets[0].value).items():
        assert first[:8] == second[:8]
        date = datetime.strptime(first[2:8], '%y_%j').date()
        out.setdefault(date, (first, second, round(delta*T)))
    assert len(out) == 8 and list(out)[6].year == 2019
    return out


def read(path, tags):
    """Stream and check the whole input, retaining only selected timestamps and depths."""
    keys = {b'"'+x.encode()+b'"': x for x in tags}
    values = {x: {} for x in tags}
    h, ties = sha256(), 0
    with path.open('rb') as src:
        h.update(next(src))
        for raw in src:
            h.update(raw)
            _, secs, key, z = raw.split()
            name = keys.get(key)
            if name is None:
                continue
            tick = int(round(Decimal(secs.decode())*T))
            if tick in values[name]:
                ties += 1
            else:
                values[name][tick] = float(z) if z != b'NA' else np.nan
    if h.hexdigest() != TABLE:
        raise ValueError('Check the SHA-256 of the original unmodified table')
    print('paired lists', len(values), 'unique raw times', sum(map(len, values.values())),
          'ties', ties)
    return values


class Train:
    def __init__(self, ticks, offset=0):
        x = sorted(ticks)
        self.raw = np.array(x, dtype=np.int64) + offset
        z = np.array([ticks[k] for k in x])
        delta = np.diff(self.raw)
        keep = (np.r_[T,delta] > T//4) & (np.r_[delta,T] > T//4)
        self.at = self.raw[keep]
        self.z = z[keep]

    def past(self, end):
        lo, hi = np.searchsorted(self.at, [end-60*T, end], side='right')
        v, z = self.at[lo:hi], self.z[lo:hi]
        if len(v) < 20 or v[-4] <= end-10*T:
            return None, 'activity'
        if not np.all(np.isfinite(z)) or z[-1] < 100:
            return None, 'depth'
        gaps = np.diff(v)/T
        broken = np.flatnonzero(gaps > 2.5)
        run = len(v)-1-broken[-1] if len(broken) else len(v)
        counts = [len(v)-np.searchsorted(v, end-s*T, side='right') for s in (10,30,60)]
        return counts + [len(broken), np.median(gaps), max(gaps), np.median(gaps[-3:]),
                         z[-1], z[-1]-z[0], (end-v[-1])/T, run], ''


def common(x, y):
    """Every pair of five-mark starts less than 2.5 s apart."""
    left = np.searchsorted(y, x[:-4]-2_500_000, side='right')
    right = np.minimum(len(y)-4, np.searchsorted(y, x[:-4]+2_500_000))
    count = np.maximum(0, right-left)
    if not np.any(count):
        return np.empty((0,2,5), dtype=np.int64)
    i = np.repeat(np.arange(len(count)), count)
    j = np.repeat(left - (np.cumsum(count)-count), count) + np.arange(len(i))
    dx, dy = np.diff(x), np.diff(y)
    take = abs(dx[i]-dy[j]) < 2000
    i, j = i[take], j[take]
    for h in range(1,4):
        ok = abs(dx[i+h]-dy[j+h]) < 2000
        i, j = i[ok], j[ok]
    return np.stack((x[i[:,None]+np.arange(5)], y[j[:,None]+np.arange(5)]), axis=1)


def count(x, l, r):
    return int(np.searchsorted(x, r, side='right')-np.searchsorted(x, l, side='right'))


@dataclass(frozen=True)
class Test:
    day: int
    direction: int
    group: int
    t: int
    features: tuple
    exposure: bool
    stale: bool
    lead: bool
    y: bool
    any_raw: bool
    train: bool
    wait: int
    first: str
    clean: bool


def first_return(t, a, b):
    def get(x):
        i = np.searchsorted(x, t, side='right')
        return x[i]-t if i < len(x) else 4*T
    u, v = get(a), get(b)
    if min(u,v) > 3*T:
        return 'neither'
    if u == v:
        return 'tie'
    return 'A' if u < v else 'B'


def opportunities(pair, direction, day, group, lag, stats):
    first, second, shared, uncertain = pair
    a, b = (first, second) if direction else (second, first)
    ticks = b.at
    raw = b.raw
    issue = ticks + 3_250_000
    future = np.r_[ticks[1:], ticks[-1]+20*T]
    valid = np.ones(len(issue), dtype=bool)
    stats['ordinary B marks'] += len(issue)

    def require(rule, cause):
        stats[cause] += int(np.sum(valid & ~rule))
        valid[:] &= rule

    require(future > issue-250_000, 'not a gap')
    require(np.searchsorted(raw, issue, 'right') ==
            np.searchsorted(raw, issue-250_000, 'right'), 'pending raw')
    past = np.diff(ticks) <= 2_500_000
    last_five = np.convolve(past.astype(int), np.ones(5,dtype=int), 'valid') == 5
    require(np.r_[np.zeros(5, dtype=bool), last_five], 'prior run')
    require((issue-65*T >= max(a.raw[0], b.raw[0])) &
            (issue+8*T <= min(a.raw[-1], b.raw[-1])), 'extent')
    for i in np.flatnonzero(valid):
        t = int(issue[i])
        u, s = t-3_250_000, t-lag
        end = s-3_250_000
        x, reason = b.past(u)
        if reason:
            stats['B '+reason] += 1
            continue
        z, reason = a.past(end)
        if reason:
            stats['A '+reason] += 1
            continue
        if count(shared, t-60*T, s-250_000):
            stats['shared history'] += 1
            continue
        ratio = np.log((ticks[i]-ticks[i-1])/np.median(np.diff(ticks[i-5:i])))
        features = tuple(x+z+[ratio, ratio**2, count(raw, u, t), abs(x[7]-z[7])])
        exposed = not count(a.at, end, end+3*T)
        stale = not count(a.at, end-15*T, end-12*T)
        lead = not count(a.at, t+3_500_000, t+6_500_000)
        hit = future[i] <= t+3*T
        confirm = hit and i+3 < len(ticks) and max(np.diff(ticks[i+1:i+4])) <= 1_500_000
        near = count(uncertain, t-30*T-1, t+30*T)
        yield Test(day, direction, group, t, features, exposed, stale, lead, bool(hit),
                   bool(count(raw, t,t+3*T)), bool(confirm), min(3*T, int(future[i])-t),
                   first_return(t,a.at,b.at), not near)


def build(args):
    dates = pairs(args.clock)
    values = read(args.input, {key for a,b,_ in dates.values() for key in (a,b)})
    group, prev = 0, None
    pool = {}
    for day, (date, (x,y,offset)) in enumerate(dates.items(), 1):
        if prev is None or (date-prev).days > 1:
            group += 1
        assert prev is None or prev < date
        prev = date
        first, second = Train(values[x]), Train(values[y], offset)
        both = common(first.at, second.at)
        final = np.unique(both[:,:,-1].max(1))
        uncertain = np.unique(both)
        pool[day] = (group, (first,second,final,uncertain))
    return pool


def sample(pool, lag=700000, spacing=12, strict=False, drop=False):
    stats = Counter(dict.fromkeys(('ordinary B marks','not a gap','pending raw','prior run',
                                  'extent','B activity','B depth','A activity','A depth',
                                  'shared history','strict','spacing'), 0))
    grid = []
    for day, (group, pair) in pool.items():
        if day == 7 and drop:
            continue
        choices = [item for k in (0,1)
                   for item in opportunities(pair, k, day, group, lag, stats)]
        prior = -10**30
        for row in sorted(choices, key=lambda a: (a.t, a.direction)):
            if strict and not row.clean:
                stats['strict'] += 1
            elif row.t < prior + spacing*T:
                stats['spacing'] += 1
            else:
                prior = row.t
                grid.append(row)
    return grid, stats
