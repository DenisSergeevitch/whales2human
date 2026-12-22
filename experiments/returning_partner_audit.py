"""Independent audit of returning-partner-plan.md. Input: python3 -I returning_partner_audit.py retag.csv"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal as D
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from statistics import mean

DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091b sw097a sw100b sw103a sw115b sw133b sw134a'.split()
LIMITS = dict(zip(DEV[:6], [30655, 23390, 33470, 26830, 35600, 34260]))
Mark = namedtuple('Mark', 'line role t third shape pulse')
Row = namedtuple('Row', 'group a x f near far y pick stale')


def marks(path, reject_missing=True):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Wrong S19A checksum')
    groups = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as fp:
        for i, v in enumerate(csv.DictReader(fp), 2):
            key = v['Tag'], v['REC'], v['Bout']
            if key[0] not in DEV + LATER:
                continue
            t, u, w = (round(D(v[k]) * 1000000) for k in ('TsTo', 'ICI1', 'ICI2'))
            shape = None
            if min(u, w) >= 15000 and max(u, w) <= 600000:
                shape = (Q(u, u+w), Q(w, u+w))
            lo, med, hi = sorted(D(v[f'IPI{k}'] or 0) for k in (1, 2, 3))
            pulse = med if lo > 0 and (not reject_missing or hi < 65535) and hi-lo <= D('.1') else None
            groups[key].append(Mark(i, int(v['Whale']), t, t+u+w, shape, pulse))
    return groups


def prediction(a, group):
    if not a.shape:
        return None
    visible = [m for m in group if a.t-30000000 <= m.t <= a.third]
    starts = set(m.t for m in visible)
    if len(visible) != len(starts) or max(starts) > a.t:
        return None
    history = sorted((m for m in visible if m != a), key=lambda m: m.t)
    by_role = {m.role: m for m in history if m.role != a.role}
    prior = [m for m in history if m.role == a.role]
    if len(by_role) < 2 or not prior or not prior[-1].shape:
        return None
    near, far = sorted(by_role.values(), key=lambda m: -m.t)[:2]
    x = prior[-1]
    f = next((m for m in history if m.t > x.t), None)
    if not f or f.role not in (near.role, far.role) or not 100000 <= f.t-x.third <= 4000000:
        return None

    def choose(other):
        if not other or not other.shape:
            return None
        ratios = [m/n for m,n in zip(x.shape, other.shape)]
        change = max(ratios) > Q(23,20) or min(ratios) < Q(20,23)
        return near.role+far.role-f.role if change else f.role

    return x, f, near, far, choose(a), choose(prior[-2] if len(prior)>1 else None)


def cases(groups, tags, release=False, margin=100000):
    dispositions = Counter()
    rows = []
    for key, group in groups.items():
        if key[0] not in tags:
            continue
        if release:
            group = [m for m in group if m.t < (LIMITS[key[0]]-30)*1000000]
        for a in sorted(group, key=lambda x: x.t):
            data = prediction(a, group)
            if data is None:
                continue
            x, f, near, far, pick, stale = data
            future = sorted((m for m in group if m.t > a.third), key=lambda m: m.t)
            if not future or future[0].t-a.third > 4000000:
                dispositions['missing'] += 1
            elif len(future) > 1 and future[0].t == future[1].t:
                dispositions['tied'] += 1
            elif future[0].t-a.third < margin:
                dispositions['early'] += 1
            elif future[0].role == a.role:
                dispositions['same'] += 1
            elif future[0].role not in (near.role, far.role):
                dispositions['outsider'] += 1
            else:
                dispositions['scored'] += 1
                rows.append(Row(key, a, x, f, near, far, future[0], pick, stale))
    return rows, dict(dispositions)


def pulse_screens(r):
    anchors = r.a, r.near, r.far
    if not all(m.pulse for m in anchors) or any(abs(x.pulse-y.pulse) < D('.25') for x,y in combinations(anchors, 2)):
        return 0
    for level, m in enumerate((r.y, r.x, r.f), 1):
        if not m.pulse or not all((abs(a.pulse-m.pulse) <= D('.1') if a.role == m.role
                                   else abs(a.pulse-m.pulse) >= D('.25')) for a in anchors):
            return level
    return 4


def counts(rows):
    return (len(rows), sum(r.pick == r.y.role for r in rows), sum(r.f.role == r.y.role for r in rows),
            sum(r.near.role == r.y.role for r in rows), sum(r.pick != r.f.role for r in rows))


def stats(rows):
    hits = defaultdict(list)
    for r in rows:
        hits[r.group[0]].append(r)
    gains = []
    for k in sorted(hits):
        n, p, f, h, c = counts(hits[k])
        gains.append(Q(p-f,n))
        print(k, n,p,f,h,c, 'gain', round(float(gains[-1]*100), 5), file=sys.stderr)
    if gains:
        tail = sum(sum(i*j for i,j in zip(gains, signs)) >= sum(gains) for signs in product([-1,1],repeat=len(gains)))
        print('gain', float(100*mean(gains)), 'tail', tail, 2**len(gains), file=sys.stderr)
    keep, used = [], set()
    for r in rows:
        ids = {x.line for x in r[1:7]}
        if not used.intersection(ids):
            keep.append(r)
            used.update(ids)
    stale = [r for r in rows if r.stale is not None]
    print('disjoint', counts(keep), 'stale', counts(stale), sum(r.stale==r.y.role for r in stale), file=sys.stderr)
    print('pulse (cumulative)', [counts([r for r in rows if pulse_screens(r)>=i]) for i in range(1,5)], file=sys.stderr)
    strata = defaultdict(lambda: defaultdict(list))
    for r in rows:
        key = (r.group, r.a.role, r.f.role, r.near.role+r.far.role-r.f.role)
        strata[key][r.pick != r.f.role].append(int(r.y.role != r.f.role))
    days = defaultdict(list)
    for k,z in strata.items():
        if len(z) == 2:
            days[k[0][0]].append(mean(z[True])-mean(z[False]))
    print('strata, mixed, day effects', len(strata), sum(map(len,days.values())),
          {k:mean(v) for k,v in days.items()}, file=sys.stderr)
    print('changed,switched', Counter((r.pick!=r.f.role,r.y.role!=r.f.role) for r in rows),file=sys.stderr)


if __name__ == '__main__':
    data = marks(Path(sys.argv[1]))
    literal = marks(Path(sys.argv[1]), reject_missing=False)
    out = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    out.writerow('a x f recent older outcome predicted actual'.split())
    for tags in (DEV,LATER):
        sample, flow = cases(data,tags)
        print('N forecast last-follower recency changed', counts(sample),flow,file=sys.stderr)
        stats(sample)
        raw = cases(literal,tags)[0]
        print('literal pulse',Counter(map(pulse_screens,raw)),file=sys.stderr)
        print('margin', counts(cases(data,tags,margin=300000)[0]),file=sys.stderr)
        for r in sorted(sample, key=lambda v:v.a.line):
            out.writerow([m.line for m in r[1:7]]+[r.pick,r.y.role])
    print('release',counts(cases(data,LIMITS,release=True)[0]),file=sys.stderr)
