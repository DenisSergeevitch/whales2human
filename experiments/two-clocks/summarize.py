"""Report denominators, uncertainty checks, fixed-date exclusions and alternative readings."""

from collections import Counter
from pathlib import Path
import csv
import json
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from raw import HERE
from verify import directed


def strict(r):
    return bool(
        r.get("example")
        and r["same"]
        and r["tests"]["line15"].get("new")
        and r.get("center15", {}).get("new")
        and min(r["gap"]) > 0.004
    )


def summarize(root):
    def load(name):
        return json.loads((root / (name + ".json")).read_text())

    all_cases = load("corrected")
    original = {(r["group"], r["index"]): r for r in all_cases}
    with (root / "run2/results.csv").open() as f:
        base = list(csv.DictReader(f))
    rec = load("fits/main")
    second = load("extra/readings")
    assert len(rec) == len(second)
    outcomes = {}
    field = []
    for name in ("close", "D", "E"):
        proto = [r for r in base if r["group"] == name]
        observed = [r for r in rec if r["group"] == name]
        ndays = Counter(r["day"] for r in observed if strict(r))
        days = sorted({r["day"] for r in proto})
        outcomes[name] = dict(
            initial=len(proto),
            eligible=sum(r["status"] == "scored" for r in proto),
            first_extra=sum(int(r["extra"] or 0) for r in proto),
            same=sum(r["same"] for r in observed),
            same_order_line10=sum(
                bool(r["same"] and r["example"] and r["tests"]["line10"].get("new"))
                for r in observed
            ),
            strict15=sum(ndays.values()),
            strict_dates=len(ndays),
            without_each_date={d: sum(ndays.values()) - ndays[d] for d in days},
        )
    confirmed = {}
    for r, s in zip(rec, second, strict=True):
        group, i = r["group"], r["index"]
        key = group + str(i)
        if not strict(r):
            continue
        ticks = original[group, i]["ticks"]
        assert s["group"] == group and s["index"] == i
        margins = [directed(ticks, r[k], j)[1] for k in ("rays", "second") for j in [0, 1]]
        assert min(margins) > 0
        limit = 15 + min(margins) * 1000 / 1570
        other = None
        if "alt" in s and s["difference"] <= 5 and min(s["newgap"]) > 0.004:
            v = min(directed(s["ticks"], s["alt"], j)[1] for j in [0, 1])
            if v > 0:
                other = math.floor(15 + v * 1000 / 1570)
        confirmed[key] = [math.floor(limit), other]
        field.append(
            dict(
                group=group,
                case=i,
                date=r["day"],
                gap384_ms=round(1000 * r["gap"][0], 6),
                gap705_ms=round(1000 * r["gap"][1], 6),
                lower_ms=math.floor(limit),
                alternate_lower_ms=other,
                lost_at_25ms=not all(
                    directed(ticks, r[k], j, late=25)[1] > 0
                    for k in ("rays", "second")
                    for j in (0, 1)
                ),
                overlap3198=int(r["overlap"]),
                possible_hum_file=int(r["hum"]),
            )
        )
    with (root / "decisions.csv").open("x") as f:
        w = csv.DictWriter(f, fieldnames=list(field[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(field)
    calibration = load("cal")
    ext = load("other-report")
    report = {
        "panels": outcomes,
        "floors_ms": confirmed,
        "layers": load("layers")["main"],
        "without_both": load("extra/joint-removal"),
        "calibration": [
            len(calibration),
            len({r["pair"] for r in calibration}),
            len({r["day"] for r in calibration}),
        ],
        "extension": {},
    }
    for prior in [True, False]:
        rows = [r for r in ext if bool(r["old"]) == prior]
        report["extension"]["matched" if prior else "unmatched"] = {
            "total": len(rows),
            "unique": sum(bool(r["unique"]) for r in rows),
            "same_order": sum(bool(r.get("robust") and "main" in r) for r in rows),
            "confirmed": sum(bool(r.get("passes") and r.get("confirmed")) for r in rows),
            "shifted": sum(int(r["minus"]) + int(r["plus"]) for r in rows),
        }
    return report


if __name__ == "__main__":
    path = Path(sys.argv[1]).resolve()
    if path.is_relative_to(HERE.parents[1]):
        raise ValueError("Use external results")
    result = summarize(path)
    with (path / "summary.json").open("x") as out:
        out.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
