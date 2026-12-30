"""Apply the locked two-receiver criterion to the two T-3326 panels."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import decisions, example, SETTINGS


def evaluate(r, angles, setting):
    gap = r["gap"]
    verdict = decisions(gap, angles, **setting)
    both = "open" not in verdict
    same = gap[0] * gap[1] > 0
    extra = both and same and "angle" in verdict
    return dict(
        decision="/".join(verdict),
        both=int(both),
        same=int(same),
        extra=int(extra),
        robust=int(extra and min(map(abs, gap)) > 2 * setting.get("error", 0.002)),
    )


def analyze(rows):
    primary = []
    constructions = {}
    for row in rows:
        key = f"{row['group']}{row['index']}"
        record = {k: row[k] for k in ("group", "index", "day")}
        primary.append(record)
        record["status"] = "no unique pair" if not row["ticks"] else "signal screen"
        if "main" not in row:
            continue
        w = example(row["gap"], row["main"])
        if w is None:
            record["status"] = "geometry unverified"
            continue
        constructions[key] = w
        record["status"] = "scored"
        record.update(evaluate(row, row["main"], {}))
        record["repeat"] = int(
            row.get("repeat", 180) <= 5
            and evaluate(row, row["center"], {})["extra"] == 1
            and record["extra"] == 1
        )
        for name, settings in SETTINGS.items():
            v = evaluate(row, row["main"], settings)
            record[name + "_extra"] = v["extra"]
            record[name + "_both"] = v["both"]
    return primary, constructions


def describe(rows):
    for group in ["close", "D", "E"]:
        data = [r for r in rows if r["group"] == group]
        scored = [r for r in data if r["status"] == "scored"]
        print(
            group,
            len(data),
            "within",
            len(set(r["day"] for r in data)),
            "UTC dates",
            dict(Counter(r["status"] for r in data)),
        )
        print(
            "both, same order, additional, robust, repeat",
            *(sum(r[k] for r in scored) for k in ("both", "same", "extra", "robust", "repeat")),
        )
        print("decisions", dict(Counter(r["decision"] for r in scored)))
        print(
            "positive by day", sorted(Counter(r["day"] for r in scored if r["extra"]).items())
        )
        print(
            "sensitivity (additional, both)",
            {
                s: (sum(r[s + "_extra"] for r in scored), sum(r[s + "_both"] for r in scored))
                for s in SETTINGS
            },
        )
        if group == "close":
            print(
                "primary passes",
                sum(r["extra"] for r in scored) >= 3
                and len({r["day"] for r in scored if r["extra"]}) >= 2,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("measurements", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    if args.out.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
        p.error("Use a fresh directory outside the checkout")
    samples = json.loads(args.measurements.read_text())
    assert Counter(row["group"] for row in samples) == dict(close=24, D=67, E=67)
    r, w = analyze(samples)
    describe(r)
    args.out.mkdir()
    with (args.out / "results.csv").open("x") as out:
        writer = csv.DictWriter(
            out,
            fieldnames=list(dict.fromkeys(k for row in r for k in row)),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(r)
    with (args.out / "examples.json").open("x") as out:
        json.dump(w, out, allow_nan=False)
