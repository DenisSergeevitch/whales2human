"""Recompute delay dispersion from the two published #3518 summaries."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]


def read(name, digest):
    data = (ROOT / 'experiments/gulf-first-click' / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return [line.split() for line in data.decode().splitlines()]


def score(rows, same=False, show=False):
    recipients = []
    for b in sorted({r[2] for r in rows}):
        diffs = []
        for x, y in combinations([r for r in rows if r[2] == b], 2):
            if same and x[1] != y[1]:
                continue
            change = [abs(i-j) for i, j in zip(x[3:], y[3:])]
            if show:
                print(b, x[0], y[0], *(f'{v:.1f}' for v in change))
            diffs.append(change)
        if diffs:
            recipients.append(list(map(mean, zip(*diffs))))
    if not recipients:
        print('unresolved')
        return
    result = list(map(mean, zip(*recipients)))
    print(len(recipients), *(f'{v:.2f}' for v in result),
          f'contrast {result[0]-result[1]:+.2f}')
    return result


raw = read('output.txt', 'b17ab12388f91344d59a2d3d32ed0f6d9a4d436cbb2379dd9dde554bac6994f0')
check = read('check.txt', 'a42876c5b80a58d5078bd7db6364669955a75eae6efd5a2f8a504e5c70d69567')
kept = [r for r in raw if r[2:3] == ['keep']]
if [r[0] for r in kept] != list('1234567'):
    raise ValueError('unexpected recipients')
rows = [(t, r[1][0], r[1][-1], float(r[7]), float(r[8])-3, float(r[5]))
        for t, r in zip([1, 1, 2, 3, 3, 4, 4], kept)]
print('B, trains, tenth, descent, first (seconds)')
main = score(rows, show=True)
delta = main[0]-main[1]
print('stress', round(delta-69.1, 2), round(delta+69.1, 2))
for t in range(1, 5):
    print('omit', t, end=': ')
    score([r for r in rows if r[0] != t])
print('same sender', end=': ')
score(rows, same=True, show=True)

# Independent reconstruction. Link numbers in check.txt correspond to
# the seven rows of the published table, skipping the late alternatives.
page = (ROOT / 'theories/current/first-click-cue.md').read_text()
table = [line.split('|') for line in page.splitlines() if ' → ' in line and
         line.startswith('| ') and line.split('|')[1].strip().isdigit()]
assert len(table) == 7
for col, expected in zip([5, None, 3], main):
    values = {}
    for line, pos in zip(table, [1, 2, 4, 5, 6, 8, 9]):
        mark = check[pos]
        assert line[2].strip().replace(' → ', '>') == mark[0]
        assert float(line[3]) == float(mark[3])
        assert float(line[4]) == float(mark[5])
        # The constant three-second movement offset cancels.
        value = float(line[5]) if col is None else float(mark[col])
        values.setdefault(mark[0][-1], []).append(value)
    # For two or three values total pairwise distance is (n-1)*range.
    assert sorted(map(len, values.values())) == [2, 2, 3]
    estimate = sum(2*(max(v)-min(v))/len(v) for v in values.values())/3
    assert abs(estimate-expected) < 1e-8
print('independent range check passed')
