"""Post-score re-count and diagnostics, no fitting of alternative rules.

Python 3.12+, stdlib. Reads pinned inputs and the two result JSONs.
"""

import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby, pairwise
from math import exp, fsum, hypot, log, sqrt, sumprod
from pathlib import Path
from statistics import fmean


def check(value: bool) -> None:
    if not value:
        raise ValueError("Audit mismatch")


def read(name: str, digest: str) -> list[dict[str, str]]:
    raw = Path(name).read_bytes()
    check(hashlib.sha256(raw).hexdigest() == digest)
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def recalculate(
    train: list[list[float]], labels: list[float], test: list[list[float]], lo: float
) -> list[float]:
    # Solve the regularised system by conjugate gradients, not Cholesky.
    columns = []
    for col in zip(*train, strict=True):
        mu = fmean(col)
        sd = sqrt(fmean((v - mu) ** 2 for v in col))
        columns.append((mu, sd))

    def transform(row: list[float]) -> list[float]:
        return [1.0] + [
            max(-4.0, min(4.0, (x - m) / s)) if s else 0.0
            for x, (m, s) in zip(row, columns, strict=True)
        ]

    design = [transform(row) for row in train]
    transpose = list(zip(*design, strict=True))
    residual = [sumprod(col, labels) for col in transpose]
    direction = residual.copy()
    result = [0.0] * len(residual)
    for _ in range(250):
        norm = sumprod(residual, residual)
        if norm < 1e-22:
            break
        u = [sumprod(row, direction) for row in design]
        v = [
            sumprod(col, u) + (30.0 * direction[k] if k else 0.0)
            for k, col in enumerate(transpose)
        ]
        step = norm / sumprod(v, direction)
        for k in range(len(result)):
            result[k] += step * direction[k]
            residual[k] -= step * v[k]
        ratio = sumprod(residual, residual) / norm
        direction = [r + ratio * d for r, d in zip(residual, direction, strict=True)]
    check(sumprod(residual, residual) < 1e-18)
    return [min(1.0, max(lo, sumprod(transform(row), result))) for row in test]


def run() -> None:
    raw = json.loads(Path("raw.json").read_text())
    gate = json.loads(Path("gate.json").read_text())
    check(gate["gate"]["eligible"] and raw["post"]["eligible"])
    dev = sorted(gate["flow"])
    secondary = sorted(raw["secondary_starts"])
    check(not set(dev).intersection(secondary))
    calls = dict(enumerate(read("retag.csv", raw["data"]), 2))
    flags = {int(row["line"]) for row in read("rows.csv", raw["flags"])}
    pairs = read(
        "pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    )
    dual: set[int] = set()
    for row in pairs:
        if row["table"] == "S19A":
            i, j = int(row["line"]), int(row["other_line"])
            check(calls[i]["Tag"] == row["tag"] and calls[j]["Tag"] == row["other_tag"])
            if calls[i]["Whale"] == calls[j]["Whale"] == "1":
                dual.update([i, j])
    time = {i: round(Fraction(r["TsTo"]) * 1000000) for i, r in calls.items()}
    gaps = {
        i: (
            round(Fraction(r["ICI1"] or "0") * 1000000),
            round(Fraction(r["ICI2"] or "0") * 1000000),
        )
        for i, r in calls.items()
    }
    third = {i: time[i] + sum(gaps[i]) for i in calls}
    valid = {i for i in calls if all(20000 <= d <= 1000000 for d in gaps[i])}
    role = {i: r["Whale"] for i, r in calls.items()}
    tag = {i: r["Tag"] for i, r in calls.items()}

    def key(i: int) -> tuple[str, str, str]:
        return tag[i], calls[i]["REC"], calls[i]["Bout"]

    def shape(i: int) -> list[float]:
        a, b = gaps[i]
        v = log(a / b) * 0.5
        return [log(sqrt(a * b) / 200000), v, abs(v)]

    def step(i: int, j: int) -> list[float]:
        a, b = (log(v / u) for u, v in zip(gaps[i], gaps[j], strict=True))
        m, r = (a + b) / 2, (a - b) / 2
        x = (2 / (1 + exp(-25 * a)) - 1) * (2 / (1 + exp(-25 * b)) - 1)
        return [m, r, abs(m), abs(r), x]

    outcomes: dict[int, float] = {}
    features: dict[int, list[float]] = {}
    cues: dict[int, float] = {}
    histories: dict[int, set[int]] = {}
    conflicts: set[int] = set()
    strict: set[int] = set()
    issued: Counter[str] = Counter()
    used: dict[int, set[int]] = {}
    for (day, _, _), rows in groupby(sorted(calls, key=key), key):
        if day not in dev + secondary:
            continue
        seq = sorted(rows, key=time.__getitem__)
        freq = Counter(time[i] for i in seq)
        for pos, i in enumerate(seq):
            hist = [j for j in seq[:pos] if 0 < time[i] - time[j] <= 20000000]
            by_role: dict[str, list[int]] = defaultdict(list)
            for j in hist:
                by_role[role[j]].append(j)
            if (
                not hist
                or role[hist[-1]] == role[i]
                or time[i] - time[hist[-1]] > 5000000
            ):
                continue
            own = by_role.get(role[i], [])
            seen = by_role[role[hist[-1]]]
            if len(own) < 2 or len(seen) < 3:
                continue
            a, b, c = seen[-3:]
            d, e = own[-2:]
            six = {i, a, b, c, d, e}
            if any(freq[time[j]] != 1 for j in six) or not (six - {i}) <= valid:
                continue
            margin = time[i] - max(third[j] for j in six - {i})
            if (
                margin <= 100000
                or third[a] >= time[b]
                or third[b] >= time[c]
                or third[d] >= time[e]
            ):
                continue
            issued[day] += 1
            if i not in valid:
                continue
            v = [j for j in own if j in valid and time[i] - third[j] > 100000]
            summary = [fmean(shape(j)[k] for j in v) for k in range(3)]
            summary.append(fmean(step(k, j)[-1] for k, j in pairwise(v)))
            lags = [
                (time[j] - time[k]) / 1e6
                for j, k in [(i, e), (e, d), (i, c), (c, b), (b, a)]
            ]
            state = [
                len(hist),
                len(own),
                len(by_role),
                int(role[i] == "1"),
                int(role[c] == "1"),
            ]
            h = shape(d) + shape(e) + step(d, e) + lags + state + summary
            move = step(b, c)[:2]
            features[i] = (
                h
                + shape(a)
                + shape(b)
                + shape(c)
                + move
                + [hypot(*move)]
                + step(e, c)
                + step(a, b)
            )
            outcomes[i] = (1 + step(e, i)[-1]) / 2
            x, z = step(b, c)[-1], step(a, b)[-1]
            cues[i] = x
            if (x >= 0.15 and z <= -0.15) or (x <= -0.15 and z >= 0.15):
                conflicts.add(i)
            histories[i] = six
            used[i] = six.union(v)
            ticks = sorted(
                (t, j) for j in six for t in (time[j], time[j] + gaps[j][0], third[j])
            )
            close = any(s - t <= 2000 and j != k for (t, j), (s, k) in pairwise(ticks))
            copies = any(
                abs(time[j] - time[k]) <= 1000000
                and max(abs(gaps[j][n] - gaps[k][n]) for n in (0, 1)) <= 2000
                for j in six
                for k in six
                if j < k
            )
            if (
                margin > 300000
                and not close
                and not copies
                and not six.intersection(flags)
            ):
                strict.add(i)
    check(all(issued[t] == gate["flow"][t]["issued"] for t in dev))
    check(all(issued[t] == raw["secondary_starts"][t]["issued"] for t in secondary))
    main = {i for i in outcomes if tag[i] in dev}
    later = set(outcomes) - main
    predictions: dict[int, dict[str, float]] = {}
    for test in [{i for i in main if tag[i] == t} for t in dev] + [later]:
        train = sorted(main - test)
        targets = sorted(test)
        a_train, b_test = [features[i] for i in train], [features[i] for i in targets]
        yy = [outcomes[i] for i in train]
        h_values = recalculate(
            [v[:25] for v in a_train], yy, [v[:25] for v in b_test], 0.0
        )
        r_values = recalculate(a_train, yy, b_test, 0.0)
        x_values = recalculate(a_train, [cues[i] for i in train], b_test, -1.0)
        for i, h_pred, r_pred, x_pred in zip(
            targets, h_values, r_values, x_values, strict=True
        ):
            shift = 0.08 * (cues[i] - x_pred)
            predictions[i] = {
                "H": h_pred,
                "R": r_pred,
                "C": r_pred + shift,
                "mirror": r_pred - shift,
                "L": r_pred + 0.08 * (features[i][-1] - x_pred),
            }

    def loss(i: int, name: str) -> float:
        return (max(0.0, min(1.0, predictions[i][name])) - outcomes[i]) ** 2

    def gain(i: int) -> float:
        return loss(i, "R") - loss(i, "C")

    def macro(ids: set[int]) -> float:
        return fmean(
            fmean(gain(i) for i in ids if tag[i] == t)
            for t in sorted({tag[i] for i in ids})
        )

    def report(ids: set[int]) -> dict[str, object]:
        return {
            "n": len(ids),
            "gain_R": macro(ids) if ids else None,
            "dates": Counter(tag[i] for i in ids),
        }

    err = []
    for section, ids in [
        ("main", main),
        ("secondary", later),
        ("strict", main & strict),
        ("conflicts", main & conflicts),
    ]:
        check(raw[section]["by_tag"] == Counter(tag[i] for i in ids))
        for day, losses in raw[section]["dates"].items():
            for name in ("H", "R", "C", "mirror", "L"):
                computed = fmean(loss(i, name) for i in ids if tag[i] == day)
                err.append(abs(losses[name] - computed))
        check(abs(raw[section]["macro"]["gain_R"] - macro(ids)) < 1e-10)
    check(max(err) < 1e-10)
    disputed = {i for i, s in used.items() if s & dual}
    conflict = main & conflicts
    high = {i for i in conflict if tag[i] == "sw090a"}
    overlap = Counter(j for i in high for j in histories[i])
    shared_targets = set.intersection(*(histories[i] for i in high)) & high
    speakers = {
        (
            role[i],
            role[
                max(
                    (j for j in histories[i] if role[j] != role[i]),
                    key=time.__getitem__,
                )
            ],
        )
        for i in high
    }
    diagnostics = {
        "conflicts_sw090a_n_pairs_of_roles": len(speakers),
        "conflicts_sw090a_n_targets_reused": len(shared_targets),
        "conflicts_sw090a_n_cases": len(high),
        "conflicts_sw090a_n_bouts": len({calls[i]["Bout"] for i in high}),
        "loss_comparisons": len(err),
        "max_abs_error": max(err),
        "dual_rows": len(dual),
        "both_focal_removed_main": report(main - disputed),
        "both_focal_removed_secondary": report(later - disputed),
        "both_focal_removed_conflicts": report(conflict - disputed),
        "strict_conflicts": report(conflict & strict),
        "conflicts_drop_sw090a_fixed": report(conflict - high),
        "conflicts_sw090a_strict_n": len(high & strict),
        "conflicts_sw090a_both_focal_affected_n": len(high & disputed),
        "conflicts_sw090a_common_rows": sum(v > 1 for v in overlap.values()),
        "conflicts_sw090a_same_section_n": len({key(i) for i in high}),
        "conflicts_sw090a_single_omission_gains": sorted(
            macro(conflict - {i}) for i in high
        ),
        "main_cases_with_prior_scored_target": sum(
            bool((histories[i] - {i}) & main) for i in main
        ),
        "main_distinct_six_rows": len(set().union(*(histories[i] for i in main))),
        "main_unique_sections": len({key(i) for i in main}),
        "main_fixed_gain_if_unbiased_C": raw["main"]["macro"]["step_sq"],
        "main_fixed_gain_if_unbiased_R": -raw["main"]["macro"]["step_sq"],
        "main_fixed_expected_gain_margin_to_goal": fsum(
            [raw["main"]["macro"]["step_sq"], -0.001]
        ),
    }
    Path("audit.json").write_text(
        json.dumps(diagnostics, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
    print(len(err), max(err))


if __name__ == "__main__":
    run()
