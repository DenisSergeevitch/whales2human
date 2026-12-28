"""Post hoc: why the 12 gap-passing cues found no matched controls.

Not part of the frozen score. Run after output.txt.

  python3 -I experiments/companion-coda-depth/posthoc.py S19A_CSV S06_DIR
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))

spec = importlib.util.spec_from_file_location("score", HERE / "score.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def main():
    csv_path, s06dir = sys.argv[1], sys.argv[2]
    sc.check_hash(csv_path)
    codas = sc.load_codas(csv_path)
    depth = {tag: sc.load_depth(s06dir, tag) for a, b, _, _ in sc.PAIRS for tag in (a, b)}
    offsets = {}
    for a, b, pub, date in sc.PAIRS:
        est, n = sc.estimate_offset(codas[a], codas[b])
        offsets[(a, b)] = est
    print("gap-pass cues and control counts")
    n_gap = 0
    for a, b, _, date in sc.PAIRS:
        off = offsets[(a, b)]
        for caller, listener, shift in ((a, b, off), (b, a, -off)):
            pC, fsC = depth[caller]
            pL, fsL = depth[listener]
            ov0, ov1 = sc.overlap_window(caller, listener, len(pC), len(pL), fsC, fsL, shift)
            startsL = np.asarray([c["s"] for c in codas[listener] if c["focal"]], float)
            grid = sc.build_grid(
                pC, pL, fsC, fsL, len(pC), len(pL), caller, listener, shift, ov0, ov1, startsL
            )
            focC = [c for c in codas[caller] if c["focal"]]
            focL = [c for c in codas[listener] if c["focal"]]
            startsC = np.asarray([c["s"] for c in focC], float)
            print(f"  grid {date} {caller}->{listener}: ok moments {int(grid['ok'].sum())} of {grid['ok'].size}")
            for c in focC:
                mapped = c["s"] + shift
                if sc.double_credit(c, focL, mapped):
                    continue
                tC = c["e"]
                tL = tC + shift
                feat, why = sc.cue_features(
                    pC, pL, fsC, fsL, len(pC), len(pL), caller, listener, tC, tL
                )
                if feat is None:
                    continue
                n_gap += 1
                ctr = sc.match_vals(grid, startsC, tL, feat["dL"], feat["v0"], feat["gap"])
                mask = grid["ok"] & (np.abs(grid["tL"] - tL) > 40)
                n_time = int(mask.sum())
                mask2 = mask & (np.abs(grid["dL"] - feat["dL"]) <= 20) & (np.abs(grid["gap"] - feat["gap"]) <= 20)
                n_depth = int(mask2.sum())
                mask3 = mask2 & (np.abs(grid["vel"] - feat["v0"]) <= 0.10)
                n_vel = int(mask3.sum())
                mask4 = mask3 & ~grid["nearL"] & ~sc.near_mask(startsC, grid["tC"])
                print(
                    f"    cue {caller}->{listener} tC={tC:.1f} gap={feat['gap']:.1f} "
                    f"dL={feat['dL']:.1f} v={feat['v0']:.3f} n_time={n_time} "
                    f"n_depthgap={n_depth} n_vel={n_vel} n_quiet={int(mask4.sum())} n_match={ctr.size}"
                )
    print("gap-pass total", n_gap)


if __name__ == "__main__":
    main()
