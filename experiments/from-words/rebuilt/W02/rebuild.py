import json, os
import numpy as np, pandas as pd, scipy.io as sio
H = os.path.dirname(os.path.abspath(__file__))
DATE = {**dict.fromkeys(['sw106a','sw106b'],'2014-04-16'), **dict.fromkeys(['sw114a','sw114b'],'2014-04-24'),
        **dict.fromkeys(['sw119a','sw119b'],'2014-04-29'), 'sw061b':'2015-03-02',
        **dict.fromkeys(['sw078a','sw078b','sw078c'],'2015-03-19'), 'sw085a':'2015-03-26',
        **dict.fromkeys(['sw090a','sw090b'],'2015-03-31')}
d = pd.read_csv(f'{H}/data/dominica_dialogues.csv')
d['tag'] = d.REC.str[:6]
d = d[d.tag.isin(DATE)].copy()
G = [f'ICI{i}' for i in range(1, 29)]
I = d[G].fillna(0).values
d['conf'] = (np.abs(I.sum(1) - d.Duration) > .002) | ((I > 0).sum(1) != d.nClicks - 1)
d['dup'] = d.groupby(['tag', 'TsTo']).Whale.transform('nunique') > 1
d['five'] = (d.nClicks >= 5) & (I[:, :4] > 0).all(1)
d['open'] = I[:, :4].sum(1)
d = d.sort_values(['tag', 'TsTo'])
P = {}
for t in DATE:
    m = sio.loadmat(f"{H}/data/tags/{'sw14' if DATE[t][:4]=='2014' else 'sw15'}_{t[2:]}prh10.mat", variable_names=['p', 'fs'])
    assert m['fs'].item() == 10
    P[t] = m['p'].ravel().astype(float)

def run(first=True, med=True, release='final', visit=50, onset=True, need_start=True, conf=True, dup=True,
        overlap=True, neardup=0, cover=1205, strict_first=False, interp='floor', start_deep=False, detail=False):
    out = []
    for t in DATE:
        p = P[t].copy()
        if first: p[0] = p[1]
        if med:
            p = np.median(np.lib.stride_tricks.sliding_window_view(np.r_[[p[0]] * 4, p], 5), axis=1)
        sh = p <= 10
        end = len(p)
        if release == 'final' and sh[-1]: end = np.flatnonzero(~sh)[-1] + 1
        e = np.flatnonzero(np.diff(np.r_[0, sh[:end].astype(int), 0]))
        runs = [(a, b) for a, b in zip(e[::2], e[1::2]) if b - a >= visit]
        w = d[(d.tag == t) & (d.Whale == 1)]
        prev_end = (w.TsTo + w.Duration).shift().fillna(-1)
        bad = pd.Series(False, w.index)
        if conf: bad |= w.conf
        if dup: bad |= w.dup
        if overlap: bad |= w.TsTo < prev_end
        if neardup:
            o = d[(d.tag == t) & (d.Whale != 1)].TsTo.values
            bad |= np.array([np.any(np.abs(o - x) < neardup) for x in w.TsTo], bool)
        ix = lambda x: int(np.floor(x * 10 + 1e-6)) if interp == 'floor' else int(round(x * 10))
        seen = set()
        for r in w[w.five & ~bad].itertuples():
            t5 = r.TsTo + r.open; k = ix(t5)
            if k >= end or sh[k] or r.TsTo < 6: continue
            if start_deep and sh[ix(r.TsTo)]: continue
            before = [q for q in runs if q[0] <= k]; after = [q for q in runs if q[0] > k]
            if before and before[-1][1] > k: continue
            if need_start and not before: continue
            exc = before[-1][1] if before else 0
            if exc in seen: continue
            ok = t5 + cover <= end / 10
            if strict_first: seen.add(exc)
            if not ok: continue
            seen.add(exc)
            ret = (after[0][0] if after else end) / 10 - t5 + (0 if onset else 5)
            v = (p[ix(r.TsTo - 1)] - p[ix(r.TsTo - 6)]) / 5
            out.append((t, DATE[t], r.REC, r.TsTo, r.open, v, ret, bool(after), p[k], exc / 10))
    x = pd.DataFrame(out, columns='tag date rec first_click opening speed ret seen_return depth exc_start'.split())
    f, a, m = x.opening < .5, x.ret >= 1200, x.speed >= .9
    exp = sum(((f[i].sum() * a[i].sum() + (~f[i]).sum() * (~a[i]).sum()) / len(i)) for i in x.groupby('tag').groups.values())
    med_ = lambda s: round(float(s.median() / 60), 3) if len(s) else None
    res = dict(excursions=len(x), tags=x.tag.nunique(), dates=x.date.nunique(), fast_away=int((f & a).sum()),
               fast_back=int((f & ~a).sum()), slow_away=int((~f & a).sum()), slow_back=int((~f & ~a).sum()),
               sound_right=int((f == a).sum()), movement_right=int((m == a).sum()),
               both_right=int(((f == a) & (m == a)).sum()), sound_expected=round(float(exp), 4),
               median_return_fast_min=med_(x.ret[f]), median_return_slow_min=med_(x.ret[~f]))
    return (res, x) if detail else res

prim, x = run(detail=True)
V = [('trace_to_record_end', 'No cut at the final shallow stretch.', dict(release='none')),
     ('unobserved_start_allowed', 'The stretch before the first sustained visit counts as an excursion.', dict(need_start=False)),
     ('coverage_ignored_for_choice', 'The very first deep call decides; without coverage the excursion is dropped.', dict(strict_first=True)),
     ('return_at_end_of_five_seconds', 'Return time runs to the end of the five shallow seconds.', dict(onset=False)),
     ('visit_51_samples', 'Five seconds need 51 samples, spanning 5.0 s.', dict(visit=51)),
     ('overlapping_wearer_calls_kept', 'A wearer call starting before the previous one ended is kept.', dict(overlap=False)),
     ('all_labels_kept', 'No exclusion of duplicates, conflicts or overlaps.', dict(overlap=False, conf=False, dup=False)),
     ('near_duplicates_removed', 'Another whale starting within 50 ms also makes the owner ambiguous.', dict(neardup=.05)),
     ('no_median', 'Raw pressure after replacing the first sample.', dict(med=False)),
     ('nearest_sample', 'Depth at the nearest sample instead of the last one.', dict(interp='near')),
     ('first_click_deep_too', 'Added after the primary run: the first click must also be deeper than 10 m.', dict(start_deep=True))]
json.dump(dict(primary=prim, other={n: dict(why=w, **run(**k)) for n, w, k in V}), open(f'{H}/answers.json', 'w'), indent=1)
print(json.dumps(prim, indent=1)); print(x.round(3).to_string())
for n, w, k in V:
    r = run(**k); print(n, [i for i in run(**k, detail=True)[1].rec + '@' + run(**k, detail=True)[1].first_click.astype(str) if i not in set(x.rec + '@' + x.first_click.astype(str))], {a: b for a, b in r.items() if b != prim[a]})
