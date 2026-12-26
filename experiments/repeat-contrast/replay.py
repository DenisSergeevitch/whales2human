"""Reproduce the two analyses locally, then check them by a second implementation."""
import argparse
import json
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="fresh directory outside this checkout")
    parser.add_argument("--fetch", action="store_true", help="download missing pinned inputs")
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions, run without -O")
    here = Path(__file__).resolve().parent
    work = args.work.resolve()
    if work.is_relative_to(here.parents[1]):
        parser.error("keep source data and row-level results outside the checkout")
    if work.exists() and (not work.is_dir() or any(p.name != "input" for p in work.iterdir())):
        parser.error("choose a fresh directory containing at most input/")
    work.mkdir(parents=True, exist_ok=True)
    os.chdir(work)
    sys.path.insert(0, str(here))
    import fetch

    if args.fetch:
        fetch.main()
    elif not all((work / "input" / name).is_file() for name in fetch.FILES):
        parser.error("place S19A.csv and deployments.csv in input/ or use --fetch")

    import study
    import verify

    result = study.main()
    checks = verify.compare(verify.calculate())
    assert (checks["base"], checks["risk"], checks["pairs"], checks["no"]) == (647, 119, 100, 61)
    assert (checks["shifts_ge"], checks["selection_ge"]) == (8661, 1401)
    assert checks["tested_estimates"] == 113
    assert abs(checks["beta"] + 0.02265762595190112) < 1e-8
    assert result["verdict"] == "inconclusive"
    Path("verification.json").write_text(
        json.dumps(checks, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    m = result["main"]
    print(f'Pairs {checks["base"]}, eligible starts {checks["risk"]}, repeats {m["n"]}')
    print(f'{m["pct"]:+.2f}% [{m["low_pct"]:+.2f}%, {m["high_pct"]:+.2f}%], {result["verdict"]}')
    print(f'{checks["tested_estimates"]} numeric checks passed, max deviation {checks["max_error"]:.3g}')


if __name__ == "__main__":
    main()
