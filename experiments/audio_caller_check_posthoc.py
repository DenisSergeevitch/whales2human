"""Usage: python3 -I experiments/audio_caller_check_posthoc.py DATA_DIR

Post hoc, added after an internal review before merging; the reviewer's figures came first. Nothing
here is in the frozen plan (audio-caller-check-plan.md) or its reading, which stays "erased". The
scorer audio_caller_check.py is imported unchanged, with the same DATA_DIR and pinned inputs, and
every refit goes through its functions and T-465's model. Prints:

(a) T-465's matched random-removal null (own_cycle.py: seed 465, 100 draws, P = (1 + count) /
    (1 + draws)): per tag, as many random complete other codas as the near set holds are removed
    from the cue. For the audio near set the pools are all complete other codas and those with a
    reliable audio IPI; for the worksheet near set the pool is all complete other codas.
(b) band sweep of the audio caller check, with the clip jackknife;
(c) near codas also removed from the other-activity covariate, or moved into own activity;
(d) signatures swapped across tags, and the signature shifted by -0.05 and +0.05 ms;
(e) where the rotation null is centred for the audio, worksheet and empty near sets.
Point HRs only in (a); "erased" (HR >= 0.90) needs no interval. Nothing is written.
"""

import argparse
import contextlib
import io
import itertools
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import audio_caller_check as A

DRAWS, SEED = 100, 465  # T-465's DRAWS and DIAG_SEED
SWEEP = ("0.05", "0.07", "0.08", "0.09", "0.10", "0.12", "0.15", "0.20")  # ms
SHIFT = Fraction(1, 20)  # ms


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("data_dir", type=Path)
    data = parser.parse_args().data_dir
    A.load(data)
    oc = A.oc
    sample, clip_of, ivs, ctx, oth, own = A.cohort(data)
    sound = A.audio(data / "S04", sample, clip_of)
    sheet = {r["line"]: r["ipi"] for r in sample}
    tags = sorted(ctx)
    comp = {
        t: [r for r in c["group"] if r["focal"] == 0 and r["complete"]]
        for t, c in ctx.items()
    }
    rel = {t: [r for r in comp[t] if sound[r["line"]] is not None] for t in tags}
    a, w = A.near(ctx, clip_of, sound), A.near(ctx, clip_of, sheet)
    none = {t: set() for t in tags}

    def hr(drop):
        return math.exp(oc.fit(A.cue_model(ctx, oth, own, drop)(ivs), A.WHICH)[0])

    def count(s):
        return f"{sum(map(len, s.values()))} ({', '.join(f'{t} {len(s[t])}' for t in tags)})"

    def show(name, build):
        x = A.show(name, ivs, clip_of, build)
        print(f"    frozen rule would give: {A.reading(float(x[2]), float(x[4]))}")
        return x

    print("== Share of measurable other codas the 0.10 ms audio band removes")
    for t in tags:
        print(f"  {t}: {len(a[t])} of {len(rel[t])} ({len(a[t]) / len(rel[t]):.0%})")
    n_a, n_rel = sum(map(len, a.values())), sum(map(len, rel.values()))
    print(f"  all: {n_a} of {n_rel} ({n_a / n_rel:.0%})")
    assert (n_a, n_rel, sum(map(len, w.values()))) == (125, 170, 99)

    print(
        f"== (a) Matched random removal, T-465's convention ({DRAWS} draws, seed {SEED})"
    )
    obs_a, obs_w = hr(a), hr(w)
    assert (f"{obs_a:.6f}", f"{obs_w:.6f}") == ("0.936875", "0.644397")
    for label, target, obs, pool in (
        ("audio near set, pool all complete other codas", a, obs_a, comp),
        ("audio near set, pool other codas with a reliable audio IPI", a, obs_a, rel),
        ("worksheet near set, pool all complete other codas", w, obs_w, comp),
    ):
        rng = random.Random(SEED)
        hrs = sorted(
            hr(
                {
                    t: {r["line"] for r in rng.sample(pool[t], len(target[t]))}
                    for t in tags
                }
            )
            for _ in range(DRAWS)
        )
        ge, le = sum(h >= obs for h in hrs), sum(h <= obs for h in hrs)
        print(
            f"  {label}: removed {count(target)}; median HR {hrs[DRAWS // 2]:.3f}, range "
            f"{hrs[0]:.3f}-{hrs[-1]:.3f}; draws reading erased (HR >= 0.90) {sum(h >= 0.90 for h in hrs)}; "
            f"{ge} of {DRAWS} >= {obs:.6f} (P = {(1 + ge) / (1 + DRAWS):.3f}); "
            f"{le} of {DRAWS} <= {obs:.6f} (P = {(1 + le) / (1 + DRAWS):.3f})"
        )

    print("== (b) Band sweep, audio IPI, near codas removed from the cue")
    for band in SWEEP:
        s = A.near(ctx, clip_of, sound, Fraction(band))
        print(f"  band {band} ms: removed {count(s)}")
        x = show(f"band {band} ms", A.cue_model(ctx, oth, own, s))
        if band == "0.10":
            assert s == a and x[2] == "0.936875"

    print("== (c) Near codas handled as the wearer's in the covariates too")
    for label, s in (("audio", a), ("worksheet", w)):
        keep = {
            t: sorted(r["end"] for r in comp[t] if r["line"] not in s[t]) for t in tags
        }
        moved = {
            t: sorted(own[t] + [r["end"] for r in comp[t] if r["line"] in s[t]])
            for t in tags
        }
        assert keep == A.far(ctx, s)
        for name, own_ in (
            ("removed from the cue and from other activity", own),
            ("moved into own activity", moved),
        ):
            show(
                f"{label} near codas {name}",
                lambda iv, k=keep, o=own_: oc.design(iv, oc.risk_sets(iv), k, o),
            )

    print("== (d) Signature specificity, audio IPI, 0.10 ms")
    sigs = {t: A.signatures(ctx[t]["group"], clip_of, sound) for t in tags}
    med = {t: A.m.median([v[0] for v in sigs[t].values()]) for t in tags}
    print(
        "  tag signature (median of its clip signatures): "
        + ", ".join(f"{t} {med[t]:.4f} ms" for t in tags)
    )
    for perm in itertools.permutations(tags):
        mp = dict(zip(tags, perm))
        s = {
            t: {
                r["line"]
                for r in rel[t]
                if abs(sound[r["line"]] - med[mp[t]]) <= A.NEAR
            }
            for t in tags
        }
        name = ", ".join(f"{t} with {mp[t]}'s" for t in tags)
        print(f"  {name}: removed {count(s)}")
        show(
            "signatures " + ("as tagged" if perm == tuple(tags) else "swapped"),
            A.cue_model(ctx, oth, own, s),
        )
    for d in (-SHIFT, SHIFT):
        s = {
            t: {
                r["line"]
                for r in rel[t]
                if (g := sigs[t][clip_of[r["line"]]][0]) is not None
                and abs(sound[r["line"]] - (g + d)) <= A.NEAR
            }
            for t in tags
        }
        print(f"  clip signature {float(d):+.2f} ms: removed {count(s)}")
        show(f"signature {float(d):+.2f} ms", A.cue_model(ctx, oth, own, s))

    print(
        "== (e) Rotation null centre (T-465's 499 rotations, near set held as observed)"
    )
    for label, s in (
        ("audio near set", a),
        ("worksheet near set", w),
        ("nothing removed", none),
    ):
        with contextlib.redirect_stdout(io.StringIO()):
            beta, mid, p, R = A.p_lower(
                ctx, ivs, oth, own, s, A.cue_model(ctx, oth, own, s), oc.ROTATIONS
            )
        print(
            f"  {label}: beta {beta:.6f} (HR {math.exp(beta):.3f}); median rotated beta {mid:.6f} "
            f"(HR {math.exp(mid):.3f}); p_lower {p:.4f} of {R}"
        )


if __name__ == "__main__":
    main()
