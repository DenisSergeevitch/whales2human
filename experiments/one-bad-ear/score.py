"""T-3788: reconstruct the T-3339 cohort and score one faulty local sensor."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import subprocess
import sys

DATA = Path(__file__).resolve().parent.parent / 'who-clicks'
HASH = {
    'voices': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'delays': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
}
B3_CHANGE = datetime(2023, 12, 11, 10, tzinfo=timezone.utc).timestamp()
PP = tuple(combinations(range(3), 2))
SETTINGS = ((10, 10), (20, 30))  # m/s, ticks
BLOCK = 100000


def rows(name):
    file = DATA / (name+'.csv.gz')
    if sha256(file.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError('Unexpected input '+name)
    with gzip.open(file, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def key(r):
    return int(r['time']), r['site'], r['way']


def flag_rank(a, b):
    # Histogram of contacts across circular shifts by arc endpoints.
    edges = Counter({0: 0, BLOCK: 0})
    for x in a:
        for y in b:
            if x//BLOCK != y//BLOCK:
                continue
            for lo, hi in ((600, 2500), (-2500, -600)):
                start, end = (x-y+lo) % BLOCK, (x-y+hi) % BLOCK
                edges[start] += 1
                edges[end+1] -= 1
                if end < start:
                    edges[0] += 1
                    edges[BLOCK] -= 1
    n = last = score = 0
    for pos, change in sorted(edges.items()):
        score += (pos-last) * ((n >= edges[0]) + (n > edges[0]))
        last, n = pos, n+change
    assert n == 0
    return F(score, 2*BLOCK)


@dataclass(frozen=True)
class Trial:
    t: int
    site: str
    a: int
    b: int
    label: str
    s: F

    @property
    def night(self):
        return datetime.fromtimestamp(self.t-72000, timezone.utc).date().isoformat()

    @property
    def flagged(self):
        return self.s >= F(9, 10)


def sample():
    export = defaultdict(dict)
    for site in 'AB':
        for r in rows('decisive-'+site):
            h = r['hydrophone']
            if not h.startswith(site):
                continue
            e = export[key(r)]
            assert h not in e and r['site'] == site
            e[h] = tuple(int(10*Decimal(z)) for z in r['clicks'].split())
    groups, marks, seen = defaultdict(list), {}, set()
    for line, (r, d) in enumerate(zip(rows('voices'), rows('delays'), strict=True), 2):
        k = key(r)
        assert k == key(d) and k not in seen
        seen.add(k)
        v = Decimal(r['voice'])
        if not (v.is_finite() and v > Decimal('5.75') and
                Decimal(r['share']) < Decimal('.30') and Decimal(r['quality']) >= 2):
            continue
        offsets = {h: int(100*Decimal(d[h]))
                   for h in ('A1','A2','A3','C','B1','B2','B3') if d[h]}
        groups[k[:2]].append((line, v, offsets))
        if k in export and len(export[k]) == 3:
            marks[line] = tuple(export[k][k[1]+i] for i in '123')
            u = marks[line][0]
            assert len(u) == int(r['clicks']) and u == tuple(sorted(set(u)))
    assert export.keys() <= seen

    totals = Counter()
    trials = []
    for (t, site), g in sorted(groups.items()):
        for (a, va, da), (b, vb, db) in combinations(g, 2):
            if abs(va-vb) >= Decimal('.10'):
                continue
            z = sorted(da[h]-db[h] for h in da.keys() & db.keys())
            if len(z) < 4:
                totals['few'] += 1
                continue
            common = max(sum(lo <= d <= lo+150 for d in z) for lo in z)
            label = '+' if common >= 4 else '-' if common <= 2 else '?'
            if a not in marks or b not in marks or not all(marks[a]+marks[b]):
                totals['missing'+label] += 1
                continue
            x, y = marks[a][0], marks[b][0]
            if min(x+y) < 0 or max(x+y) >= 6*BLOCK:
                totals['outside'+label] += 1
                continue
            p, q = Counter(i//BLOCK for i in x), Counter(j//BLOCK for j in y)
            if sum(min(p[i], q[i]) >= 2 for i in range(6)) < 2:
                totals['exposure'+label] += 1
                continue
            trials.append(Trial(t, site, a, b, label, flag_rank(x, y)))
    assert [sum(t.label == k for t in trials) for k in '+-?'] == [29, 291, 38]
    assert [sum(t.flagged and t.label == k for t in trials) for k in '+-'] == [23, 29]
    print('input trains', len(seen), 'local exports', len(export),
          'unscored pairs', *sorted(totals.items()))
    return trials, marks


def merge(a, b):
    return tuple(tuple(sorted(set(x+y))) for x, y in zip(a, b))


def plant(a, channels):
    return tuple(tuple(sorted({x + (200*(h+1) if h < channels and i%2 else 0)
                               for i, x in enumerate(s)})) for h, s in enumerate(a))


def scored(program, jobs):
    queries, ids = {}, {}
    for tag, (sensors, speed, error) in jobs.items():
        ref = []
        for i, j in PP:
            x, y = sensors[i], sensors[j]
            q = (len(x), len(y), speed, error, *x, *y)
            ref.append((queries.setdefault(q, len(queries)), min(len(x), len(y))))
        ids[tag] = ref
    data = ''.join(' '.join(map(str, q))+'\n' for q in queries)
    result = subprocess.run([Path(program).resolve()], input=data,
                            check=True, text=True, stdout=subprocess.PIPE)
    best = list(map(int, result.stdout.split()))
    assert len(best) == len(queries)
    for tag, tuples in ids.items():
        assert all(0 < best[i] <= n for i, n in tuples)
        yield tag, tuple((n-best[i], n) for i, n in tuples)


def loss(triple):
    return tuple(F(*p) for p in triple)


def summarize(trials, score):
    def report(name, group):
        print(name, len(group), len({t.night for t in group}),
              len({(t.t, t.site) for t in group}), len({t.t for t in group}),
              len({i for t in group for i in (t.a, t.b)}), end='')
        for mode in range(2):
            values = [loss(score[t, mode]) for t in group]
            print(' |', *(sum(min(v) > q for v in values) for q in [0, F(1,10), F(1,4)]),
                  sum(max(v) > F(1,10) for v in values), end='')
        print()
    print('group pairs nights site_minutes UTC_minutes trains | best>0 >10% >25% worst>10% | stress same')
    report('all', trials)
    marked = [t for t in trials if t.flagged and t.label != '?']
    report('flags', marked)
    for k in '+-?':
        for flag in (True, False):
            report(('high' if flag else 'low')+k,
                   [t for t in trials if t.label == k and t.flagged == flag])
    passed = True
    for k in '+-':
        group = [t for t in marked if t.label == k]
        days = sorted({t.night for t in group})
        passed &= len(days) >= 2
        for d in days:
            report(d+k, [t for t in group if t.night == d])
        report('omit_early_B'+k, [t for t in group if t.site != 'B' or t.t >= B3_CHANGE])
        for mode in range(2):
            rates = []
            for d in [None]+days:
                sub = [t for t in group if t.night != d]
                if sub:
                    rates.append(F(sum(min(loss(score[t, mode])) > F(1,10) for t in sub), len(sub)))
            if rates:
                print('rates', k, SETTINGS[mode], 'pool', rates[0], 'deletion',
                      (str(min(rates[1:])), str(max(rates[1:]))) if len(rates) > 1 else 'NA')
                if not mode:
                    passed &= (max(rates) <= F(1,10) if k == '+' else min(rates) >= F(1,2))
    print('planned contrast passes', passed)


def main(program, full):
    trials, marks = sample()
    jobs = {}
    touched = set()
    for t in trials:
        sensors = merge(marks[t.a], marks[t.b])
        for i, (speed, error) in enumerate(SETTINGS):
            jobs[t, i] = sensors, speed, error
        if t.flagged and t.label != '?':
            touched.update((t.a, t.b))
    for a in sorted(touched):
        for h in range(3):
            jobs[a, h] = plant(marks[a], h), *SETTINGS[0]
    score = dict(scored(program, jobs))
    summarize(trials, score)
    for h in range(3):
        ctrl = [loss(score[i, h]) for i in sorted(touched)]
        print('altered channels', h, 'trains', len(ctrl),
              'best>10%', sum(min(s) > F(1,10) for s in ctrl),
              'worst>10%', sum(max(s) > F(1,10) for s in ctrl))
    for label, group in [('all', trials), ('flags',[t for t in trials if t.flagged and t.label in '+-'])]:
        lines = {i for t in group for i in (t.a, t.b)}
        dups = Counter(sum(len(a)-len(b) for a,b in
                           zip((x+y for x,y in zip(marks[t.a],marks[t.b])), merge(marks[t.a], marks[t.b])))
                       for t in group)
        print(label, 'anchor marks (unique lines)', sum(len(marks[i][0]) for i in lines),
              'pooled duplicate counts per pair', sorted(dups.items()))
    print('night site label line line S | loss numerator/shorter for 12 13 23 main then stress')
    for t in trials:
        if full or (t.flagged and t.label in '+-') or (t.a,t.b) in [(6895,6896),(9430,9432)]:
            print(t.night, t.site, t.label, t.a, t.b, f'{float(t.s):.6f}',
                  *(f'{u}/{v}' for m in range(2) for u,v in score[t,m]))


if __name__ == '__main__':
    main(sys.argv[1], '--all' in sys.argv[2:])
