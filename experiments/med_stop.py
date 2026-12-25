import hashlib
import math
import sys
from collections import Counter, defaultdict


def read(path, days):
    """S429C. Use the first listed depth at equal elapsed times."""
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
            raise ValueError('check clall.txt revision')
    data, total = defaultdict(dict), 0
    with open(path, 'rb') as f:
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name[1:-1].decode()
            if tag[:8] in days:
                total += 1
                data[tag].setdefault(float(t), math.nan if z == b'NA' else float(z))
    print('input', total, 'unique', sum(map(len, data.values())))
    return {tag: sorted(rows.items()) for tag, rows in data.items()}


from bisect import bisect_right
from itertools import permutations
from statistics import median, mean

CLOCK = {'a': 0, 'b': 582.55, 'c': 2363.91}


def runs(rows, offset):
    values = [[]]
    for t, z in rows:
        t += offset
        if values[-1] and t-values[-1][-1][0] >= 480:
            values.append([])
        values[-1].append((t, z))
    return [(list(t), list(z), offset) for t, z in (zip(*v) for v in values)]


def qualify(bout, issue):
    t, z, offset = bout
    j = bisect_right(t, issue)
    if t[0]-offset < 480 or issue-t[0] < 300 or j == 0 or t[j-1] < issue-5:
        return False
    def depth(sec):
        vals = [v for v in z[bisect_right(t, issue-sec-20):bisect_right(t, issue-sec)]
                if math.isfinite(v)]
        return median(vals) if len(vals) >= 3 else math.nan
    now = depth(0)
    return now >= 200 and now-depth(60) >= -30


def outcome(tag, k, issue):
    return int(k+1 < len(tag) and issue < tag[k][0][-1] <= issue+600)


def compare(tag, k, issue):
    if not qualify(tag[k], issue) or tag[-1][0][-1] < issue+1080:
        return None
    age = issue-tag[k][0][0]
    peers = []
    for h, row in enumerate(tag):
        at = row[0][0]+age
        if h != k and qualify(row, at) and at+1080 <= tag[-1][0][-1]:
            peers.append(outcome(tag, h, at))
    if peers:
        return outcome(tag, k, issue), mean(peers), len(peers)


def test(tags, delta):
    counts, issued, paired = Counter(), {}, []
    for a, b in permutations(tags, 2):
        for i, (t, z, _) in enumerate(tags[a]):
            starts = [x[0][0] for x in tags[b]]
            # The next mark can still be in the same 480-second run.
            for u, (stamp, depth) in enumerate(zip(t, z)):
                if stamp-t[0] < 600 or not depth >= 100:
                    counts['A screen per direction'] += 1
                    continue
                if u+1 < len(t) and t[u+1]-stamp <= 120:
                    counts['A resumes by 120'] += 1
                    continue
                if u+1 == len(t) and i+1 == len(tags[a]):
                    counts['A unobserved'] += 1
                    continue
                counts['short' if u+1 < len(t) else 'long'] += 1
                issue = stamp+120+delta
                k = bisect_right(starts, issue)-1
                if k < 0 or not qualify(tags[b][k], issue):
                    counts['B screen'] += 1
                    continue
                key = b, k
                record = (issue, a, i)
                if key in issued:
                    counts['repeat'] += 1
                issued[key] = min(record, issued.get(key, record))
    for (b, k), (issue, a, i) in sorted(issued.items()):
        group = tags[b]
        if issue+1080 > group[-1][0][-1]:
            counts['censored B'] += 1
            continue
        result = compare(group, k, issue)
        early = compare(group, k, issue-240)
        print('shift A', delta, 'A run, B run (one-based)', a, i+1, b, k+1,
              'age', round(issue-group[k][0][0], 1), 'outcome, peer fraction, peers', result,
              'early', early)
        if result is None:
            counts['no peers'] += 1
        else:
            paired.append((b, result, early))
    print('shift A', delta, 'counts', dict(counts), 'issued', len(issued), 'scored', len(paired))
    for drop in [None, *tags]:
        rows = [r for b, r, _ in paired if b != drop]
        if rows:
            print('omit', drop, 'n observed expected excess', len(rows), sum(x for x, _, _ in rows),
                  sum(y for _, y, _ in rows), mean(x-y for x, y, _ in rows))
    both = [(r, e) for _, r, e in paired if e]
    if both:
        print('same early set', len(both), *[mean(x-y for x, y, _ in group) for group in zip(*both)])


if __name__ == '__main__':
    data = read(sys.argv[1], {'sw03_253'})
    tags = {k: runs(data['sw03_253'+k], dt) for k, dt in CLOCK.items()}
    for k, v in tags.items():
        print('tag runs', k, len(v))
    for shift in (0, -5, 5):
        test(tags, shift)
