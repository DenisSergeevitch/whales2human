"""Look for rapid click sequences across two lists. Python 3.11+."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import pairwise
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent / 'dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz'
PAIRS = [('05_199a', '05_199b'), ('17_182a', '17_182b'), ('17_186a', '17_186b'),
         ('19_241a', '19_241b'), ('19_254a', '19_255b'), ('19_259a', '19_259b')]
SEC, TOL = 1_000_000, 1_000
SHIFTS = (-120, -30, 30, 120)


def union(rows):
    out = []
    for a, b in sorted(rows):
        if out and out[-1][1] >= a:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a, b))
    return out


class Tag:
    def __init__(self, rows, clicks):
        origins = [float(r['GMTtime']) - float(r['sfromtot']) for r in rows]
        epoch = round(median(origins))
        if max(abs(x - epoch) for x in origins) > .1:
            raise ValueError('check clocks')

        def time(x):
            return epoch * SEC + round(x * SEC)

        self.clicks = sorted({time(x) for x in clicks})
        rc, self.buzz = [], {}
        starts, ends = [], []
        for row in rows:
            x = float(row['sfromtot'])
            t, u = time(x), time(x + float(row['duration']))
            starts.append(t)
            ends.append(u)
            if u <= t:
                continue
            if row['label'] == 'BUZZ':
                self.buzz[t] = max(self.buzz.get(t, u), u)
            elif row['label'] == 'RC':
                rc.append((t, u))
            else:
                raise ValueError(row['label'])
        self.rc = union(rc)
        self.lo = max(min(starts), self.clicks[0])
        self.hi = min(max(ends), self.clicks[-1])

    def before(self, t):
        a, b = t - 10 * SEC, t - 5 * SEC
        return (any(x <= a and y >= b for x, y in self.rc)
                and not any(a <= x < b for x in self.buzz))

    def window(self, points, radius=3):
        lo, hi = points[0] - radius * SEC - TOL, points[-1] + radius * SEC + TOL
        if self.lo <= lo and hi <= self.hi:
            return self.clicks[bisect_left(self.clicks, lo):bisect_right(self.clicks, hi)]
        return None


def load(path):
    pins = dict(line.split()[::-1] for line in (HERE / 'input.sha256').read_text().splitlines())
    for name, file in [('clall.txt', path), (AUDIT.name, AUDIT)]:
        with open(file, 'rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != pins[name]:
                raise ValueError(name)
    rows, clicks = defaultdict(list), defaultdict(list)
    wanted = {f'"sw{x}"'.encode(): x for pair in PAIRS + [('19_244a','19_245a')] for x in pair}
    with gzip.open(AUDIT, 'rt') as f:
        for r in csv.DictReader(f):
            rows[r['ind'][2:]].append(r)
    with open(path, 'rb') as f:
        next(f)
        for line in f:
            _, s, k, _ = line.split()
            if k in wanted:
                clicks[wanted[k]].append(float(s))
    print('input tag and raw list rows')
    for k in sorted(wanted.values()):
        print(k, len(clicks.get(k, [])))
    assert set(clicks)==set(wanted.values())-{'19_244a'} and len(clicks['19_259a'])==54580
    return {k: Tag(rows[k], clicks[k]) for pair in PAIRS for k in pair}


def first(clicks, t, u, slow=False):
    n, low, high = (5, 200_000, 2 * SEC) if slow else (16, 2 * TOL, SEC // 10)
    a, b = (t, min(t + 10 * SEC, u)) if slow else (t - SEC, min(t + 3 * SEC, u + SEC))
    for i in range(bisect_left(clicks, a), bisect_left(clicks, b) - n + 1):
        p = clicks[i:i+n]
        if p[-1] - p[0] >= SEC // 10 and all(low < y - x < high for x, y in pairwise(p)):
            return p


def dense(p, marks, n):
    # Necessary even with arbitrary missed points and a free choice of lag.
    return any(y - x <= p[-1] - p[0] + 2 * TOL for x, y in zip(marks, marks[n-1:]))


def match(p, marks, n=12, radius=3):
    """Width of the hull of all qualifying integer lags, None for no hit."""
    if not dense(p, marks, n):
        return None
    limit = radius * SEC
    events = Counter()
    # Different points are >2 ms apart, so cannot use the same mark.
    for x in p:
        spans = []
        for y in marks:
            a = max(-limit, y - x - TOL)
            b = min(limit, y - x + TOL)
            if a <= b:
                spans.append((a, b))
        for a, b in union(spans):
            events[a] += 1
            events[b + 1] -= 1
    count, lo, hi = 0, None, None
    for lag in sorted(events):
        if count >= n:
            hi = lag - 1
        count += events[lag]
        if count >= n and lo is None:
            lo = lag
    return None if lo is None else hi - lo


def reverse(p):
    return [p[0] + p[-1] - x for x in reversed(p)]


def plant(p):
    return [x + 500_000 + (250 if i % 2 else -250)
            for i, x in enumerate(p, 1) if i % 4]


def slow_control(a, b):
    c = Counter(starts=len(a.rc))
    for t, u in a.rc:
        p = first(a.clicks, t, u, True)
        if p is None:
            continue
        c['template'] += 1
        marks = b.window(p)
        if marks is not None:
            c['eligible'] += 1
            c['hit'] += match(p, marks, 5) is not None
            c['reverse'] += match(reverse(p), marks, 5) is not None
    return c


def rapid(a, b):
    c = Counter(starts=len(a.buzz))
    seen = defaultdict(set)
    for t, u in sorted(a.buzz.items()):
        p = first(a.clicks, t, u)
        if p is None:
            continue
        c['template'] += 1
        c['reused'] += p[0] in seen['template']
        seen['template'].add(p[0])
        wide = b.window(p, 10)
        if wide is not None:
            c['wide'] += 1
            c['wideDense'] += dense(p, wide, 12)
            large = match(p, wide, radius=10)
            c['wideHit'] += large is not None
            c['wideRev'] += match(reverse(p), wide, radius=10) is not None
            if large is not None:
                print("also in primary window, width (us)",match(p, b.window(p)))
                diagnose(a, b, p, wide, large)
        marks = b.window(p)
        if marks is None:
            continue
        width = match(p, marks)
        narrow = width is not None and width <= 5_000
        rev = match(reverse(p), marks) is not None
        competing = any(abs(x - t) <= 5 * SEC for x in b.buzz)
        combined = sorted(marks + plant(p))
        planted = match(p, combined)
        c['atLag'] += fixed(p, combined, 500_000) >= 12
        c['recovered'] += planted is not None
        c['ambiguousPlant'] += planted is not None and planted > 5_000
        for group in (['all', 'prior'] if b.before(t) else ['all']):
            r = Counter(eligible=1, dense=int(dense(p, marks, 12)), hit=int(width is not None),
                        ambiguous=int(width is not None and not narrow), reverse=int(rev),
                        competing=int(competing), denseBoth=int(competing and dense(p, marks, 12)),
                        hitBoth=int(competing and width is not None))
            if narrow:
                seen[group].add(p[0])
            for s in SHIFTS:
                shifted = [x + s * SEC for x in p]
                other = b.window(shifted)
                if other is None:
                    continue
                r[f'n{s}'] += 1
                r[f'false{s}'] += match(shifted, other) is not None
                if narrow:
                    seen[group + str(s)].add(p[0])
            c.update({group + k: v for k, v in r.items()})
    for k in seen:
        if k != 'template':
            c[k + 'unique'] = len(seen[k])
    return c


def qualifies(c):
    return (c['priorunique'] >= 5 and c['priorunique'] > c['priorreverse']
            and all(c[f'prior{s}unique'] > c[f'priorfalse{s}'] for s in SHIFTS))


def show(rows, columns, group=''):
    print('\ndirection', columns)
    for k, c in rows.items():
        print(k, *(c[group + col] for col in columns.split()))


def main(path):
    tags = load(path)
    rows, slow, blocks = {}, {}, {}
    for pair in PAIRS:
        for i, j in [pair, pair[::-1]]:
            key = i + '>' + j
            rows[key] = rapid(tags[i], tags[j])
            if i.startswith('19_241'):
                slow[key] = slow_control(tags[i], tags[j])
        blocks[pair[0]] = rows[pair[0] + '>' + pair[1]] + rows[pair[1] + '>' + pair[0]]
    total = rows['total'] = sum(rows.values(), Counter())
    show(rows, 'starts template reused alleligible recovered ambiguousPlant atLag wide wideDense wideHit wideRev')
    for group in ['all', 'prior']:
        print('\n' + group)
        show(rows, 'eligible dense hit ambiguous unique reverse competing denseBoth hitBoth', group)
        show(rows, ' '.join(f'n{s} {s}unique false{s}' for s in SHIFTS), group)
    print('\nslow control')
    check = slow['total'] = sum(slow.values(), Counter())
    show(slow, 'starts template eligible hit reverse')
    wins = sum(qualifies(c) for c in blocks.values())
    print('\nblock prior hits qualifies remainingWins')
    for k, c in blocks.items():
        print(k, c['prioreligible'], c['priorhit'], qualifies(c), wins - qualifies(c))
    print('support', total['recovered'] == total['alleligible'] and check['hit'] > check['reverse']
          and wins >= 2)
    verify(tags)


def fixed(points, marks, lag):
    """Independent earliest-feasible pairing at one lag."""
    j = matched = 0
    for x in points:
        j = bisect_left(marks, x + lag - TOL, j)
        if j < len(marks) and marks[j] <= x + lag + TOL:
            j += 1
            matched += 1
    return matched


def best(p, marks, radius):
    # A new match becomes possible only at a left endpoint or the lower bound.
    limit = radius * SEC
    candidates = {-limit}
    for x in p:
        for y in marks:
            if -limit < y - x - TOL <= limit:
                candidates.add(y - x - TOL)
    count, neg = max((fixed(p, marks, lag), -lag) for lag in candidates)
    return count, -neg


def diagnose(a, b, p, marks, width):
    k, lag = best(p, marks, 10)
    r, _ = best(reverse(p), marks, 10)
    overlap = any(abs(x - p[0] - lag) <= 5 * SEC for x in b.buzz)
    print('wide exception: matched, earliest best lag (us), width (us), reversed best, nearby B buzz')
    print(k, lag, width, r, overlap)
    before = a.clicks[bisect_left(a.clicks, p[0]-2*SEC):bisect_left(a.clicks, p[0])][-32:]
    after = a.clicks[bisect_right(a.clicks, p[-1]):bisect_right(a.clicks, p[-1]+2*SEC)][:32]
    print('flanks: lag change (us), before matches/tried, after matches/tried')
    for delta in [0, -100_000, 100_000]:
        d = lag + delta
        left = b.clicks[:bisect_left(b.clicks, p[0]+d-TOL)]
        right = b.clicks[bisect_right(b.clicks, p[-1]+d+TOL):]
        print(delta, fixed(before, left, d), len(before), fixed(after, right, d), len(after))


def verify(tags):
    cases = []
    tests = Counter()
    for pair in PAIRS:
        for i, j in [pair, pair[::-1]]:
            a, b = tags[i], tags[j]
            for t, u in sorted(a.buzz.items()):
                p = first(a.clicks, t, u)
                if p is None:
                    continue
                for radius in (3, 10):
                    marks = b.window(p, radius)
                    if marks is None:
                        continue
                    tests[radius] += 1
                    # Independent density check by a moving right edge.
                    span = p[-1] - p[0] + 2 * TOL
                    possible = any(bisect_right(marks, x + span) - k >= 12
                                   for k, x in enumerate(marks))
                    count = best(p, marks, radius)[0] if possible else 0
                    if ((count >= 12) != (match(p, marks, radius=radius) is not None)
                            or possible != dense(p, marks, 12)):
                        raise ValueError('inconsistent hit or density')
                    if possible and radius == 10:
                        cases.append((pair[0], b, p, count >= 12))
    print('\nverified primary and wide', tests[3], tests[10])
    challenges = defaultdict(Counter)
    for block, b, local, exceptional in cases:
        for source, _, donor, special in cases:
            if source[:2] == block[:2]:
                continue
            p = [local[0] + x - donor[0] for x in donor]
            marks = b.window(p, 10)
            if marks is None:
                continue
            hit = match(p, marks, radius=10) is not None
            k = best(p, marks, 10)[0] if hit else 0
            if hit and k < 12:
                raise ValueError('inconsistent challenge')
            stronger = k >= 13
            labels = [block, 'total']
            if exceptional:
                labels.extend(["exceptionB", "exceptionB-" + block])
            if special:
                labels.extend(["exceptionA", "exceptionA-" + source])
            for label in labels:
                challenges[label].update(trials=1, dense=int(dense(p, marks, 12)),
                                         hit=int(hit), stronger=int(stronger))
    print('different years, by recipient block and wide exception')
    show(dict(sorted(challenges.items())), 'trials dense hit stronger')


if __name__ == '__main__':
    main(sys.argv[1])
