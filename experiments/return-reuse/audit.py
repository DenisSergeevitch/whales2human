"""Rebuild both issue rosters from one S19A release. Standard library only."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
GROUP = {tag: i for i, tags in enumerate([
    '106a', '114b 100b 133a 134a', '119b 078a 085a 090b 091b 097a',
    '061b', '103a', '115b'], 1) for tag in tags.split()}


def checked(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'Wrong version of {Path(path).name}')
    return data.decode('utf-8-sig').splitlines()


@dataclass(frozen=True)
class Call:
    line: int
    role: str
    label: str
    start: int
    end: int
    clicks: tuple
    gaps: tuple
    valid: bool

    @property
    def form(self):
        return self.label, len(self.clicks)


def micros(x):
    return round(float(x or 0) * 1_000_000)


def records(path):
    raw = dict(enumerate(csv.DictReader(checked(path,
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')), 2))
    bounds = {r['tag'][-4:]: (micros(r['on_whale_s']), micros(r['off_whale_s']))
              for r in csv.DictReader(checked(ROOT/'experiments/behaviour-labels/deployments.csv',
                  'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'))}
    disputed = set()
    component = {i: i for i in raw}
    for r in csv.DictReader(checked(ROOT/'tools/coda-pairs.csv',
            '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')):
        if r['table'] != 'S19A':
            continue
        a, b = int(r['line']), int(r['other_line'])
        if all(float(raw[i]['Focal'] or 0) == 1 for i in (a, b)):
            disputed.update((a, b))
        old, new = component[a], component[b]
        for i in component:
            if component[i] == old:
                component[i] = new
    streams = defaultdict(list)
    for i, r in raw.items():
        tag = r['Tag'][-4:]
        if tag not in GROUP:
            continue
        t = micros(r['TsTo'])
        n = int(float(r['nClicks']))
        label = r['guy_coda_type'].strip()
        gaps = tuple(micros(r[f'ICI{j}']) for j in range(1, min(n, 41)))
        clicks = [t]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        lo, hi = bounds[tag]
        valid = (2 <= n <= 41 and all(15000 <= g <= 600000 for g in gaps)
                 and bool(label) and 'NOISE' not in label.upper()
                 and lo <= t <= clicks[-1] <= hi and i not in disputed)
        part = sum(t >= s for s in (15000000000, 24000000000)) if tag == '061b' else 0
        streams[tag, r['REC'], r['Bout'], part].append(
            Call(i, r['Whale'], label, t, clicks[-1], tuple(clicks), gaps, valid))
    return streams, component


def conflict(a, rows):
    for b in rows:
        if a == b:
            continue
        if a.start <= b.end + 2000 and b.start <= a.end + 2000:
            if any(abs(x-y) <= 2000 for x in a.clicks for y in b.clicks):
                return True
        if abs(a.start-b.start) <= 2000000 and len(a.gaps) == len(b.gaps):
            if all(abs(x-y) <= 2000 for x, y in zip(a.gaps, b.gaps)):
                return True
    return False


def issue(rows, j):
    u, v = rows[j:j+2]
    if not (u.valid and v.valid and u.role != v.role and
            u.end < v.start <= u.start+10000000):
        return
    prev = {r.role: r for r in rows[:j]}
    q, w = prev.get(u.role), prev.get(v.role)
    if not (q and w and q.valid and w.valid and q.end < u.start and w.end < v.start
            and u.start-q.start <= 15000000 and v.start-w.start <= 15000000):
        return
    parent = q.label == u.label != v.label
    switch = w.label != v.label
    if not (parent or switch):
        return
    t = v.end + 600000
    past = [r for r in rows if r.start < t]
    if any(r != v and r.end >= v.start for r in past):
        return
    if any(conflict(r, past) for r in (q, u, w, v)):
        return
    freq = Counter(r.form for r in past if r.valid and r.end < v.start)
    h = {f: n / (2 * freq.total()) for f, n in freq.items()}
    h[u.form] += 1/3
    h[q.form] += 1/6
    return q, u, w, v, t, parent, switch, h


def losses(h, w, v, x):
    def score(old, latest):
        return sum(((1-old-latest)*h.get(f, 0) + old*(f == w)
                    + latest*(f == v) - (f == x))**2
                   for f in sorted(h.keys() | {v, x}))
    return score(0, 0), score(.05, .05), score(.1, 0)


def rebuild(streams):
    first, second, scores, hits = {}, {}, {}, {}
    for (tag, *_), calls in streams.items():
        rows = sorted(calls, key=lambda a: (a.start, a.line))
        for j in range(len(rows)-1):
            decision = issue(rows, j)
            if not decision:
                continue
            q, u, w, v, t, parent, switch, h = decision
            past = [a for a in rows if a.start < t]
            sentinel = replace(u, line=-1, start=t, end=t, clicks=(t,), gaps=())
            assert decision == issue(past, j) == issue(past + [sentinel], j)
            end = t + 10000000
            x = next((r for r in rows if r.role == u.role and t <= r.start <= end), None)
            state = 'scored'
            if x is None:
                state = 'gap' if rows[-1].start >= end else 'edge'
            elif not x.valid or conflict(x, rows):
                state = 'unclear'
            key = (q.line, u.line, w.line, v.line, x.line if x else 0)
            if parent:
                outcome = state
                if state == 'scored':
                    outcome = {u.label: 'keep', v.label: 'copy'}.get(x.label, 'third')
                first[key] = (tag, int(switch), outcome)
            if switch:
                second[key] = (tag, int(parent), state)
                if state == 'scored':
                    hits[key] = ''.join(letter for letter, call in zip('WVU', (w, v, u))
                                        if call.form == x.form) or '-'
                    scores[key] = losses(h, w.form, v.form, x.form)
    return first, second, scores, hits


def check(first, second, a, b):
    published = {}
    for line in checked(a, '1a2f834f922cd90bc589e9da252efc49f6b269400f6f112562dcc2d345fa0e6c'):
        if line.startswith('case '):
            fields = line.split()
            published[tuple(map(int, fields[1:6]))] = int(fields[6]), fields[7]
    observed = {k: v[1:] for k, v in first.items()}
    assert published == observed, published.items() ^ observed.items()
    published = {}
    for line in checked(b, '01ad734636ce619f2c9c8b8c0bffd6f4b5fb1422fc267873aa7a5382e4f51287')[1:]:
        if line.startswith('first exclusions'):
            break
        fields = line.split()
        published[tuple(map(int, fields[1:6]))] = fields[0], int(fields[6]), fields[7]
    assert published == second, published.items() ^ second.items()


def report(first, second, scores, hits, component):
    for name, table in [('first', first), ('second', second)]:
        print(name, len(table), sorted(Counter(v[2] for v in table.values()).items()))
    both = first.keys() & second.keys()
    print('shared issues', len(both), sorted(Counter(second[k][2] for k in both).items()))
    a = {k for k, v in first.items() if v[2] in ('keep', 'copy', 'third')}
    b = set(scores)
    shared, extra = a & b, b-a
    print('scored first second shared union X paired-X', len(a), len(b), len(shared),
          len(a|b), len({k[-1] for k in a|b}), len({component[k[-1]] for k in a|b}))
    used = {i for k in a for i in k}
    print('extra sharing lines', sum(bool(used.intersection(k)) for k in extra))
    tags = {k: v[0] for k, v in (first | second).items()}
    def dates(keys):
        return {tags[k] for k in keys}
    def groups(keys):
        return {GROUP[t] for t in dates(keys)}
    for name, keys in [('first', a), ('switch', shared), ('second', b)]:
        print(name, sorted(dates(keys)), sorted(groups(keys)))
    common = {k for k in b if tags[k] in dates(shared)}
    def summary(keys):
        if not keys:
            return []
        return [mean(mean(scores[k][i] for k in sorted(keys) if tags[k] == tag)
                     for tag in sorted(dates(keys))) for i in range(3)]
    def gains(keys):
        h, split, older = summary(keys)
        return h-older, split-older
    print('sample N dates groups H split W H-W split-W')
    for name, keys in [('shared', shared), ('same_dates', common), ('all', b),
                       ('added', extra), ('added_same_dates', common-shared),
                       ('added_other_dates', b-common),
                       ('outside_first_dates', {k for k in b if tags[k] not in dates(a)}),
                       ('outside_first_groups', {k for k in b if GROUP[tags[k]] not in groups(a)})]:
        def show(label, subset):
            vals = summary(subset) + list(gains(subset)) if subset else []
            print(label, len(subset), len(dates(subset)), len(groups(subset)),
                  *(f'{x:+.6f}' for x in vals))
        show(name, keys)
        for tag in sorted(dates(keys)):
            show(tag, {k for k in keys if tags[k] == tag})
        for g in sorted(groups(keys)):
            show(f'omit-{g}', {k for k in keys if GROUP[tags[k]] != g})
    for i, rival in enumerate(['history', 'split']):
        x, y, z = [gains(keys)[i] for keys in (shared, common, b)]
        print(rival, 'change within, across', f'{y-x:+.6f}', f'{z-y:+.6f}')
        print('flip when dropping X', [(k[-1], round(gains(shared-{k})[i], 6))
              for k in sorted(shared) if x*gains(shared-{k})[i] <= 0])
    print('tag Q U W V X shared common-line hits H split W')
    for k in sorted(b):
        print(tags[k], *k, int(k in a), len(used.intersection(k)), hits[k],
              *(f'{x:.6f}' for x in scores[k]))


if __name__ == '__main__':
    streams, component = records(sys.argv[1])
    print(sum(map(len, streams.values())), 'rows', len(streams), 'streams')
    first, second, scores, hits = rebuild(streams)
    check(first, second, *sys.argv[2:])
    report(first, second, scores, hits, component)
