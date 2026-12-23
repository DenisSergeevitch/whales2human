"""Replay the exploratory acceleration interruption study with CPython 3.11+."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import ceil, comb, cos, hypot, isfinite, log, sin, sqrt, tau
from pathlib import Path
from statistics import median, fmean
from struct import unpack_from
import csv
import sys

EARLY = '106a 114b 119a 061b 078a 085a 090a'.split()
LATE = '091a 097a 100b 103a 115b'.split()
STOP = dict(zip(EARLY, [30655, 23390, 33470, 26830, 35600, 34260]))
RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PIN = '5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35'


def checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'Unexpected checksum for {path.name}')
    return data


def movement(data):
    """Only these pinned, uncompressed little-endian v5 MAT arrays."""
    assert sys.byteorder == 'little' and data[126:128] == b'IM'
    i, fields = 128, {}
    while i < len(data):
        kind, size = unpack_from('<II', data, i)
        assert kind == 14
        short = unpack_from('<H', data, i + 42)[0]
        if short:
            name = data[i + 44:i + 44 + short]
            j = i + 48
        else:
            width = unpack_from('<I', data, i + 44)[0]
            name = data[i + 48:i + 48 + width]
            j = i + 48 + 8 * ((width + 7) // 8)
        code, amount = unpack_from('<II', data, j)
        if name == b'fs':
            assert (code, amount) == (65538, 10)
            fields[name] = amount
        if name in (b'p', b'A'):
            n, m = unpack_from('<ii', data, i + 32)
            assert m == (3 if name == b'A' else 1)
            assert code == 9 and amount == n * m * 8
            fields[name] = memoryview(data)[j + 8:j + 8 + amount].cast('d')
        i += size + 8
    assert fields[b'fs'] == 10 and 3 * len(fields[b'p']) == len(fields[b'A'])
    return fields[b'p'], fields[b'A']


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    time: D
    own: bool
    n: int
    gaps: tuple


def timing(root):
    data = checked(root / 'S19A/retagged.csv', RETAG)
    tags = defaultdict(list)
    for line, row in enumerate(csv.DictReader(data.decode().splitlines()), 2):
        tag = row['Tag'][2:]
        if tag[:3] not in {t[:3] for t in EARLY + LATE} or tag == '114a':
            continue  # no local 10 Hz trace for this alternate recorder
        assert row['Focal'] in ('1.0', '0.0')
        wearer = row['Focal'] == '1.0'
        assert wearer == (int(row['Whale']) == 1)
        gaps = []
        for k in range(1, 41):
            gap = D(row[f'ICI{k}'] or 0)
            if gap <= 0:
                break
            gaps.append(gap)
        tags[tag].append(Mark(line, tag, D(row['TsTo']), wearer,
                              int(row['nClicks']), tuple(gaps)))
    return tags


def corroboration(tags):
    links = defaultdict(list)
    candidates = [m for track in tags.values() for m in track
                  if m.n >= 5 and len(m.gaps) == m.n - 1]
    for i, a in enumerate(candidates):
        for b in candidates[:i]:
            if a.tag == b.tag or a.tag[:3] != b.tag[:3] or a.n != b.n:
                continue
            if all(abs(x-y) <= D('.002') for x, y in zip(a.gaps, b.gaps)):
                links[a.line].append(b)
                links[b.line].append(a)
    return {i for i, l in links.items() if len(l) == 1 and l[0].own and len(links[l[0].line]) == 1}


def deviation(values):
    mu = fmean(values)
    return sqrt(fmean((v - mu) ** 2 for v in values))


def detector(a, naive=False):
    """50 consecutive magnitudes, centers 5..44. Reversing time is allowed."""
    assert len(a) == 50 and all(map(isfinite, a))
    if naive:
        bins = [deviation(a[j:j+10]) for j in range(5, 45, 10)]
        return min(bins[::3]) > 1e-7 and max(bins[1:3]) < min(bins[::3])/sqrt(2)
    y = [right-left for right, left in zip(a[4:], a)]
    energy = [abs(y[i]**2 - y[i-3]*y[i+3]) for i in range(3, 43)]
    bins = tuple(median(energy[j:j+10]) for j in range(0, 40, 10))
    return bins, min(bins[::3]) > 1e-14 and max(bins[1:3]) < min(bins[::3])/2


def controls():
    grid = range(10, 51)
    waves = {i: [.02*cos(tau*i*k/1000) for k in range(50)] for i in grid}
    for two in (False, True):
        total = count = raw = 0
        first = None
        for i in grid:
            for phase in range(100):
                wave = [1+.02*cos(tau*(i*k/1000+phase/100)) for k in range(50)]
                for j in grid if two else (None,):
                    if i == j:
                        continue
                    a = wave if j is None else [x+y for x, y in zip(wave, waves[j])]
                    total += 1
                    fire = detector(a)[1]
                    count += fire
                    raw += detector(a, True)
                    if first is None and (fire if two else detector(a, True)):
                        first = i, phase, j
        print('synthetic', two, 'N, energy, SD, example', total, count, raw, first)


def certificate(a, masked):
    """Sufficient dip/no-dip checks even if all marked samples are unusable."""
    assert len(a) == 50
    lower, upper = [], []
    for j in range(5,45):
        if any(j+h in masked for h in (-5,-2,-1,1,2,5)):
            lower.append(0.)
            upper.append(float('inf'))
        else:
            e = abs((a[j+2]-a[j-2])**2 - (a[j-1]-a[j-5])*(a[j+5]-a[j+1]))
            lower.append(e)
            upper.append(e)
    def summary(v):
        bins = [median(v[k:k+10]) for k in range(0,40,10)]
        return min(bins[::3]), max(bins[1:3])
    lo_side, lo_middle = summary(lower)
    hi_side, hi_middle = summary(upper)
    if lo_side > 1e-14 and hi_middle < lo_side / 2:
        return 'dip'
    if hi_side <= 1e-14 or lo_middle >= hi_side / 2:
        return 'absent'
    return 'unknown'



def signed_products(v):
    y = [right-left for right, left in zip(v[4:], v)]
    return [y[i+3]**2 - y[i]*y[i+6] for i in range(40)]


def vector_bins(components):
    """Sum signed product differences, then take the absolute value."""
    power = [sum(row) for row in zip(*(signed_products(v) for v in components))]
    return [median(abs(v) for v in power[i:i+10]) for i in range(0,40,10)]


def vector_dip(components):
    bins = vector_bins(components)
    return min(bins[::3]) > 1e-14 and max(bins[1:3]) < min(bins[::3])/2


def harmonic_check():
    """Post hoc counterexample from review. Keep both detection rules fixed."""
    theta = [tau*n/50 for n in range(50)]
    x = [.02*sin(t) for t in theta]
    z = [1+.02*cos(t)+.005*cos(2*t) for t in theta]
    components = [x, [0.]*50, z]
    magnitude, dip = detector([hypot(*p) for p in zip(*components)])
    vector = vector_bins(components)
    assert dip and vector_dip(components)
    assert min(signed_products(x)) > 0 and min(signed_products(z)) > 0
    distance = min(hypot(a,b-1) for a,b in zip(x,z))
    assert abs(distance-.015) < 1e-12
    for name,bins,expected in [('magnitude', magnitude, .0475250048807908),
                                ('vector', vector, .3193432757348593)]:
        ratio = max(bins[1:3])/min(bins[::3])
        assert abs(ratio-expected) < 1e-10
        print('two harmonics', name, 'ratio', round(ratio,8), 'bins', bins)


def certain(a, marked, radius):
    """Outer intervals for all possible marked-sample perturbations."""
    y = []
    for i in range(46):
        err = radius*((i in marked)+((i+4) in marked))
        d = a[i+4]-a[i]
        y.append((d-err,d+err))
    low, high = [], []
    for j in range(40):
        left, right = y[j+3]
        products = [u*v for u in y[j] for v in y[j+6]]
        sq = 0 if left <= 0 <= right else min(left**2, right**2)
        lo = sq-max(products)
        hi = max(left**2,right**2)-min(products)
        low.append(max(0, lo, -hi))
        high.append(max(hi,-lo))
    side = min(median(low[:10]),median(low[-10:]))
    middle = max(median(high[10:20]),median(high[20:30]))
    return side > 1e-14 and middle < side/2


def challenges(a, masked):
    marked = set(range(50)) & masked
    ref = median(a)
    assert ref > 0
    def dev(j):
        return abs(a[j]-(a[j-1]+a[j+1])/2)/ref
    near = [dev(j) for j in range(1,49) if j in marked]
    far = [dev(j) for j in range(1,49) if marked.isdisjoint([j-1,j,j+1])]
    if not detector(a)[1]:
        return near, far, None
    assert certain(a,marked,0)
    # Interpolate marked runs, extending the available neighbor at either edge.
    good = sorted(set(range(50))-marked)
    assert good
    alt = a.copy()
    for j in marked:
        split = bisect_left(good,j)
        if split == 0:
            alt[j] = a[good[0]]
        elif split == len(good):
            alt[j] = a[good[-1]]
        else:
            l,r = good[split-1:split+1]
            alt[j] = (a[l]*(r-j)+a[r]*(j-l))/(r-l)
    interp = not detector(alt)[1]
    lo, hi = 0., .02
    for _ in range(30):
        mid = (lo+hi)/2
        if certain(a,marked,ref*mid):
            lo = mid
        else:
            hi = mid
    if certain(a,marked,.02*ref):
        lo = .02
    witness = None
    choices = [(j,) for j in sorted(marked)]+[tuple(sorted(marked))]
    for radius in (.001,.005,.01,.02):
        for js in choices:
            for sign in (-1,1):
                def holds(v):
                    edited = [u + sign*ref*v if j in js else u for j,u in enumerate(a)]
                    assert min(edited) > 0
                    return detector(edited)[1]
                if not holds(radius):
                    bottom, top = 0.,radius
                    for _ in range(30):
                        mid = (bottom+top)/2
                        if holds(mid):
                            bottom = mid
                        else:
                            top = mid
                    assert not holds(top) and lo <= top
                    witness = js,sign,top
                    break
            if witness:
                break
        if witness:
            break
    interp_scale = max(abs(x-y) for x,y in zip(a,alt))/ref
    return near, far, (len(marked),lo,witness,interp,max(near,default=None),interp_scale)


def transients(cases):
    near, far = [], []
    differences = defaultdict(list)
    for c in cases:
        here,away,test = c.audit[4]
        if test is not None:
            print('perturbation',c.line,'marked, lower, witness, interpolation flips, local max, interpolation size',test)
        near.extend(here)
        far.extend(away)
        if here and away:
            differences[c.tag].append(median(here)-median(away))
    print('vector events pre and post, also scalar dip',
          [(sum(c.audit[3][j] for c in cases),
            sum(c.audit[3][j] and (c.past,c.hit)[j] for c in cases)) for j in (0,1)])
    for name,l in [('marked',near),('unmarked',far)]:
        print(name,len(l),median(l),sorted(l)[ceil(.95*len(l))-1])
    print('within-window deviations',sum(map(len,differences.values())),
          {k:round(fmean(v),7) for k,v in differences.items()},
          fmean(map(fmean,differences.values())))


def vector_controls():
    for vertical in [.02] + [j*.00005 for j in range(21)]:
        hit = vector = 0
        first = None
        for i in range(10,51):
            for phase in range(100):
                angles = [tau*(i*k/1000+phase/100) for k in range(50)]
                a = [hypot(.02*sin(x),1+vertical*cos(x)) for x in angles]
                if vertical == .0002:
                    vector += vector_dip([[.02*sin(x) for x in angles],
                                          [1+vertical*cos(x) for x in angles]])
                bins, event = detector(a)
                if event:
                    hit += 1
                    if not first:
                        first = i, phase, bins
        print('vector', round(vertical,6), hit, first)
        if vertical == .0002:
            print('vector dot product hits',vector)


def checks(cases):
    transients(cases)
    n = Counter(c.tag for c in cases)
    def wt(c):
        return 1/(len(n)*n[c.tag])
    def raw(c):
        return round(c.prediction*(c.ndonor+1)-.125)/c.ndonor
    def cost(c):
        p = raw(c)
        return (c.hit-p)**2-(c.hit-min(1,p+.05))**2
    print('dates, raw rate forecast, event minus raw, gain', len(n),
          sum(wt(c)*raw(c) for c in cases),
          sum(wt(c)*(c.hit-raw(c)) for c in cases),
          sum(wt(c)*cost(c) for c in cases))
    print('pooled event, forecast planned, raw, gain raw', fmean(c.hit for c in cases),
          fmean(c.prediction for c in cases), fmean(raw(c) for c in cases), fmean(map(cost,cases)))
    print('largest raw loss contributions',
          sorted((round(wt(c)*cost(c),8),c.line) for c in cases)[:5])
    for radius in (0,1):
        for when in (0,1):
            pairs = Counter((c.audit[radius][when], int((c.past,c.hit)[when])) for c in cases)
            print('mask radius',radius,'post' if when else 'pre',dict(pairs))
    print('post examples: line, broad status, closest other onset or click in 5.8 s')
    print('confirmed by vector', [c.line for c in cases if c.hit and c.audit[3][1]])
    print([(c.line,c.audit[1][1],c.audit[2]) for c in cases if c.hit])


@dataclass
class Case:
    tag: str
    line: int
    clean: bool
    single: bool
    link: bool
    hit: int
    past: int
    prediction: float
    excess: float
    naive: int
    injected: int
    ndonor: int
    audit: tuple


def run(tag, rows, links, trace, shift):
    p, vectors = trace
    n = len(p)
    limit = min(D(n)/10, D(STOP.get(tag, 99999))-30)
    starts = [sorted(m.time for m in rows if m.own == own) for own in (False, True)]
    clicks = sorted((s, m.line, m.own) for m in rows for s in accumulate((m.time, *m.gaps)))

    def nearby(t, radius):
        d = D(radius)
        return clicks[bisect_left(clicks, (t-d, -1)):bisect_right(clicks, (t+d, 10**8))]

    def allowed(t):
        k = ceil(10*t)
        return t+6 < limit and (tag != '091a' or not k-60 <= 64324 <= k+60)

    def wearer(t, radius):
        return any(own for _, _, own in nearby(t, radius))

    def eligible_donor(t):
        return (t >= 30 and allowed(t) and not wearer(t, '5.8')
                and bisect_right(starts[0], t+D('.5')) == bisect_left(starts[0], t-D('.5')))

    @lru_cache(maxsize=50000)
    def norm(k):
        assert 0 <= k < n
        return hypot(vectors[k], vectors[k+n], vectors[k+2*n])

    @lru_cache(maxsize=4096)
    def read(t):
        k = ceil(10*t) + shift
        post = [norm(k+j) for j in range(5, 55)]
        before = [norm(k-1-j) for j in range(5, 55)]
        bins, old = detector(before)
        feat = [log(1e-14+x) for x in bins] + [p[k-1], p[k-1]-p[k-51]]
        feat += [bisect_left(s, t) - bisect_left(s, t-30) for s in starts]
        assert all(map(isfinite, feat))
        return feat, old, detector(post)[1], post


    def audit(b):
        k = ceil(10*b.time)
        marks = nearby(b.time,'5.8')
        earlier = [norm(k-1-j) for j in range(5,55)]
        later = [norm(k+j) for j in range(5,55)]
        def status(radius):
            bad = {int(10*t+D('.5'))-k+j for t,i,own in marks for j in range(-radius,radius+1)}
            return (certificate(earlier,{-6-j for j in bad}), certificate(later,{j-5 for j in bad}))
        near = [(abs(t-b.time), i, t-b.time) for t,i,_ in marks if i != b.line]
        closest = min(near, default=None)
        def vtest(direction):
            return vector_dip([[vectors[k+j+u*n] for j in direction] for u in range(3)])
        vr = vtest(range(-6,-56,-1)), vtest(range(5,55))
        bad = {int(10*t+D('.5'))-k-5 for t,_,_ in marks}
        return (status(0), status(1), (closest[1],float(closest[2])) if closest else None,
                vr, challenges(later, bad))

    census = Counter()
    cases = []
    due = D(0)
    for b in sorted(rows, key=lambda a: (a.time, a.line)):
        if b.own:
            continue
        t = b.time
        if t <= 30 or not allowed(t):
            census['time'] += 1
        elif not b.gaps or not D('.01') <= b.gaps[0] <= D('.5'):
            census['gap'] += 1
        elif sum(bisect_right(u, t+D('.05'))-bisect_left(u, t-D('.05')) for u in starts) > 1:
            census['competing'] += 1
        elif wearer(t, '.5'):
            census['wearer'] += 1
        elif t < due:
            census['spacing'] += 1
        else:
            due = t+12
            clean = not wearer(t, '5.8')
            single = all(i == b.line for _, i, _ in nearby(t, '5.8'))
            controls = [read(t-12*r) for r in range(1, 21) if eligible_donor(t-12*r)]
            if len(controls) < 4:
                census['history'] += 1
                continue
            feat, old, outcome, post = read(t)
            scales = [deviation(v) for v in zip(*(h[0] for h in controls))]

            def cost(row):
                return sum(abs(x-y)/s for x,y,s in zip(feat,row[0],scales) if s)

            best = sorted(controls, key=cost)[:8]
            probability = (sum(r[2] for r in best)+.125)/(len(best)+1)
            excess = outcome-old-fmean(r[2]-r[1] for r in best)
            mu = fmean(post)
            injected = [mu+.1*(v-mu) if 15 <= j < 35 else v for j,v in enumerate(post)]
            cases.append(Case(tag, b.line, clean, single, b.line in links, outcome, old,
                              probability, excess, detector(post, True), detector(injected)[1],
                              len(best), audit(b) if clean and not shift else ()))
            census['tested'] += 1
    assert sum(census.values()) == len(starts[0])
    if not shift:
        print(tag, 'outside', len(starts[0]), dict(census))
    return cases

def tail(values):
    wins = sum(v > 0 for v in values)
    n = sum(v != 0 for v in values)
    return sum(comb(n,k) for k in range(wins,n+1))/2**n


def report(rows, group, title, detail=False):
    support = [c for c in rows if c.tag in group]
    if not support:
        print(title, 0)
        return
    by = {t: [c for c in support if c.tag == t] for t in group}
    by = {t: l for t,l in by.items() if l}
    def averages(fn):
        return {t:fmean(fn(c) for c in l) for t,l in by.items()}

    def avg(fn):
        return fmean(averages(fn).values())
    post_pre = averages(lambda c:c.hit-c.past)
    def gain(c):
        return .1*(c.hit-c.prediction)-.0025
    savings = averages(gain)
    loss = avg(lambda c:(c.hit-c.prediction)**2)
    diff = avg(lambda c:c.hit-c.prediction)
    step = min(1-max(c.prediction for c in support), max(0, diff))
    paired = Counter((c.past,c.hit) for c in support)
    print(title, 'N/dates', len(support), len(by), 'pre+,post+,both', sum(c.past for c in support),
          sum(c.hit for c in support), paired[1,1], 'base loss, gain, post-pre, adjusted',
          *(round(v,8) for v in [loss, avg(gain), fmean(post_pre.values()), avg(lambda c:c.excess)]))
    if not detail:
        return
    print('tails gain, paired', tail(savings.values()), tail(post_pre.values()))
    print('mean rate, baseline, best step, gain', avg(lambda c:c.hit),
          avg(lambda c:c.prediction), step, 2*step*diff-step**2)
    print('SD, injected, eligible',sum(c.naive for c in support), sum(c.injected for c in support),
          len(support), 'donors', Counter(c.ndonor for c in support))
    for t in by:
        print(t,'N post pre both, gain, pre-difference',len(by[t]),sum(c.hit for c in by[t]),
              sum(c.past for c in by[t]),sum(c.hit and c.past for c in by[t]),
              round(savings[t],8),round(post_pre[t],8))
    groups = [{t} for t in by]
    if '078a' in by:
        groups.append({'078a','085a'})
    for criterion in (savings, post_pre):
        print('worst omission', min((fmean(v for k,v in criterion.items() if k not in g),
                                      ','.join(sorted(g))) for g in groups))
    for event in [(True,False),(False,True)]:
        print('example',event,next((c.line for c in support if (c.past,c.hit)==event),None))


def main(root):
    tags = timing(root)
    links = corroboration(tags)
    pins = checked(Path(__file__).parent/'translator/sensors.sha256', PIN)
    refs = {f[5:9]:(p,f) for p,f in (s.split() for s in pins.decode().splitlines())}
    results = defaultdict(list)
    for tag in EARLY+LATE:
        checksum, name = refs[tag]
        trace = movement(checked(root/'S06'/name, checksum))
        for shift in (0,-1,1):
            results[shift].extend(run(tag, tags[tag], links, trace, shift))
    for g in (EARLY, LATE):
        print('PANEL',g)
        r = results[0]
        report([c for c in r if c.clean],g,'wearer-clear',True)
        report(r,g,'prospective',True)
        report([c for c in r if c.single],g,'isolated')
        report([c for c in r if c.link],g,'reciprocal')
        for d in (-1,1):
            report([c for c in results[d] if c.clean],g,f'shift {d}')
        checks([c for c in r if c.clean and c.tag in g])
    controls()
    vector_controls()
    harmonic_check()


if __name__ == '__main__':
    main(Path(sys.argv[1]))
