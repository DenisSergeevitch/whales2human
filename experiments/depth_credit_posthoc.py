"""POST HOC diagnostics for experiments/depth-credit-plan.md, written after the
frozen test returned INSUFFICIENT (0 matched candidates). Not part of the plan.

D1. Depth gap at every shared view (any credit) used for the clock: how far
    apart in depth were the two wearers whenever both tags annotated a coda?
D2. For focal codas with |dz| >= 75 m and no matching view, did the other tag
    annotate any coda (any rhythm, any credit) within 10 s and 60 s of the
    predicted time? Compared with focal codas at |dz| < 15 m.
D3. Locators for the focal codas at |dz| >= 150 m.
D4. Added after review in #877. The clock line is fitted on shared views where
    the wearers were within 15 m in depth, which bounds only their vertical
    gap. Each view's time difference holds the clock offset plus the difference
    in path delay to the two tags, so the line absorbs the calibration codas'
    mean path delay. D4 splits the kept calibration views by which wearer is
    credited and prints the mean residual of each group. If the credits mark the
    source, codas credited to A sit later on B's clock than codas credited to
    B, by about the two-way travel time. This is conditional on the credits,
    so it describes the calibration; it does not make the clock independent.

    python3 -I experiments/depth_credit_posthoc.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depth_credit as dc  # noqa: E402


def main():
    import numpy as np
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    tags = {t for _, x, y in dc.PAIRS for t in (x, y)}
    codas = dc.load_retag(a.retag, tags)
    deps = {t: dc.load_depth(a.tags, t) for t in sorted(tags)}
    tol = 0.003
    print("## D1 depth gap at shared views (all credits), metres")
    alldz = []
    for date, A, B in dc.PAIRS:
        views = dc.shared_views(codas[A], codas[B], tol)
        dz = np.array([abs(dc.depth_at(deps[A], va["t"]) - dc.depth_at(deps[B], vb["t"])) for va, vb in views])
        dz = dz[np.isfinite(dz)]
        alldz += list(dz)
        if len(dz):
            print(f"  {date} {A}/{B}: {len(dz)} views, median {np.median(dz):.1f}, 95th pct {np.percentile(dz, 95):.1f}, "
                  f"max {dz.max():.1f}; >=15 m {int((dz >= 15).sum())}, >=30 m {int((dz >= 30).sum())}, >=75 m {int((dz >= 75).sum())}")
    alldz = np.array(alldz)
    print(f"  pooled: {len(alldz)} views, max {alldz.max():.1f} m, >=30 m {int((alldz >= 30).sum())}")

    print("\n## D2 annotation on the other tag near focal codas (counts of codas)")
    print("  group: focal codas | with a same-rhythm view within 2 s | any other-tag coda within 10 s | within 60 s")
    far_rows = []
    for date, A, B in dc.PAIRS:
        views = dc.shared_views(codas[A], codas[B], tol)
        cal = dc.clock(views, deps, A, B)
        for X, Y in ((A, B), (B, A)):
            grp = {"near (<15 m)": [0, 0, 0, 0], "far (>=75 m)": [0, 0, 0, 0]}
            for cx in codas[X]:
                if cx["focal"] != 1 or cx["n"] < dc.MIN_CLICKS:
                    continue
                ty = cx["t"] + cal["a"] + cal["b"] * cx["t"] if X == A else (cx["t"] - cal["a"]) / (1 + cal["b"])
                zx, zy = dc.depth_at(deps[X], cx["t"]), dc.depth_at(deps[Y], ty)
                if not (math.isfinite(zx) and math.isfinite(zy)):
                    continue
                dz = abs(zx - zy)
                g = "near (<15 m)" if dz < 15 else "far (>=75 m)" if dz >= 75 else None
                if g is None:
                    continue
                s = grp[g]
                s[0] += 1
                s[1] += any(abs(cy["t"] - ty) <= dc.WIN and dc.same(cx, cy, tol) for cy in codas[Y])
                s[2] += any(abs(cy["t"] - ty) <= 10 for cy in codas[Y])
                s[3] += any(abs(cy["t"] - ty) <= 60 for cy in codas[Y])
            for g, s in grp.items():
                if s[0]:
                    print(f"  {date} caller {X}, other tag {Y}, {g}: {s[0]} | {s[1]} | {s[2]} | {s[3]}")
            far_rows.append((date, X, Y, cal, A))

    print("\n## D3 locators for focal codas at |dz| >= 150 m (for an audio review of the other tag)")
    print("  date caller CSV-line TsTo depth-caller other-tag predicted-TsTo-on-other-tag depth-other")
    for date, X, Y, cal, A in far_rows:
        for cx in codas[X]:
            if cx["focal"] != 1 or cx["n"] < dc.MIN_CLICKS:
                continue
            ty = cx["t"] + cal["a"] + cal["b"] * cx["t"] if X == A else (cx["t"] - cal["a"]) / (1 + cal["b"])
            zx, zy = dc.depth_at(deps[X], cx["t"]), dc.depth_at(deps[Y], ty)
            if math.isfinite(zx) and math.isfinite(zy) and abs(zx - zy) >= 150:
                print(f"  {date} {X} {cx['row']} {cx['t']:.2f} {zx:.0f} m {Y} {ty:.1f} {zy:.0f} m")


    print("\n## D4 calibration residuals by credit (added after review in #877), ms")
    print("  pair: kept views | group: n, mean residual, sd | A-credited minus B-credited")
    for date, A, B in dc.PAIRS:
        views = dc.shared_views(codas[A], codas[B], tol)
        cal = dc.clock(views, deps, A, B)
        if cal is None:
            continue
        grp = {}
        for va, vb in views:
            dz = dc.depth_at(deps[A], va["t"]) - dc.depth_at(deps[B], vb["t"])
            if not (math.isfinite(dz) and abs(dz) < dc.CAL_DZ):
                continue
            r = vb["t"] - va["t"] - cal["a"] - cal["b"] * va["t"]
            if abs(r) > dc.CAL_RESID:
                continue
            key = {(1, 0): f"credited {A}", (0, 1): f"credited {B}", (1, 1): "credited both",
                   (0, 0): "credited neither"}[(int(va["focal"] == 1), int(vb["focal"] == 1))]
            grp.setdefault(key, []).append(1000 * r)
        print(f"  {date} {A}/{B}: {cal['n']}")
        for k in sorted(grp):
            v = np.array(grp[k])
            print(f"    {k}: {len(v)}, {v.mean():+.2f}, {v.std():.2f}")
        ka, kb = f"credited {A}", f"credited {B}"
        if ka in grp and kb in grp:
            print(f"    {ka} minus {kb}: {np.mean(grp[ka]) - np.mean(grp[kb]):+.2f}")


if __name__ == "__main__":
    main()
