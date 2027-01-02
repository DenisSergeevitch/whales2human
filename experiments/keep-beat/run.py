"""Do the starts following a return keep the old pace? Python 3.10+."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

TAGS = '106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a'.split()
D = Decimal


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Expected the pinned S19A table')
    groups = defaultdict(list)
    t, role, clicks = {}, {}, {}
    with path.open(encoding='utf-8') as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row['Tag'][2:]
            if tag not in TAGS:
                continue
            groups[tag, row['REC'], row['Bout']].append(i)
            role[i] = int(row['Whale'])
            t[i] = D(row['TsTo'])
            clicks[i] = [t[i]]
            for k in range(1, 41):
                gap = D(row['ICI'+str(k)] or '0')
                if gap > 0:
                    clicks[i].append(clicks[i][-1]+gap)
    ties, suspect = set(), set()
    for seq in groups.values():
        seq.sort(key=t.get)
        freq = Counter(t[i] for i in seq)
        ties.update(i for i in seq if freq[t[i]] > 1)
        for k, i in enumerate(seq):
            if i-2 in (899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799):
                suspect.add(i)
            for j in seq[k+1:]:
                if t[j]-clicks[i][-1] >= D('.001'):
                    break
                if role[i] != role[j] and any(abs(x-y) < D('.001') for x in clicks[i] for y in clicks[j]):
                    suspect.update((i, j))
    return groups, t, role, ties, suspect


def history(ids, t):
    used = ids[-1:]
    intervals = []
    for i in ids[-6:-1][::-1]:
        gap = t[used[-1]]-t[i]
        if gap > 30:
            break
        intervals.append(gap)
        used.append(i)
    if len(intervals) >= 2 and D('1.5') <= median(intervals) <= 8:
        return median(intervals), used


class Beat(NamedTuple):
    key: tuple
    anchor: int
    d: Decimal
    p: Decimal
    q: Decimal
    steady: bool
    both: bool
    a: int | None
    b: int | None

    @property
    def group(self):
        tag = self.key[0]
        return {'091b': '090b', '134a': '133a'}.get(tag, tag)


def project(groups, t, role, bad, flow):
    beats = []
    for key, seq in groups.items():
        past = defaultdict(list)
        for k, i in enumerate(seq):
            a = role[i]
            past[a].append(i)
            ah = history(past[a], t)
            if not ah:
                flow['no period'] += 1
                continue
            p, ai = ah
            d = t[i]+p
            first_a = next((j for j in seq[k+1:] if role[j] == a), None)
            if first_a and t[first_a] < d:
                flow['early'] += 1
                continue
            last = next((j for j in reversed(seq) if role[j] != a and t[j] < d), None)
            if last is None or d-t[last] > 10:
                flow['no recent B'] += 1
                continue
            b = role[last]
            bs = [j for j in seq if role[j] == b]
            bh = history([j for j in bs if t[j] < d], t)
            if not bh:
                flow['no B history'] += 1
                continue
            q, bi = bh
            if bad.intersection(ai+bi):
                flow['history flag'] += 1
                continue

            def steady(ids, m):
                return all(abs(t[x]-t[y]-m) <= D('.5') for x, y in zip(ids, ids[1:]))

            sa = steady(ai, p)
            first_b = next((j for j in bs if t[j] >= d), None)
            beats.append(Beat(key+(a, b), i, d, p, q, sa, sa and steady(bi, q), first_a, first_b))
    return beats


def issue(c, t, bad):
    if not c.b or t[c.b]-c.d >= c.p/2:
        return 'no B in window'
    if c.a and t[c.a] <= t[c.b]:
        return 'A first or tied'
    return 'B flag' if c.b in bad else 'issued'


class Pathway(NamedTuple):
    c: Beat
    start: Decimal
    lines: tuple
    status: str
    gaps: tuple

    def wait(self):
        return t[self.lines[0]]-self.start

    def errors(self):
        return [abs(t[j]-t[i]-self.c.p) for i, j in zip(self.lines, self.lines[1:])]

    def metrics(self):
        first, second = self.lines[:2]
        gap = t[second]-t[first]
        p, q = self.c.p, self.c.q
        on1 = abs(t[first]-self.c.d) <= D('.5')
        on2 = abs(t[second]-self.c.d-p) <= D('.5')
        error = abs(gap-p)
        prior = abs(self.gaps[0]-p)
        return (error, prior, error-prior, abs(gap-q), abs(gap-(p+q)/2),
                abs(gap-D('4.2865875')), int(self.wait()<=1),
                int(error<=D('.5')), int(on1), int(on2), int(on1 and on2))

    def older(self):
        p = median(self.gaps[1:])
        a, b = self.lines[:2]
        return abs(t[b]-t[a]-p)-abs(self.gaps[0]-p)


def path(c, x, bad):
    seq = groups[c.key[:3]]
    ids = [i for i in seq if role[i] == c.key[3]]
    k = ids.index(c.anchor)
    used = history(ids[:k+1], t)[1]
    gaps = tuple(t[i]-t[j] for i, j in zip(used, used[1:]))
    start = prev = c.d+x
    seen = []
    status = 'complete'
    for pos in range(k+1, k+4):
        if pos >= len(ids):
            status = 'missing'
            break
        j = ids[pos]
        assert t[j] > prev
        if t[j]-prev > 10:
            status = 'long'
            break
        if j in bad:
            status = 'flag'
            break
        seen.append(j)
        prev = t[j]
    return Pathway(c, start, tuple(seen), status, gaps)


def summarize(rows, values):
    by = defaultdict(list)
    for row in rows:
        by[row[0].c.group].append(values(row))
    return {g: [mean(v) for v in zip(*items)] for g, items in by.items()}


def avg(by):
    return [round(float(mean(col)), 6) for col in zip(*by.values())]


def report(label, pairs):
    if not pairs:
        print(label, 0)
        return
    by = summarize(pairs, lambda r: (r[0].errors()[0], r[1].errors()[0]))
    gains = [b-a for a, b in by.values()]
    omit = [mean(gains[:j]+gains[j+1:]) for j in range(len(by)) if len(by)>1]
    pooled = mean(b.errors()[0]-a.errors()[0] for a, b in pairs)
    print(label, len(pairs), len(by), 'group', avg(by), 'gain', float(mean(gains)),
          'pooled', float(pooled), 'omit', (float(min(omit)), float(max(omit))) if omit else '-')
    for j in range(2):
        metrics = summarize(pairs, lambda r: r[j].metrics())
        counts = [sum(col) for col in zip(*(r[j].metrics()[6:] for r in pairs))]
        print('side', j, avg(metrics), counts)


def challenge(pairs, complete):
    counts = Counter(a.c.group for a, b in pairs)
    report('repeated', [(a, b) for a, b in pairs if counts[a.c.group]>=2])
    report('before', [(a, b) for a, b in pairs if b.start<a.start])
    report('after', [(a, b) for a, b in pairs if b.start>a.start])
    print('shared A1 or A2', sum(bool(set(a.lines[:2]) & set(b.lines[:2])) for a, b in pairs))
    report('separated', [(a, b) for a, b in pairs if min(a.wait(), b.wait())>D('.15')
                         and (t[a.lines[1]]<b.start or t[b.lines[1]]<a.start)])

    def split(v):
        return min(v.errors()[0], abs((t[v.lines[1]]-t[v.lines[0]])/2-v.c.p))

    print('split', avg(summarize(pairs, lambda r: (split(r[0]), split(r[1])))))
    print('wins', sum(a.errors()[0]<b.errors()[0] for a, b in pairs))
    for k in (0, 1):
        by = summarize(complete, lambda r: (r[0].errors()[k], r[1].errors()[k]))
        gains = [b-a for a, b in by.values()]
        omit = [mean(gains[:j]+gains[j+1:]) for j in range(len(by)) if len(by)>1]
        print('triple', k, len(by), avg(by),
              [float(mean(r[j].errors()[k] for r in complete)) for j in range(2)] if complete else [],
              sum(a.errors()[k]<b.errors()[k] for a, b in complete),
              (float(min(omit)), float(max(omit))) if omit else '-')
    def intervals(z):
        return set(zip(z.lines, z.lines[1:]))

    for name, subset in (
        ('distinct gaps', [(a, b) for a, b in complete if intervals(a).isdisjoint(intervals(b))]),
        ('distinct lines', [(a, b) for a, b in complete if set(a.lines).isdisjoint(b.lines)]),
        ('distinct windows', [(a, b) for a, b in complete if t[a.lines[2]]<b.start or t[b.lines[2]]<a.start])):
        by = summarize(subset, lambda r: (*r[0].errors(), *r[1].errors()))
        print(name, len(subset), len(by), avg(by))
    change = [(b.errors()[1]-a.errors()[1])-(b.errors()[0]-a.errors()[0]) for a, b in complete]
    print('gain fell', sum(v<0 for v in change), float(mean(change)) if change else '-')


def coverage(full, n):
    """Retrospective availability only. Each candidate uses two closed windows."""
    blocks = defaultdict(list)
    nearest = []
    for a, controls in full:
        if len(a.lines)<n:
            continue
        found = False
        for b in controls:
            if len(b.lines)<n:
                continue
            one, two = ((z.start, t[z.lines[n-1]]) for z in (a, b))
            if one[1]<two[0] or two[1]<one[0]:
                if not found:
                    nearest.append((a, b))
                    print('separate match', n, a.c.group, a.c.b, b.c.anchor, a.lines[:n], b.lines[:n])
                    found = True
                blocks[a.c.key[:3]].append((one, two))

    def largest(pool):
        if not pool:
            return 0
        first, rest = pool[0], pool[1:]
        allowed = [r for r in rest if all(u[1]<v[0] or v[1]<u[0] for u in first for v in r)]
        return max(1+largest(allowed), largest(rest))

    by = summarize(nearest, lambda r: (*r[0].errors()[:n-1], *r[1].errors()[:n-1]))
    print('coverage', n, sum(map(len, blocks.values())), len(nearest), len(by),
          sum(largest(pool) for pool in blocks.values()), avg(by))


def panel(real, control, full, label):
    print('panel', label)
    if label == 'early':
        coverage(full, 2)
        coverage(full, 3)
    for side in (real, control):
        ok = [v for v in side if len(v.lines)>=2]
        print('paths', len(side), Counter((len(v.lines), v.status) for v in side),
              'A2 errors', avg(summarize([(v,) for v in ok], lambda r: r[0].metrics())))
    pairs = [(a, b) for a, b in zip(real, control) if len(a.lines)>=2 and len(b.lines)>=2]
    report('pairs', pairs)
    for g in sorted({a.c.group for a, b in pairs}):
        report(g, [(a, b) for a, b in pairs if a.c.group==g])
    for a, b in pairs:
        print('pair', a.c.group, a.c.b, a.lines, b.c.anchor, b.lines, a.c.p, b.c.p,
              a.errors(), b.errors(), a.wait(), b.wait())
    report('150ms', [(a, b) for a, b in pairs if min(a.wait(), b.wait())>D('.15')])
    report('clean', [(a, b) for a, b in pairs if not b.c.b or t[b.c.b]>=t[b.c.a]])
    report('steady', [(a, b) for a, b in pairs if a.c.steady and b.c.steady])
    older = [(a, b) for a, b in pairs if min(len(a.gaps), len(b.gaps))>=3]
    print('older', len(older), avg(summarize(older, lambda r: (r[0].older(), r[1].older()))))
    for skip in [('061b',), ('119b', '090b', '091b')]:
        report('without '+str(skip), [(a, b) for a, b in pairs if a.c.key[0] not in skip])
    used = defaultdict(list)
    kept = []
    for a, b in pairs:
        block = a.c.key[:3]
        one, two = ((z.start, t[z.lines[1]]) for z in (a, b))
        if all(y[1]<z[0] or z[1]<y[0] for y, z in
               [(one, two)]+[(s, v) for s in (one, two) for v in used[block]]):
            used[block].extend((one, two))
            kept.append((a, b))
    report('disjoint', kept)
    print('all controls', len(full), avg(summarize(full, lambda r: (
        r[0].errors()[0], mean(v.errors()[0] for v in r[1])))))
    complete = [(a, b) for a, b in pairs if len(a.lines)==len(b.lines)==3]
    challenge(pairs, complete)
    print('A3', len(complete))
    for j in range(2):
        print('two gaps', avg(summarize(complete, lambda r: (
            mean(r[j].errors()), r[j].errors()[1], int(max(r[j].errors())<=D('.5'))))),
            sum(max(r[j].errors())<=D('.5') for r in complete))


def run(bad):
    flow = Counter()
    beats = project(groups, t, role, bad, flow)
    rematch = defaultdict(list)
    panels = {True: ([], [], []), False: ([], [], [])}
    for c in sorted(beats, key=lambda v: (t.get(v.b, D('Infinity')), v.anchor)):
        state = issue(c, t, bad)
        flow[state] += 1
        if state != 'issued':
            continue
        key = c.key[:3]
        prefix = {key: [j for j in groups[key] if t[j]<=t[c.b]]}
        assert c._replace(a=None) in project(prefix, t, role, bad, Counter())
        x = t[c.b]-c.d
        real, control, full = panels[x<=D('.5')]
        a = path(c, x, bad)
        pool = sorted((v for v in beats if v.key==c.key and v!=c and x<v.p/2
                       and (not v.a or t[v.a]>v.d+x) and (not v.b or t[v.b]>v.d+x)),
                      key=lambda z: (abs(z.d-c.d), z.anchor))
        paths = [path(v, x, bad) for v in pool]
        print('issue', c.b, c.anchor, x, a.lines, a.status, pool[0].anchor if pool else '-',
              paths[0].lines if paths else '-')
        if not paths:
            flow['unmatched', x<=D('.5'), len(a.lines)] += 1
            continue
        if x<=D('.5'):
            prior = abs(a.gaps[0]-c.p)
            for label, valid in (
                ('earlier', [v for v in paths if v.start<a.start]),
                ('balanced', [v for v in paths if abs(v.c.p-c.p)<=D('.5')
                              and abs(abs(v.gaps[0]-v.c.p)-prior)<=D('.5')])):
                if valid:
                    rematch[label].append((a, valid[0]))
        real.append(a)
        control.append(paths[0])
        ok = [v for v in paths if len(v.lines)>=2]
        if len(a.lines)>=2 and ok:
            full.append((a, ok))
    for label, matches in rematch.items():
        print('rematched', label, len(matches))
        report(label, [(a, b) for a, b in matches if min(len(a.lines), len(b.lines))>=2])
    print('flow', len(beats), flow)
    for early, args in panels.items():
        panel(*args, 'early' if early else 'late')


if __name__ == '__main__':
    groups, t, role, ties, suspect = load(Path(sys.argv[1]))
    print('marks, blocks, ties, suspect', len(t), len(groups), len(ties), len(suspect))
    run(ties | suspect)
    print('ties only')
    run(ties)
