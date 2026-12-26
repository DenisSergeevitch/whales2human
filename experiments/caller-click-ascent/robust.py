"""POST HOC attempts to break the held-out result of score.py (written after result.txt was committed).
Nothing here changes the verdict of plan.md; each line is a sensitivity or a null.

python3 -I experiments/caller-click-ascent/robust.py --data ~/whales-data --out experiments/caller-click-ascent/robust.txt

S1 richer movement rival: + vertical speed over 10, 60 and 180 s, SD of depth over 60 s, pitch change (mean of last 10 s
   minus mean of the 20 s before), the T-1420 kinematic set adapted to continuous depth.
S2 outcome variants: final ascent at 0.7 and 0.9 of max depth; horizon 120 s.
S3 lagged placebo: the same pace cue from (t-90, t-60] in place of (t-30, t].
S4 within-dive rotation null: every dive's click times are rotated by a random offset inside the dive (wrapping),
   on development and held-out tags alike, the model refitted and the held-out gain recomputed. 200 rotations, seed 1.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import score as S  # noqa: E402

EXTRA = ["vz10", "vz60", "vz180", "zsd60", "dpitch"]


def pace(cl, t, lo, hi):
    w = cl[(cl >= t + 1 - lo) & (cl < t + 1 - hi)]
    ici = np.diff(w)
    ici = ici[(ici >= 0.20) & (ici <= 2.50)]
    return float(np.log(np.median(ici))) if len(ici) >= 3 else np.nan


def build(data, tags, clall, frac=C.ASCENT_FRAC, horizon=C.HORIZON):
    """rows as score.py, with the extra movement features, the lagged cue, and per-dive click lists kept for rotation"""
    rows, dives = [], {}
    for tag in tags:
        rec = C.load_record(data, tag)
        z, th = rec["z"], rec["pitch"]
        sss = clall[C.TAGS[tag]][0]
        for dv in C.dives(rec):
            if dv["dmax"] < C.DMAX_MIN:
                continue
            s, e = dv["start"], dv["end"]
            seg = z[s:e]
            A = s + int(np.nonzero(seg >= frac * dv["dmax"])[0].max())
            cl = sss[(sss >= s) & (sss < e)]
            if len(cl) == 0:
                continue
            did = f"{tag}:{s}"
            dives[did] = (s, e, cl)
            t0 = max(s + C.WIN, int(np.ceil(cl[0])))
            for t in range(t0, A, C.STEP):
                if not (z[t] >= C.RISK_DEPTH):
                    continue
                w = th[t - C.WIN + 1:t + 1]
                if not np.isfinite(w).all() or not np.isfinite(z[t - C.WIN]):
                    continue
                vz = (z[t] - z[t - C.WIN]) / C.WIN
                tm = float(np.mean(w))
                hs = min(abs(vz) * abs(np.cos(tm)) / max(abs(np.sin(tm)), np.sin(np.radians(20))), 4.0)
                msf = float(np.max(z[s:t + 1]))
                a60, a180 = max(s, t - 60), max(s, t - 180)
                rows.append(dict(tag=tag, date=C.date_of(tag), dev=C.is_dev(tag), dive=did, t=t, y=int(A - t <= horizon),
                                 depth=z[t], vz=vz, pitch=tm, hspeed=hs, ln_elapsed=np.log1p(t - s), maxsofar=msf,
                                 relz=z[t] / msf, vz10=(z[t] - z[t - 10]) / 10, vz60=(z[t] - z[a60]) / max(t - a60, 1),
                                 vz180=(z[t] - z[a180]) / max(t - a180, 1), zsd60=float(np.std(z[a60:t + 1])),
                                 dpitch=float(np.mean(th[t - 9:t + 1]) - np.mean(th[t - 29:t - 9])),
                                 C2_pace=pace(cl, t, C.WIN, 0), C2_lag=pace(cl, t, 90, 60)))
    return rows, dives


def run(rows, cue, rival):
    dev = [r for r in rows if r["dev"]]
    held = [r for r in rows if not r["dev"]]
    fill = float(np.nanmedian([r[cue] for r in dev]))
    for r in rows:
        r["_cue"] = fill if np.isnan(r[cue]) else r[cue]
    old = S.RIVAL
    S.RIVAL = rival
    try:
        res = S.compare(dev, held, "_cue", fill)
    finally:
        S.RIVAL = old
    return S.gain_of(res), len({r["dive"] for r in held}), sum(r["y"] for r in held)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rotations", type=int, default=200)
    a = ap.parse_args()
    data = Path(a.data).expanduser()
    tags = [t for t in C.TAGS if t not in S.EXCLUDED]
    clall = C.read_clall(data)
    L = ["# POST HOC (after result.txt was committed); does not change the plan verdict"]
    rows, dives = build(data, tags, clall)
    g, nd, ny = run(rows, "C2_pace", S.RIVAL)
    L.append(f"S0 reproduction of the headline: held-out gain {g:+.5f} over {nd} dives ({ny} events)")
    g, nd, ny = run(rows, "C2_pace", S.RIVAL + EXTRA)
    L.append(f"S1 richer rival (+{', '.join(EXTRA)}): held-out gain {g:+.5f}")
    g, nd, ny = run(rows, "C2_lag", S.RIVAL)
    L.append(f"S3 lagged placebo, pace in (t-90, t-60]: held-out gain {g:+.5f}")
    g, nd, ny = run(rows, "C2_lag", S.RIVAL + EXTRA)
    L.append(f"S3b lagged placebo with richer rival: held-out gain {g:+.5f}")
    for frac, hor in ((0.7, 60), (0.9, 60), (0.8, 120)):
        r2, _ = build(data, tags, clall, frac=frac, horizon=hor)
        g, nd, ny = run(r2, "C2_pace", S.RIVAL)
        g2, _, _ = run(r2, "C2_pace", S.RIVAL + EXTRA)
        L.append(f"S2 ascent at {frac} x max depth, horizon {hor} s: held-out gain {g:+.5f} (richer rival {g2:+.5f}) over {nd} dives, {ny} events")
    # S4 rotation null
    rng = np.random.default_rng(1)
    obs = run(rows, "C2_pace", S.RIVAL)[0]
    null = []
    by_dive = {}
    for r in rows:
        by_dive.setdefault(r["dive"], []).append(r)
    for _ in range(a.rotations):
        for did, (s, e, cl) in dives.items():
            sh = rng.uniform(0, e - s)
            rot = np.sort((cl - s + sh) % (e - s) + s)
            for r in by_dive.get(did, []):
                r["C2_rot"] = pace(rot, r["t"], C.WIN, 0)
        null.append(run(rows, "C2_rot", S.RIVAL)[0])
    null = np.array(null)
    L.append(f"S4 within-dive rotation null ({a.rotations} rotations, seed 1): observed {obs:+.5f}; null median {np.median(null):+.5f}, "
             f"95th percentile {np.percentile(null, 95):+.5f}; share of null >= observed {(np.sum(null >= obs) + 1) / (len(null) + 1):.4f}")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
