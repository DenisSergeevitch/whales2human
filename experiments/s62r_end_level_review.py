"""POST HOC AFTER REVIEW (2026-12-23): checks asked for by the pre-publication review.

Usage:
  python3 -I experiments/s62r_end_level_review.py XLS_DIR WAV_DIR

R1 bootstrap over the 16 groups that have scored rows (the frozen run drew from 17,
   including CETI23-131, whose 6 rows all abstain).
R2 slowed endings (last gap >= 1.5 x earlier median): E_end and trend with a group
   bootstrap, and the slowed-minus-other difference.
R3 planted faint tails at fixed shares scored by the FULL frozen rule (point criteria,
   group bootstrap upper bound <= 0.15 with 1,000 draws, leave-one-group-out max <= 0.15),
   3 seeds per share.
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import s62r_end_level as el  # noqa: E402

CAP = 30


def boot(recs, fl, draws, seed, stat):
    gl = sorted({r["group"] for r in recs})
    gr = {g: [r for r in recs if r["group"] == g] for g in gl}
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        pick = []
        for _ in gl:
            pick.extend(gr[rng.choice(gl)])
        v = stat(pick)
        if v is not None:
            out.append(v)
    out.sort()
    return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1], len(out)


def full_rule(recs, fl, draws, seed):
    s = el.score(recs, fl)
    lo, hi, _ = boot(recs, fl, draws, seed, lambda p: el.score(p, fl)["E_end"])
    gl = sorted({r["group"] for r in recs})
    lmax = max(el.score([r for r in recs if r["group"] != g], fl)["E_end"] for g in gl)
    ok = s["E_end"] <= 0.10 and hi <= 0.15 and s["trend"] <= 0.10 and lmax <= 0.15
    return ok, s["E_end"], s["trend"], hi, lmax


def main(xls_dir, wav_dir):
    recs, _ = el.collect(xls_dir, wav_dir)
    fl = el.floors(recs)
    recs = [r for r in recs if fl[r["key"]] is not None]

    print("\nR1 bootstrap over groups with scored rows")
    lo, hi, n = boot(recs, fl, el.DRAWS, el.SEED, lambda p: el.score(p, fl)["E_end"])
    print(f"  groups {len({r['group'] for r in recs})}, draws {n}: E_end 95% [{lo:.4f}, {hi:.4f}]")

    print("\nR2 slowed endings")
    slow = [r for r in recs if r["slowed"]]
    other = [r for r in recs if not r["slowed"]]
    s = el.score(slow, fl)
    print(f"  slowed rows {s['n']}, groups {s['groups']}: E_end {s['E_end']:.4f}, trend {s['trend']:.4f}")
    lo, hi, n = boot(slow, fl, el.DRAWS, el.SEED, lambda p: el.score(p, fl)["E_end"] if p else None)
    print(f"  slowed E_end 95% [{lo:.4f}, {hi:.4f}] ({n} draws)")
    lo, hi, n = boot(slow, fl, el.DRAWS, el.SEED, lambda p: el.score(p, fl)["trend"] if p else None)
    print(f"  slowed trend 95% [{lo:.4f}, {hi:.4f}] ({n} draws)")

    def diff(p):
        a = [r for r in p if r["slowed"]]
        b = [r for r in p if not r["slowed"]]
        if not a or not b:
            return None
        return el.score(a, fl)["E_end"] - el.score(b, fl)["E_end"]
    d0 = el.score(slow, fl)["E_end"] - el.score(other, fl)["E_end"]
    lo, hi, n = boot(recs, fl, el.DRAWS, el.SEED, diff)
    print(f"  slowed - other E_end {d0:+.4f}, 95% [{lo:+.4f}, {hi:+.4f}] ({n} draws)")

    print("\nR3 planted faint tails scored by the full frozen rule (1,000 bootstrap draws, 3 seeds)")
    steps = []
    for r in recs:
        lv = r["lv"]
        steps.extend(lv[k + 1] - lv[k] for k in range(1, len(lv) - 2))
    for share in (0.05, 0.10, 0.15, 0.20):
        res = []
        for seed in range(3):
            rng = random.Random(2000 + seed)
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
            res.append(full_rule(planted, fl, 1000, seed))
        txt = "; ".join(f"{'pass' if ok else 'fail'} E {e:.3f} tr {t:.3f} hi {h:.3f} logo {m:.3f}" for ok, e, t, h, m in res)
        print(f"  share {share:.2f}: still 'ruled out' {sum(x[0] for x in res)}/3  ({txt})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
