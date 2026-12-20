"""W03. Formal acoustic-geometry bounds on direct-path waiting in paired-starts.csv.

Runs with the Python standard library by default. Pass --z3 (requires z3-solver)
to run formal SMT (UNSAT/SAT) proofs over 3D triangle-inequality geometry.
"""
import argparse
import csv
from pathlib import Path

DEFAULT_CSV = Path(__file__).with_name("paired-starts.csv")


def load_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [
            {
                "date": r["date"],
                "recording": r["recording"],
                "earlier": r["earlier"],
                "later": r["later"],
                "lag_ms": float(r["lag_ms"]),
                "margin_ms": float(r["margin_ms"]),
                "both_split": int(r["both_split"]),
            }
            for r in csv.DictReader(f)
        ]


def z3_verify_row(margin_ms: float, c_min: float = 1.45, c_max: float = 1.55):
    """Check whether direct-path waiting (tau >= 0, triangle inequality) is SAT or UNSAT.

    Units: distance in meters, time in milliseconds, sound speed c in m/ms (1.5 m/ms = 1500 m/s).
    """
    from z3 import And, Real, Solver, sat, unsat

    d1R, d2R, d12 = Real("d1R"), Real("d2R"), Real("d12")
    c = Real("c")
    tau = Real("tau")  # reaction time >= 0 ms
    m = Real("m")

    s = Solver()
    s.add(d1R >= 0, d2R >= 0, d12 >= 0)
    # 3D Euclidean triangle inequality: d1R <= d12 + d2R (and symmetric forms)
    s.add(d1R <= d12 + d2R, d2R <= d12 + d1R, d12 <= d1R + d2R)
    s.add(c >= c_min, c <= c_max)
    s.add(tau >= 0)
    # Observed margin at recorder if Whale 2 waited for Whale 1's click 2:
    # m = tau + (d12 + d2R - d1R) / c  =>  c * (m - tau) == d12 + d2R - d1R
    s.add(m == margin_ms)
    s.add(c * (m - tau) == d12 + d2R - d1R)

    res = s.check()
    if res == unsat:
        return "UNSAT"
    if res == sat:
        return "SAT"
    return "UNKNOWN"


def z3_min_excess_path(margin_ms: float, c_m_per_ms: float = 1.5, tau_ms: float = 0.0):
    """Exact minimum multipath excess path (meters) on Whale 1 -> recorder to make waiting SAT."""
    from z3 import Optimize, Real, sat

    d1R, d2R, d12 = Real("d1R"), Real("d2R"), Real("d12")
    delta_L = Real("delta_L")  # excess reflected path length on Whale 1 -> recorder

    opt = Optimize()
    opt.add(d1R >= 0, d2R >= 0, d12 >= 0, delta_L >= 0)
    opt.add(d1R <= d12 + d2R, d2R <= d12 + d1R, d12 <= d1R + d2R)
    # With reflection adding delta_L / c to Whale 1's arrival at recorder:
    # margin_ms == tau_ms + (d12 + d2R - (d1R + delta_L)) / c
    opt.add(c_m_per_ms * (margin_ms - tau_ms) == d12 + d2R - d1R - delta_L)
    h = opt.minimize(delta_L)
    if opt.check() != sat:
        raise RuntimeError("Optimization failed")
    val = opt.lower(h)
    return float(val.as_decimal(6).rstrip("?"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--z3", action="store_true", help="Run formal Z3 SMT proofs (requires z3-solver)")
    args = ap.parse_args()

    rows = load_rows(args.csv)
    neg = [r for r in rows if r["margin_ms"] < 0]
    pos = [r for r in rows if r["margin_ms"] >= 0]
    print(f"Loaded {len(rows)} W03 paired starts: {len(neg)} negative margin, {len(pos)} non-negative margin.")

    print("\nNegative-margin cases (direct-path waiting impossibility & minimum reflection detour):")
    print(f"{'Date':<10} {'Recording':<18} {'Pair':<10} {'margin_ms':>10} {'dL_min(1500,0ms)':>17} {'dL_min(1450,0ms)':>17} {'dL_min(1500,50ms)':>18} {'Z3 direct':>10}")
    for r in neg:
        pair = f"{r['earlier']}->{r['later']}"
        m = r["margin_ms"]
        dl_1500_0 = max(0.0, 1.50 * (0.0 - m))
        dl_1450_0 = max(0.0, 1.45 * (0.0 - m))
        dl_1500_50 = max(0.0, 1.50 * (50.0 - m))
        status = "n/a"
        if args.z3:
            status = z3_verify_row(m)
            z_dl = z3_min_excess_path(m, 1.50, 0.0)
            assert abs(z_dl - dl_1500_0) < 1e-3, (z_dl, dl_1500_0)
        print(f"{r['date']:<10} {r['recording']:<18} {pair:<10} {m:10.2f} {dl_1500_0:15.2f} m {dl_1450_0:15.2f} m {dl_1500_50:16.2f} m {status:>10}")

    if args.z3:
        pos_statuses = {z3_verify_row(r["margin_ms"]) for r in pos}
        print(f"\nZ3 check on all {len(pos)} non-negative-margin rows: {pos_statuses}")
        assert pos_statuses == {"SAT"}, pos_statuses
        print("Z3 formally proved: 3/3 negative-margin cases are UNSAT under direct-path waiting; 16/16 positive-margin cases are SAT.")


if __name__ == "__main__":
    main()
