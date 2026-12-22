"""Forecast repeated marked feeding starts, with a strictly earlier control."""
import argparse
import csv
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_rdx import read_table
from buzz_time_direction import PAIRS, contiguous, get_sequence

EARLIER = 480
MARKS = {(0, 1, 1): 1, (1, 0, 1): 0 }
EXPOSURE = ("DW_2h", "UPAS_2h", "TS")
MODELS = ("H", "C", "F")


def phase(series, end):
    depth = series["depth_first"]
    first = end
    while first > max(0, end - 9):
        if not contiguous(series, first - 1, first) or not (
            np.isfinite(depth[first - 1]) and depth[first - 1] >= 100
        ):
            break
        first -= 1
    return end - first + 1


def motion(series, end):
    depth = series["depth_first"]
    return [depth[end], phase(series, end), *np.diff(depth[end - 4:end + 1]),
            *series["fluken"][end - 4:end], *(series[key][end - 1] for key in EXPOSURE)]


def context(a, b, j):
    """Return past-only features and the A index at the cue's right endpoint."""
    t = b["datetime"][j]
    if not contiguous(b, j - 4, j) or not b["valid"][j - 4:j].all():
        return None, "B history"
    end = int(np.searchsorted(a["datetime"], t - 60, side="right") - 1)
    if not contiguous(a, end - 6, end) or not a["valid"][end - 6:end].all():
        return None, "A history"
    lead = t - a["datetime"][end]
    if not 60 <= lead < 120:
        return None, "A lead"
    a_depth, b_depth = a["depth_first"][end], b["depth_first"][j]
    if not (np.isfinite(a_depth) and a_depth >= 100 and np.isfinite(b_depth) and b_depth >= 100):
        return None, "endpoint shallow or missing"
    own = motion(b, j) + list(b["BUZZ_pres"][j - 4:j])
    joint = own + motion(a, end) + [a["BUZZ_pres"][end - 6:end - 3].mean(),
                                   a_depth - b_depth, lead]
    return (end, own, joint), None


def issue(a, b, j):
    past, reason = context(a, b, j)
    if past is None:
        return None, reason
    end, own, joint = past
    cue = MARKS.get(tuple(a["BUZZ_pres"][end - 3:end]))
    if cue is None:
        return None, "not 011 or 101"
    return (end, own, joint, cue), None


def blank_future(series, t):
    right = np.searchsorted(series["datetime"], t, side="right")
    result = {key: values[:right] for key, values in series.items()}
    incomplete = result["datetime"] > t - 60
    for key in ("valid", "baseline", "BUZZ_pres", "fluken", *EXPOSURE):
        result[key] = result[key].copy()
        result[key][incomplete] = 0 if key in ("valid", "baseline") else np.nan
    return result


def target(b, j):
    if not contiguous(b, j, j + 1) or not b["valid"][j:j + 2].all():
        return None
    return int(b["BUZZ_pres"][j:j + 2].sum() == 2)


def collect(table):
    events = []
    gates = defaultdict(Counter)
    for pair, tags in PAIRS.items():
        for a_tag, b_tag in (tags, tags[::-1]):
            a, b = get_sequence(table, a_tag), get_sequence(table, b_tag)
            gate = gates[pair, b_tag]
            for j, t in enumerate(b["datetime"]):
                gate["candidate"] += 1
                post, reason = issue(a, b, j)
                truncated = issue(blank_future(a, t), blank_future(b, t), j)
                # Reasons for missing A history can never depend on incomplete rows.
                assert (post, reason) == truncated
                if post is None:
                    gate[reason] += 1
                    continue
                gate["issued"] += 1
                y = target(b, j)
                if y is None:
                    gate["post censored"] += 1
                    continue
                end, own, joint, cue = post
                event = dict(pair=pair, a=a_tag, b=b_tag, cue=cue,
                             a_first=a["row"][end - 3], b_first=b["row"][j],
                             lead=t - a["datetime"][end], y=y, own=own, joint=joint)
                events.append(event)
                gate["post scored"] += 1
                k = j - EARLIER // 60
                if not contiguous(b, k, j) or abs(t - b["datetime"][k] - EARLIER) > .001:
                    gate["pre grid"] += 1
                    continue
                pre, pre_reason = context(a, b, k)
                pre_t = b["datetime"][k]
                assert (pre, pre_reason) == context(blank_future(a, pre_t), blank_future(b, pre_t), k)
                if pre is None:
                    gate["pre " + pre_reason] += 1
                    continue
                y_pre = target(b, k)
                if y_pre is None:
                    gate["pre censored"] += 1
                    continue
                margin = a["datetime"][end - 3] - (pre_t + 120)
                assert margin >= 60 - .004
                event.update(pre_first=b["row"][k], margin=margin, pre_y=y_pre,
                             pre_own=pre[1], pre_joint=pre[2])
                gate["matched"] += 1
    return events, gates


def fit(train, test, prefix, model):
    def features(event):
        row = event[prefix + ("own" if model == "H" else "joint")]
        return row + [event["cue"]] if model == "F" else row

    matrix = np.array([features(event) for event in train])
    target_values = np.array([event[prefix + "y"] for event in train])
    center, scale = matrix.mean(axis=0), matrix.std(axis=0)
    scale[scale == 0] = 1
    scaled = (matrix - center) / scale
    coefficients = np.linalg.solve(scaled.T @ scaled + 10 * np.eye(scaled.shape[1]),
                                   scaled.T @ (target_values - target_values.mean()))
    values = (np.array([features(event) for event in test]) - center) / scale
    predictions = np.clip(target_values.mean() + values @ coefficients, 0, 1)
    return predictions, float(coefficients[-1])


def cross_validate(events, label, prefix):
    coefficients = {}
    for held in PAIRS:
        train = [event for event in events if event["pair"] != held]
        test = [event for event in events if event["pair"] == held]
        if not train or not test:
            continue
        for model in MODELS:
            predictions, coefficient = fit(train, test, prefix, model)
            for event, prediction in zip(test, predictions):
                event[label + "_" + model] = float(prediction)
            if model == "F":
                coefficients[held] = coefficient
    return coefficients


def summarize(events, label, prefix, coefficients):
    pairs = {}
    print(label)
    for pair in PAIRS:
        group = [event for event in events if event["pair"] == pair and label + "_F" in event]
        if not group:
            print(pair, "no scored directions")
            continue
        by_direction = defaultdict(list)
        for event in group:
            by_direction[event["b"]].append(event)
        direction_losses = [np.mean([[(event[label + "_" + m] - event[prefix + "y"])**2
                                      for m in MODELS] for event in rows], axis=0)
                            for rows in by_direction.values()]
        losses = np.mean(direction_losses, axis=0)
        pairs[pair] = losses
        counts = [sum(event["cue"] == cue for event in group) for cue in (1, 0)]
        hits = [sum(event["cue"] == cue and event[prefix + "y"] for event in group)
                for cue in (1, 0)]
        print(f"{pair}: 011 {hits[0]}/{counts[0]}; 101 {hits[1]}/{counts[1]}; "
              f"H/C/F {losses[0]:.9f} {losses[1]:.9f} {losses[2]:.9f}; "
              f"cue beta {coefficients[pair]:+.9f}")
    if pairs:
        equal = np.mean(list(pairs.values()), axis=0)
        print(f"Equal pairs H/C/F {equal[0]:.9f} {equal[1]:.9f} {equal[2]:.9f}; "
              f"C-F {equal[1]-equal[2]:+.9f}")
    if len(pairs) >= 2:
        for omit in pairs:
            loss = np.mean([value for pair, value in pairs.items() if pair != omit], axis=0)
            print(f"Omit {omit}: C-F {loss[1]-loss[2]:+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    events, gates = collect(read_table(args.data))
    for key, counts in gates.items():
        print(key, dict(counts))
    matched = [event for event in events if "pre_y" in event]
    for selection, label, prefix in ((events, "post", ""), (matched, "matched_post", ""),
                                      (matched, "matched_pre", "pre_")):
        coefficients = cross_validate(selection, label, prefix)
        summarize(selection, label, prefix, coefficients)
    if events:
        print("lead range", min(event["lead"] for event in events), max(event["lead"] for event in events))
    if matched:
        print("negative margin range", min(event["margin"] for event in matched),
              max(event["margin"] for event in matched))
    header = ["pair", "a", "b", "a_first", "b_first", "pre_first", "lead", "margin", "cue", "y", "pre_y"]
    header.extend(f"{label}_{model}" for label in ("post", "matched_post", "matched_pre") for model in MODELS)
    with args.details.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(events)


if __name__ == "__main__":
    main()
