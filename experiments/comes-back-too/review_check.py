"""Reviewer's own recount of T-2799, written from plan.md alone (comeback.py and check.py were not opened before it ran;
the result page and the scout's counting scripts had been seen).
The part after "ATTACK", and the second order of sources, were added after reading them.
Standard library only. Usage: python3 -I review_check.py FILE [exchanges] [draws] [plan|code]   (order in which a remark that names two sources is read)"""
import sys, json, re, math, random, collections as C, datetime as D, itertools as I

FILE = sys.argv[1]
NX = int(sys.argv[2]) if len(sys.argv) > 2 else 999
NB = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
WIN = {'days': (1, 14), 'months': (15, 250), 'years': (251, 10**6)}
KEYS = [('steiner', ('steiner',)), ('dbuac', ('dbuac',)), ('quaresma', ('quaresma',)), ('rita', ('rita ferreira', 'rita.ferreira')),
        ('filipa', ('inês filipa', 'ines filipa', 'filipa gonçalves', 'filipa goncalves')), ('clara', ('ines clara', 'inês clara'))]

if len(sys.argv) > 4 and sys.argv[4] == 'code': KEYS.append(KEYS.pop(1))   # comeback.py reads DBUAC last; plan.md lists it second

def source(rem):                       # rule 3: the first listed name found in the remark
    s = rem.lower()
    for k, words in KEYS:
        if any(w in s for w in words): return k
    return 'none' if 'no remarks' in s else 'other'

def km(p, q):
    a, b = math.radians(p[0]), math.radians(q[0])
    h = math.sin((b - a) / 2) ** 2 + math.cos(a) * math.cos(b) * math.sin(math.radians(q[1] - p[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))

def group(p): return 0 if p[1] > -26.4 else 1 if p[1] > -27.7 else 2 if p[1] > -29.5 else 3

rows = []
for line in open(FILE, encoding='utf-8'):
    r = json.loads(line); s = r['occurrenceRemarks'] or ''
    m = re.search(r'"organism_id":"([^"]*)"', s); w = m.group(1) if m else ''
    la, lo = r['decimalLatitude'], r['decimalLongitude']
    if la is None or lo is None or not (36 <= la <= 40.5 and -32 <= lo <= -24) or w in ('', '(unknown)'): continue
    t = r['eventDate']
    rows.append((w, D.date.fromisoformat(t[:10]).toordinal(), D.datetime.fromisoformat(t).timestamp() / 3600 if 'T' in t else None,
                 (la, lo), source(s.split('"occurrence_remarks":', 1)[-1])))
pdates = C.defaultdict(set)
for w, d, t, p, s in rows: pdates[p].add(d)
seen = C.defaultdict(set)              # whale -> all dates (every row)
on = C.defaultdict(set)                # date -> whales
allpos = C.defaultdict(list)           # (whale, date) -> every place
slot = C.defaultdict(list)             # (date, whale) -> rows with own place and time
trips = C.defaultdict(set)             # (source, island group) -> dates with named photographs
for w, d, t, p, s in rows:
    seen[w].add(d); on[d].add(w); trips[s, group(p)].add(d)
    if len(pdates[p]) == 1:
        allpos[w, d].append(p)
        if t is not None: slot[d, w].append((t, p, s))
stand = [p for p in pdates if len(pdates[p]) > 1]
print('rows', len(rows), 'whales', len(seen), 'dates', len(on), 'whale-days with own place and time', len(slot),
      '| stand-in places', len(stand), 'rows there', sum(1 for r in rows if len(pdates[r[3]]) > 1), '| seen on one date only', sum(len(v) == 1 for v in seen.values()))

def kind(u, v):
    if not {x[2] for x in u} & {x[2] for x in v}: return 'x'
    ps = [(abs(a[0] - b[0]), km(a[1], b[1])) for a in u for b in v]
    if any(t <= .5 and k <= 3 for t, k in ps): return 'near'
    if {group(x[1]) for x in u} == {group(x[1]) for x in v} and all(k >= 8 for t, k in ps): return 'far'
    return 'x'

byday = C.defaultdict(list)
for (d, w) in slot: byday[d].append(w)
K = {}; cnt = C.Counter(); cd = C.defaultdict(set); times = C.Counter()
for d, ws in byday.items():
    ws.sort(); K[d] = {w: {'near': [], 'far': []} for w in ws}
    for a, b in I.combinations(ws, 2):
        k = kind(slot[d, a], slot[d, b]); cnt[k] += 1; cd[k].add(d)
        if k != 'x':
            K[d][a][k].append(b); K[d][b][k].append(a)
            if k == 'near': times[a, b] += 1
print('pairs of one day', dict(cnt), 'dates', {k: len(v) for k, v in cd.items()})

par = {w: w for w in seen}
def root(w):
    while par[w] != w: w = par[w]
    return w
for (a, b), n in times.items():
    if n >= 2: par[root(a)] = root(b)

def mean(x): return sum(x) / len(x)

def cases(win, sign=1, away=False, own=False, KK=None, naming=None):
    """rows (date, A, weight, near, far); naming maps slot whale -> name for the exchange"""
    lo, hi = win; out = []
    for d, tab in (KK or K).items():
        nm = (lambda w: w) if naming is None else (lambda w, m=naming[d]: m[w])
        late = {}
        for w in tab:
            L = [e for e in seen[nm(w)] if lo <= sign * (e - d) <= hi]
            if away: L = [e for e in L if allpos.get((nm(w), e)) and all(km(p, q[1]) >= 8 for p in allpos[nm(w), e] for q in slot[d, w])]
            if L: late[w] = L
        for w in late:
            if not (tab[w]['near'] and tab[w]['far']): continue
            v = []
            for k in ('near', 'far'):
                sh = []
                for b in tab[w][k]:
                    x = mean([nm(b) in on[e] for e in late[w]])
                    if own:
                        ss = {q[2] for q in slot[d, w]} & {q[2] for q in slot[d, b]}; g = group(slot[d, w][0][1])
                        T = {e for s in ss for e in trips[s, g] if lo <= sign * (e - d) <= hi} - seen[nm(w)]
                        x -= mean([nm(b) in on[e] for e in T]) if T else 0
                    sh.append(x)
                v.append(mean(sh))
            out.append((d, nm(w), 1 / len(late), v[0], v[1]))
    return out

def est(R):
    W = sum(r[2] for r in R); return sum(r[2] * r[3] for r in R) / W, sum(r[2] * r[4] for r in R) / W

def rng(R, level=.975, coef=1, n=None):
    """wider of whole weeks and whole families drawn again"""
    out = []
    for key in (lambda r: D.date.fromordinal(r[0]).isocalendar()[:2], lambda r: root(r[1])):
        g = C.defaultdict(lambda: [0., 0.])
        for r in R: q = g[key(r)]; q[0] += r[2]; q[1] += r[2] * (r[3] - coef * r[4])
        g = list(g.values()); bs = []
        for _ in range(n or NB):
            x = random.choices(g, k=len(g)); bs.append(sum(a[1] for a in x) / sum(a[0] for a in x))
        bs.sort(); a = (1 - level) / 2; out.append((bs[int(a * len(bs))], bs[int((1 - a) * len(bs))]))
    return max(out, key=lambda x: x[1] - x[0])

if __name__ == '__main__':
    random.seed(20261225)
    pc = lambda *x: ' '.join('%+.1f' % (100 * y) for y in x)
    for name, win in WIN.items():
        for lab, kw in (('later', {}), ('away', dict(away=True)), ('beyond own rate', dict(own=True)), ('earlier', dict(sign=-1))):
            R = cases(win, **kw); n, f = est(R)
            print('%-6s %-15s cases %d dates %d whales A %d | near %.1f far %.1f diff %s range97.5 %s | near-2far range %s' % (name, lab, len(R), len({r[0] for r in R}),
                  len({r[1] for r in R}), 100 * n, 100 * f, pc(n - f), pc(*rng(R)), pc(*rng(R, coef=2))), flush=True)
    for win in ((1, 1), (2, 3), (4, 7), (8, 14), (15, 60), (61, 250), (251, 800), (801, 1600), (1601, 10**6)):
        r = cases(win); n, f = est(r); r2 = cases(win, sign=-1); n2, f2 = est(r2)
        print('curve %d to %d: dates %d near %.1f far %.1f | mirror dates %d near %.1f far %.1f' % (*win, len({x[0] for x in r}), 100 * n, 100 * f, len({x[0] for x in r2}), 100 * n2, 100 * f2))
    real = {n: (lambda e: e[0] - e[1])(est(cases(WIN[n]))) for n in ('days', 'years')}; hit = C.Counter(); tot = C.Counter()
    for _ in range(NX):
        nam = {}
        for d, ws in byday.items():
            c = C.defaultdict(list); m = {}
            for w in ws: c[tuple(sorted({q[2] for q in slot[d, w]})), group(slot[d, w][0][1])].append(w)
            for v in c.values(): u = v[:]; random.shuffle(u); m.update(zip(v, u))
            nam[d] = m
        for n in real:
            e = est(cases(WIN[n], naming=nam)); x = e[0] - e[1]; tot[n] += x; hit[n] += x >= real[n] - 1e-12
    for n in real: print('names exchanged', n, 'mean', pc(tot[n] / NX), 'p', (hit[n] + 1) / (NX + 1), 'of', NX)

    # ------------------------------------------------------------ ATTACK (after reading the study)
    print('\nremarks naming two sources', sum(1 for l in open(FILE, encoding='utf-8') if 'dbuac' in l.lower() and any(k in l.lower() for k in ('steiner', 'quaresma', 'filipa', 'ines clara'))), '| rows by source', dict(C.Counter(r[4] for r in rows)))
    same = sum(any(a[0] == b[0] and a[1] == b[1] for a in slot[d, x] for b in slot[d, y]) for d in K for x in K[d] for y in K[d][x]['near'] if x < y)
    print('near pairs with the very same clock time and place', same, 'of', cnt['near'])
    isl = C.defaultdict(set)
    for w, d, t, p, s in rows: isl[w, d].add(group(p))
    def where(a, b, e):                    # what "seen on the same later day" is made of
        if b not in on[e]: return None
        if not isl[a, e] & isl[b, e]: return 'other islands'
        if (e, a) not in slot or (e, b) not in slot: return 'same islands, no place or time'
        ps = [(abs(x[0] - y[0]), km(x[1], y[1])) for x in slot[e, a] for y in slot[e, b]]
        return 'side by side' if any(t <= .5 and k <= 3 for t, k in ps) else 'under 8 km' if min(k for t, k in ps) < 8 else '8 km or more'
    for n in ('days', 'years'):
        lo, hi = WIN[n]; T = {'near': C.Counter(), 'far': C.Counter()}; tot = 0; anyn = anyf = nc = 0; R2 = []; R3 = []
        for d, tab in K.items():
            late = {w: L for w in tab if (L := [e for e in seen[w] if lo <= e - d <= hi])}
            for w, L in late.items():
                if not (tab[w]['near'] and tab[w]['far']): continue
                wt = 1 / len(late); tot += wt; nc += 1; side = {}; cond = {}
                for k in ('near', 'far'):
                    B = tab[w][k]; side[k] = 0; h = C.Counter()
                    for b in B:
                        for e in L:
                            x = where(w, b, e)
                            if x: T[k][x] += wt / len(B) / len(L); h[x] += 1; side[k] += (x == 'side by side') / len(B) / len(L)
                    m = sum(h[x] for x in ('side by side', 'under 8 km', '8 km or more')); cond[k] = h['side by side'] / m if m else None
                    if h: anyn += k == 'near'; anyf += k == 'far'
                R2.append((d, w, wt, side['near'], side['far']))
                if None not in cond.values(): R3.append((d, w, wt, cond['near'], cond['far']))
        for k in T: print(n, k, 'share of later days, points:', {x: round(100 * v / tot, 1) for x, v in T[k].most_common()})
        a = est(R2); print(n, 'seen SIDE BY SIDE again: near %.1f far %.1f' % (100 * a[0], 100 * a[1]), 'diff', pc(a[0] - a[1]), 'range97.5', pc(*rng(R2)))
        a = est(R3); print(n, 'of days with both placed, side by side (cases with such days for near AND far): cases %d dates %d near %.1f far %.1f' % (len(R3), len({r[0] for r in R3}), 100 * a[0], 100 * a[1]), 'diff', pc(a[0] - a[1]), 'range97.5', pc(*rng(R3)))
        print(n, 'cases with any near whale seen again %d, any far whale %d, of %d' % (anyn, anyf, nc))
        # mirror in time: how many of its hits come after A and B had already been near each other?
        nd = C.defaultdict(set)
        for d in K:
            for x in K[d]:
                for y in K[d][x]['near']: nd[x, y].add(d)
        h = b4 = both = 0
        for d in K:
            for x in K[d]:
                if not (K[d][x]['near'] and K[d][x]['far']): continue
                for y in K[d][x]['near']:
                    for e in seen[x]:
                        if lo <= d - e <= hi and e in seen[y]: h += 1; b4 += any(q <= e for q in nd[x, y]); both += e in nd[x, y]
        print(n, 'mirror hits (A, near B, earlier day)', h, '| A and B already near each other by that day', b4, '| near each other on that very day', both)
        # both units at once: weeks and families drawn together, weights multiplied; and whole years
        R = cases(WIN[n]); wk = lambda r: D.date.fromordinal(r[0]).isocalendar()[:2]; bs = []
        for _ in range(NB):
            u = C.Counter(random.choices(sorted({wk(r) for r in R}), k=len({wk(r) for r in R}))); f = C.Counter(random.choices(sorted({root(r[1]) for r in R}), k=len({root(r[1]) for r in R})))
            z = [(r[2] * u[wk(r)] * f[root(r[1])], r[3] - r[4]) for r in R]; q = sum(a for a, _ in z)
            if q: bs.append(sum(a * v for a, v in z) / q)
        bs.sort(); print(n, 'weeks and families drawn at once, 97.5%', pc(bs[int(.0125 * len(bs))], bs[int(.9875 * len(bs))]))
        F = C.Counter(root(r[1]) for r in R); print(n, 'cases in the three largest families', sum(v for _, v in F.most_common(3)), 'of', len(R), '| left out one family at a time, smallest difference', pc(min((lambda e: e[0] - e[1])(est([r for r in R if root(r[1]) != f])) for f in F)))
    # pairs taken only on the first day they are on record near each other (far whales: never near A up to that day)
    for n in ('days', 'years'):
        lo, hi = WIN[n]
        KK = {d: {w: {'near': [b for b in t[w]['near'] if min(nd[w, b]) == d], 'far': [b for b in t[w]['far'] if min(nd.get((w, b), {d + 1})) > d]} for w in t} for d, t in K.items()}
        for s in (1, -1):
            R = cases(WIN[n], sign=s, KK=KK); a = est(R)
            print(n, 'first recorded meeting only,', 'later days' if s > 0 else 'EARLIER days', 'cases %d dates %d near %.1f far %.1f' % (len(R), len({x[0] for x in R}), 100 * a[0], 100 * a[1]), 'diff', pc(a[0] - a[1]), 'range97.5', pc(*rng(R)))
        P = [(w, b) for d, t in K.items() for w in t if t[w]['near'] and t[w]['far'] and any(lo <= e - d <= hi for e in seen[w]) for b in t[w]['far']]
        KK = {d: {w: {'near': t[w]['near'], 'far': [b for b in t[w]['far'] if root(b) != root(w)]} for w in t} for d, t in K.items()}
        a = est(cases(WIN[n], KK=KK)); print(n, 'far whales of the same family as A: %d of %d; without them near %.1f far %.1f' % (sum(root(w) == root(b) for w, b in P), len(P), 100 * a[0], 100 * a[1]))
