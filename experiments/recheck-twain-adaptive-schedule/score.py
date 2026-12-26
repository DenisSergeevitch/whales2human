"""Time-forward forecast and adaptive-schedule benchmark for the Twain timeline."""

import argparse
import hashlib
import json
import os
import random
import re
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
from pypdf import PdfReader
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "5b7462f2e146e5164b1ab44c4814609e1fdaa6a9ede9d3b806b1f9798fab6559"
BLOCK = 240
MISSING = -10000
CLOCK = re.compile(r"(11:\d\d(?::\d\d)?)(?:\s+([ET]\d+)\s+[YN])?")
HYDRO = re.compile(r"(?:B\d\s*|H\s*e\s*a\s*d\s*L\s*u\s*n\s*g\s*e\s*)?(\d+):(\d\d)")
NUMBER_OF_DRAWS = 999


def seconds(value):
    fields = [int(part) for part in value.split(":")]
    return sum(part * 60 ** index for index, part in enumerate(reversed(fields)))


def rows(path, layout=True):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected source digest")
    pages = PdfReader(path).pages
    text = [page.extract_text(extraction_mode="layout" if layout else "plain") for page in pages]
    wall = [m.groups() for page in text[:2] for line in page.splitlines()
            if (m := CLOCK.fullmatch(line.strip()))]
    elapsed = [int(m[1]) * 60 + int(m[2]) for page in text[2:] for line in page.splitlines()
               if (m := HYDRO.fullmatch(line.strip()))]
    if len(wall) != 82 or len(elapsed) != 82:
        raise ValueError(f"Unexpected source row pairing: {len(wall)}, {len(elapsed)}")
    events = {}
    for (clock, label), hydro in zip(wall, elapsed, strict=True):
        if label is None:
            continue
        if label in events or (label == "T33") != (len(clock) == 5):
            raise ValueError(f"Unexpected call label or clock: {label}")
        events[label] = (hydro if label == "T33" else seconds(clock) - seconds("11:16:00"), hydro)
    for kind, count in [("E", 38), ("T", 36)]:
        labels = [f"{kind}{i}" for i in range(1, count + 1)]
        if [label for label in events if label[0] == kind] != labels:
            raise ValueError(f"Unexpected {kind} labels")
        if list(sorted(events[label][0] for label in labels)) != [events[label][0] for label in labels]:
            raise ValueError(f"Nonmonotone {kind} stream on the primary clock")
    return events


def event_bins(events, clock, omit_t33=False):
    origin = events["E1"][clock]
    t = np.arange(events["E38"][clock] - origin + 1)
    playback, whale = (np.zeros(len(t), dtype=bool) for _ in range(2))
    for label, pair in events.items():
        index = pair[clock] - origin
        if 0 <= index < len(t) and (label != "T33" or not omit_t33):
            stream = playback if label[0] == "E" else whale
            stream[index] = True
    omit = np.zeros(len(t), dtype=bool)
    if omit_t33:
        omit[events["T33"][clock] - origin:events["T35"][clock] - origin] = True
    return t, playback, whale, omit


def last_before(stream):
    times = np.arange(len(stream))
    known = np.where(stream, times, MISSING)
    return np.r_[MISSING, np.maximum.accumulate(known)[:-1]]


def age(t, past):
    return np.where(past == MISSING, np.inf, t - past)


def log_age(values):
    return np.log1p(np.minimum(values, 120)) / np.log(121)


def age_columns(values):
    return [log_age(values), np.isinf(values)]


def previous_at(past, prior):
    return np.where(past == MISSING, MISSING, prior[np.maximum(past, 0)])


def older_playback(playback, low=2):
    before = last_before(playback)
    lag = low + 4
    return np.r_[np.full(lag, MISSING), before[:-lag]]


def listeners(t, whale):
    prior = last_before(whale)
    previous = previous_at(prior, prior)
    return prior, age(t, prior), age(prior, previous)


def risk(t, playback, whale, omitted, low=2):
    prior, own_age, own_gap = listeners(t, whale)
    newest = last_before(playback)
    e_age = age(t, newest)
    old_e_age = age(t, older_playback(playback, low))
    selected = (e_age >= low) & np.isfinite(own_gap) & ~omitted
    exposed = e_age <= low + 4
    block = t // BLOCK
    code = (
        block * 24
        + np.searchsorted([3, 7, 15], own_age, side="left") * 6
        + (own_gap >= 12) * 3
        + np.searchsorted([15, 30], old_e_age, side="left")
    )
    return selected, exposed, block, code, newest, prior


def forward_values(compute, playback, observed):
    if observed is None:
        return compute(playback)
    value = [array.copy() for array in compute(observed)]
    for start in range(BLOCK, len(playback), BLOCK):
        stop = min(start + BLOCK, len(playback))
        prefix = np.r_[observed[:start], playback[start:stop]]
        for destination, array in zip(value, compute(prefix), strict=True):
            destination[start:stop] = array[start:stop]
    return value


def summarize_risk(t, playback, whale, omitted, low=2, omit_block=None, min_blocks=2, misses=None, observed=None):
    def compute(stream):
        n = len(stream)
        return risk(t[:n], stream, whale[:n], omitted[:n], low)

    selected, exposed, block, code, newest, prior = forward_values(compute, playback, observed)
    selected &= block > 0
    if omit_block is not None:
        selected &= block != omit_block
    treatment = selected & exposed
    controls = selected & ~exposed
    count = int(code.max()) + 1
    n1 = np.bincount(code[treatment], minlength=count)
    n0 = np.bincount(code[controls], minlength=count)
    y1 = np.bincount(code[treatment & whale], minlength=count)
    y0 = np.bincount(code[controls & whale], minlength=count)
    keep = (n1 >= 2) & (n0 >= 2)
    exp_used = treatment & keep[code]
    con_used = controls & keep[code]
    numerator1, numerator0 = int(y1[keep].sum()), int(y0[keep].sum())
    total1, total0 = int(n1[keep].sum()), int(n0[keep].sum())
    contrast = 100 * (numerator1 - np.sum(n1[keep] * y0[keep] / n0[keep])) / total1 if total1 else None
    distinct_e = len(set(newest[exp_used]))
    distinct_t = len(set(prior[exp_used]))
    blocks = len(set(block[exp_used]))
    if misses is not None:
        for i in t[~(exp_used | con_used) | (exp_used & ~whale) | (con_used & whale)]:
            if omitted[i]:
                reason = "omitted clock sensitivity"
            elif block[i] == 0:
                reason = "training block"
            elif not selected[i]:
                reason = "insufficient listener history or playback too recent"
            elif not keep[code[i]]:
                reason = "lack of within-stratum support"
            else:
                reason = "exposed no start or unexposed start"
            misses.append((int(i), reason, int(exposed[i]), int(whale[i])))
    return {
        "contrast_pp": contrast, "starts": [numerator1, numerator0], "seconds": [total1, total0],
        "strata": int(sum(keep)), "broadcasts": distinct_e, "listener_intervals": distinct_t,
        "blocks": blocks, "scorable_seconds_before_matching": int(sum(selected)),
        "supported": distinct_e >= 12 and distinct_t >= 8 and numerator1 + numerator0 >= 10 and blocks >= min_blocks,
    }


def fit(features, targets):
    if not len(targets) or np.all(targets == targets[0]):
        return None
    x = np.column_stack((np.ones(len(features)), features))
    y = targets.astype(float)

    def objective(coef):
        pred = x @ coef
        loss = np.sum(np.logaddexp(0.0, pred) - y * pred) + np.dot(coef[1:], coef[1:])
        derivative = x.T @ (expit(pred) - y)
        derivative[1:] += 2 * coef[1:]
        return loss, derivative

    answer = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                      options={"ftol": 1e-13, "gtol": 1e-8})
    if not answer.success:
        raise RuntimeError(answer.message)
    return answer.x


def predict(features, coef):
    return np.clip(expit(coef[0] + features @ coef[1:]), 1e-6, 1 - 1e-6)


def logscore(predictions, outcomes):
    return np.where(outcomes, np.log(predictions), np.log1p(-predictions))


def operator_features(t, e_age, t_age, own_gap, last_reply_age):
    return np.stack([np.broadcast_to(t / 1200, np.shape(e_age)), *age_columns(e_age),
                     *age_columns(t_age), *age_columns(own_gap), *age_columns(last_reply_age),
                     (e_age >= 8) & (e_age <= 12), (t_age >= 8) & (t_age <= 12)], axis=-1)


def historical_operator(t, playback, whale):
    e_first = last_before(playback)
    t_first, t_age, t_gap = listeners(t, whale)
    reply = age(t_first, previous_at(t_first, e_first))
    return operator_features(t, age(t, e_first), t_age, t_gap, reply)


def simulated_playbacks(t, playback, whale):
    observed = historical_operator(t, playback, whale)
    prior, t_age, t_gap = listeners(t, whale)
    generator = random.Random(268935)
    probabilities = np.array([generator.random() for _ in range(NUMBER_OF_DRAWS * (len(t) - BLOCK))])
    probabilities = probabilities.reshape((NUMBER_OF_DRAWS, -1))
    schedules = np.tile(playback, (NUMBER_OF_DRAWS, 1))
    fitted_loss = [0.0, 0.0]
    simple_columns = [0, 1, 2, 9]
    for start in range(BLOCK, len(t), BLOCK):
        stop = min(start + BLOCK, len(t))
        training = slice(1, start)
        held = slice(start, stop)
        model = fit(observed[training], playback[training])
        simple = fit(observed[training][:, simple_columns], playback[training])
        if model is None or simple is None:
            raise ValueError("Operator training target has no variation")
        for i, (features, coef) in enumerate([(observed[held], model), (observed[held][:, simple_columns], simple)]):
            fitted_loss[i] -= float(sum(logscore(predict(features, coef), playback[held])))
        before = last_before(playback[:start])
        last_e = np.full(NUMBER_OF_DRAWS, np.flatnonzero(playback[:start])[-1])
        for second in range(start, stop):
            last_t = prior[second]
            if last_t == MISSING:
                reply_age = np.full(NUMBER_OF_DRAWS, np.inf)
            elif last_t < start:
                reply_age = np.full(NUMBER_OF_DRAWS, age(last_t, before[last_t]))
            else:
                reply_age = age(last_t, first_e_at_t)
            features = operator_features(second, second - last_e, np.full(NUMBER_OF_DRAWS, t_age[second]),
                                         np.full(NUMBER_OF_DRAWS, t_gap[second]), reply_age)
            event = probabilities[:, second - BLOCK] < predict(features, model)
            schedules[:, second] = event
            if whale[second]:
                first_e_at_t = last_e.copy()
            last_e[event] = second
    return schedules, fitted_loss


def diagnostics(t, playback, whale, observed=None):
    e = playback & (t >= BLOCK)
    e_age, = forward_values(lambda stream: (age(t[:len(stream)], last_before(stream)),), playback, observed)
    e_age = e_age[e]
    t_age = age(t, last_before(whale))[e]
    e_age, t_age = e_age[np.isfinite(e_age)], t_age[np.isfinite(t_age)]
    return [
        (int(sum(e)), int(sum(e))),
        (float(np.median(e_age)) if len(e_age) else None, len(e_age)),
        (float(np.median(t_age)) if len(t_age) else None, len(t_age)),
        (float(np.mean((t_age >= 8) & (t_age <= 12))) if len(t_age) else None, len(t_age)),
    ]


def envelope(observed, simulations):
    output = []
    for i, (point, available) in enumerate(observed):
        values = sorted(row[i][0] for row in simulations if row[i][0] is not None)
        n = len(values)
        bounds = [values[int(np.ceil(p * n)) - 1] for p in (0.025, 0.975)] if n >= 900 else None
        output.append({"value": point, "marks": available, "valid": n, "bounds": bounds,
                       "pass": bool(bounds and point is not None and bounds[0] <= point <= bounds[1])})
    return output


def wide_features(t, playback, whale):
    _, own_age, own_gap = listeners(t, whale)
    earlier = age(t, older_playback(playback))
    starts = np.r_[0, np.cumsum(playback)]
    count = starts[np.maximum(t - 6, 0)] - starts[np.maximum(t - 30, 0)]
    return np.column_stack([t / 1200, *age_columns(own_age), *age_columns(own_gap),
                            *age_columns(earlier), count / 24])


def fit_wide(t, playback, whale, omitted):
    features = wide_features(t, playback, whale)
    selected, exposed, *_ = risk(t, playback, whale, omitted)
    augmented = np.column_stack([features, exposed])
    fits = []
    for start in range(BLOCK, len(t), BLOCK):
        train = selected & (t < start)
        fits.append((fit(features[train], whale[train]), fit(augmented[train], whale[train])))
    return fits


def wide_score(t, playback, whale, omitted, fits, observed=None):
    def compute(stream):
        n = len(stream)
        return (wide_features(t[:n], stream, whale[:n]), *risk(t[:n], stream, whale[:n], omitted[:n])[:2])

    features, selected, exposed = forward_values(compute, playback, observed)
    augmented = np.column_stack([features, exposed])
    result = []
    for (model, extended), start in zip(fits, range(BLOCK, len(t), BLOCK), strict=True):
        block = (t >= start) & (t < start + BLOCK)
        use = selected & block
        if model is None or extended is None:
            use = np.zeros_like(use)
        forecasts = [predict(data[use], coef) if np.any(use) else np.array([])
                     for data, coef in [(features, model), (augmented, extended)]]
        targets = whale[use]
        result.append({
            "block": start // BLOCK, "seconds": int(sum(use)), "starts": int(sum(targets)),
            "excluded_seconds": int(sum(block & ~use)), "excluded_starts": int(sum(whale & block & ~use)),
            "log_score": [float(np.sum(logscore(pred, targets))) for pred in forecasts],
            "predicted_starts": [float(np.sum(pred)) for pred in forecasts],
        })
    gains = [row["log_score"][1] - row["log_score"][0] for row in result]
    return {"blocks": result, "gain": sum(gains), "seconds": sum(row["seconds"] for row in result),
            "starts": sum(row["starts"] for row in result)}


def calc(events, misses=None):
    t, e, y, skip = event_bins(events, 0)
    main = summarize_risk(t, e, y, skip, misses=misses)
    omissions = [summarize_risk(t, e, y, skip, omit_block=int(block), min_blocks=1)
                 for block in sorted(set(t // BLOCK) - {0})]
    clocks = {
        "elapsed": summarize_risk(*event_bins(events, 1)),
        "without_t33_intervals": summarize_risk(*event_bins(events, 0, omit_t33=True)),
        "without_simultaneous_outcomes": summarize_risk(t, e, y, skip | (e & y)),
        "age_3_to_7": summarize_risk(t, e, y, skip, low=3),
    }
    simulations, operator_losses = simulated_playbacks(t, e, y)
    benchmark = envelope(diagnostics(t, e, y), [diagnostics(t, schedule, y, e) for schedule in simulations])
    summaries = [summarize_risk(t, schedule, y, skip, observed=e) for schedule in simulations]
    comparisons = [row["contrast_pp"] for row in summaries if row["supported"]]
    tail = (1 + sum(value >= main["contrast_pp"] for value in comparisons)) / (1 + len(comparisons)) \
        if main["supported"] else None
    schedule_pass = all(row["pass"] for row in benchmark)
    supported_omits = [row["contrast_pp"] for row in omissions if row["supported"]]
    if not main["supported"] or not schedule_pass or len(comparisons) < 900:
        verdict = "unresolved"
    elif (tail <= .05 and main["contrast_pp"] > 0 and supported_omits and min(supported_omits) > 0
          and clocks["elapsed"]["supported"] and clocks["elapsed"]["contrast_pp"] > 0):
        verdict = "positive"
    else:
        verdict = "no positive evidence"
    fits = fit_wide(t, e, y, skip)
    wide = wide_score(t, e, y, skip, fits)
    sham = [wide_score(t, schedule, y, skip, fits, observed=e)["gain"] for schedule in simulations[:199]]
    wide["sham_worse"] = int(sum(value < wide["gain"] for value in sham))
    wide["sham_n"] = len(sham)
    wide["sham_median"] = float(np.median(sham))
    wide["gain_per_second"] = wide["gain"] / wide["seconds"] if wide["seconds"] else None
    wide["gain_per_start"] = wide["gain"] / wide["starts"] if wide["starts"] else None
    wide["calibrated_positive"] = bool(schedule_pass and wide["gain_per_start"] is not None
                                       and wide["gain_per_start"] >= .05 and wide["sham_worse"] > .95 * len(sham))
    return {
        "inventory": {
            "labels": [sum(label[0] == kind for label in events) for kind in ("E", "T")],
            "wall_bins": len(t), "bins_with_marks": [int(sum(e)), int(sum(y))],
            "same_bin": int(sum(e & y)), "clock_disagreement_over_3_seconds":
                int(sum(abs(pair[1] - pair[0]) > 3 for pair in events.values())),
            "elapsed_reversals": sum(
                events[f"{kind}{i}"][1] > events[f"{kind}{i + 1}"][1]
                for kind, count in (("E", 38), ("T", 36)) for i in range(1, count)
            ),
        },
        "primary": main, "omissions": omissions, "sensitivities": clocks,
        "schedule_diagnostics": benchmark, "operator_log_losses": operator_losses,
        "supported_simulations": len(comparisons), "primary_model_tail": tail,
        "primary_verdict": verdict, "wide": wide,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--misses", type=Path, help="Write a private tab-separated case inventory")
    args = parser.parse_args()
    misses = [] if args.misses else None
    result = calc(rows(args.pdf), misses)
    if args.misses:
        text = "second\treason\trecent_playback\tcall_mark\n"
        text += "".join(f"{t}\t{reason}\t{exposed}\t{event}\n" for t, reason, exposed, event in misses)
        args.misses.write_text(text, encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
