"""Replay the frozen S130 displacement audit; the optional case file stays private."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json
from math import hypot
from pathlib import Path
from statistics import mean, median


PIN = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
SCENES = {"081356": ("scene3", "scene4"), "085452": ("scene8", "scene9")}
MODELS = ("true", "previous", "next", "reverse")
TOL = 1e-12


def number(value):
    try:
        x = Decimal(value)
        return x if x.is_finite() else None
    except InvalidOperation:
        return None


def xy(row, prefix):
    return tuple(number(row[prefix + axis + "_fov"]) for axis in ("x", "y"))


def sign(value):
    return int(value > TOL) - int(value < -TOL)


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (hypot(*a) * hypot(*b))


def group_pairs(rows):
    counts = Counter(strict=len(rows))
    repeats = Counter(row["time"] for row in rows)
    unique = sorted((r for r in rows if repeats[r["time"]] == 1),
                    key=lambda r: r["time"])
    counts["duplicate"] = len(rows) - len(unique)
    counts["incomplete_acoustic"] = sum(None in r["acoustic"] for r in unique)
    counts["unpaired"] = len(unique) % 2
    pairs = []
    for first, last in zip(unique[::2], unique[1::2]):
        counts["pairs"] += 1
        gap = last["time"] - first["time"]
        if None in first["acoustic"] or None in last["acoustic"]:
            counts["pair_acoustic"] += 1
            pairs.append(None)
            continue
        if not Decimal(".050") <= gap <= Decimal(".600"):
            counts["pair_interval"] += 1
            pairs.append(None)
            continue
        counts["pair_eligible"] += 1
        pairs.append({
            "rows": [first["row"], last["row"]],
            "gap": gap,
            "middle": (first["time"] + last["time"]) / 2,
            "a": tuple(float(y - x) for x, y in zip(first["acoustic"], last["acoustic"])),
            "v": tuple(float(y - x) for x, y in zip(first["optical"], last["optical"])),
        })

    cases = []
    for i, pair in enumerate(pairs):
        if pair is None:
            continue
        if i == 0 or i == len(pairs) - 1:
            counts["boundary"] += 1
            continue
        before, after = pairs[i - 1], pairs[i + 1]
        if before is None or after is None:
            counts["unusable_neighbor"] += 1
            continue
        previous_delta = pair["middle"] - before["middle"]
        next_delta = after["middle"] - pair["middle"]
        if max(previous_delta, next_delta) > Decimal("1.200"):
            counts["distant_neighbor"] += 1
            continue
        if any(not any(v) for v in (pair["a"], pair["v"], before["v"], after["v"])):
            counts["zero_direction"] += 1
            continue
        scores = (cosine(pair["a"], pair["v"]), cosine(pair["a"], before["v"]),
                  cosine(pair["a"], after["v"]))
        cases.append({
            "rows": [before["rows"], pair["rows"], after["rows"]],
            "gap": float(pair["gap"]),
            "previous_dt": float(previous_delta),
            "next_dt": float(next_delta),
            "similar": all(pair["gap"] / 2 <= p["gap"] <= pair["gap"] * 2
                           for p in (before, after)),
            "scores": dict(zip(MODELS, (*scores, -scores[0]))),
        })
    counts["scored"] = len(cases)
    return counts, cases


def summarize(cases):
    if not cases:
        return {"n": 0}
    result = {"n": len(cases), "scores": {}, "wins": {}, "timing": {}}
    for model in MODELS:
        values = [r["scores"][model] for r in cases]
        result["scores"][model] = {
            "mean": mean(values),
            "signs": [sum(sign(x) == i for x in values) for i in (1, 0, -1)],
        }
        if model != "true":
            differences = [r["scores"]["true"] - r["scores"][model] for r in cases]
            result["wins"][model] = [sum(sign(x) == i for x in differences) for i in (1, 0, -1)]
    for key in ("gap", "previous_dt", "next_dt"):
        values = [r[key] for r in cases]
        result["timing"][key] = [min(values), median(values), max(values)]
    return result


def weighted(groups):
    scene_ids = defaultdict(list)
    for group, summary in groups.items():
        if summary["n"]:
            scene_ids[group[:2]].append(summary)
    by_scene = {
        scene: {m: mean(s["scores"][m]["mean"] for s in ids) for m in MODELS}
        for scene, ids in scene_ids.items()
    }

    def average(scenes):
        if not scenes:
            return {}
        result = {m: mean(by_scene[k][m] for k in scenes) for m in MODELS}
        return {"scores": result, "margins": {m: result["true"] - result[m] for m in MODELS[1:]}}

    keys = sorted(by_scene)
    return {
        "all": average(keys),
        "scenes": {" ".join(k): average([k]) for k in keys},
        "files": {f: average([k for k in keys if k[0] == f]) for f in SCENES},
        "drop": {" ".join(k): average([j for j in keys if j != k]) for k in keys},
    }


def decision_rows(cases):
    return [
        [name, *row["rows"], row["similar"],
         [sign(row["scores"][m]) for m in MODELS],
         [sign(row["scores"]["true"] - row["scores"][m]) for m in MODELS[1:]]]
        for name, group in sorted(cases.items()) for row in group
    ]


def replay(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected S130 source checksum")

    inventory = defaultdict(Counter)
    groups = defaultdict(list)
    case_rows = {}
    funnels = {}
    for row_id, row in enumerate(csv.DictReader(StringIO(raw.decode("utf-8-sig"))), 1):
        session, scene = row["session_id"][-6:], row["scene_id"]
        name = row["final_ID"].strip()
        counts = inventory[session, scene]
        counts["all"] += 1
        if name not in ("Ali", "Daren"):
            continue
        counts["named"] += 1
        t = number(row["T_H0_loc"])
        optical = xy(row, "ref_anat_")
        if t is None or None in optical or number(row["focal"]) != 1 or number(row["optical_subset"]) != 1:
            continue
        counts[name] += 1
        if scene in SCENES.get(session, ()):
            groups[session, scene, name].append({
                "row": row_id, "time": t, "acoustic": xy(row, "acoustic_"), "optical": optical,
            })

    main = {}
    diagnostic = {}
    for group, rows in sorted(groups.items()):
        key = " ".join(group)
        funnels[key], cases = group_pairs(rows)
        main[group] = summarize(cases)
        diagnostic[group] = summarize([row for row in cases if row["similar"]])
        case_rows[key] = cases

    primary = weighted(main)
    n_by_file = {f: sum(s["n"] for g, s in main.items() if g[0] == f) for f in SCENES}
    enough = min(n_by_file.values()) >= 10 and len(primary["scenes"]) == 4
    relevant = list(primary["files"].values()) + list(primary["drop"].values())
    supported = enough and all(x["margins"][m] > TOL for x in relevant for m in ("previous", "next"))
    decisions = json.dumps(decision_rows(case_rows), separators=(",", ":")).encode()
    result = {
        "inventory": {" ".join(k): dict(v) for k, v in sorted(inventory.items())},
        "funnels": {k: dict(v) for k, v in funnels.items()},
        "groups": {" ".join(k): v for k, v in main.items()},
        "weighted": primary,
        "diagnostic_groups": {" ".join(k): v for k, v in diagnostic.items()},
        "diagnostic_weighted": weighted(diagnostic),
        "n_by_file": n_by_file,
        "verdict": "supported" if supported else "unsupported" if enough else "sparse coverage",
        "decisions_sha256": sha256(decisions).hexdigest(),
    }
    return result, case_rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    report, details = replay(args.input)
    if args.private_cases is not None:
        args.private_cases.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
