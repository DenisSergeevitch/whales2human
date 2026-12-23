"""Usage: python3 -I experiments/own_cycle_2018_rotation.py DATA_DIR

Post hoc, added after scoring following review (T-738). Not part of the frozen plan.
Recomputes T-738's rotation null under the two corrections @siriusfreak asked of #516 and in
#516's draw order, to show where T-738's E_rot (58.64) and #516's (58.48, corrected 58.21) differ:
- draw order: clusters take the seeded offsets in clip-number order (T-738, as scored) or in
  sheet-name order, as #516's scorer iterates sheets (sw140a 15, 16, 2, 3);
- flagged other rows (duplicate-flagged non-wearer rows): rotated (as scored) or held at their
  observed end;
- wrap rule: wrap when the rotated start passes the cluster end (T-465, as scored) or when the
  rotated end does (an end exactly at the cluster end stays).
Same inputs as own_cycle_2018.py, which is imported unchanged; nothing is written.
"""

import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import own_cycle_2018 as m


def shifts(oc, ctx, flagged, order, hold, wrap_end):
    """T-465's rotation_shifts with the three switches; the defaults reproduce it exactly."""
    rng = random.Random(oc.SEED)
    out = []
    for _ in range(oc.ROTATIONS):
        rot = {}
        for tag in sorted(ctx):
            ends = {}
            for a, b, members in sorted(ctx[tag]["clusters"], key=order):
                L = b - a
                others = [r for r in members if r["focal"] == 0 and r["complete"]]
                if L <= 0:
                    ends.update((r["line"], r["end"]) for r in others)
                    continue
                k = rng.randrange(1000000)
                assert (k * L) % 1000000 == 0
                u = k * L // 1000000
                for r in others:
                    if hold and r["line"] in flagged:
                        ends[r["line"]] = r["end"]
                        continue
                    back = L if (r["end"] + u > b if wrap_end else r["start"] + u >= b) else 0
                    ends[r["line"]] = r["end"] + u - back
            rot[tag] = ends
        out.append(rot)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("data_dir", type=Path)
    data = parser.parse_args().data_dir
    oc = m.load_t465(data / "t465")
    rows, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, m.DATES)
    ivs, _, ctx = oc.build(sample, m.DATES, flagged, censor_flags=True)
    rs = oc.risk_sets(ivs)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {
        t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
        for t, c in ctx.items()
    }
    D = oc.design(ivs, rs, oth, own)
    O = sum(X[pos][0] for _, X, pos in D)
    beta = oc.fit(D, oc.FULL)[0]
    pool = sum(
        r["line"] in flagged and r["focal"] == 0 and r["complete"]
        for c in ctx.values()
        for _, _, mem in c["clusters"]
        for r in mem
    )
    print(f"O {O}; observed beta cue {beta:.6f}; flagged other rows in the rotation pool {pool}")
    orders = {
        "clip number": lambda cl: clip_of[cl[2][0]["line"]][1],
        "sheet name": lambda cl: str(clip_of[cl[2][0]["line"]][1]),
    }
    print("draw order | flagged other rows | wrap by | E_rot | O/E_rot | premise p | p_lower | p_upper")
    for name, order in orders.items():
        for hold in (False, True):
            for wrap_end in (False, True):
                counts, betas = [], []
                for rot in shifts(oc, ctx, flagged, order, hold, wrap_end):
                    Dr = oc.design(ivs, rs, {t: sorted(rot[t].values()) for t in ctx}, own)
                    counts.append(sum(X[pos][0] for _, X, pos in Dr))
                    betas.append(oc.fit(Dr, oc.FULL)[0])
                R = len(counts)
                e_rot = sum(counts) / R
                p = [
                    (1 + sum(x)) / (1 + R)
                    for x in ([c <= O for c in counts], [b <= beta for b in betas], [b >= beta for b in betas])
                ]
                print(
                    f"{name} | {'held' if hold else 'rotated'} | {'end' if wrap_end else 'start'} | "
                    f"{e_rot:.6f} | {O / e_rot:.6f} | {p[0]:.4f} | {p[1]:.4f} | {p[2]:.4f}"
                )


if __name__ == "__main__":
    main()
