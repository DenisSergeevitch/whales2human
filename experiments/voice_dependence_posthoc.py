#!/usr/bin/env python3
"""Post hoc for T-1027: is the structure beyond the co-onset count its shadow?

Written after the frozen scorer had run. If two voices start together and each
then keeps its own rhythm, the pair is mechanically short of starts 1-3 s
apart and rich in starts one cycle apart. That would be the co-onset excess
seen again through each voice's own rhythm, not a second dependence.

The check deletes every coda that starts within 0.5 s of another role's coda
and rescores what is left with the frozen instrument. A shadow needs a
co-onset coda at one end of each pair, so it cannot survive the deletion.
Synthetic worlds show what the deletion does to independent voices and to a
pure shadow before the real recordings are read.

Plan and limits: theories/current/voice-dependence.md
"""
from __future__ import annotations

import argparse
import math
import pathlib
import random
import sys
from bisect import bisect_left, bisect_right

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import voice_dependence as vd  # noqa: E402


def without_co_onsets(exchanges):
    """Drop every coda within 0.5 s of another role's start; keep eligible exchanges."""
    out = {}
    for key, (date, streams) in exchanges.items():
        onsets = {r: [c[0] for c in codas] for r, codas in streams.items()}
        kept = {}
        for role, codas in streams.items():
            kept[role] = [c for c in codas if not any(
                bisect_left(other, c[0] + vd.CO_WINDOW) - bisect_right(other, c[0] - vd.CO_WINDOW)
                for r, other in onsets.items() if r != role)]
        kept = {r: c for r, c in kept.items() if len(c) >= vd.MIN_ROLE_CODAS}
        every = [c[0] for codas in kept.values() for c in codas]
        if len(kept) >= 2 and max(every) - min(every) >= vd.MIN_SPAN:
            out[key] = (date, kept)
    return out


def reset_phases(world, q: float, rng: random.Random, jitter: float = 0.2):
    """Add a pure shadow: followers sometimes reset their phase to the busiest role.

    With probability q per coda of the busiest role, every other role's nearest
    coda and all its later codas are shifted so that it starts within `jitter`
    seconds of that coda. The follower then simply continues its own rhythm. Nothing else
    links the voices.
    """
    out = {}
    for key, (date, streams) in world.items():
        order = sorted(streams, key=lambda r: (-len(streams[r]), r))
        new = {order[0]: streams[order[0]]}
        for role in order[1:]:
            follow = list(streams[role])
            for on, _, _ in streams[order[0]]:
                if rng.random() >= q:
                    continue
                j = min(range(len(follow)), key=lambda i: abs(follow[i][0] - on))
                delta = on + rng.uniform(-jitter, jitter) - follow[j][0]
                if j and follow[j][0] + delta - follow[j - 1][0] < 1.5:
                    continue
                follow[j:] = [(t + delta, d, c) for t, d, c in follow[j:]]
            new[role] = follow
        out[key] = (date, new)
    return out


def ratios(exchanges):
    """Pooled real-over-twin ratio in each count bin, conventional twins."""
    _, real, twin = vd.family(exchanges, vd.SHIFTS["conventional"], vd.POWER_TWINS, vd.SEED)
    return [real[f] / twin[f] if twin[f] else float("nan") for f in range(vd.COUNTS)]


def envelope(label: str, target, worlds) -> None:
    """Print the target's ratios beside the range over a set of rival worlds."""
    print(f"  {label}")
    for f in range(vd.COUNTS):
        values = [w[f] for w in worlds]
        lo, hi = min(values), max(values)
        mark = "" if lo <= target[f] <= hi else "   outside"
        print(f"    {vd.NAMES[f]:<24} S01 {target[f]:.2f}   rival {lo:.2f}-{hi:.2f}{mark}")


def report(label: str, exchanges) -> None:
    lines = [f"--- {label}: {len(exchanges)} exchanges"]
    cells = {}
    for name, bounds in vd.SHIFTS.items():
        z, real, twin = vd.family(exchanges, bounds, vd.TWINS, vd.SEED)
        scores = list(vd.held_out_scores(z, exchanges, vd.GROUPS["primary"]).values())
        lines.append(f"  {name:<12} primary mean score {sum(scores) / len(scores):+.3f}, "
                     f"{sum(s > 0 for s in scores)}/{len(scores)} positive, p {vd.p_upper(scores):.4f}")
        cells[name] = [f"{real[f] / twin[f]:.2f}" if twin[f] else "  - " for f in range(vd.COUNTS)]
    lines.append(f"  {'real over twin mean':<26}" + "".join(f"{n:>14}" for n in vd.SHIFTS))
    for f in range(vd.COUNTS):
        lines.append(f"  {vd.NAMES[f]:<26}" + "".join(f"{cells[n][f]:>14}" for n in vd.SHIFTS))
    print("\n".join(lines))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dialogues", required=True, help="path to sperm-whale-dialogues.csv")
    parser.add_argument("--no-checksum", action="store_true", help="skip the SHA-256 check")
    args = parser.parse_args()

    rng = random.Random(41)
    flat = vd.synthetic(rng, 49, "flat")
    shadow = reset_phases(vd.synthetic(rng, 49, "flat"), 0.25, rng)
    report("synthetic independent voices, co-onset codas deleted", without_co_onsets(flat))
    report("synthetic pure shadow (phase resets only), all codas", shadow)
    report("synthetic pure shadow, co-onset codas deleted", without_co_onsets(shadow))

    exchanges, _, _ = vd.load(pathlib.Path(args.dialogues), not args.no_checksum)
    deleted = without_co_onsets(exchanges)
    kept = sum(len(c) for _, s in deleted.values() for c in s.values())
    total = sum(len(c) for _, s in exchanges.values() for c in s.values())
    print(f"\nS01: {total} codas in {len(exchanges)} exchanges; {kept} remain after deletion")
    report("S01, co-onset codas deleted", deleted)

    print("\nS01 against ten pure-shadow copies of itself per reset rate "
          f"(roles displaced 20-60 s, then phase resets; conventional twins, {vd.POWER_TWINS} twins)")
    rng = random.Random(vd.SEED + 11)
    full, cut = ratios(exchanges), ratios(deleted)
    for q in (0.0, 0.1, 0.2, 0.3):
        worlds = [reset_phases(vd.plant(exchanges, "reply", 0.0, rng), q, rng) for _ in range(10)]
        envelope(f"reset rate {q:.1f}, all codas", full, [ratios(w) for w in worlds])
        envelope(f"reset rate {q:.1f}, co-onset codas deleted", cut,
                 [ratios(without_co_onsets(w)) for w in worlds])

    print("\nlooser synchrony: bins of S01 outside the range of ten shadow copies, all codas")
    best = None
    for jitter in (0.2, 0.5, 1.0):
        for q in (0.1, 0.15, 0.2, 0.3, 0.4):
            got = [ratios(reset_phases(vd.plant(exchanges, "reply", 0.0, rng), q, rng, jitter))
                   for _ in range(10)]
            outside = [f for f in range(vd.COUNTS)
                       if not min(g[f] for g in got) <= full[f] <= max(g[f] for g in got)]
            print(f"  starts within {jitter:.1f} s, reset rate {q:.2f}: co-onset ratio "
                  f"{min(g[0] for g in got):.2f}-{max(g[0] for g in got):.2f}, "
                  f"{len(outside)} of {vd.COUNTS} bins outside")
            if best is None or len(outside) < best[0]:
                best = (len(outside), jitter, q, got)
    envelope(f"closest shadow: starts within {best[1]:.1f} s, reset rate {best[2]:.2f}", full, best[3])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
