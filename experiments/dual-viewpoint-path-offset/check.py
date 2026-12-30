"""Independent integer-microsecond calculation and replay comparison."""

import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import math
import subprocess
import sys

OBJECT = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/dual-viewpoint-ipi/full-tracks.tsv"
EXPECTED_HASH = "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46"
EXCLUDED = {"Atlantic": {(2011, 33), (2011, 34)},
            "Pacific": {(2006, 35), (2006, 36), (2008, 31), (2008, 32), (2011, 25), (2011, 26), (2011, 48)}}
observed = json.loads(subprocess.check_output([sys.executable, "-I", str(Path(__file__).with_name("score.py"))]))
raw = subprocess.check_output(["git", "cat-file", "blob", OBJECT])
assert sha256(raw).hexdigest() == EXPECTED_HASH
source = list(csv.reader(raw.decode().splitlines(), dialect="excel-tab"))
columns = {name: i for i, name in enumerate(source[0])}
counts = {"candidate": len(source) - 1, "DEV": 0, "not_four_clear": 0}
records, identities = [], set()
for values in source[1:]:
    fields = dict(zip(columns, values))
    identifier = tuple(fields[k] for k in ("deployment", "file_sha256", "block_idx", "track_idx"))
    assert identifier not in identities
    identities.add(identifier)
    day = date.fromisoformat(fields["block_utc"][:10])
    year, week, _ = day.isocalendar()
    ocean = fields["ocean"]
    if (year, week) in EXCLUDED[ocean]:
        counts["DEV"] += 1
        continue
    prefixes = ["e2", "d2", "e1", "d1"]
    try:
        qualities = [Fraction(fields[p + "_q"]) for p in prefixes]
        readings = [Fraction(fields[p + "_ipi_ms"]) * 1000 for p in prefixes]
    except ValueError:
        counts["not_four_clear"] += 1
        continue
    if min(qualities) < 2:
        counts["not_four_clear"] += 1
        continue
    assert all(x.denominator == 1 for x in readings)
    echo2, direct2, echo1, direct1 = map(int, readings)
    records.append((ocean, f"{year}-W{week:02}", identifier[0], day, echo1 - direct1, echo2 - direct2))

assert observed["counts"] == {k: v for k, v in counts.items() if v}
assert observed["eligible"] == len(records)


def tally(rows):
    scores = {}
    for ocean, week in sorted({x[:2] for x in rows}):
        target = [x for x in rows if x[:2] == (ocean, week)]
        late = sorted(x[-1] for x in rows if x[0] == ocean and x[1] != week)
        if not late:
            continue
        twice_fixed = late[(len(late) - 1) // 2] + late[len(late) // 2]
        early_error = sum(2 * abs(x[-2] - x[-1]) for x in target)
        zero_error = sum(2 * abs(x[-1]) for x in target)
        fixed_error = sum(abs(twice_fixed - 2 * x[-1]) for x in target)
        maes = [Fraction(error, 2000 * len(target)) for error in (early_error, zero_error, fixed_error)]
        scores[(ocean, week)] = (len(target), len({x[3] for x in target}), maes)
    return scores


def reduce_panel(panel):
    errors = [x[2] for x in panel]
    maes = [sum(x) / len(errors) for x in zip(*errors)]
    differences = [[x[i] - x[0] for x in errors] for i in (1, 2)]
    wtl = [[sum(d > 0 for d in ds), sum(d == 0 for d in ds), sum(d < 0 for d in ds)] for ds in differences]
    return maes, wtl


def close(exact, floating):
    assert len(exact) == len(floating)
    assert all(math.isclose(a, b, rel_tol=0, abs_tol=1e-12) for a, b in zip(exact, floating))


weeks = tally(records)
assert set(observed["weeks"]) == {f"{o}:{w}" for o, w in weeks}
for (ocean, week), (n, n_days, maes) in weeks.items():
    replay = observed["weeks"][f"{ocean}:{week}"]
    assert (replay["tracks"], replay["dates"]) == (n, n_days)
    close(maes, replay["mae_ms"])

for name, panel in observed["panels"].items():
    target = [x for (ocean, _), x in weeks.items() if name in ("Combined", ocean)]
    assert panel["weeks"] == len(target)
    assert panel["tracks"] == sum(x[0] for x in target)
    maes, wtl = reduce_panel(target)
    close(maes, panel["mae_ms"])
    assert wtl == panel["weekly_wtl"]

robust = True
for index, kind in ((1, "week"), (2, "deployment")):
    replay = observed["deletions"][kind]
    assert set(replay) == {x[index] for x in records}
    for removed, actual in replay.items():
        subset = tally([x for x in records if x[index] != removed])
        if len(subset) < 8 or any(sum(k[0] == o for k in subset) < 2 for o in EXCLUDED):
            assert actual is None
            robust = False
            continue
        (early, zero, fixed), _ = reduce_panel(subset.values())
        close([zero - early, fixed - early], actual)
        robust &= min(zero - early, fixed - early) > Fraction(4, 1000)

combined, _ = reduce_panel(weeks.values())
early, zero, fixed = combined
if len(weeks) < 8 or any(sum(k[0] == o for k in weeks) < 2 for o in EXCLUDED):
    verdict = "INSUFFICIENT_SUPPORT"
elif min(zero - early, fixed - early) <= Fraction(4, 1000):
    verdict = "NO_DEMONSTRATED_IMPROVEMENT"
else:
    verdict = "SUPPORTED" if robust else "ROBUSTNESS_INCONCLUSIVE"
assert observed["verdict"] == verdict
print(f"Independent integer check passed: {len(records)} tracks in {len(weeks)} weeks")
print("MAE (ms) early / zero / fixed: " + " / ".join(f"{float(x):.6f}" for x in combined))
