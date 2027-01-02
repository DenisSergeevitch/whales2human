"""Narwhal tag pairs: sanity counts and cross-tag call co-detection (plan dated note 2).

Inputs (outside the repository):
  --blackwell  figshare 6217754 file 'Dataset for Blackwell et al. 2018 PLoS ONE.txt' (MD5 f487f716cd116b6ee732964f57e856d0)
  --ames-dir   folder with Eistla_FS.txt and Thora_FS.txt from figshare 15050277 (S-NARWHAL-CALLS)
Writes counts only (no rows) to --out.

Usage: python3 -I codetect.py --blackwell FILE --ames-dir DIR --out FILE
"""
import argparse
import collections
import datetime as dt
import itertools
import json
import os

import numpy as np

OWN = {'contactCall', 'tonalCall', 'pulsedCall', 'mixedCall'}
PUBLISHED = {'Eistla': 500, 'Thora': 586, 'Freya': 26}  # Ames et al. 2021 Results text (via #3256)
LAGS = np.arange(-600, 601)
EPOCH = dt.datetime(1970, 1, 1)


def secs(s):
    return int((dt.datetime.strptime(s.strip(), '%m/%d/%y %H:%M:%S') - EPOCH).total_seconds())


def load_blackwell(path):
    raw = open(path, 'rb').read().decode('utf-8', 'replace').replace('\r\n', '\n').replace('\r', '\n')
    lines = raw.split('\n')
    hdr = lines[0].split('\t')
    assert hdr[:6] == ['Datetime', 'Ind', 'Depth', 'Area', 'Buzz', 'Call'], hdr
    w = collections.defaultdict(lambda: {'t': [], 'depth': [], 'area': [], 'call': []})
    bad = collections.Counter()
    callvals = collections.Counter()
    for ln in lines[1:]:
        if not ln.strip():
            continue
        p = ln.split('\t')
        try:
            t = secs(p[0])
        except ValueError:
            bad[p[1] if len(p) > 1 else '?'] += 1
            continue
        d = w[p[1].strip()]
        d['t'].append(t)
        d['depth'].append(float(p[2]) if p[2].strip() not in ('', 'NA', 'NaN') else np.nan)
        d['area'].append(p[3].strip())
        callvals[p[5].strip()] += 1
        d['call'].append(p[5].strip() not in ('0', '', 'NA', 'NaN'))
    out = {}
    for k, d in w.items():
        out[k] = {'t': np.array(d['t']), 'depth': np.array(d['depth']), 'area': np.array(d['area']),
                  'call': np.array(d['call'])}
    return out, dict(bad), dict(callvals)


def load_ames(path):
    t, depth, own, anyl = [], [], [], []
    with open(path, encoding='utf-8', errors='replace') as f:
        f.readline()
        for line in f:
            p = line.rstrip('\n').rstrip('\r').split('\t')
            t.append(secs(p[0]))
            depth.append(float(p[1]) if p[1].strip() not in ('', 'NaN') else np.nan)
            labs = [x.strip() for x in p[2:]]
            own.append(any(x in OWN for x in labs))
            anyl.append(any(x not in ('NaN', '') for x in labs))
    return {'t': np.array(t), 'depth': np.array(depth), 'own': np.array(own), 'any': np.array(anyl)}


def iso(s):
    return (EPOCH + dt.timedelta(seconds=int(s))).isoformat(sep=' ')


def match_counts(cue_idx, target, lags):
    """M(L): cues with a target onset at cue + L +/- 1 s. target is a boolean array over the overlap."""
    n = len(target)
    dil = target.copy()
    dil[1:] |= target[:-1]
    dil[:-1] |= target[1:]
    idx = cue_idx[:, None] + lags[None, :]
    valid = (idx >= 0) & (idx < n)
    hit = np.zeros(idx.shape, bool)
    hit[valid] = dil[idx[valid]]
    return hit.sum(axis=0)


def best(m, lags):
    top = m.max()
    cands = lags[m == top]
    return int(top), int(cands[np.argmin(np.abs(cands))]), [int(x) for x in cands]


def test_pair(cue_times, part, lo, hi, rng, n_null=1000):
    n = hi - lo + 1
    target = np.zeros(n, bool)
    pt = part['t'][part['call']]
    pt = pt[(pt >= lo) & (pt <= hi)]
    target[pt - lo] = True
    cue_idx = np.array(sorted(set(int(x) for x in cue_times if lo <= x <= hi))) - lo
    res = {'n_cue': int(len(cue_idx)), 'n_target_onsets': int(target.sum()), 'overlap_s': int(n)}
    if len(cue_idx) == 0 or target.sum() == 0:
        res['note'] = 'no cues or no target onsets'
        return res
    m = match_counts(cue_idx, target, LAGS)
    top, lstar, ties = best(m, LAGS)
    res.update({'max_M': top, 'L_star': lstar, 'tied_lags': ties[:20], 'M_at_0': int(m[LAGS == 0][0]),
                'share_cues_codetected_at_L_star': round(top / len(cue_idx), 4)})
    nulls = []
    for _ in range(n_null):
        d = int(rng.integers(3600, 43201)) * (1 if rng.random() < 0.5 else -1)
        nulls.append(match_counts(cue_idx, np.roll(target, d), LAGS).max())
    nulls = np.array(nulls)
    res['null_p99'] = float(np.percentile(nulls, 99))
    res['null_mean'] = round(float(nulls.mean()), 3)
    res['null_max'] = int(nulls.max())
    res['p_null_ge_obs'] = round(float((np.sum(nulls >= top) + 1) / (n_null + 1)), 4)
    mid = n // 2
    halves = []
    for sel in (cue_idx < mid, cue_idx >= mid):
        if sel.sum() == 0:
            halves.append(None)
            continue
        mh = match_counts(cue_idx[sel], target, LAGS)
        halves.append({'n_cue': int(sel.sum()), 'max_M': best(mh, LAGS)[0], 'L_star': best(mh, LAGS)[1]})
    res['halves'] = halves
    stable = all(h is not None for h in halves) and abs(halves[0]['L_star'] - halves[1]['L_star']) <= 2
    res['halves_agree_within_2s'] = bool(stable)
    res['codetection_shown'] = bool(top > res['null_p99'] and stable)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blackwell', required=True)
    ap.add_argument('--ames-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    rng = np.random.default_rng(1)
    bw, bad, callvals = load_blackwell(a.blackwell)
    out = {'call_column_values': callvals, 'unparsed_rows_by_whale': bad, 'whales': {}}
    for k in sorted(bw):
        d = bw[k]
        steps = collections.Counter(np.diff(d['t']).tolist()).most_common(3)
        out['whales'][k] = {'rows': int(len(d['t'])), 'start': iso(d['t'].min()), 'end': iso(d['t'].max()),
                            'call_seconds': int(d['call'].sum()), 'buzz_rows_not_counted': None,
                            'commonest_steps': steps, 'published_total_Ames2021': PUBLISHED.get(k)}
        if k in PUBLISHED:
            c, p = int(d['call'].sum()), PUBLISHED[k]
            out['whales'][k]['sanity'] = 'match' if c == p else ('close (within 2%)' if abs(c - p) <= 0.02 * p else 'no match')
    ames = {}
    for k in ('Eistla', 'Thora'):
        f = os.path.join(a.ames_dir, k + '_FS.txt')
        ames[k] = load_ames(f)
        # same-clock check: depth agreement between the two releases on common seconds
        if k in bw:
            common, ia, ib = np.intersect1d(ames[k]['t'], bw[k]['t'], return_indices=True)
            da, db = ames[k]['depth'][ia], bw[k]['depth'][ib]
            ok = np.isfinite(da) & np.isfinite(db)
            # Ames any-label seconds vs Blackwell call seconds on common seconds
            la, lb = ames[k]['any'][ia], bw[k]['call'][ib]
            out['whales'][k]['vs_Ames_release'] = {
                'common_seconds': int(len(common)),
                'depth_within_0.5m_share': round(float(np.mean(np.abs(da[ok] - db[ok]) <= 0.5)), 5),
                'ames_any_label_seconds_on_common': int(la.sum()), 'blackwell_call_seconds_on_common': int(lb.sum()),
                'both': int((la & lb).sum())}
    pairs = []
    for x, y in itertools.combinations(sorted(bw), 2):
        lo = max(bw[x]['t'].min(), bw[y]['t'].min())
        hi = min(bw[x]['t'].max(), bw[y]['t'].max())
        if hi - lo < 600:
            continue
        rec = {'pair': [x, y], 'overlap_start': iso(lo), 'overlap_end': iso(hi), 'overlap_h': round((hi - lo) / 3600, 2)}
        # descriptive: same Area code on common seconds
        common, ix, iy = np.intersect1d(bw[x]['t'], bw[y]['t'], return_indices=True)
        rec['common_seconds'] = int(len(common))
        rec['same_area_share'] = round(float(np.mean(bw[x]['area'][ix] == bw[y]['area'][iy])), 4) if len(common) else None
        rec['area_codes'] = {x: dict(collections.Counter(bw[x]['area'][ix].tolist())),
                             y: dict(collections.Counter(bw[y]['area'][iy].tolist()))}
        for lab, part in ((x, y), (y, x)):
            if lab in ames:
                at = ames[lab]['t']
                rec['primary_' + lab + '_own_to_' + part] = test_pair(at[ames[lab]['own']], bw[part], lo, hi, rng)
            rec['secondary_' + lab + '_allcalls_to_' + part] = test_pair(bw[lab]['t'][bw[lab]['call']], bw[part], lo, hi, rng)
        pairs.append(rec)
    out['pairs'] = pairs
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))


if __name__ == '__main__':
    main()
