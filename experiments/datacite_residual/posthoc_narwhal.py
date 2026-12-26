"""POST HOC, 2026-12-26, after the second review. Five checks of the narwhal part.

codetect.py, blackwell_check.py, review_fix.py and their outputs are unchanged.
1. Call rows against distinct call seconds. The plan's sanity check says "seconds", codetect.py counted rows.
2. Thora's depth disagreement between the two releases: is it only negative depths against 0?
3. Thora-Mara null: the share of the null's shifts that, after wrapping round the short overlap, fall back
   inside the +/-600 s lag window (such a shift can reproduce the tested alignment).
4. Planted calls: k of Eistla's own-call seconds, moved by one fixed offset, replace k of Balder's 67 flagged
   seconds. How often does the frozen test (codetect.test_pair, 1,000 shifts) then say "shown"?
5. The null of Eistla's own calls -> Balder over every allowed shift (3,600 to 43,200 s, both directions), in place
   of 1,000 random ones, and how much the 99th percentile of 1,000 draws moves with the seed.

Usage: python3 -I posthoc_narwhal.py --blackwell FILE --ames-dir DIR --out FILE
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codetect import LAGS, PUBLISHED, load_ames, load_blackwell, match_counts, test_pair  # noqa: E402

REPEATS = 40


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blackwell', required=True)
    ap.add_argument('--ames-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    bw, _, _ = load_blackwell(a.blackwell)
    out = {'label': 'post hoc, after the second review', 'calls': {}, 'depth': {}}
    for k in sorted(bw):
        t, c = bw[k]['t'], bw[k]['call']
        n = int(len(np.unique(t[c])))
        out['calls'][k] = {'call_rows': int(c.sum()), 'distinct_call_seconds': n,
                           'repeated_timestamps': int(len(t) - len(np.unique(t)))}
        if k in PUBLISHED:
            p = PUBLISHED[k]
            out['calls'][k]['plan_target_Ames2021'] = p
            out['calls'][k]['seconds_vs_target_percent'] = round(100 * (n - p) / p, 1)
            out['calls'][k]['by_plan_wording'] = 'match' if n == p else 'close' if abs(n - p) <= 0.02 * p else 'no match'
    ames = {k: load_ames(os.path.join(a.ames_dir, k + '_FS.txt')) for k in ('Eistla', 'Thora')}
    for k in ames:
        c, ia, ib = np.intersect1d(ames[k]['t'], bw[k]['t'], return_indices=True)
        da, db = ames[k]['depth'][ia], bw[k]['depth'][ib]
        bad = np.abs(da - db) > 0.5
        clip = np.abs(da - np.maximum(db, 0))
        out['depth'][k] = {
            'shared_seconds': int(len(c)), 'disagree_over_0.5m': int(bad.sum()),
            'of_these_ames_0_and_blackwell_negative': int(np.sum(bad & (da == 0) & (db < 0))),
            'lowest_blackwell_depth_m': float(db.min()),
            'disagree_after_setting_negative_to_0': int(np.sum(clip > 0.5)),
            'largest_difference_after_setting_negative_to_0_m': round(float(clip.max()), 3)}
    n = int(min(bw['Mara']['t'].max(), bw['Thora']['t'].max()) - max(bw['Mara']['t'].min(), bw['Thora']['t'].min()) + 1)
    d = np.arange(3600, 43201) % n
    out['thora_mara_null'] = {'overlap_s': n, 'share_of_shifts_wrapping_into_lag_window':
                              round(float(np.mean(np.minimum(d, n - d) <= 600)), 3)}
    b, e = bw['Balder'], bw['Eistla']
    lo, hi = int(max(b['t'].min(), e['t'].min())), int(min(b['t'].max(), e['t'].max()))
    own = np.unique(ames['Eistla']['t'][ames['Eistla']['own']])
    own = own[(own >= lo + 600) & (own <= hi - 600)]
    bt = np.unique(b['t'][b['call']])
    bt = bt[(bt >= lo) & (bt <= hi)]
    rng = np.random.default_rng(4)
    out['planted'] = {'cue_seconds': int(len(own)), 'target_seconds': int(len(bt)), 'repeats': REPEATS, 'shown': {}}
    for k in (3, 5, 8, 10, 15, 20):
        shown = above = 0
        for _ in range(REPEATS):
            off = int(rng.integers(-500, 501))
            keep = rng.choice(bt, len(bt) - k, replace=False)
            t = np.unique(np.concatenate([keep, rng.choice(own, k, replace=False) + off]))
            r = test_pair(own, {'t': t, 'call': np.ones(len(t), bool)}, lo, hi, rng)
            shown += r['codetection_shown']
            above += r['max_M'] > r['null_p99']
        out['planted']['shown'][str(k)] = {'shown': int(shown), 'above_null_99th': int(above)}
    target = np.zeros(hi - lo + 1, bool)
    target[bt - lo] = True
    cues = np.unique(ames['Eistla']['t'][ames['Eistla']['own']])
    cues = cues[(cues >= lo) & (cues <= hi)] - lo
    null = np.array([match_counts(cues, np.roll(target, s * d), LAGS).max() for s in (1, -1) for d in range(3600, 43201)])
    obs = int(match_counts(cues, target, LAGS).max())
    rng = np.random.default_rng(5)
    p99 = [float(np.percentile(rng.choice(null, 1000), 99)) for _ in range(1000)]
    out['eistla_balder_null_all_shifts'] = {
        'cue_seconds': int(len(cues)), 'shifts': int(len(null)), 'observed_max': obs, 'mean': round(float(null.mean()), 3),
        'p99': float(np.percentile(null, 99)), 'share_of_shifts_reaching_observed': round(float(np.mean(null >= obs)), 4),
        'p99_of_1000_draws_over_1000_repeats': {'lowest': min(p99), 'median': float(np.median(p99)), 'highest': max(p99)}}
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
