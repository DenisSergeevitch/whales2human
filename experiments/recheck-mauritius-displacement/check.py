"""Independently reconstruct the S130 audit with exact rational timing and coordinates."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
from io import StringIO
import json
import math
from pathlib import Path
from statistics import median
import subprocess
import sys


PIN = "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d"
PRIMARY = {"081356 scene3", "081356 scene4", "085452 scene8", "085452 scene9"}
LABELS = ("true", "previous", "next", "reverse")
EPSILON = 1e-12


def read_number(value):
    try:
        return Fraction(value)
    except ValueError:
        return None


def avg(values):
    values = list(values)
    return math.fsum(values) / len(values)


def direction(u, v):
    dot = sum(a * b for a, b in zip(u, v))
    denom = sum(a * a for a in u) * sum(b * b for b in v)
    with localcontext() as ctx:
        ctx.prec = 40
        return float(Decimal(dot.numerator) / Decimal(dot.denominator)
                     / (Decimal(denom.numerator) / Decimal(denom.denominator)).sqrt())


def polarity(x):
    if abs(x) <= EPSILON:
        return 0
    return 1 if x > 0 else -1


def test_numbers(actual, expected):
    if isinstance(actual, dict):
        assert actual.keys() == expected.keys(), (actual.keys(), expected.keys())
        for key in actual:
            test_numbers(actual[key], expected[key])
    elif isinstance(actual, (tuple, list)):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected):
            test_numbers(a, b)
    elif isinstance(actual, float):
        assert abs(actual - expected) <= EPSILON, (actual, expected)
    else:
        assert actual == expected, (actual, expected)


def verify(input_path):
    raw = input_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Unexpected S130 source checksum")
    reader = csv.reader(StringIO(raw.decode("utf-8-sig")))
    columns = {name: i for i, name in enumerate(next(reader))}
    rows = defaultdict(list)
    inventory = defaultdict(Counter)
    fields = ["T_H0_loc", "focal", "optical_subset", "acoustic_x_fov", "acoustic_y_fov",
              "ref_anat_x_fov", "ref_anat_y_fov"]

    for i, record in enumerate(reader, 1):
        scene = " ".join((record[columns["session_id"]][-6:], record[columns["scene_id"]]))
        name = record[columns["final_ID"]].strip()
        inventory[scene]["all"] += 1
        if name in {"Ali", "Daren"}:
            inventory[scene]["named"] += 1
            t, focal, subset, ax, ay, vx, vy = (read_number(record[columns[k]]) for k in fields)
            if focal == subset == 1 and None not in (t, vx, vy):
                inventory[scene][name] += 1
                if scene in PRIMARY:
                    rows[scene + " " + name].append((t, i, (ax, ay), (vx, vy)))

    independently = {}
    all_decisions = []
    funnels = {}
    for name, group in sorted(rows.items()):
        occurrence = Counter(r[0] for r in group)
        timeline = sorted(r for r in group if occurrence[r[0]] == 1)
        end = len(timeline) - len(timeline) % 2
        counts = Counter(strict=len(group), duplicate=len(group)-len(timeline),
                         incomplete_acoustic=sum(None in r[2] for r in timeline),
                         unpaired=len(timeline) - end)
        candidates = {}
        for i in range(0, end, 2):
            low, high = timeline[i:i + 2]
            interval = high[0] - low[0]
            counts["pairs"] += 1
            if None in low[2] + high[2]:
                counts["pair_acoustic"] += 1
            elif not Fraction(1, 20) <= interval <= Fraction(3, 5):
                counts["pair_interval"] += 1
            else:
                counts["pair_eligible"] += 1
                candidates[i] = (low, high, interval, low[0] + high[0])

        def delta(pair, k):
            return tuple(pair[1][k][j] - pair[0][k][j] for j in (0, 1))

        out = []
        for i, pair in sorted(candidates.items()):
            if i == 0 or i + 2 == end:
                counts["boundary"] += 1
            elif i - 2 not in candidates or i + 2 not in candidates:
                counts["unusable_neighbor"] += 1
            else:
                before, after = candidates[i - 2], candidates[i + 2]
                d0, d1 = (pair[3] - before[3]) / 2, (after[3] - pair[3]) / 2
                if d0 > Fraction(6, 5) or d1 > Fraction(6, 5):
                    counts["distant_neighbor"] += 1
                    continue
                a = delta(pair, 2)
                visual = [delta(p, 3) for p in (pair, before, after)]
                if (0, 0) in [a, *visual]:
                    counts["zero_direction"] += 1
                    continue
                scores = [direction(a, v) for v in visual]
                scores.append(-scores[0])
                similar = all(Fraction(1, 2) <= p[2] / pair[2] <= 2 for p in (before, after))
                locators = [[p[0][1], p[1][1]] for p in (before, pair, after)]
                all_decisions.append([name, *locators, similar, [polarity(s) for s in scores],
                                      [polarity(scores[0] - s) for s in scores[1:]]])
                out.append((scores, similar, [float(pair[2]), float(d0), float(d1)]))
        counts["scored"] = len(out)
        independently[name] = out
        funnels[name] = dict(counts)

    score_script = Path(__file__).with_name("score.py")
    expected = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(score_script), str(input_path)]))
    test_numbers(dict(inventory), expected["inventory"])
    test_numbers(funnels, expected["funnels"])
    encoded = json.dumps(all_decisions, separators=(",", ":")).encode()
    assert hashlib.sha256(encoded).hexdigest() == expected["decisions_sha256"]

    for diagnostic in (False, True):
        prefix = "diagnostic_" if diagnostic else ""
        units = defaultdict(list)
        for group, cases in independently.items():
            chosen = [row for row in cases if not diagnostic or row[1]]
            report = expected[prefix + "groups"][group]
            assert report["n"] == len(chosen)
            if not chosen:
                continue
            method_means = []
            for i, model in enumerate(LABELS):
                values = [r[0][i] for r in chosen]
                method_means.append(avg(values))
                score = report["scores"][model]
                test_numbers(method_means[-1], score["mean"])
                test_numbers([sum(polarity(v) == j for v in values) for j in (1, 0, -1)], score["signs"])
                if i:
                    diff = [r[0][0] - r[0][i] for r in chosen]
                    test_numbers([sum(polarity(v) == j for v in diff) for j in (1, 0, -1)],
                                 report["wins"][model])
            units[group.rsplit(" ", 1)[0]].append(method_means)
            for j, key in enumerate(("gap", "previous_dt", "next_dt")):
                times = [r[2][j] for r in chosen]
                test_numbers([min(times), median(times), max(times)], report["timing"][key])

        scenes = {name: list(map(avg, zip(*means))) for name, means in units.items()}
        weighted = expected[prefix + "weighted"]

        def check_scenes(names, reference):
            if not names:
                assert reference == {}
                return []
            means = list(map(avg, zip(*(scenes[name] for name in names))))
            test_numbers(dict(zip(LABELS, means)), reference["scores"])
            test_numbers(dict(zip(LABELS[1:], (means[0]-m for m in means[1:]))), reference["margins"])
            return means

        check_scenes(list(scenes), weighted["all"])
        file_checks = [check_scenes([s for s in scenes if s.startswith(f)], expected_file)
                       for f, expected_file in weighted["files"].items()]
        drop_checks = [
            check_scenes([s for s in scenes if s != name], weighted["drop"][name])
            for name in scenes
        ]
        for name in scenes:
            check_scenes([name], weighted["scenes"][name])

        if not diagnostic:
            n = {f: sum(len(cases) for g, cases in independently.items() if g.startswith(f))
                 for f in ("081356", "085452")}
            test_numbers(n, expected["n_by_file"])
            enough = min(n.values()) >= 10 and set(scenes) == PRIMARY
            supported = enough and all(v[0] > v[1] + EPSILON and v[0] > v[2] + EPSILON
                                       for v in file_checks + drop_checks)
            verdict = "supported" if supported else "unsupported" if enough else "sparse coverage"
            assert verdict == expected["verdict"]

    print(f"Verified all {sum(n.values())} center decisions, denominators, scores and verdict ({verdict}).")
    print(f"Decision SHA-256 {expected['decisions_sha256']}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
