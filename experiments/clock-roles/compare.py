"""Compare independent and primary outputs only after independent reconstruction."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from independent import recount, check
from forecast import run


def compare(root):
    alt, directions, p, receipt = recount(root)
    check(receipt == json.loads((HERE / "expected/independent.json").read_text()), "recount")
    main, fits, signals, summary = run(root, with_arrays=True)
    check(len(alt) == len(main) == 2503, "eligibility")
    for s, r in zip(alt, main, strict=True):
        check(
            (s.tag, s.clock, s.k, s.y, s.cov) == (r.wearer, r.time, r.index, r.y, r.features),
            "grid/feature/target",
        )
    check(
        directions[0] == signals["nominal"] and directions[60] == signals["delayed"],
        "role or minute label at trigger",
    )
    largest = max(abs(x - y) for x, y in zip(p, fits["activity"], strict=True))
    check(largest < 1e-7, "probability")
    for wait, mode in [(0, "nominal"), (60, "delayed")]:
        for budget, kind in [(0, "no_bad"), (1, "one_bad")]:
            for role in ("recipient", "emitter"):
                entry = summary[mode][kind]["predictions"]["activity"][role]
                n, num, gain, lim = receipt[f"{wait}_{budget}_{role}"]
                check((n, num) == (entry["n"], entry["events"]), "count")
                check(
                    abs(gain - entry["gain"]) < 1e-8 and abs(lim - entry["oracle_all"]) < 1e-8,
                    "loss",
                )
    return {
        "eligibility_features_and_outcomes": len(alt),
        "paired_decisions_by_lag": [len(directions[j]) for j in (0, 60)],
        "max_abs_error": float(largest),
        "squared_loss_checks": 8,
        "match": True,
    }


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])), sort_keys=True, indent=2))
