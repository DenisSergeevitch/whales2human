"""Post-hoc counts for the third-listener depth test. Does not change the verdict.

    python3 -I experiments/third-listener-depth/posthoc.py S19A_CSV S06_DIR
"""
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402


def main():
    csv_path, s06_dir = sys.argv[1], sys.argv[2]
    scored, primary, p, verdict = score.run(csv_path, s06_dir, do_shift=False)
    print("posthoc does not change", verdict, "primary", primary)
    by_listener = defaultdict(list)
    by_date = defaultdict(list)
    wide = 0
    for row in scored:
        by_listener[row["listener"]].append(row)
        by_date[row["date"]].append(row)
        if row["gap"] >= 20.0:
            wide += 1
    print("scored with gap >= 20 m", wide, "of", len(scored))
    for listener, rows in sorted(by_listener.items()):
        excess = sum(r["excess"] for r in rows) / len(rows)
        towards = sum(r["towards"] for r in rows) / len(rows)
        placebo = sum(r["placebo"] for r in rows) / len(rows)
        print(
            f"listener {listener}: n {len(rows)} mean excess {excess:.3f} "
            f"towards {towards:.3f} placebo {placebo:.3f}"
        )
    for date, rows in sorted(by_date.items()):
        print(f"date {date}: n {len(rows)}")
    # two listeners of 2 March, same caller
    for listener in ("sw15_061a", "sw15_061c"):
        rows = by_listener[listener]
        if rows:
            print(
                f"2 March {listener}: mean towards {sum(r['towards'] for r in rows)/len(rows):.3f} "
                f"mean excess {sum(r['excess'] for r in rows)/len(rows):.3f}"
            )
    ranked = sorted(scored, key=lambda r: r["excess"])
    print("smallest excess", [(r["date"], r["caller"], r["listener"], round(r["t_l"], 1), round(r["excess"], 2), round(r["gap"], 1)) for r in ranked[:3]])
    print("largest excess", [(r["date"], r["caller"], r["listener"], round(r["t_l"], 1), round(r["excess"], 2), round(r["gap"], 1)) for r in ranked[-3:]])
    dates = sorted(by_date)
    means = {d: sum(r["excess"] for r in by_date[d]) / len(by_date[d]) for d in dates}
    for drop in dates:
        kept = [means[d] for d in dates if d != drop]
        print(f"leave out {drop}: {sum(kept)/len(kept):.3f}")


if __name__ == "__main__":
    main()
