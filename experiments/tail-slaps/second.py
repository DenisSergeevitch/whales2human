"""Second program, written from plan.md alone: do other adult whales leave after slaps or leaps?
Usage: python -I second.py photo.xlsx"""
import re, sys, zipfile
import xml.etree.ElementTree as ET
from bisect import bisect_left as bl, bisect_right as br
from collections import defaultdict
import numpy as np

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
W, GAP, DRAWS = 15 * 60, 20, 20000
DIVE = {'F', 'NNF', 'ESCF', 'FF', 'ESF', 'SLOWF', 'NN1F', 'NN2F', 'FFF', 'NNF FCF', 'NNFFCF'}
ADULT = {'A', 'AA', 'M', 'MA'}
rng = np.random.default_rng(20261225)

def slap(p): return 'LOB' in p or 'BREACH' in p                    # so "F - LOB" is a slap, not a dive
def quiet(p): return not slap(p) and (('SF' in p and p != 'ESF') or 'HEAD' in p or 'ROLL' in p)

def read(path):
    """Rows as (second, day, whale or '', class, code, cluster), in time order."""
    z = zipfile.ZipFile(path)
    words = [''.join(t.text or '' for t in s.iter(NS + 't')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    table = []
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(NS + 'row'):
        cells = [(re.match('[A-Z]+', c.get('r')).group(), c.get('t'), c.find(NS + 'v')) for c in row]
        table.append({k: (words[int(v.text)] if t == 's' else v.text or '').strip() for k, t, v in cells if v is not None})
    col, out = {name: k for k, name in table[0].items()}, []
    for r in table[1:]:
        t, whale, *rest = [r.get(col[n], '').upper() for n in ('DateTime', 'IDN', 'Class', 'Part', 'Cluster')]
        t = round(float(t) * 86400)
        out.append((t, t // 86400, '' if whale in ('0', 'UNID') else whale, *rest))
    return sorted(out, key=lambda r: r[0])

def chains(rs, gap):
    """Split time-ordered rows into runs of one day whose neighbours are at most `gap` seconds apart."""
    out = []
    for r in rs:
        if out and out[-1][-1][1] == r[1] and r[0] - out[-1][-1][0] <= gap: out[-1].append(r)
        else: out.append([r])
    return out

rows = read(sys.argv[1])
times = [r[0] for r in rows]
slap_times = [r[0] for r in rows if slap(r[4])]
ever_adult = {r[2] for r in rows if r[2] and r[3] in ADULT}
by_whale = defaultdict(list)
for r in rows:
    if r[4] in DIVE and r[2]: by_whale[r[2]].append(r)
dives = sorted((g[0][0], w, g[0][5]) for w, rs in by_whale.items() for g in chains(rs, GAP) if any(r[3] in ADULT for r in g))
dive_times = [d[0] for d in dives]

def boat_there(t): return bl(times, t) > bl(times, t - W)          # some photograph in the 15 minutes before
slaps = [b for b in chains([r for r in rows if slap(r[4])], W) if boat_there(b[0][0])]
quiets = [b for b in chains([r for r in rows if quiet(r[4])], W) if boat_there(b[0][0])
          and bl(slap_times, b[0][0] - W) == br(slap_times, b[0][0] + W)]
start = lambda b: b[0][0]
actors = lambda b: {r[2] for r in b if r[2]}
clusters = lambda b: {r[5] for r in b if r[5]}

def left(t, after, keep):
    """Distinct numbered adults that dive in (t, t + 15 min], or in [t - 15 min, t), and pass `keep`."""
    lo, hi = (br(dive_times, t), br(dive_times, t + W)) if after else (bl(dive_times, t - W), bl(dive_times, t))
    return len({w for _, w, c in dives[lo:hi] if keep(w, c)})

def report(label, seen, mean, total):
    """p: share of draws at least as far from the expected number; beside it, twice the smaller tail."""
    p = (1 + (abs(total - mean) >= abs(seen - mean) - 1e-9).sum()) / (DRAWS + 1)
    tail = min(1, 2 * (1 + min((total >= seen).sum(), (total <= seen).sum())) / (DRAWS + 1))
    print(f'{label:<44} observed {seen:3d}  expected {mean:6.2f}  ratio {seen / mean:.2f}  p {p:.4f}  (twice the tail {tail:.4f})')
    return seen / mean, p

def deal(label, S, Q, count, layer=lambda b: 0):
    """Deal the words "slap" and "quiet" out again within layers and count departures after "slap"."""
    y, k = np.array([count(b) for b in S + Q]), np.array([layer(b) for b in S + Q])
    is_slap, total, mean = np.arange(len(y)) < len(S), np.zeros(DRAWS), 0.0
    for v in np.unique(k):
        pool, n = y[k == v], (is_slap & (k == v)).sum()
        mean += n * pool.mean()
        total += [rng.permutation(pool)[:n].sum() for _ in range(DRAWS)]
    print(f'  {len(S)} bouts on {len({b[0][1] for b in S})} days against {len(Q)} on {len({b[0][1] for b in Q})}')
    return report(label, int(y[is_slap].sum()), mean, total)

def others(b, after, far=False):
    a, c = actors(b), clusters(b)
    return left(start(b), after, lambda w, k: w not in a and (not far or (k and k not in c)))

print('MAIN TEST, 15 minutes after, alike before')
before = lambda b: others(b, False) > 0
ratio, p = deal('others leave after slaps', slaps, quiets, lambda b: others(b, True), before)
for name, B in (('slap', slaps), ('quiet', quiets)):
    for k in (False, True):
        v = [others(b, True) for b in B if before(b) == k]
        print(f'  {name:5} others left before: {k!s:5}  {len(v):3d} bouts, {sum(v):3d} departures, {np.mean(v):.2f} each')

print('RANDOM MINUTES of the same day, with a photograph and departures (or none) before, like the bout')
seen, mean, total, used = 0, 0.0, np.zeros(DRAWS), []
for b in slaps:
    a, day = actors(b), [r[0] for r in rows if r[1] == b[0][1]]
    keep = lambda w, c: w not in a
    pool = [left(t, True, keep) for t in range(day[0], day[-1] + 1, 60) if boat_there(t) and (left(t, False, keep) > 0) == before(b)]
    if not pool: continue
    used.append(b); seen += others(b, True); mean += np.mean(pool); total += rng.choice(pool, DRAWS)
print(f'  {len(used)} bouts on {len({b[0][1] for b in used})} days')
ratio_minutes, _ = report('others leave after slaps', seen, mean, total)

print('MIRROR, 15 minutes before, no layers'); deal('others left before slaps', slaps, quiets, lambda b: others(b, False))
print('OTHER CLUSTERS ONLY, after, alike before'); S, Q = [[b for b in B if clusters(b)] for B in (slaps, quiets)]
deal('others of other clusters', S, Q, lambda b: others(b, True, True), lambda b: others(b, False, True) > 0)

print('THE SLAPPER ITSELF, does it leave in the 15 minutes after (describes only)')
self_leaves = lambda b: left(start(b), True, lambda w, c: w == b[0][2])
for label, ok in (('bout begun by a numbered adult', lambda b: b[0][2] and b[0][3] in ADULT),
                  ('begun by a whale ever logged as adult', lambda b: b[0][2] in ever_adult)):
    deal(label, *[[b for b in B if ok(b)] for B in (slaps, quiets)], self_leaves)

same = (ratio > 1) == (ratio_minutes > 1)
print('VERDICT:', ('THEY LEAVE MORE' if ratio > 1 else 'THEY LEAVE LESS') if p <= .05 and same else 'NOT SHOWN')
