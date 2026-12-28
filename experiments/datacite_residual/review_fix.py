"""POST HOC AFTER REVIEW (2026-12-26). Two checks of the Balder-Eistla pair the reviewer asked for.

1. Clusters: the cue and target series are flagged seconds, not calls. Count clusters of flagged seconds
   (a new cluster starts after a gap of more than 10 s).
2. Same-area subset: rerun the co-detection test of codetect.py using only Eistla own-call seconds that fall
   in seconds where both whales carry the same Area code (target unchanged), with the same lags, tolerance
   and null (1,000 circular shifts of 1-12 h, seed 3).

Usage: python3 -I review_fix.py --blackwell FILE --ames-dir DIR --out FILE
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codetect import load_ames, load_blackwell, test_pair  # noqa: E402


def clusters(t, gap=10):
    t = np.sort(np.unique(t))
    return int(1 + np.sum(np.diff(t) > gap)) if len(t) else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blackwell', required=True)
    ap.add_argument('--ames-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    bw, _, _ = load_blackwell(a.blackwell)
    am = load_ames(os.path.join(a.ames_dir, 'Eistla_FS.txt'))
    b, e = bw['Balder'], bw['Eistla']
    lo, hi = max(b['t'].min(), e['t'].min()), min(b['t'].max(), e['t'].max())
    own = am['t'][am['own']]
    own = own[(own >= lo) & (own <= hi)]
    bt = b['t'][b['call']]
    bt = bt[(bt >= lo) & (bt <= hi)]
    out = {'eistla_own_seconds': int(len(own)), 'eistla_own_clusters_gap10s': clusters(own),
           'balder_call_seconds': int(len(bt)), 'balder_call_clusters_gap10s': clusters(bt)}
    common, ib, ie = np.intersect1d(b['t'], e['t'], return_indices=True)
    same = set(common[b['area'][ib] == e['area'][ie]].tolist())
    out['same_area_seconds'] = len(same)
    own_same = np.array([x for x in own if int(x) in same])
    out['eistla_own_seconds_in_same_area'] = int(len(own_same))
    out['cues_with_any_balder_call_within_600s'] = int(sum(np.any(np.abs(bt - x) <= 600) for x in own))
    rng = np.random.default_rng(3)
    out['same_area_test'] = test_pair(own_same, b, lo, hi, rng)
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
