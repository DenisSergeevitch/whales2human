"""W04: sharp acceleration at click four versus reaching seven clicks. Run from this folder."""
import glob, itertools, json, os, re
import numpy as np, pandas as pd, xlrd
H = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(H, 'data')
DEV = 'sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b'.split()
NAMES = ['dominica', 'older', 'may', 'birth', 'pacific', 'galapagos']

def gaps(d):
    c = [x for x in d.columns if re.fullmatch(r'ICI\d+', x)]
    return d[c].apply(pd.to_numeric, errors='coerce').fillna(0).to_numpy(float)

def frame(G, date):
    n = (G > 0).sum(1) + 1
    return pd.DataFrame(dict(g1=G[:, 0], g2=G[:, 1], g3=G[:, 2], n=n, date=np.asarray(date).astype(str)))

def read(f): return pd.read_csv(os.path.join(DATA, f), encoding='utf-8-sig', low_memory=False)

def dominica(mode='primary', gaptol=.020):
    d = read('dominica_dialogues.csv'); d['tag'] = d.REC.str[:6]
    d = d[d.tag.isin(DEV)].reset_index(drop=True); G = gaps(d); tag = d.tag.values; t = d.TsTo.values; n = d.nClicks.values
    day = d.REC.str[2:5].values; f = frame(G, day)
    if mode == 'raw': return f, {}
    if mode == 'first_tag': return f[~d.tag.isin(['sw078b', 'sw078c', 'sw090b', 'sw119b'])], {}
    def offset(a, b):
        ia, ib = np.where(tag == a)[0], np.where(tag == b)[0]
        o = np.array([t[i]-t[j] for i in ia for j in ib if n[i] == n[j] and abs(G[i]-G[j]).max() < .002])
        if len(o) < 3: return None
        v, c = np.unique(np.round(o), return_counts=True)
        return float(np.median(o[abs(np.round(o)-v[c.argmax()]) <= 1])) if c.max() >= 3 else None
    off = {(a, b): offset(a, b) for a, b in itertools.combinations(sorted(DEV), 2) if a[:5] == b[:5]}
    if off[('sw078a', 'sw078b')] is None:
        off[('sw078a', 'sw078b')] = off[('sw078a', 'sw078c')] - off[('sw078b', 'sw078c')]
    par = list(range(len(d)))
    def root(i):
        while par[i] != i: i = par[i]
        return i
    near = []
    for (a, b), o in off.items():
        if o is None: continue
        for i in np.where(tag == a)[0]:
            for j in np.where(tag == b)[0]:
                dt = abs(t[i]-t[j]-o)
                if dt <= .15 and n[i] == n[j] and abs(G[i]-G[j]).max() <= gaptol: par[root(i)] = root(j)
                elif dt <= .05: near.append((i, j))
    grp = pd.Series([root(i) for i in range(len(d))]); keep = np.ones(len(d), bool); amb = 0; col = 0
    for _, ix in grp.groupby(grp).groups.items():
        ix = sorted(ix, key=lambda i: (tag[i], i))
        if len(ix) == 1: continue
        if len(set(tag[ix])) < len(ix): 
            amb += 1
            if mode != 'collapse_all': keep[ix] = False; continue
        keep[ix[1:]] = False; col += 1
    size = grp.map(grp.value_counts()); mism = 0
    for i, j in near:
        if size[i] == 1 and size[j] == 1:
            mism += 1
            keep[j] = False
            if mode != 'collapse_all': keep[i] = False
    if mode == 'drop_all_dups': keep &= (size == 1).values
    return f[keep], dict(offsets={'/'.join(k): v for k, v in off.items()}, collapsed_groups=col, ambiguous_groups=amb, mismatched_pairs=mism, calls_kept=int(keep.sum()), calls_all=len(d))

def older():
    d = read('dominica_catalogue.csv'); dt = pd.to_datetime(d.Date.str.replace('-', '/'), format='%d/%m/%Y')
    m = dt.dt.year.between(2005, 2012).values
    return frame(gaps(d), dt.dt.strftime('%Y-%m-%d'))[m]

def may(skip=('sw140b_Coda_19', 'sw140b_Coda_21', 'sw140b_Coda_26', 'sw143a_Coda_8')):
    out, dates = [], []
    for p in sorted(glob.glob(os.path.join(DATA, 'may', '*.xls'))):
        b = os.path.basename(p)[:-4]
        if b in skip: continue
        s = xlrd.open_workbook(p).sheet_by_index(0)
        for r in range(1, s.nrows):
            v = []
            for x in s.row_values(r)[4:]:
                if not isinstance(x, float) or x == 0: break
                v.append(x)
            g = np.zeros(60); k = np.diff(v); g[:len(k)] = k
            if len(k) >= 1 and (k <= 0).any(): print('non-increasing arrival', b, r + 1)
            out.append(g); dates.append(b[:5])
    return frame(np.array(out), dates)

def simple(name, col=None, dedup=False):
    d = read(name + '.csv'); G = gaps(d)
    f = frame(G, d[col] if col else np.zeros(len(d)))
    if dedup: f = f[~pd.DataFrame(np.round(G, 6)).assign(d=f.date).duplicated().values]
    return f

def score(f, rule=lambda n: n >= 7):
    e = f[(f.g1 >= .22) & (f.g2 >= .22) & (f.g3 >= .015) & (f.g3 < .16)]
    sh = (e.g3 / ((e.g1 + e.g2) / 2) < 1 / 3).values; y = rule(e.n.values)
    S, M = e[sh], e[~sh]; ys, ym = y[sh], y[~sh]; ms = k7 = 0; ex = 0.
    for r, yy in zip(S.itertuples(), ys):
        a, b = np.log(M.g1.values / r.g1), np.log(M.g2.values / r.g2); L = np.log(1.15) + 1e-12
        c = np.where((M.date.values == r.date) & (abs(a) <= L) & (abs(b) <= L))[0]
        if not len(c): continue
        c = c[np.argsort((a**2 + b**2)[c], kind='stable')[:3]]
        ms += 1; k7 += int(yy); ex += ym[c].mean()
    return dict(sharp=len(S), sharp_seven=int(ys.sum()), mild=len(M), mild_seven=int(ym.sum()),
                matched_sharp=ms, matched_seven=k7, matched_expected=round(ex, 2))

dom, info = dominica()
sets = dict(dominica=dom, older=older(), may=may(), birth=simple('birth'), pacific=simple('pacific', 'date'), galapagos=simple('galapagos', 'date'))
primary = {k: score(sets[k]) for k in NAMES}
o = {}
for m, note in [('raw', 'every tag copy kept, no de-duplication'), ('first_tag', 'only one tag kept where tags overlap (078a, 090a, 119a; both 106 and 114 tags)'),
                ('collapse_all', 'duplicates collapsed, disputed groups kept as one call'), ('drop_all_dups', 'every call with any cross-tag copy removed')]:
    o['dominica_' + m] = dict(note=note, **score(dominica(m)[0]))
o['dominica_10ms'] = dict(note='copies must agree within 10 ms per gap', **score(dominica('primary', .010)[0]))
o['pacific_no_exact_repeats'] = dict(note='exact repeated gap rows within a date removed', **score(simple('pacific', 'date', True)))
o['birth_no_exact_repeats'] = dict(note='exact repeated gap rows removed', **score(simple('birth', None, True)))
o['may_all_views'] = dict(note='140b 19, 21, 26 put back, 143a 8 still out', **score(may(('sw143a_Coda_8',))))
for k in NAMES: o[k + '_exactly_seven'] = dict(note='outcome read as exactly seven clicks', **score(sets[k], lambda n: n == 7))
json.dump(dict(primary=primary, other=o, dominica_duplicates=info), open(os.path.join(H, 'answers.json'), 'w'), indent=1)
for k, v in {**primary, **o}.items(): print(k, *[v[x] for x in primary['dominica']])
print(info)
