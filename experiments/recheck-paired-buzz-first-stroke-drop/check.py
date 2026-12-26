"""Independent grid joins and neighbor calculations for the saved private inventory."""

import argparse
from collections import defaultdict
from math import fsum, inf, isfinite, log, sqrt
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import DIGESTS, PAIRS, PRIMARY, original, pin, repair

CLASSES = "BAUN"


def audit(archive, pairs, shift, strict):
    for p, q in pairs:
        target = {tag: {r.time + (shift if tag == p else 0): r for r in archive[tag]}
                  for tag in (p, q)}
        stop = min((ts for rows in target.values() for ts, r in rows.items() if r.exposed),
                   default=inf)
        common_start = max(min(rows) for rows in target.values())
        common_end = min(max(rows) for rows in target.values())

        def rows(tag, boundaries):
            out = [target[tag].get(ts) if ts < stop else None for ts in boundaries]
            return out if all(r is not None and r.baseline for r in out) else ()

        def history(tag, issue):
            last = max((ts for ts in range(issue - 59, issue + 1) if ts in target[tag]), default=None)
            if last is None:
                return None
            window = rows(tag, range(last - 240, last + 1, 60))
            if not window:
                return None
            pressure = [r.depth for r in window]
            stroke = [r.stroke for r in window[:-1]]
            if (not all(map(isfinite, pressure)) or pressure[4] < 100
                    or any(not isfinite(n) or n < 0 for n in stroke)
                    or stroke[2] <= 0 or stroke[2] > stroke[3]):
                return None
            age = 0
            cut = 0
            if pressure[4] >= 20:
                for back in range(last - 60, last - 1201, -60):
                    earlier = rows(tag, [back])
                    if not earlier or not isfinite(earlier[0].depth):
                        cut = 1
                        break
                    age += 1
                    if earlier[0].depth < 20:
                        break
            return last, pressure[4], stroke, [pressure[i + 1] - pressure[i] for i in range(4)], age, cut

        def flag_window(tag, cutoff, count):
            lower = cutoff - 119
            options = [ts for ts in range(lower, cutoff - 59) if ts in target[tag]]
            if not options:
                return ()
            start = options[-1]
            past = rows(tag, [start - 60 * k for k in range(count - 1, -1, -1)])
            return (past, start + 60) if past and all(r.buzz in (0, 1) for r in past) else ()

        def next_drop(tag, issue, floor):
            first = next((ts for ts in range(issue, issue + 60) if ts in target[tag]), None)
            if first is None:
                return None
            future = rows(tag, range(first, first + 181, 60))
            if not future or any(not isfinite(r.stroke) or r.stroke < 0 for r in future[:3]):
                return None
            dropped = [i for i in range(3) if future[i].stroke < floor]
            return min(dropped, default=-1), [r.loc for r in future]

        def classify(i, j):
            if min(i, j) >= 0:
                return {2: "A", -2: "B"}.get(j - i, "U")
            if i == j:
                return "N"
            if max(i, j) == 2 or strict:
                return "U"
            return "A" if i >= 0 else "B"

        for t in range(-(-common_start // 60) * 60, common_end + 1, 60):
            histories = {tag: history(tag, t) for tag in (p, q)}
            for a, b in ((p, q), (q, p)):
                key = p, a, b, t
                ma, mb = histories[a], histories[b]
                xa = flag_window(a, t - 30, 3)
                xb = flag_window(b, xa[1] - 60, 2) if xa else ()
                conditions = (ma, mb, xa, xb)
                if not all(conditions):
                    reasons = ("A movement", "B movement", "A acoustic", "B acoustic")
                    yield key, {"issue": next(reason for okay, reason in zip(conditions, reasons) if not okay)}
                    continue
                h_a, z_a, s_a, dz_a, age_a, cut_a = ma
                h_b, z_b, s_b, dz_b, age_b, cut_b = mb
                cue_rows, end = xa
                baseline_rows, _ = xb
                h = s_b + [z_b] + dz_b + [age_b, cut_b, *(r.buzz for r in baseline_rows), t - h_b]
                c = h + s_a + [z_a, z_a - z_b] + dz_a + [
                    age_a, cut_a, cue_rows[0].buzz, cue_rows[1].buzz, t - end, t - h_a]
                result = {"issue": "issued", "x": int(cue_rows[-1].buzz), "h": h, "c": c,
                          "locators": [target[a][h_a].loc, target[b][h_b].loc,
                                       [r.loc for r in cue_rows], [r.loc for r in baseline_rows]]}
                drops = next_drop(a, t, s_a[2]), next_drop(b, t, s_b[2])
                if any(drop is None for drop in drops):
                    yield key, result
                    continue
                i, j = [drop[0] for drop in drops]
                result["locators"] += [drop[1] for drop in drops]
                result.update(indices=[i, j], label=classify(i, j))
                earlier = t - 420
                prior = [history(tag, earlier) for tag in (a, b)]
                if all(prior):
                    prior_drops = [next_drop(tag, earlier, f[2][2]) for tag, f in zip((a, b), prior)]
                    if all(prior_drops):
                        result["earlier"] = classify(*(drop[0] for drop in prior_drops))
                future = flag_window(a, t + 390, 1)
                if future:
                    result["future"] = int(future[0][0].buzz)
                yield key, result


def compare_grid(expected, actual, name):
    if expected.keys() != actual.keys():
        raise ValueError(f"Different opportunity keys in {name}")
    for key, row in actual.items():
        for field in ("issue", "x", "h", "c", "label", "indices", "earlier", "future", "locators"):
            default = [] if field in ("h", "c", "indices", "locators") else None
            value = expected[key].get(field, default)
            if value != row[field]:
                raise ValueError(f"{name} {key} {field}: checker {value!r}, scorer {row[field]!r}")


def independent_fit(expected, actual):
    groups = defaultdict(list)
    for key, row in expected.items():
        if "label" in row:
            groups[key[0]].append((key, row))
    if any(group not in groups for group, *_ in expected):
        if any(row["pred"] for row in actual.values()):
            raise ValueError("Scorer fitted despite an empty group")
        return {}, 0
    maximum = 0.
    losses = defaultdict(list)
    for held in groups:
        training = {g: entries for g, entries in groups.items() if g != held}
        params = {}
        for feature in ("h", "c"):
            source = [row[feature] for pool in training.values() for _, row in pool]
            size = len(source)
            scales = []
            for column in zip(*source):
                mean = fsum(column) / size
                sd = sqrt(fsum((x - mean) ** 2 for x in column) / size)
                scales.append(sd or 1)
            params[feature] = scales

        for key, row in expected.items():
            if key[0] != held or row["issue"] != "issued":
                continue
            predictions = []
            for feature in ("h", "c"):
                scales = params[feature]
                vectors, fractions = [], []
                for pool in training.values():
                    nearest = sorted(pool, key=lambda item: (
                        fsum(((a - b) / s) ** 2 for a, b, s in zip(row[feature], item[1][feature], scales)),
                        item[0][2], item[0][3], item[0][1],
                    ))[:30]
                    counts = [sum(r["label"] == label for _, r in nearest) + .5 for label in CLASSES]
                    vectors.append([n / (len(nearest) + 2) for n in counts])
                    fractions.append((fsum(r["x"] for _, r in nearest) + .5) / (len(nearest) + 1))
                predictions.append([fsum(col) / len(vectors) for col in zip(*vectors)])
                q = fsum(fractions) / len(fractions)
            b, a, u, neither = predictions[1]
            multiplier = 1.25 ** (row["x"] - q)
            f = [b * multiplier, a / multiplier, u, neither]
            predictions.append([x / fsum(f) for x in f])
            delta = max(abs(a - b) for one, two in zip(predictions, actual[key]["pred"])
                        for a, b in zip(one, two))
            maximum = max(maximum, delta, abs(q - actual[key]["q"]))
            if delta > 1e-12 or abs(q - actual[key]["q"]) > 1e-12:
                raise ValueError(f"Prediction mismatch {key} delta {delta}")
            if row.get("label"):
                j = CLASSES.index(row["label"])
                losses[key[0]].append((-log(predictions[1][j]), -log(predictions[2][j])))
    return {g: (len(rows), *(fsum(col) / len(rows) for col in zip(*rows)))
            for g, rows in sorted(losses.items())}, maximum


def check_edits(raw, filled, masked, details):
    for tag, rr in raw.items():
        a, b = filled[tag], masked[tag]
        if len(rr) != len(a) or len(rr) != len(b):
            raise ValueError(f"Repair changed record length: {tag}")
        restored, excluded = 0, 0
        for original_row, corrected_row, masked_row in zip(rr, a, b):
            for name in ("loc", "time", "depth", "stroke", "exposed"):
                values = [getattr(row, name) for row in (original_row, corrected_row, masked_row)]
                if not (values[0] == values[1] == values[2] or all(x != x for x in values)):
                    raise ValueError(f"Repair changed {name} on {tag}")
            if original_row.baseline != corrected_row.baseline:
                raise ValueError("Fill changed baseline")
            if original_row.buzz != masked_row.buzz and not (
                    original_row.buzz != original_row.buzz and masked_row.buzz != masked_row.buzz):
                raise ValueError("Mask changed flag")
            if original_row.buzz == 0 and corrected_row.buzz == 1:
                restored += 1
            elif original_row.buzz != corrected_row.buzz and not (
                    original_row.buzz != original_row.buzz and corrected_row.buzz != corrected_row.buzz):
                raise ValueError("Unexpected filled value")
            if masked_row.baseline and not original_row.baseline:
                raise ValueError("Mask added baseline")
            excluded += bool(original_row.baseline and not masked_row.baseline)
        detail = details.get(tag, dict(restored=0, eligible_before=0))
        if (restored, excluded) != (detail["restored"], detail["eligible_before"]):
            raise ValueError(f"Bad edit counts for {tag}")


def main():
    parser = argparse.ArgumentParser()
    for name in ("s160w", "s148m", "plots"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    pin(args.s148m, DIGESTS[1])
    pin(args.plots, DIGESTS[2])
    inventory = defaultdict(dict)
    with args.cases.open(encoding="utf-8") as file:
        for line in file:
            row = json.loads(line)
            key = tuple(row[k] for k in ("group", "a", "b", "t"))
            case_set = inventory[row["version"]]
            if key in case_set:
                raise ValueError(f"Duplicate inventory key {key}")
            case_set[key] = row
    raw = original(args.s160w)
    variants = [("primary", raw, PRIMARY, 0, False),
                ("minus20", raw, PRIMARY, -20, False),
                ("plus20", raw, PRIMARY, 20, False),
                ("strict", raw, PRIMARY, 0, True),
                ("published", raw, PAIRS, 0, False)]
    if "restored" in inventory or "excluded" in inventory:
        filled, masked, details = repair(args.s160w, args.s148m, args.plots, raw)
        check_edits(raw, filled, masked, details)
        variants += [("restored", filled, PAIRS, 0, False), ("excluded", masked, PAIRS, 0, False)]
    if set(inventory) != {v[0] for v in variants}:
        raise ValueError("Unexpected inventory version set")
    for name, tags, pairs, shift, strict in variants:
        expected = dict(audit(tags, pairs, shift, strict))
        compare_grid(expected, inventory[name], name)
        scores, delta = independent_fit(expected, inventory[name])
        print(json.dumps(dict(version=name, opportunities=len(expected), scores=scores,
                              maximum_difference=delta)))


if __name__ == "__main__":
    main()
