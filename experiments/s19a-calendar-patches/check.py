import sys, hashlib, csv, math, statistics
from pathlib import Path
from collections import Counter, defaultdict
from scipy.stats import spearmanr
p = Path(sys.argv[1])
if hashlib.sha256(p.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError('Unexpected S19A version')
if hashlib.sha256(Path('tools/coda-pairs.csv').read_bytes()).hexdigest() != '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b':
    raise ValueError('Unexpected T-3074 register version')
rows = dict(enumerate(csv.DictReader(p.open(encoding='utf-8', newline='')), 2))
mode = sys.argv[2]
if mode not in ('raw', 'components', 'calendar'):
    raise ValueError('Unknown selection method')
for r in rows.values():
    for key in ('Date', 'Tag', 'REC', 'Bout', 'Whale'):
        r[key] = r[key].strip()
if mode == 'calendar':
    for r in rows.values():
        r['Date'] = r['Date'].replace('-מרץ-', '-03-').replace('-מאי-', '-05-')
counts = defaultdict(Counter)
for r in rows.values():
    if r['Date'] and r['Tag']:
        counts[r['Date']][r['Tag']] += 1
best = {d: min(c, key=lambda k: (-c[k], k)) for d, c in counts.items()}
parent = {i: i for i in rows}

def root(i):
    while i != parent[i]:
        i = parent[i]
    return i
behind = set()
for r in csv.DictReader(open('tools/coda-pairs.csv', encoding='utf-8', newline='')):
    if r['table'] == 'S19A':
        behind.add(int(r['click_twice'] or max(int(r['line']), int(r['other_line']))))
    if r['table'] == 'S19A':
        parent[root(int(r['line']))] = root(int(r['other_line']))
selected = [i for i, r in rows.items() if r['Date'] and r['Tag'] and (r['Tag'] == best[r['Date']])]
if mode == 'components':
    keep = {}
    for i in sorted(selected, key=lambda i: (i in behind, i)):
        keep.setdefault(root(i), i)
    selected = sorted(keep.values())
print(mode, len(counts), 'selected, components', len(selected), len(set(map(root, selected))))

def val(x):
    try:
        v = float(x)
    except ValueError:
        return None
    return v if math.isfinite(v) else None
groups = defaultdict(list)
for i in selected:
    r = rows[i]
    d = r['Date']
    t = val(r['TsTo'])
    if r['REC'] and r['Bout'] and (t is not None):
        groups[d, r['REC'], r['Bout']].append((t, i))

def metrics(r):
    n = round(val(r['nClicks']) or 0)
    v = float(r['Duration'])
    g = [x for j in range(1, 41) if (x := val(r['ICI' + str(j)])) and x > 0]
    return (v, n if n >= 3 else None, v / (n - 1) if n >= 3 else None, g[0] if g else None, g[-1] if g else None)
mask = sys.argv[3:] == ['tag-off']
guard = sys.argv[3] if not mask and len(sys.argv) == 4 else None
if mask:
    flagged = {i for i, r in rows.items() if r['Tag'] == 'sw106a'
               and val(r['Focal']) == 1 and float(r['TsTo']) >= 30625}
    assert len(flagged) == 25
    linked = []
if guard not in (None, 'G3', 'G4') or len(sys.argv) > 4:
    raise ValueError('Optional guard must be G3 or G4')

def exact_p(values):
    # Enumerate both signs for every day in this pinned sample.
    totals = [0.0]
    for value in values:
        totals = [t + sign * value for t in totals for sign in (-1, 1)]
    cutoff = abs(sum(values)) - 1e-15 * len(values)
    return sum(abs(t) >= cutoff for t in totals) / len(totals)

pairs = []
for (d, rec, b), seq in groups.items():
    prev = None
    for pos, (t, i) in enumerate(sorted(seq)):
        r = rows[i]
        if not r['Whale'] or (val(r['Duration']) or 0) <= 0:
            continue
        if prev:
            last, j, u = prev
            eligible = (guard != 'G3' or val(r['Focal']) == 1) and (
                guard != 'G4' or all((val(rows[q]['nClicks']) or 0) >= 4 for q in (i, j)))
            if 0 < t - last <= 5 and eligible:
                if mask:
                    linked.append((j, i))
                pairs.append((d, rows[j]['Whale'] == r['Whale'], metrics(rows[j]), metrics(r), pos - u))
        prev = (t + float(r['Duration']), i, pos)
if mask:
    # Independent reconstruction by globally sorting valid rows, then
    # checking neighbouring records. Keep flagged rows through pairing.
    def key(i):
        r = rows[i]
        return r['Date'], r['REC'], r['Bout']

    ids = sorted((i for i in selected if all(key(i)) and rows[i]['Whale']
                  and val(rows[i]['TsTo']) is not None
                  and (val(rows[i]['Duration']) or 0) > 0),
                 key=lambda i: (key(i), float(rows[i]['TsTo']), i))
    expected = [(a, b) for a, b in zip(ids, ids[1:]) if key(a) == key(b)
                and 0 < float(rows[b]['TsTo']) - (float(rows[a]['TsTo'])
                                                  + float(rows[a]['Duration'])) <= 5]
    assert sorted(expected) == sorted(linked)
    keep = [not flagged.intersection(edge) for edge in linked]
    print('flagged, selected, paired rows, excluded pairs', len(flagged),
          len(flagged.intersection(selected)),
          len(flagged.intersection(i for edge in linked for i in edge)),
          keep.count(False))
    pairs = [pair for pair, ok in zip(pairs, keep, strict=True) if ok]
print('pairs, skipped', len(pairs), sum((s > 1 for *_, s in pairs)))
for k, n in enumerate([4168, 4169, 4170, 4171, 4173]):
    for strict in sorted({False, any((s > 1 for *_, s in pairs))}):
        by = defaultdict(lambda: [[], []])
        for d, same, x, y, s in pairs:
            if (not strict or s == 1) and None not in (x[k], y[k]):
                by[d][same].append((x[k], y[k]))
        v = []
        total = 0
        for d, (a, b) in sorted(by.items()):
            if min(len(a), len(b)) < 6:
                continue
            if any((len(set(x)) < 2 for a0 in (a, b) for x in zip(*a0))):
                continue
            z = spearmanr(*zip(*b)).statistic - spearmanr(*zip(*a)).statistic
            if math.isfinite(z):
                v.append(z)
                total += len(a) + len(b)
        print(n, 'strict' if strict else 'primary', len(v), total, statistics.mean(v) if v else None)
        if guard and v:
            print(n, guard, 'exact two-sided p', exact_p(v))
