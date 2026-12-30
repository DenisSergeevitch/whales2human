"""Written in review, after the score. Tempo AND shape, all three numbers and their chance level, standard library only.
Added after the second review: the chance level with one sign for each date, all 4,096 assignments.
Usage: python3 -I both.py dswp-2014-2016-retagged-maor-2025.csv"""
import csv, itertools, math, random, sys
from collections import defaultdict
KEEP = 'sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw106a sw114b sw115b sw119a sw133b sw134a'.split()   # one tag a day
rows, seen = defaultdict(list), set()
for r in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')):
    n, s = int(float(r['nClicks'] or 0)), float(r['TsTo'])
    if r['Tag'] not in KEEP or n < 3 or (r['Tag'], s) in seen: continue
    g = [float(r[f'ICI{i}'] or 0) for i in range(1, min(n, 41))]
    if min(g) <= .001: continue
    seen.add((r['Tag'], s)); L = sum(g)
    rows[r['Tag']].append(dict(s=s, e=s + L, who=r['Whale'], kind=(r['guy_coda_type'], n), tempo=math.log(L), shape=[x / L for x in g]))
DIST = {'tempo': lambda a, b: min(.3, abs(a['tempo'] - b['tempo'])),
        'shape': lambda a, b: sum(abs(x - y) for x, y in zip(a['shape'], b['shape']))}
def exchanges():
    for tag, R in rows.items():
        R.sort(key=lambda r: r['s']); names = sorted({r['who'] for r in R})
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                Z = [r for r in R if r['who'] in (a, b)]
                if len(Z) < 5: continue
                E, end = [], -1e9
                for r in Z:
                    if r['s'] - end > 20: E.append([])
                    E[-1].append(r); end = max(end, r['e'])
                for e in E:
                    p, T = -1, []
                    for k in range(1, len(e)):
                        x, y = e[k - 1], e[k]
                        if x['who'] == y['who']: continue
                        p += 1
                        if y['s'] <= x['e'] or x['kind'] != y['kind']: continue
                        own = [r for r in e[:k] if r['who'] == y['who'] and r['kind'] == y['kind']]
                        mv = [r for r in R if r['who'] == x['who'] and r['kind'] == x['kind'] and 60 <= abs(r['s'] - x['s']) <= 600]
                        T.append((p, x, y, own[-1] if own else None, mv if len(mv) > 2 else None))
                    if len(T) >= 4: yield tag, p, T
X = list(exchanges()); rng = random.Random(3)
print(sum(len(t[2]) for t in X), 'pairs', len(X), 'exchanges', len({t[0] for t in X}), 'days')
for m, D in DIST.items():
    for name, f in (('closing to the partner', lambda x, y, o, mv: -D(x, y)),
                    ('beyond own', lambda x, y, o, mv: D(o, y) - D(x, y) if o else None),
                    ('beyond moved partner', lambda x, y, o, mv: sum(D(r, y) for r in mv) / len(mv) - D(x, y) if mv else None)):
        num, den, cnt = [], defaultdict(float), defaultdict(int)
        for tag, last, T in X:
            V = [(t[0] / last, f(*t[1:])) for t in T]; V = [v for v in V if v[1] is not None]
            if not V: continue
            u0 = sum(u for u, _ in V) / len(V); cnt[tag] += len(V); den[tag] += sum((u - u0) ** 2 for u, _ in V)
            num.append((tag, sum((u - u0) * v for u, v in V)))
        w = {t: min(60, cnt[t]) for t in den if den[t] > 0}; tot = sum(w.values())
        c = [w[t] / den[t] * v / tot for t, v in num if t in w]; obs = sum(c)
        hit = sum(sum(v if rng.random() < .5 else -v for v in c) >= obs - 1e-12 for _ in range(20000))
        d = defaultdict(float)
        for t, v in num:
            if t in w: d[t] += w[t] / den[t] * v / tot
        date = sum(sum(a * b for a, b in zip(k, d.values())) >= obs - 1e-12 for k in itertools.product((1, -1), repeat=len(d))) / 2 ** len(d)
        print(f'{m:6s} {name:24s} {obs:+.4f}  p {(1 + hit) / 20001:.3f}  one sign for each date {date:.4f}')
