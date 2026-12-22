"""Independent recount for theories/failed/vowel-move.md, written from the frozen plan without reading vowel_move.py."""
import csv, sys, os, glob, collections, itertools
import numpy as np, scipy.io as sio
D = sys.argv[1]  # input directory, kept outside the checkout
# Sensor index = last sample at or before the time on each tag's clock.
# Pass --rounded as second argument for the earlier nearest-sample version.
ROUNDED = '--rounded' in sys.argv[2:]
def idx(fs, t):
    return int(round(fs * t)) if ROUNDED else int(np.floor(fs * t + 1e-9))
print('sensor index:', 'nearest (earlier version)' if ROUNDED else 'floor (at or before t0)')

rows = list(csv.DictReader(open(f'{D}/S19A/dswp-2014-2016-retagged-maor-2025.csv', encoding='utf-8-sig')))
for i, r in enumerate(rows):
    r['i'] = i
    r['tag'] = r['Tag'][2:]
    n = int(float(r['nClicks'])); r['n'] = n
    r['gaps'] = np.array([float(r[f'ICI{j}']) for j in range(1, n)]) if n <= 41 else None
    r['start'] = float(r['TsTo'])
    r['end'] = r['start'] + (r['gaps'].sum() if r['gaps'] is not None else np.nan)
    r['claimed'] = r['Focal'] == '1.0' or r['Whale'] == '1'
    r['valid'] = r['Focal'] == '1.0' and r['Whale'] == '1' and n <= 41 and bool(np.all(r['gaps'] > 0))
over41 = sum(r['n'] > 41 for r in rows)

# dates
dom = {}
for r in csv.DictReader(open(f'{D}/S01/DominicaCodas.csv', encoding='utf-8-sig')):
    dom[r['codaNUM2018']] = r['Date'].replace('-', '/')
tagdates = collections.defaultdict(set)
for r in rows:
    if r['codaNUM2018'] in dom: tagdates[r['tag']].add(dom[r['codaNUM2018']])
tags = sorted(set(r['tag'] for r in rows))
tagdate = {}
for t in tags:
    ds = tagdates.get(t, set())
    if len(ds) != 1: print('TAG DATE PROBLEM', t, ds)
    if len(ds) >= 1: tagdate[t] = sorted(ds)[0]
bytag = collections.defaultdict(list)
for r in rows: bytag[r['tag']].append(r)

def same(a, b):
    if a['n'] != b['n'] or a['gaps'] is None or b['gaps'] is None: return False
    return bool(np.all(np.abs(a['gaps'] - b['gaps']) <= 0.002))

datetags = collections.defaultdict(list)
for t, d in tagdate.items(): datetags[d].append(t)
upairs = [(x, y) for d in datetags for x, y in itertools.combinations(sorted(datetags[d]), 2)]

def clock(x, y):
    ds = sorted(b['start'] - a['start'] for a in bytag[x] if a['n'] >= 3 for b in bytag[y] if b['n'] >= 3 and same(a, b))
    ds = np.array(ds); best = (0, None, 0)
    cnts = []
    for lo in ds:
        w = ds[(ds >= lo) & (ds <= lo + 3.0)]
        cnts.append(len(w))
        if len(w) > best[0]: best = (len(w), float(np.median(w)), lo)
    ties = sum(c == best[0] for c in cnts) if cnts else 0
    return len(ds), best[0], (best[1] if best[0] >= 5 else None), ties, best[1]

print('== clocks (offset: Y = X + off)')
off = {}
for x, y in upairs:
    nall, nwin, o, ties, med = clock(x, y)
    _, nwin2, o2, _, med2 = clock(y, x)
    print(f'{tagdate[x]} {x}-{y}: same pairs={nall} in-window={nwin} offset={o} (reverse offset={o2}, nwin={nwin2}; left-endpoints achieving max={ties})')
    if o is not None: off[(x, y)] = o
    if o2 is not None: off[(y, x)] = o2

# cross-view flags
flag = set()
for x, y in upairs:
    for a in bytag[x]:
        if not a['claimed']: continue
        for b in bytag[y]:
            if b['claimed'] and same(a, b): flag.add(a['i']); flag.add(b['i'])
print('flagged claimed-wearer rows:', len(flag), ' (n>41 rows in table:', over41, ')')

# categories
md = {}
for r in csv.DictReader(open(f'{D}/S58B/codamd.csv', encoding='utf-8-sig')):
    if r['codanum'] in md: print('dup codamd', r['codanum'])
    md[r['codanum']] = r
sp = {}
for r in csv.DictReader(open(f'{D}/S58B/codasp.csv', encoding='utf-8-sig')):
    if r['codanum'] in sp: print('dup codasp', r['codanum'])
    sp[r['codanum']] = r
def cat_hand(r):
    m = md.get(r['codaNUM2018'])
    if m is None or m['focal'] != 'True' or m['handv'] not in ('a', 'i'): return None
    if abs(float(m['Duration']) - r['gaps'].sum()) > 0.001: return None
    return m['handv']
def cat_auto(r):
    s = sp.get(r['codaNUM2018']); m = md.get(r['codaNUM2018'])
    if s is None or m is None or s['focal'] != 'True' or s['autovbycoda'] not in ('a', 'i'): return None
    if abs(float(m['Duration']) - r['gaps'].sum()) > 0.001: return None
    return s['autovbycoda']

# sensors
sens = {}
for t in tags:
    yy = {'2014': '14', '2015': '15', '2016': '16'}.get(tagdate.get(t, '')[-4:], None)
    fs_ = glob.glob(f'{D}/S06/sw{yy}_{t}prh1[03].mat') if yy else []
    if fs_:
        m = sio.loadmat(fs_[0])
        sens[t] = (np.asarray(m['p'], float).ravel(), np.degrees(np.asarray(m['pitch'], float).ravel()), float(np.asarray(m['fs']).ravel()[0]))
print('sensor tags:', sorted(sens), 'fs:', {t: sens[t][2] for t in sens})
def okrange(arr, lo, hi):
    if lo < 0 or hi >= len(arr): return False
    return bool(np.all(np.isfinite(arr[lo:hi + 1])))

span = {}
for t in tags:
    v = [r for r in bytag[t] if r['valid']]
    span[t] = (min(r['start'] for r in v), max(r['end'] for r in v)) if v else None

def build(catfn):
    excl = collections.Counter(); units = []
    for x in tags:
        if x not in tagdate: continue
        for y in datetags[tagdate[x]]:
            if y == x: continue
            for a in bytag[x]:
                if not a['claimed']: continue
                if (x, y) not in off: excl['no clock'] += 1; continue
                if not a['valid']: excl['1 invalid caller coda'] += 1; continue
                t0 = a['end']; o = off[(x, y)]; tB = t0 + o
                if any(r['i'] in flag and t0 - 30 <= r['end'] <= t0 for r in bytag[x] if r['claimed']) or \
                   any(r['i'] in flag and tB - 30 <= r['end'] <= tB for r in bytag[y] if r['claimed']):
                    excl['2 cross-view'] += 1; continue
                c = catfn(a)
                if c is None: excl['3 no category'] += 1; continue
                if span[y] is None or not (span[y][0] <= tB <= span[y][1]): excl['4 B off-animal'] += 1; continue
                if y not in sens or x not in sens: excl['5 sensor'] += 1; continue
                pB, qB, fB = sens[y]; pA, _, fA = sens[x]
                kB = idx(fB, tB); h = int(round(fB * 10)); h5 = int(round(fB * 5))
                kA = idx(fA, t0); hA = int(round(fA * 10))
                if not (okrange(pB, kB - h, kB + h) and okrange(qB, kB - h, kB + h) and okrange(pA, kA - hA, kA)):
                    excl['5 sensor'] += 1; continue
                feats = [pB[kB], pB[kB] - pB[kB - h], qB[kB], abs(qB[kB] - qB[kB - h5]), pA[kA], pA[kA] - pA[kA - hA],
                         float(a['guy_coda_type'] == '1+1+3'), a['n'],
                         sum(r['valid'] and t0 - 30 <= r['end'] <= t0 for r in bytag[x]),
                         sum(r['valid'] and tB - 30 <= r['end'] <= tB for r in bytag[y])]
                units.append(dict(date=tagdate[x], pair=f'{x}->{y}', cat=c, X=feats,
                                  y=pB[kB + h] - pB[kB], y2=abs(qB[kB + h5] - qB[kB])))
    return excl, units

def ridge_fit_pred(Xtr, ytr, Xte, lam=1.0):
    mu = Xtr.mean(0); sd = Xtr.std(0); sd[sd == 0] = 1
    Z = (Xtr - mu) / sd; Zte = (Xte - mu) / sd
    Z1 = np.column_stack([np.ones(len(Z)), Z]); P = lam * np.eye(Z1.shape[1]); P[0, 0] = 0
    b = np.linalg.solve(Z1.T @ Z1 + P, Z1.T @ ytr)
    return np.column_stack([np.ones(len(Zte)), Zte]) @ b

def lodo(units, key):
    X = np.array([u['X'] for u in units], float); Y = np.array([u[key] for u in units]); C = np.array([u['cat'] == 'i' for u in units], float)
    dates = np.array([u['date'] for u in units]); out = {}
    for d in sorted(set(dates)):
        te = dates == d; tr = ~te
        Xc = np.column_stack([X, C])
        mb = np.mean((Y[te] - ridge_fit_pred(X[tr], Y[tr], X[te])) ** 2)
        mc = np.mean((Y[te] - ridge_fit_pred(Xc[tr], Y[tr], Xc[te])) ** 2)
        out[d] = (mb, mc, mb - mc)
    return out

for name, fn in [('HAND (handv)', cat_hand), ('AUTO (autovbycoda)', cat_auto)]:
    excl, units = build(fn)
    print(f'\n===== {name}')
    tot = sum(excl.values()) + len(units)
    print('candidates', tot, '= retained', len(units), '+', dict(sorted(excl.items())))
    print('retained per date:', dict(sorted(collections.Counter(u['date'] for u in units).items())))
    print('retained per pair:', dict(sorted(collections.Counter(u['pair'] for u in units).items())))
    print('a/i per date:', {d: dict(collections.Counter(u['cat'] for u in units if u['date'] == d)) for d in sorted(set(u['date'] for u in units))})
    for key in ('y', 'y2'):
        res = lodo(units, key)
        print(f' outcome {key}:')
        for d, (mb, mc, s) in res.items(): print(f'   {d}: base={mb:.6f} cue={mc:.6f} saving={s:.6f}')
        print(f'   date-mean saving = {np.mean([v[2] for v in res.values()]):.6f}; positive dates {sum(v[2] > 0 for v in res.values())}/{len(res)}')
