"""Fixed ordinal alignment on Gulf detections and corrected Pacific lists."""
from collections import defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
TOL = D('.75')


def table(name, digest):
    path = HERE/name
    data = path.read_bytes() if path.exists() else subprocess.check_output(
        ['git', 'show', 'HEAD:experiments/'+name], cwd=HERE)
    assert sha256(data).hexdigest() == digest
    return list(csv.DictReader(data.decode().splitlines()))


def panels():
    gulf = table('gulf-fast-start/calls.csv',
        'd121f06b5e96898b7c2b0bf4d6a972b4ccc4081c4c5b67104ee80acbbd6423cc')
    assert all(r['deployment'] != 'dep01_s6' and
               ('_s9' not in r['deployment'] or r['file'][:8] < '20200402') for r in gulf)
    yield 'gulf', gulf
    pacific = table('distil-echoes/pacific_calls.csv',
        '358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8')
    yield 'pacific', pacific
    faint = table('distil-echoes/faint.csv',
        'c3e8c6df19d5a3285e6b7ebb870c1019259b3e9799219a27d436627adf6c9b36')
    def key(r):
        return r['deployment'], r['file'], round(float(r['start']), 3)
    bad = {key(r) for r in faint if D(r['level_again']) < 24}
    yield 'remeasured', [r for r in pacific if key(r) not in bad]
    delta = table('distil-echoes/mended-calls.csv',
        'e6dd0141d0e4af9ee55e25ded1d2d08cb02128a46e9cf1f28babacaef3f0cc52')
    fixed = [r for r in pacific if not any(d['what']=='out' and key(d)[:2]==key(r)[:2]
             and abs(D(d['start'])-D(r['start'])) < D('.003') for d in delta)]
    assert len(fixed) == len(pacific)-10
    yield 'mended', fixed + [d for d in delta if d['what']=='in']


def events(rows, screen):
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        times = tuple(accumulate(map(D, r['gaps'].split()), initial=1000*D(r['start'])))
        groups[r['deployment'], r['file']].append((times[0], i, times))
    for (dep, name), calls in groups.items():
        fmt = '%Y%m%d_%H%M%S' if dep.startswith('dep') else '%y%m%d_%H%M%S'
        origin = datetime.strptime('_'.join(name.split('.')[0].split('_')[-2:]), fmt)
        used = defaultdict(list)
        for (s, i, a), (t, j, b) in combinations(sorted(calls), 2):
            if t-s < 500:
                band = 'near'
            elif 1000 <= t-s < 3000:
                band = 'control'
            else:
                continue
            if screen != 'all' and any(abs(x-y)<=1 for x in a for y in b):
                continue
            if screen == 'disjoint':
                if any(abs(x-y)<=1 for x in a+b for y in used[band]):
                    continue
                used[band].extend(a+b)
            delta = [y-x for x,y in zip(a,b)]
            passed = len(delta)>=3 and max(abs(z-sorted(delta[:3])[1]) for z in delta[:3]) <= TOL
            valid = passed and len(delta)>=4
            hit = valid and abs(delta[3]-sorted(delta[:3])[1])<=TOL
            future = valid and min(a[3], b[3]) > max(a[2], b[2])
            day = (origin+timedelta(seconds=int(s/1000))).date()
            yield (dep, name), day, {i,j}, band, passed, valid, hit, future


def summary(data, screen, n, pairs, group, band):
    sub = [r for r in pairs if r[3]==band]
    other = [r for r in pairs if r[3]!=band]
    def ids(rr):
        return {i for r in rr for i in r[2]}
    def files(rr):
        return {r[0] for r in rr}
    out = dict(data=data, screen=screen, catalogue=n, group=group, band=band,
               pairs=len(sub), calls=len(ids(sub)), files=len(files(sub)), days=len({r[1] for r in sub}),
               shared_files=len(files(sub)&files(other)), shared_calls=len(ids(sub)&ids(other)),
               prefix=sum(r[4] for r in sub), measurable=sum(r[5] for r in sub),
               continued=sum(r[6] for r in sub), future=sum(r[7] for r in sub),
               future_hits=sum(r[6] and r[7] for r in sub))
    valid = [r for r in sub if r[5]]
    out.update(pass_deployments=len({r[0][0] for r in valid}), pass_files=len(files(valid)),
               pass_days=len({r[1] for r in valid}), pass_calls=len(ids(valid)))
    if screen == 'disjoint':
        assert len(ids(sub)) == 2*len(sub)
    for level, key in [('deployment', lambda r:r[0][0]), ('day', lambda r:r[1])]:
        rates = []
        values = {key(r) for r in sub}
        for omit in values:
            left = [r for r in sub if r[5] and key(r)!=omit]
            if left:
                rates.append(Fraction(sum(r[6] for r in left), len(left)))
        out[level+'_empty'] = len(values)-len(rates)
        out[level+'_min'] = str(min(rates)) if rates else ''
        out[level+'_max'] = str(max(rates)) if rates else ''
    return out


def audit():
    for name, rows in panels():
        for screen in ('all','veto','disjoint'):
            pairs = list(events(rows, screen))
            for group in ['all'] + sorted({p[0][0] for p in pairs}):
                pool = [p for p in pairs if group=='all' or p[0][0]==group]
                for band in ('near','control'):
                    yield summary(name, screen, len(rows), pool, group, band)


if __name__ == '__main__':
    out = list(audit())
    with (HERE/'id-echofolds.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        w.writeheader()
        w.writerows(out)
