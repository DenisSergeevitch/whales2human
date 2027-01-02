"""Independently recount the frozen S130 comparisons by direct row searches."""
import argparse
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
from re import fullmatch

VERSIONS = (
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
)
SESSIONS = {81356: {3: (3, 4), 4: (6, 5)}, 85452: {8: (8, 9), 9: (11, 10)}}
NAMES = ("Ali", "Daren")


def rational(cell):
    if cell is None or not fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", cell.strip()):
        return None
    try:
        return Q(Decimal(cell.strip()))
    except InvalidOperation:
        return None


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(enumerate(csv.DictReader(source), 2))


def read_point(row, stem):
    xy = tuple(rational(row[f"{stem}{axis}_fov"]) for axis in "xy")
    return xy if None not in xy else None


def reconstruct(optical, first, second):
    # Index no candidate times. Search the full optical input for each potential match.
    positions = [(line, row, rational(row["session_id"]), rational(row["T_H0_clust"]))
                 for line, row in optical]
    rejected = [["optical", i, "invalid join key"] for i, _, s, t in positions if None in (s, t)]
    intake = Counter(optical_rows=len(positions), validated_rows=len(first) + len(second))
    if rejected:
        intake["invalid_optical_key"] = len(rejected)
    cases = []
    for session, arrivals in zip(SESSIONS, (first, second), strict=True):
        possible = []
        for line, row in arrivals:
            scene = {f"scene{s}": s for s in SESSIONS[session]}.get(row["scene_id"])
            if rational(row["session_id"]) != session or scene is None:
                intake["other_session_or_scene"] += 1
                continue
            track = rational(row["track"])
            if track not in SESSIONS[session][scene]:
                intake["other_or_invalid_track"] += 1
                if track is None:
                    rejected.append([session, line, "invalid validated track"])
                continue
            current = rational(row["T_H0"])
            if current is None:
                intake["invalid_validated_time"] += 1
                rejected.append([session, line, "invalid validated time"])
                continue
            possible.append((scene, line, current, SESSIONS[session][scene].index(track), track))

        for scene in SESSIONS[session]:
            raw = [(line, t, label, track) for s, line, t, label, track in possible if s == scene]
            retained = []
            for line, t, label, track in raw:
                case = dict(scene=scene, line=line, optical_line=None, label=label, gate=None)
                cases.append(case)
                if sum(t == time for _, time, _, _ in raw) != 1:
                    case["gate"] = "duplicate validated time"
                    continue
                matches = [(i, row) for i, row, sensor, clock in positions
                           if sensor == session and clock == t]
                manual = acoustic = None
                if len(matches) != 1:
                    case["gate"] = "ambiguous optical join" if matches else "missing optical join"
                else:
                    i, row = matches[0]
                    case["optical_line"] = i
                    loc = rational(row["T_H0_loc"])
                    if (row["scene_id"] != f"scene{scene}" or rational(row["track"]) != track
                            or (row["final_ID"] or "").strip() != NAMES[label]):
                        case["gate"] = "optical identity or scene gate"
                    elif any(rational(row[k]) != 1 for k in ("focal", "optical_subset")):
                        case["gate"] = "optical flags gate"
                    elif loc is None or 1000 * abs(loc - t) > 1:
                        case["gate"] = "optical clock gate"
                    else:
                        manual = read_point(row, "ref_anat_")
                        if manual is None:
                            case["gate"] = "invalid manual point"
                        acoustic = read_point(row, "acoustic_")
                retained.append((t, case, manual, acoustic))

            for t, case, manual, acoustic in retained:
                if manual is not None:
                    classify(case, t, manual, acoustic, retained)
    return sorted(cases, key=lambda c: (c["scene"], c["line"])), rejected, dict(intake)


def comparison(distances):
    order = distances[0] - distances[1]
    return None if not order else int(order > 0)


def classify(case, t, manual, acoustic, retained):
    prior = sorted((u, row, xy) for u, row, xy, _ in retained if u < t)
    by_role = [[(u, row["line"], xy) for u, row, xy in prior if row["label"] == k]
               for k in range(2)]
    recent = [next((item for item in reversed(history) if item[2] is not None and item[0] >= t - 1), None)
              for history in by_role]
    case["latest"] = [entry[1] if entry else None for entry in recent]
    if None in recent:
        case["gate"] = "missing recent visual"
        return
    original = [next((item for item in reversed(history)
                      if item[2] is not None and s - 1 <= item[0] <= s - Q(1, 10)), None)
                for (s, _, _), history in zip(recent, by_role, strict=True)]

    def distances(target, shift=0):
        result = []
        for last, older in zip(recent, original, strict=True):
            s, _, p = last
            if shift:
                r, _, q = older
                # Put both sides on the same exact denominator before measuring distance.
                squares = sum(((s - r) * (v - x) - shift * (t - s) * (x - y)) ** 2
                              for v, x, y in zip(target, p, q, strict=True))
                result.append(squares / (s - r) ** 2)
            else:
                result.append(sum((v - x) ** 2 for v, x in zip(target, p, strict=True)))
        return comparison(result)

    clocks = [[u for u, _, _ in h][-4:] for h in by_role]
    errors = []
    for series in clocks:
        if len(series) == 4:
            intervals = sorted(series[i] - series[i - 1] for i in (1, 2, 3))
            if 50 <= 1000 * intervals[0] <= 1000 * intervals[2] <= 600:
                errors.append(abs(t - series[-1] - intervals[1]))
    mode = "median"
    clock_choice = comparison(errors) if len(errors) == 2 else None
    if clock_choice is None:
        mode = "fallback"
        clock_choice = comparison([t - times[-1] for times in clocks])
    _, previous, point = next((u, row, xy) for u, row, xy in reversed(prior) if xy is not None)
    choices = dict(hold=distances(manual), acoustic=distances(acoustic) if acoustic else None,
                   timing=clock_choice, wrong_time=distances(point))
    if all(original):
        choices.update(forward=distances(manual, 1), reverse=distances(manual, -1))
    case.update(choices=choices, timing_mode=mode, acoustic_finite=acoustic is not None,
                earlier=[item[1] if item else None for item in original], previous=previous["line"])


def counters(cases, rules, compare):
    rows = [(r["label"], tuple(r.get("choices", {}).get(rule) for rule in rules)) for r in cases]
    scored = Counter(values for label, choices in rows if None not in choices
                     for values in [tuple(which == label for which in choices)])
    return {
        "n": sum(scored.values()),
        "correct": {name: sum(n for values, n in scored.items() if values[j]) for j, name in enumerate(rules)},
        "paired_wins": {f"{p}/{q}": [
            sum(n for v, n in scored.items() if v[rules.index(p)] and not v[rules.index(q)]),
            sum(n for v, n in scored.items() if v[rules.index(q)] and not v[rules.index(p)]),
        ] for p, q in compare},
    }


def independently_score(cases):
    panels = {
        "motion": (("forward", "hold", "reverse", "timing"),
                   (("forward", "hold"), ("forward", "reverse"), ("forward", "timing"))),
        "calibration": (("hold", "acoustic", "timing"),
                        (("hold", "acoustic"), ("hold", "timing"), ("acoustic", "timing"))),
        "broad_timing": (("hold", "timing"), (("hold", "timing"),)),
        "wrong_time": (("hold", "wrong_time"), (("hold", "wrong_time"),)),
    }
    summary = {}
    files = {s: str(number) for number, mapping in SESSIONS.items() for s in mapping}
    for name, (rules, comparisons) in panels.items():
        summary[name] = {"all": counters(cases, rules, comparisons)}
        for key, groups, value_of in (
            ("scene", (3, 4, 8, 9), lambda c: c["scene"]),
            ("file", ("81356", "85452"), lambda c: files[c["scene"]]),
            ("label", (0, 1), lambda c: c["label"]),
            ("coverage", ("primary", "weaker"),
             lambda c: "primary" if c["scene"] in (3, 8) else "weaker"),
        ):
            summary[name][key] = {
                str(value): counters([c for c in cases if value_of(c) == value], rules, comparisons)
                for value in groups
            }
    motion = summary["motion"]
    rules, pairs = panels["motion"]
    deletion = {str(s): counters([c for c in cases if c["scene"] != s], rules, pairs)
                for s in (3, 4, 8, 9)}
    differences = {s: sum(data["paired_wins"]["forward/hold"]) for s, data in motion["scene"].items()}
    enough = sum(differences.values()) >= 20 and len([x for x in differences.values() if x >= 3]) >= 3
    hits = [m["paired_wins"][pair] for m in [motion["all"], *deletion.values()]
            for pair in ("forward/hold", "forward/reverse")]
    verdict = "inconclusive" if not enough else "supported" if all(a > b for a, b in hits) else "failed"
    active = [s for s in motion["scene"] if motion["scene"][s]["n"]]
    equal = {r: str(sum(Q(motion["scene"][s]["correct"][r], motion["scene"][s]["n"])
                        for s in active) / len(active)) if active else None for r in rules}
    winner = int(min(active, key=lambda s: (-motion["scene"][s]["n"], int(s)))) if active else None
    motion.update(leave_one_scene_out=deletion, disagreements=differences, verdict=verdict,
                  equal_scene_accuracy=equal, largest_scene=winner)
    return summary


def verify(rebuilt, rejected, summary, cases_path):
    expected = json.loads(cases_path.read_text(encoding="utf-8"))
    for index, (actual, prior) in enumerate(zip(rebuilt, expected["cases"], strict=True), 1):
        if actual != prior:
            fields = sorted(k for k in actual.keys() | prior.keys() if actual.get(k) != prior.get(k))
            raise ValueError(f"Decision mismatch at case {index}, fields {fields}")
    if rejected != expected["invalid"]:
        raise ValueError("Invalid-input inventory mismatch")
    for section, counts in summary.items():
        if counts != expected["summary"][section]:
            raise ValueError(f"Independent recount differs in {section}")
    print(f"Verified {len(rebuilt)} private decisions, exclusions and paired summaries")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("optical", "first", "second"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--cases", type=Path, help="compare with primary private audit")
    args = parser.parse_args()
    paths = (args.optical, args.first, args.second)
    for path, pin in zip(paths, VERSIONS, strict=True):
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    rebuilt, rejected, intake = reconstruct(*(rows(path) for path in paths))
    summary = independently_score(rebuilt)
    summary["intake"] = intake
    if args.cases:
        verify(rebuilt, rejected, summary, args.cases)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
