"""Post-review exclusion of both affected S160W pairs from all folds."""

import json
from pathlib import Path
from runpy import run_path
import sys


def main(path):
    score = run_path(str(Path(__file__).with_name("score.py")))
    pairs = (("241a", "241b"), ("259a", "259b"))
    cases, exclusions = score["select"](score["load"](path), 0, check_cutoff=True, pairs=pairs)
    forecasts = score["forecast"](cases, pairs=pairs)
    groups = score["group_metrics"](cases, forecasts, pairs=pairs)
    means = {key: score["aggregate"](groups, key) for key in ("C", "F", "saving")}
    print(json.dumps(dict(groups=groups, exclusions=exclusions, **means,
                          percent_saving=100 * means["saving"] / means["C"]),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: omit_affected.py Supplementary_data.Rdata")
    main(sys.argv[1])
