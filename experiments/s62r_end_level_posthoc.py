"""POST HOC (written after the frozen verdict): could s62r_end_level.py have failed?

Usage:
  python3 -I experiments/s62r_end_level_posthoc.py XLS_DIR WAV_DIR

1. Baseline: the same score with each row's last click removed (n >= 5), so the
   "end" is a click that the whale did follow with another one.
2. Planted faint tail: each real row is continued past its last click by a level
   walk whose steps are drawn from the pooled interior steps, until the level
   falls below the file floor (at most 30 steps; rows that never cross are kept
   as they are and counted). The row is then marked to end at the last click at
   or above the floor, as the rival says annotators would. 20 seeds.
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import s62r_end_level as el  # noqa: E402

CAP = 30


def main(xls_dir, wav_dir):
    recs, _ = el.collect(xls_dir, wav_dir)
    fl = el.floors(recs)
    recs = [r for r in recs if fl[r["key"]] is not None]
    print("\nREAL")
    el.line("as marked", el.score(recs, fl))
    base = [dict(r, lv=r["lv"][:-1]) for r in recs if r["n"] >= 5]
    el.line("baseline: last click removed (n >= 5)", el.score(base, fl))

    steps = []
    for r in recs:
        lv = r["lv"]
        steps.extend(lv[k + 1] - lv[k] for k in range(1, len(lv) - 2))
    print(f"\nPLANTED FAINT TAIL (signed interior steps: n {len(steps)}, mean {np.mean(steps):+.3f} dB)")
    for seed in range(20):
        rng = random.Random(seed)
        planted, crossed = [], 0
        for r in recs:
            F = fl[r["key"]]
            lv = list(r["lv"])
            if lv[-1] < F:
                planted.append(r)
                continue
            walk = [lv[-1]]
            for _ in range(CAP):
                walk.append(walk[-1] + rng.choice(steps))
                if walk[-1] < F:
                    break
            if walk[-1] < F:
                crossed += 1
                lv = lv + walk[1:-1]
            planted.append(dict(r, lv=lv))
        s = el.score(planted, fl)
        print(f"  seed {seed:2d}: crossed {crossed}/{len(recs)}  E_end {s['E_end']:.4f}  E_start {s['E_start']:.4f}  "
              f"trend {s['trend']:.4f}  median M_end {s['med_end']:.1f} dB")

    print("\nPLANTED AT A FIXED SHARE: a share of rows (drawn at random) gets a walk that is redrawn until it")
    print("crosses the floor within 30 steps; point criteria only (E_end <= 0.10 and trend <= 0.10), 10 seeds each")
    for share in (0.05, 0.10, 0.15, 0.20, 0.30, 0.50, 1.00):
        es, ts, still = [], [], 0
        for seed in range(10):
            rng = random.Random(1000 + seed)
            planted = []
            for r in recs:
                F = fl[r["key"]]
                lv = list(r["lv"])
                if lv[-1] >= F and rng.random() < share:
                    for _ in range(1000):
                        walk = [lv[-1]]
                        for _ in range(CAP):
                            walk.append(walk[-1] + rng.choice(steps))
                            if walk[-1] < F:
                                break
                        if walk[-1] < F:
                            lv = lv + walk[1:-1]
                            break
                planted.append(dict(r, lv=lv))
            s = el.score(planted, fl)
            es.append(s["E_end"])
            ts.append(s["trend"])
            still += s["E_end"] <= 0.10 and s["trend"] <= 0.10
        print(f"  share {share:.2f}: mean E_end {np.mean(es):.4f}  mean trend {np.mean(ts):.4f}  "
              f"still 'ruled out' on point criteria in {still}/10")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
