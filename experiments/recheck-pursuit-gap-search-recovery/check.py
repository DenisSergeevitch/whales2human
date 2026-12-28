"""Check search labels by cut fragments and forecasts by weighted least squares."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import runpy
from statistics import mean

primary = runpy.run_path(str(Path(__file__).with_name("score.py")))
import numpy as np

S = 10**9
MIN = 60*S
PAD = S//4


def fragment_lengths(spans, start, end, q_left, q_right):
    """Partition a minute, then count unoccupied fragments inside/outside Q."""
    cuts = sorted({start, end, *(
        point for interval in [*spans, (q_left, q_right)] for point in interval
        if start < point < end
    )})
    inside = outside = busy = 0
    for left, right in zip(cuts, cuts[1:]):
        if any(a <= left < b for a, b in spans):
            busy += right-left
        elif q_left <= left < q_right:
            inside += right-left
        else:
            outside += right-left
    return inside, outside, busy


def get_followup(marks, minutes, index):
    mark = marks[index]
    future = marks[index+1:]
    if any(m.start < mark.stop and m.stop > mark.start for m in future + marks[:index]):
        return None
    low, high = mark.stop-PAD, mark.stop+MIN+PAD
    covering = [m for m in minutes if m.start < high and m.start+MIN > low]
    if (not covering or covering[0].start > low or covering[-1].start+MIN < high
            or any(a.start+MIN != b.start for a, b in zip(covering, covering[1:]))):
        return None

    overlaps = []
    origin = minutes[0].start
    for minute in covering:
        a, b = minute.start, minute.start+MIN
        spans = [(m.start, m.stop) for m in marks if m.start < b and a < m.stop]
        if any(s[1] > t[0] for s, t in zip(spans, spans[1:])):
            return None
        if (minute.start-origin) % MIN or not math.isfinite(minute.count):
            return None
        if minute.buzz is None or minute.regular is None:
            return None
        _, _, busy = fragment_lengths(spans, a, b, a, a)
        if (min(minute.regular, minute.buzz, minute.count) < 0
                or max(minute.regular+minute.buzz, minute.regular+busy) > MIN
                or minute.count != sum(a <= x < b for x, _ in spans)
                or abs(minute.buzz-busy) > PAD):
            return None
        overlaps.append((minute, spans))
    end = min(mark.stop+MIN, future[0].start if future else mark.stop+MIN)
    return mark.stop, end, overlaps


def endpoints(followup, pad):
    if followup is None:
        return None
    start, end, data = followup
    lower = upper = 0
    if start != end:
        for minute, buzzes in data:
            if minute.start >= end+pad or minute.start+MIN <= start-pad:
                continue
            shrunk = [(a+pad, b-pad) for a, b in buzzes if a+pad < b-pad]
            left, right = minute.start, minute.start+MIN
            _, outside, _ = fragment_lengths(shrunk, left, right, start+pad, end-pad)
            inside, _, _ = fragment_lengths(shrunk, left, right, start-pad, end+pad)
            lower += max(0, minute.regular-pad-outside)
            upper += min(inside, minute.regular+pad)
    return [lower, upper]


def discrete(pair):
    if pair is None or pair[0] > pair[1]:
        return None
    if 5*S <= pair[0]:
        return 1
    if 5*S > pair[1]:
        return 0
    return None


def design(row, mode):
    x, cue = row["features"]
    return x + ([mode*cue] if mode else [])


def regress(train, test, mode):
    groups = Counter(row["date_group"] for row in train)
    w = np.array([1/(groups[row["date_group"]]*len(groups)) for row in train])
    x = np.array([design(row, mode) for row in train])
    average = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x-average)**2, axis=0, weights=w))
    sd[np.max(x, axis=0) == np.min(x, axis=0)] = 1
    z = np.column_stack((np.ones(len(x)), (x-average)/sd))
    penalty = np.eye(z.shape[1])
    penalty[0, 0] = 0
    y = np.array([row["label"] for row in train])
    coefficients = np.linalg.lstsq(
        np.vstack((z * np.sqrt(w)[:, None], .1*penalty)),
        np.concatenate((y*np.sqrt(w), np.zeros(z.shape[1]))),
        rcond=None,
    )[0]
    if mode and coefficients[-1] > 0:
        return regress(train, test, 0)
    values = np.array([design(row, mode) for row in test])
    return np.clip(coefficients[0] + (values-average)/sd @ coefficients[1:], 0, 1)


def check(data, cases, zip_path, minute_path):
    marks, minutes, inventory, bad_time, bad_duration, bad_origin = primary["read_inputs"](zip_path, minute_path)
    if bad_time or bad_origin or any(bad_duration.values()):
        raise ValueError("This recount requires the original complete named marks and origin rows")
    assert len(cases) == sum(inventory.values())
    signed = defaultdict(list)
    for row in cases:
        signed[row["tag"]].append(row)
    proxy_table = Counter()
    for tag, rows in signed.items():
        events = sorted(marks[tag], key=lambda m: (m.start, m.row))
        bins = sorted(minutes[tag], key=lambda m: m.start)
        assert len(events) == len(rows)
        for index, (row, mark) in enumerate(zip(rows, events, strict=True)):
            assert row["row"] == mark.row
            followup = get_followup(events, bins, index)
            guarded = endpoints(followup, PAD)
            nominal = endpoints(followup, 0)
            assert row["bounds"] == guarded, (tag, row["row"], row["bounds"], guarded)
            assert row["label"] == discrete(guarded)
            assert row["nominal_label"] == discrete(nominal)
            if followup:
                proxy = int(followup[1]-followup[0] == MIN)
                assert row["proxy"] == proxy
                proxy_table[f"{proxy}/{discrete(guarded)}"] += 1
            else:
                assert row["proxy"] is None
    assert dict(proxy_table) == data["proxy"]

    predicted = [r for r in cases if "predictions" in r]
    issued = [r for r in cases if r["features"] is not None]
    assert len(predicted) == len(issued) == data["predicted"]
    errors = []
    replay = {}
    for year in primary["YEARS"]:
        train = [r for r in issued if r["year"] != year and r["label"] is not None]
        test = [r for r in issued if r["year"] == year]
        recomputed = np.array([regress(train, test, mode) for mode in (0, 1, -1)]).T
        for row, values in zip(test, recomputed, strict=True):
            errors.append(max(abs(values-np.array(row["predictions"]))))
            replay[row["row"]] = values
    error = max(errors)
    assert error < 1e-10

    resolved = defaultdict(list)
    bracket = defaultdict(list)
    for row in predicted:
        p = replay[row["row"]]
        y = row["label"]
        if y is not None:
            resolved[row["date_group"]].append((y-p)**2)
        gain0, gain1 = np.array([p[[0, 2]]**2-p[1]**2, (1-p[[0, 2]])**2-(1-p[1])**2])
        low, high = [gain0, gain0] if y == 0 else [gain1, gain1] if y == 1 else [
            np.minimum(gain0, gain1), np.maximum(gain0, gain1),
        ]
        bracket[row["date_group"]].append([low, high])
    brier = np.mean([np.mean(group, axis=0) for group in resolved.values()], axis=0)
    bounds = np.mean([np.mean(group, axis=0) for group in bracket.values()], axis=0).T
    assert max(abs(brier-np.array(data["date_weighted_brier"]))) < 1e-10
    stored = np.array([data[k]["all_bounds"] for k in ("base_vs_actual", "mirror_vs_actual")])
    assert np.max(np.abs(bounds-stored)) < 1e-10
    assert sum(len(rows) for rows in resolved.values()) == data["labelled"]
    assert mean(errors) < 1e-10
    print(f"PASS {len(cases)} labels and coverage, {len(predicted)} forecasts, "
          f"maximum prediction discrepancy {error:.3g}; proxy {sum(proxy_table.values())}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.cases:
        ledger = json.loads(args.cases.read_text(encoding="utf-8"))
        data, cases = ledger["summary"], ledger["cases"]
    else:
        cases, data = primary["evaluate_inputs"](args.zip, args.minutes)
        primary["predict"](cases)
        data.update(primary["aggregate"](cases))
    check(data, cases, args.zip, args.minutes)


if __name__ == "__main__":
    main()
