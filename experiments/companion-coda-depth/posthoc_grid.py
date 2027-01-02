"""Post hoc: listener-clock 10 s grid for the 12 gap-pass cues.

The frozen plan asks for integer seconds on the listener clock. The committed
scorer and recount put the 10 s grid on the caller clock. This program counts
matched controls under the plan reading. It is not the frozen score.

  python3 -I experiments/companion-coda-depth/posthoc_grid.py S19A_CSV S06_DIR
"""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))

spec = importlib.util.spec_from_file_location("score", HERE / "score.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def listener_grid(pC, pL, fsC, fsL, nC, nL, tagC, tagL, shift, ov0, ov1, startsL):
    # Map the caller overlap onto the listener clock, then take listener
    # integer seconds on a 10 s grid, as the plan writes.
    tL0 = ov0 + shift
    tL1 = ov1 + shift
    lo, hi = (tL0, tL1) if tL0 <= tL1 else (tL1, tL0)
    t = math.ceil((lo + 90.0) / 10.0) * 10.0
    rows = []
    while t <= hi - 60.0 + 1e-9:
        tC = t - shift
        if sc.on_whale(tagC, tC) and sc.on_whale(tagL, t):
            if (sc.record_ok(tagC, tC - 90.0, tC + 60.0, nC, fsC) and
                    sc.record_ok(tagL, t - 90.0, t + 60.0, nL, fsL)):
                if (sc.depths_finite(pC, fsC, tC - 30.0, tC + 60.0) and
                        sc.depths_finite(pL, fsL, t - 30.0, t + 60.0)):
                    dC = sc.at(pC, fsC, tC)
                    dL = sc.at(pL, fsL, t)
                    v = sc.vspeed(pL, fsL, t)
                    if (dC >= sc.DEPTH_GATE and dL >= sc.DEPTH_GATE and
                            abs(dL - dC) >= sc.GAP_MIN and math.isfinite(v)):
                        rows.append(dict(
                            tC=tC, tL=t, dL=dL, gap=abs(dL - dC), vel=v,
                            nearL=sc.near_starts(startsL, t - 60.0, t + 60.0),
                        ))
        t += 10.0
    return rows


def n_match(rows, startsC, tL, dL0, v0, gap0):
    n = 0
    for item in rows:
        if item["nearL"]:
            continue
        if abs(item["tL"] - tL) <= sc.CTRL_AWAY:
            continue
        if abs(item["dL"] - dL0) > sc.MATCH_DEPTH:
            continue
        if abs(item["gap"] - gap0) > sc.MATCH_GAP:
            continue
        if abs(item["vel"] - v0) > sc.MATCH_V:
            continue
        if sc.near_starts(startsC, item["tC"] - 60.0, item["tC"] + 60.0):
            continue
        n += 1
    return n


def main():
    csv_path, s06dir = sys.argv[1], sys.argv[2]
    sc.check_hash(csv_path)
    codas = sc.load_codas(csv_path)
    depth = {tag: sc.load_depth(s06dir, tag) for a, b, _, _ in sc.PAIRS for tag in (a, b)}
    offsets = {}
    for a, b, pub, date in sc.PAIRS:
        est, n = sc.estimate_offset(codas[a], codas[b])
        offsets[(a, b)] = est
    print("listener-clock grid, gap-pass cues")
    n_gap = 0
    n_ge8 = 0
    for a, b, _, date in sc.PAIRS:
        off = offsets[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            pC, fsC = depth[caller]
            pL, fsL = depth[listener]
            ov0, ov1 = sc.overlap_window(caller, listener, len(pC), len(pL), fsC, fsL, shift)
            startsL = np.asarray([c["s"] for c in codas[listener] if c["focal"]], float)
            grid = listener_grid(
                pC, pL, fsC, fsL, len(pC), len(pL), caller, listener, shift, ov0, ov1, startsL
            )
            focC = [c for c in codas[caller] if c["focal"]]
            focL = [c for c in codas[listener] if c["focal"]]
            startsC = np.asarray([c["s"] for c in focC], float)
            print(f"  grid {date} {caller}->{listener}: ok moments {len(grid)}")
            for c in focC:
                mapped = c["s"] + shift
                if sc.double_credit(c, focL, mapped):
                    continue
                feat, why = sc.cue_features(
                    pC, pL, fsC, fsL, len(pC), len(pL), caller, listener, c["e"], c["e"] + shift
                )
                if feat is None:
                    continue
                n_gap += 1
                n = n_match(grid, startsC, c["e"] + shift, feat["dL"], feat["v0"], feat["gap"])
                if n >= sc.MIN_CTRL:
                    n_ge8 += 1
                print(
                    f"    cue {caller}->{listener} tC={c['e']:.1f} gap={feat['gap']:.1f} "
                    f"dL={feat['dL']:.1f} n_match={n}"
                )
    print(f"gap-pass total {n_gap} with >=8 listener-grid controls {n_ge8}")


if __name__ == "__main__":
    main()
