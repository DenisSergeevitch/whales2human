"""POST HOC (chosen after codetect.py had run): two checks of figshare 6217754.

1. Call seconds per whale against Table 3 of Blackwell et al. 2018 (PLOS One 13: e0198295), the paper the
   file belongs to (n calls: Freya 39, Thora 768, Mara 1, Frida 149, Eistla 530, Balder 148; Results text: 1635 in all).
2. Depth agreement between this release and figshare 15050277 (Ames et al. 2021) for Eistla and Thora,
   for clock shifts of -7200..+7200 s on a sample of common seconds, to see whether the two releases share a clock.

Usage: python3 -I blackwell_check.py --blackwell FILE --ames-dir DIR --out FILE
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codetect import load_ames, load_blackwell  # noqa: E402

TABLE3 = {'Freya': 39, 'Thora': 768, 'Mara': 1, 'Frida': 149, 'Eistla': 530, 'Balder': 148}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--blackwell', required=True)
    ap.add_argument('--ames-dir', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    bw, _, _ = load_blackwell(a.blackwell)
    out = {'table3': {}, 'shift': {}}
    tot = 0
    for k, n in TABLE3.items():
        c = int(bw[k]['call'].sum())
        tot += c
        out['table3'][k] = {'file': c, 'table3': n, 'diff': c - n}
    out['table3']['_all'] = {'file': tot, 'table3_sum': sum(TABLE3.values()), 'results_text': 1635}
    for k in ('Eistla', 'Thora'):
        am = load_ames(os.path.join(a.ames_dir, k + '_FS.txt'))
        bt, bd = bw[k]['t'], bw[k]['depth']
        lut = dict(zip(am['t'].tolist(), am['depth'].tolist()))
        rng = np.random.default_rng(2)
        sample = rng.choice(len(bt), size=min(20000, len(bt)), replace=False)
        res = []
        for s in range(-7200, 7201, 60):
            ok = tot_ = 0
            for i in sample:
                v = lut.get(int(bt[i]) + s)
                if v is None or not np.isfinite(v) or not np.isfinite(bd[i]):
                    continue
                tot_ += 1
                ok += abs(v - bd[i]) <= 0.5
            res.append((s, ok / tot_ if tot_ else None, tot_))
        bestrow = max((r for r in res if r[1] is not None), key=lambda r: r[1])
        out['shift'][k] = {'best_shift_s': bestrow[0], 'best_share': round(bestrow[1], 4), 'n': bestrow[2],
                           'share_at_0': round(dict((r[0], r[1]) for r in res)[0], 4)}
        # where do the disagreements at shift 0 fall?
        common, ia, ib = np.intersect1d(am['t'], bt, return_indices=True)
        bad = np.abs(am['depth'][ia] - bd[ib]) > 0.5
        if bad.any():
            out['shift'][k]['disagree_seconds_at_0'] = int(bad.sum())
            out['shift'][k]['disagree_first'] = str(np.datetime64(int(common[bad].min()), 's'))
            out['shift'][k]['disagree_last'] = str(np.datetime64(int(common[bad].max()), 's'))
            out['shift'][k]['agree_after_last_disagree'] = int((common > common[bad].max()).sum())
    with open(a.out, 'w') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
