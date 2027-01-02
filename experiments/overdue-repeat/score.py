"""Forecast a listed return after a missed slot. See plan.md."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import accumulate
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import s06

S = 1_000_000
TAGS = '14_106a 14_114b 14_119a 15_061b 15_078a 15_085a 15_090a 15_091b 15_097a 15_100b 16_103a 16_115b 16_133a 16_134a'.split()


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def inputs(folder):
    pins = {}
    for line in (ROOT / 'experiments/inputs.sha256').read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            digest, name = line.split()
            pins[name] = digest

    def verified(name):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        return path

    rows = read(verified('S19A/dswp-2014-2016-retagged-maor-2025.csv'))
    by_tag = defaultdict(list)
    names = defaultdict(set)
    for i, row in enumerate(rows, 2):
        tag = row['Tag'][2:]
        by_tag[tag].append(i)
        if row['Name'] != 'UNID':
            names[tag[:3]].add(row['Name'])
    groups = {t[3:6]: t[3:6] for t in TAGS}
    for x in groups:
        for y in groups:
            if names[x] & names[y]:
                a, b = groups[x], groups[y]
                for z in groups:
                    if groups[z] in (a, b):
                        groups[z] = min(a, b)
    dual = set()
    for pair in read(ROOT / 'tools/coda-pairs.csv'):
        if pair['table'] == 'S19A':
            link = int(pair['line']), int(pair['other_line'])
            if all(rows[i-2]['Focal'] == '1.0' for i in link):
                dual.update(link)
    bounds = {r['tag']: (int(r['on_whale_s'])*S, int(r['off_whale_s'])*S)
              for r in read(ROOT / 'experiments/behaviour-labels/deployments.csv')}
    print('all rows', len(rows), 'connected groups', groups)
    for t in TAGS:
        tag = t[3:]
        path = verified('S06/sw' + t + ('prh13.mat' if tag == '134a' else 'prh10.mat'))
        mat = s06.loadmat(path, variable_names=['p', 'fs'], repair=('faults',), squeeze_me=True)
        calls = [call(i, rows[i-2]) for i in by_tag[tag]]
        yield tag, sorted(calls, key=lambda a: (a.t, a.i)), (
            bounds['sw'+t], mat['p'], float(mat['fs']), groups[tag[:3]], dual)


@dataclass(frozen=True)
class Call:
    i: int
    t: int
    role: int
    key: tuple
    gaps: tuple
    clicks: tuple
    form: tuple
    valid: bool


def call(i, row):
    t = round(float(row['TsTo'])*S)
    role = int(row['Whale'])
    n = int(row['nClicks'])
    gaps = tuple(round(float(row[f'ICI{k}'] or 0)*S) for k in range(1, min(41, n)))
    return Call(i, t, role, (row['Tag'], row['REC'], row['Bout'], role),
                gaps, tuple(accumulate(gaps, initial=t)), (row['guy_coda_type'], n),
                row['Focal'] == ('1.0' if role == 1 else '0.0'))


@dataclass(frozen=True)
class Issue:
    tag: str
    group: str
    a: Call
    history: tuple
    at: int
    lo5: int
    hi5: int
    repeat: bool
    features: tuple
    hit: int = 0
    flags: str = ''


def predict(tag, calls, a, sensors):
    bounds, depth, fs, group, _ = sensors
    at = a.clicks[2] + 100000
    past = [c for c in calls if c.t < at]
    if any(c.role == 1 and c.t >= a.t for c in past):
        return 'B by issue'
    if any(c != a and c.t >= a.t for c in past):
        return 'other by issue'
    older = [c for c in past if c.key == a.key and c.t < a.t]
    if not older or a.t - older[-1].t > 15*S or older[-1].clicks[2] >= a.t:
        return 'no recent A'
    first = older[-1]
    bs = [c for c in past if c.role == 1]
    if len(bs) < 2:
        return 'short B history'
    b0, b = bs[-2:]
    four = b0, b, first, a
    if any(not c.valid or min(c.gaps[:2]) < 15000 or
           sum(k.t == c.t for k in past) != 1 for c in four):
        return 'bad prefix'
    if any(c.form[1] > 41 or min(c.gaps) < 15000 or c.clicks[-1]+500000 >= at
           for c in (b0, b)):
        return 'B not usable'
    if min(c.t for c in four) < bounds[0] or at + 4*S > bounds[1]:
        return 'bounds'
    p = b.t - b0.t
    if not S <= p <= 8*S:
        return 'period'
    if not b.t <= first.t < b.t+p:
        return 'A1 outside'
    if 5*(a.t-b.t) <= 6*p or at-b.t > 20*S:
        return 'not overdue or too late'
    ix = [math.ceil(x*fs/S)-1 for x in (at, at-5*S)]
    if min(ix) < 0 or max(ix) >= len(depth) or not np.isfinite(depth[ix]).all():
        return 'depth'
    now, before = map(float, depth[ix])
    repeat = all(4*y <= 5*x and 4*x <= 5*y for x, y in zip(a.gaps[:2], first.gaps[:2]))
    local = [c for c in past if c.t >= at-10*S]
    features = ((at-b.t)/(2*S), p/(2*S), (at-b.t)/p, (a.t-first.t)/(2*S),
                sum(c.role == 1 for c in local)/3, sum(c.role != 1 for c in local)/3,
                now/10, (now-before)/5, b0.form, b.form, b0.form == b.form)
    return Issue(tag, group, a, (b0, b, first), at, 5*b.t+4*p, 5*b.t+6*p, repeat, features)


def evaluate(x, calls, sensors):
    _, depth, fs, _, dual = sensors
    hit = next((c for c in calls if c.role == 1 and x.at <= c.t < x.at+4*S), None)
    flags = ''
    for lo, hi, labels in [(x.lo5, x.hi5, 'DC'), (5*x.at, 5*(x.at+4*S), 'dc')]:
        start = math.ceil((lo-2.5*S)*fs/(5*S))
        end = math.floor((hi+2.5*S)*fs/(5*S))
        window = depth[max(start, 0):end+1]
        if start < 0 or end >= len(depth) or not len(window) or not np.all((window >= 2) & (window <= 200)):
            flags += labels[0]
        if any(c.role != 1 and any(lo <= 5*t <= hi for t in c.clicks) for c in calls):
            flags += labels[1]
    four = (*x.history, x.a)
    if any(c.i != k.i and abs(t-u) <= 2000 for c in four for t in c.clicks[:3]
           for k in calls if k.t < x.at for u in k.clicks if u < x.at):
        flags += 'X'
    if any(c and c.i in dual | {52, 129} for c in (*four, hit)):
        flags += 'Q'
    return replace(x, hit=hit.i if hit else 0, flags=flags)


def collect(folder):
    issues, hidden = [], []
    counts = Counter()
    for tag, calls, sensors in inputs(folder):
        print('view', tag, len(calls), 'B', sum(c.role == 1 for c in calls))
        for a in calls:
            if a.role == 1:
                continue
            x = predict(tag, calls, a, sensors)
            if isinstance(x, str):
                counts[x] += 1
                last = next((c for c in reversed(calls) if c.role == 1 and c.t < a.t), None)
                if last:
                    reduced = [c for c in calls if c != last]
                    z = predict(tag, reduced, a, sensors)
                    if isinstance(z, Issue) and z.lo5 <= 5*last.t <= z.hi5:
                        hidden.append((last.i, evaluate(z, reduced, sensors)))
                continue
            # Hide future clicks as well as future onsets. A2 need not be complete.
            truncated = []
            for c in calls:
                if c.t < x.at:
                    prefix = tuple(u for u in c.clicks if u < x.at)
                    truncated.append(replace(c, clicks=prefix, gaps=c.gaps[:len(prefix)-1]))
            cue = next(c for c in truncated if c.i == a.i)
            assert replace(x, a=cue) == predict(tag, truncated, cue, sensors)
            b = x.history[1]
            fake = replace(b, i=-1, t=x.at, clicks=tuple(x.at+u-b.t for u in b.clicks))
            boundary = truncated + [fake]
            assert replace(x, a=cue) == predict(tag, boundary, cue, sensors)
            assert evaluate(x, boundary, sensors).hit == -1
            issues.append(evaluate(x, calls, sensors))
    print('excluded', counts)
    print('tag b0 b1 A1 A2 repeat B-return flags (hidden B)')
    for removed, x in [(0, x) for x in issues] + hidden:
        print(x.tag, *(c.i for c in x.history), x.a.i, int(x.repeat), x.hit, x.flags or '-', removed)
    return issues, hidden


def distance(x, y):
    return sum(abs(a-b) if i < 8 else int(a != b)
               for i, (a, b) in enumerate(zip(x.features, y.features)))


def split(xs, key):
    out = defaultdict(list)
    for x in xs:
        out[key(x)].append(x)
    return out


def rates(xs):
    return ' '.join(f'{sum(bool(x.hit) for x in arm)}/{len(arm)}'
                    for arm in ([x for x in xs if x.repeat], [x for x in xs if not x.repeat]))


def report(xs, detail=False):
    losses = {}
    movable = []
    edges = []
    for label in split(xs, lambda x: x.a.key).values():
        if len(set(x.repeat for x in label)) == 2:
            movable.extend(label)
        for j, x in enumerate(label):
            near = sorted((y for y in xs if x.group != y.group),
                          key=lambda y: (distance(x, y), y.a.i))[:10]
            base = (1+sum(bool(y.hit) for y in near))/(2+len(near))
            losses[x.a.i] = [float((min(1, base+.1*flag)-bool(x.hit))**2)
                             for flag in (False, x.repeat, label[j-1].repeat)]
            if x.repeat:
                for y in label:
                    if not y.repeat and x.history[1] != y.history[1] and all(
                            abs(x.features[k]-y.features[k]) <= 1 for k in (0, 1)):
                        edges.append((distance(x, y), x.a.i, y.a.i, x, y))
    used = set()
    pairs = []
    for _, i, j, x, y in sorted(edges):
        if not used.intersection((i, j)):
            pairs.append((x, y))
            used.update((i, j))

    def loss(items):
        days = split(items, lambda x: x.tag)
        if not days:
            return '-'
        values = np.mean([np.mean([losses[x.a.i] for x in day], axis=0)
                          for day in days.values()], axis=0)
        return ' '.join(f'{v:.6f}' for v in values)

    if detail:
        for tag, day in split(xs, lambda x: x.tag).items():
            print(tag, rates(day), loss(day))
        for x, y in pairs:
            print('match', x.a.i, y.a.i, bool(x.hit), bool(y.hit))
        for flag in 'DCdcXQ':
            print(flag, rates([x for x in xs if flag in x.flags]))
        for repeat in (True, False):
            arm = [x for x in xs if x.repeat == repeat]
            print('arm', repeat, 'no mark', sum(not x.hit for x in arm),
                  'slot clean', rates([x for x in arm if not set(x.flags) & set('DC')]),
                  'response clean', rates([x for x in arm if not set(x.flags) & set('dc')]))
        print('unique B last, returns, local roles', len(set(x.history[1].i for x in xs)),
              len(set(x.hit for x in xs if x.hit)), len(set(x.a.key for x in xs)))
    print('all', rates(xs), loss(xs), 'movable', rates(movable), loss(movable),
          'pairs', len(pairs), Counter((bool(x.hit), bool(y.hit)) for x, y in pairs))
    if pairs:
        dates = split(pairs, lambda pair: pair[0].tag)
        diff = {tag: mean(bool(x.hit)-bool(y.hit) for x, y in day) for tag, day in dates.items()}
        print('paired difference', diff, mean(diff.values()))


if __name__ == '__main__':
    data, planted = collect(Path(sys.argv[1]))
    for name, xs in [('issued', data), ('hidden', [x for _, x in planted])]:
        print(name, rates(xs), 'slot depth clear', rates([x for x in xs if 'D' not in x.flags]),
              'slot free', rates([x for x in xs if 'C' not in x.flags]),
              'both', rates([x for x in xs if not set(x.flags) & set('DC')]))
    for sample in [data, [x for x in data if not x.flags]]:
        print('sample', len(sample))
        report(sample, True)
        for key in sorted({x.group for x in sample}):
            print('without', key, end=' ')
            report([x for x in sample if x.group != key])
