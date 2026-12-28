"""Independent forward reconstruction from source lines. Run score.py first for pins."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1])
U = 10**6


def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def us(s):
    return round(Decimal(s or '0') * U)


rows = {i: r for i, r in enumerate(table(D/'S19A/dswp-2014-2016-retagged-maor-2025.csv'), 2)}
t = {i: us(r['TsTo']) for i, r in rows.items()}
ticks, key, form = {}, {}, {}
for i, r in rows.items():
    key[i] = tuple(r[k] for k in ('Tag', 'REC', 'Bout', 'Whale'))
    form[i] = (r['guy_coda_type'], int(r['nClicks']))
    ticks[i] = [t[i]]
    for j in range(1, min(41, form[i][1])):
        ticks[i].append(ticks[i][-1] + us(r[f'ICI{j}']))

dual = set()
for p in table(HERE.parents[1]/'tools/coda-pairs.csv'):
    if p['table'] == 'S19A':
        ids = [int(p[k]) for k in ('line', 'other_line')]
        if all(rows[i]['Focal'] == '1.0' for i in ids):
            dual.update(ids)


def valid(i):
    return (3 <= form[i][1] <= 41 and rows[i]['Focal'] == '1.0'
            and all(b-a >= 15000 for a, b in zip(ticks[i], ticks[i][1:])))


bounds = {r['tag']: (int(r['on_whale_s'])*U, int(r['off_whale_s'])*U)
          for r in table(HERE.parent/'behaviour-labels/deployments.csv')}
expected = {}
for line in (HERE/'result.txt').read_text().splitlines():
    fields = line.split()
    if len(fields) == 9 and fields[0][-1] in 'ab' and fields[0][:3].isdigit():
        expected[int(fields[4])] = fields
groups = dict(enumerate(['106a', '114b 100b 133a 134a', '119a 091b 097a', '061b',
                         '078a 085a 090a', '103a', '115b']))
seen, vectors, results = {}, {}, {}
wider = defaultdict(list)
extra = Counter()
clean = defaultdict(list)
for group, tags in groups.items():
    for tag in tags.split():
        name = next(k for k in bounds if k.endswith('_'+tag))
        path = next((D/'S06').glob(name+'prh*.mat'))
        data = loadmat(path, variable_names=['p', 'fs'], squeeze_me=True)
        fs, depth = float(data['fs']), data['p']  # raw samples as a cross-check
        view = sorted((i for i in rows if key[i][0] == 'sw'+tag), key=lambda i: (t[i], i))
        count = Counter(t[i] for i in view)
        bs = [i for i in view if key[i][-1] == '1']
        others = [i for i in view if key[i][-1] != '1']
        previous = {}
        for a in others:
            old = previous.get(key[a])
            previous[key[a]] = a
            issue = ticks[a][2]+100000
            if old is None or t[a]-t[old] > 15*U or ticks[old][2] >= t[a]:
                continue
            if any(i != a and t[a] <= t[i] < issue for i in view):
                continue
            if any(rows[i]['Focal'] != '0.0' for i in (old, a)):
                continue
            history = [i for i in bs if t[i] < t[a]]
            for skip in (0, 1):
                if skip and a in seen:  # the line already qualified without a deletion
                    continue
                if len(history) < 2+skip:
                    continue
                b, c = history[-2-skip:len(history)-skip]
                drop = history[-1] if skip else 0
                four = b, c, old, a
                if not all(valid(i) and ticks[i][-1]+500000 < issue for i in (b, c)):
                    continue
                if any(count[t[i]]-(skip and t[i] == t[drop]) != 1 for i in four):
                    continue
                if any(ticks[i][j+1]-ticks[i][j] < 15000 for i in four for j in range(2)):
                    continue
                period = t[c]-t[b]
                if not U <= period <= 8*U or not 0 <= t[old]-t[c] < period:
                    continue
                if issue-t[c] > 20*U or t[b] < bounds[name][0] or issue+4*U > bounds[name][1]:
                    continue
                ratios = [Fraction(ticks[a][j]-ticks[a][j-1], ticks[old][j]-ticks[old][j-1])
                          for j in [1, 2]]
                same = all(Fraction(4, 5) <= q <= Fraction(5, 4) for q in ratios)
                lo, hi = t[c]+Fraction(4*period, 5), t[c]+Fraction(6*period, 5)
                if not skip:
                    wider[key[a]].append(same)
                if t[a] <= hi or (skip and not lo <= t[drop] <= hi):
                    continue
                hit = next((i for i in bs if issue <= t[i] < issue+4*U), 0)
                view2 = [i for i in view if i != drop]
                flags = ''
                for start, end, letters in [(lo, hi, 'DC'), (issue, issue+4*U, 'dc')]:
                    sample = [depth[j] for j in range(int(start*fs/U)-10, int(end*fs/U)+11)
                              if start-U//2 <= j*U/fs <= end+U//2]
                    if not all(2 <= v <= 200 for v in sample):
                        flags += letters[0]
                    if any(start <= u <= end for i in others for u in ticks[i]):
                        flags += letters[1]
                if any(abs(u-v) <= 2000 for i in four for u in ticks[i][:3]
                       for k in view2 if k != i for v in ticks[k] if v < issue):
                    flags += 'X'
                if (set(four) | {hit}) & (dual | {52, 129}):
                    flags += 'Q'
                assert a not in seen
                seen[a] = list(map(str, (tag, *four, int(same), hit, flags or '-', drop)))
                tail_only = not any(issue <= u <= issue+4*U for i in others if i != a for u in ticks[i])
                if tail_only and not set(flags)-{'c'}:
                    extra['no own tail', skip, same, bool(hit)] += 1
                if skip:
                    isolated = valid(drop) and drop not in dual and not any(
                        abs(u-v) <= 2000 for u in ticks[drop] for k in view2 for v in ticks[k])
                    if isolated and not set('DC') & set(flags):
                        clean[tag].append((drop, a, bool(hit)))
                        extra['isolated', same, bool(hit)] += 1
                    continue
                j, k = [int((x*fs-1)//U) for x in (issue, issue-5*U)]
                recent = [i for i in view if issue-10*U <= t[i] < issue]
                n = len(set(recent) & set(bs))
                vectors[a] = [(issue-t[c])/(2*U), period/(2*U), (issue-t[c])/period, (t[a]-t[old])/(2*U),
                              n/3, (len(recent)-n)/3, float(depth[j])/10,
                              (float(depth[j])-float(depth[k]))/5, form[b], form[c], form[b] == form[c]]
                results[a] = tag, group, same, bool(hit)

assert seen == expected, set(map(str, seen.values())) ^ set(map(str, expected.values()))
print('verified lines including hidden', len(seen))
for sample in [list(wider.values()), [v for v in wider.values() if len(set(v)) == 2]]:
    print('wider labels', len(sample), Counter(x for v in sample for x in v))
print('tail diagnostic and isolated deletions', sorted(extra.items()))
print('isolated false slots by tag (deleted, cue, hit)', dict(clean))
for omit in [None, *sorted({r[1] for r in results.values()})]:
    losses = defaultdict(list)
    for a, (tag, group, same, hit) in results.items():
        if group == omit:
            continue
        def dist(i):
            v, w = vectors[a], vectors[i]
            return sum(abs(x-y) for x, y in zip(v[:8], w[:8])) + sum(x != y for x, y in zip(v[8:], w[8:]))
        pool = sorted((dist(i), i) for i in vectors if results[i][1] not in (omit, group))[:10]
        prob = Fraction(1+sum(results[i][-1] for _, i in pool), 2+len(pool))
        losses[tag].append([(min(1, prob+Fraction(boost, 10))-hit)**2 for boost in (0, int(same))])
    print('omit', omit, *(round(float(mean(mean(v[j] for v in day) for day in losses.values())), 6)
                           for j in [0, 1]))
