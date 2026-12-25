import glob, json, os, re
import numpy as np, pandas as pd, xlrd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
E = 1e-9
DEV = {'sw106a': '2014-04-16', 'sw106b': '2014-04-16', 'sw114a': '2014-04-24', 'sw114b': '2014-04-24',
       'sw119a': '2014-04-29', 'sw119b': '2014-04-29', 'sw061b': '2015-03-02', 'sw078a': '2015-03-19',
       'sw078b': '2015-03-19', 'sw078c': '2015-03-19', 'sw085a': '2015-03-26', 'sw090a': '2015-03-31',
       'sw090b': '2015-03-31'}

def seq(row):
    v = np.nan_to_num(np.array(row, float))
    v = np.where(v > 5, v / 1000, v)
    z = np.nonzero(v <= 0)[0]
    return v[:z[0]] if len(z) else v

def load():
    out = {}
    def csv(name):
        x = pd.read_csv(f'{D}/{name}', low_memory=False, encoding='utf-8-sig')
        return x, x[[c for c in x if re.fullmatch(r'ICI\d+', c)]].values
    x, v = csv('dominica_dialogues.csv')
    out['dominica'] = [dict(g=seq(r), date=DEV[t[:6]], rec=t[:6]) for t, r in zip(x.REC, v) if t[:6] in DEV]
    m = []
    for f in sorted(glob.glob(f'{D}/may/*.xls')):
        b = os.path.basename(f)
        if b in {f'sw140b_Coda_{k}.xls' for k in (19, 21, 26)}: continue
        s = xlrd.open_workbook(f).sheet_by_index(0)
        for i in range(1, s.nrows):
            t = [q for q in s.row_values(i)[4:] if q != '']
            m.append(dict(g=np.diff(t), date={'sw140': '2018-05-20', 'sw143': '2018-05-23'}[b[:5]], rec=b[:6]))
    out['may'] = m
    x, v = csv('birth.csv'); out['birth'] = [dict(g=seq(r), date='birth', rec='') for r in v]
    x, v = csv('pacific.csv')
    out['pacific'] = [dict(g=seq(r), date=str(d), rec='', loc=l) for r, d, l in zip(v, x.date, x['loc'])]
    x, v = csv('galapagos.csv'); out['galapagos'] = [dict(g=seq(r), date=str(d), rec='') for r, d in zip(v, x.date)]
    return out

def dedupe(calls):
    kept, ndrop = {}, 0
    res = []
    for c in calls:
        k = (c['date'], len(c['g']))
        if any(o['rec'] != c['rec'] and np.all(np.abs(o['g'] - c['g']) < .002) for o in kept.get(k, [])):
            continue
        kept.setdefault(k, []).append(c); res.append(c)
    return res

def rule1(g):
    return len(g) >= 8 and (g[:8] >= .015 - E).all() and (g[:2] <= .230 + E).all()

def pace(g):
    s = 0
    if g[:2].max() >= .1 - E: s = 1 if g[0] >= g[1] else 2
    return float(np.median(g[s:s + 6]))

def run(calls, dd, need_elig=True, known=True, byloc=False, fullres=False, last=False):
    if dd: calls = dedupe(calls)
    pool = []
    for c in calls:
        g = c['g']
        if not rule1(g): continue
        p = pace(g); el = .03 - E <= p <= .06 + E
        hit = [i for i in range(7, len(g)) if g[i] >= .1 - E]
        pool.append(dict(date=c['date'], key=(c['date'], c.get('loc') if byloc else None), g=g, p=p, el=el,
                         cross=hit[0] if hit else None, t=np.cumsum(g)))
    elig = [c for c in pool if c['el']]
    fc = [c for c in elig if c['cross'] is not None]
    peers = elig if need_elig else pool
    rows = []
    for c in fc:
        i = c['cross']; ok = len(c['g']) - 1 - i <= 2   # clicks after the forecast click
        cand = []
        for n, o in enumerate(peers):
            if o is c or o['key'] != c['key'] or len(o['g']) <= i: continue
            if o['cross'] is not None and (o['cross'] <= i if known else o['cross'] < i): continue
            dt, dp = abs(o['t'][i] - c['t'][i]), abs(o['p'] - c['p'])
            if dt <= .1 + E and dp <= .01 + E: cand.append((round(dt + 4 * dp, 9), -n if last else n, len(o['g']) - 1 - i <= 2))
        cand.sort()
        rows.append(dict(date=c['date'], ok=ok, exp=np.mean([q[2] for q in cand[:3]]) if cand else np.nan, npeer=min(3, len(cand))))
    r = pd.DataFrame(rows, columns=['date', 'ok', 'exp', 'npeer']); m = r[r.exp.notna()]
    a = dict(eligible=len(elig), no_forecast=len(elig) - len(fc), correct=int(r.ok.sum()), forecasts=len(r),
             dates_with_forecasts=int(r.date.nunique()), matched=len(m), matched_correct=int(m.ok.sum()),
             matched_expected=round(float(m.exp.sum()), 4))
    if fullres:
        d = m.astype({'ok': float, 'exp': float}).groupby('date')[['ok', 'exp']].mean(); q = d.ok - d.exp
        a.update(matched_dates=len(d), equal_date_correct_pct=round(100 * d.ok.mean(), 3), equal_date_expected_pct=round(100 * d.exp.mean(), 3),
                 dates_favor_forecast=int((q > E).sum()), dates_tie=int((abs(q) <= E).sum()), dates_favor_peers=int((q < -E).sum()))
    return a

L = load(); DD = {'dominica', 'may'}
def allof(**k): return {n: run(L[n], n in DD, fullres=n == 'pacific', **k) for n in L}
ans = {'primary': allof(), 'other': {
    'peers_only_rule1': {'explanation': 'Peers pass rule 1 but need not pass the 30-60 ms median test.', 'figures': allof(need_elig=False)},
    'peer_gap_at_forecast_click_ignored': {'explanation': 'Peers are barred only by long gaps ending before the forecast click, not the one ending at it.', 'figures': allof(known=False)},
    'peer_ties_last_first': {'explanation': 'Equal peer scores broken by latest file position instead of earliest.', 'figures': allof(last=True)},
    'no_duplicate_removal': {'explanation': 'Every tag view kept.', 'figures': {n: run(L[n], False) for n in sorted(DD)}},
    'pacific_date_and_place': {'explanation': 'Pacific peers must share date and loc.', 'figures': run(L['pacific'], False, byloc=True, fullres=True)},
    'pacific_full_dates_only': {'explanation': 'Pacific rows with only a year in date are left out.', 'figures': run([c for c in L['pacific'] if len(c['date']) == 10], False, fullres=True)},
}}
json.dump(ans, open(os.path.join(os.path.dirname(D), 'answers.json'), 'w'), indent=1)
print(pd.DataFrame(ans['primary']).T.to_string())
for k, o in ans['other'].items():
    f = o['figures']; print('\n', k); print((pd.DataFrame(f).T if isinstance(next(iter(f.values())), dict) else pd.DataFrame([f])).to_string())
