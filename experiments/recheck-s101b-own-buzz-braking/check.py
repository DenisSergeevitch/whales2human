"""Independently recount scored opportunities and refit both forecasts."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
from statistics import mean
import zipfile

for _setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_setting] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

HASH = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
DATE_TAGS = {
    "2005-07-18": ("sw05_199a", "sw05_199b", "sw05_199c"),
    "2017-07-01": ("sw17_182a", "sw17_182b"),
    "2017-07-05": ("sw17_186a", "sw17_186b"),
}
CLASSES = ("braking", "reversal", "other")


def num(raw):
    if raw in ("NA", ""):
        return None
    value = Decimal(raw)
    return value if value.is_finite() else None


def ticks(value):
    raw = num(value)
    return None if raw is None else int(raw.scaleb(3).to_integral_value())


def table(archive, stem, tags):
    filename = "IsojunnoMiller_2018_" + stem + ".csv"
    with archive.open(filename) as file:
        lines = (line.decode("utf-8") for line in file)
        for line, row in enumerate(csv.DictReader(lines), 2):
            if row["ind"] in tags:
                yield row["ind"], line, row


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Input digest differs from the registered archive")
    tag_date = {tag: date for date, tags in DATE_TAGS.items() for tag in tags}
    marks, by_tick = defaultdict(list), defaultdict(lambda: defaultdict(list))
    tallies = {}
    with zipfile.ZipFile(path) as archive:
        for tag, line, row in table(archive, "btab", tag_date):
            marks[tag].append((line, ticks(row["sfromtot"]), ticks(row["duration"])))
        for tag, line, row in table(archive, "ltab", tag_date):
            start = ticks(row["sfromtot"])
            if ticks(row["duration"]) == 500 and start is not None:
                by_tick[tag][start].append(
                    (line, num(row["depth"]), num(row["clickrate"]), row["filtBool1"]))
    for tag, series in marks.items():
        valid = [(line, start, start + duration) for line, start, duration in series
                 if start is not None and duration is not None and duration > 0]
        for line, start, duration in series:
            date = tag_date[tag]
            stored = tallies[date, tag, line] = {"history": "", "one_second": "", "two_seconds": "",
                                                "hist": [], "future": [], "anchor": None}
            if start is None or duration is None or duration <= 0:
                stored["history"] = "invalid mark"
                continue
            end = start + duration
            if any(source != line and left < end and right > start for source, left, right in valid):
                stored["history"] = "overlapping mark"
                continue
            rows = by_tick[tag]
            anchors = [start + offset for offset in range(min(500, max(0, duration - 499)))
                       if start + offset in rows]
            if len(anchors) != 1:
                stored["history"] = "no unique anchor"
                continue
            anchor = stored["anchor"] = anchors[0]
            owned, stop = [], ""
            for tick in range(anchor, anchor + 4000, 500):
                if not rows.get(tick) or tick + 500 > end:
                    stop = "missing full bin"
                    break
                if len(rows[tick]) > 1:
                    stop = "duplicate bin"
                    break
                owned.append(rows[tick][0])
            stored["hist"] = [row[0] for row in owned[:4]]
            if len(owned) < 4:
                stored["history"] = stop
                continue
            depths = [row[1] for row in owned[:4]]
            rates = [row[2] for row in owned[:4]]
            quality = [row[3] for row in owned[:4]]
            if None in depths:
                stored["history"] = "history depth missing"
                continue
            if any(r is None or r < 0 for r in rates):
                stored["history"] = "history rate invalid"
                continue
            if set(quality) - {"TRUE", "FALSE"}:
                stored["history"] = "history quality missing"
                continue
            early, recent = [(y - x) / Decimal("0.5") for x, y in zip(depths[::2], depths[1::2])]
            if not ((early > 0 and recent >= Decimal(".25"))
                    or (early < 0 and recent <= Decimal("-.25"))):
                stored["history"] = "motion screen"
                continue
            stored["history"] = "eligible"
            stored["future"] = [row[0] for row in owned[4:]]
            acoustic = mean(rates[2:]) - mean(rates[:2])
            stored["x"] = tuple(map(float, (mean(depths), early, recent, abs(early), abs(recent),
                                           (anchor + 2000) / 1000, (anchor + 2000 - start) / 1000,
                                           *sorted(rates), quality.count("TRUE"), acoustic)))
            if len(owned) < 6:
                stored["one_second"] = stop
            elif any(row[1] is None for row in owned[4:6]):
                stored["one_second"] = "outcome depth missing"
            else:
                stored["one_second"] = "covered"
                first = (owned[5][1] - owned[4][1]) / Decimal("0.5")
                stored["speed"] = float(abs(first))
            if len(owned) < 8:
                stored["two_seconds"] = stop
            elif any(row[1] is None for row in owned[4:8]):
                stored["two_seconds"] = "outcome depth missing"
            else:
                stored["two_seconds"] = "covered"
                direction = 1 if recent > 0 else -1
                next_pair = [first * direction, (owned[7][1] - owned[6][1]) * 2 * direction]
                labels = (min(next_pair) >= 0 and mean(next_pair) <= abs(recent) / 2,
                          all(speed <= Decimal("-.125") for speed in next_pair))
                stored["label"] = CLASSES[labels.index(True)] if any(labels) else "other"
    return tallies


def predict(training, test, response, classification):
    x, check = np.array(training), np.array(test)
    center = np.average(x, axis=0)
    scale = np.sqrt(np.average((x - center) ** 2, axis=0))
    scale[scale == 0] = 1
    x = np.insert((x - center) / scale, 0, 1, axis=1)
    check = np.insert((check - center) / scale, 0, 1, axis=1)
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0
    if not classification:
        fit = np.linalg.lstsq(np.vstack((x, penalty)), np.r_[response, np.zeros(x.shape[1])],
                              rcond=None)[0]
        return np.maximum(check @ fit, 0)
    y = np.array([[label == name for name in CLASSES] for label in response], dtype=float)

    def parts(theta):
        theta = theta.reshape(x.shape[1], 2)
        log_p = log_softmax(np.column_stack((x @ theta, np.zeros(len(x)))), axis=1)
        residual = np.exp(log_p[:, :2]) - y[:, :2]
        loss = -(y * log_p).sum() + .5 * np.sum(theta[1:] ** 2)
        grad = x.T @ residual + penalty @ theta
        return loss, grad.ravel(), np.exp(log_p[:, :2])

    def hessian(theta):
        probabilities = parts(theta)[2]
        weights = probabilities[:, :, None] * (np.eye(2) - probabilities[:, None, :])
        return (np.einsum("ni,nj,nab->iajb", x, x, weights)
                .reshape(x.shape[1] * 2, x.shape[1] * 2) + np.kron(penalty, np.eye(2)))

    answer = minimize(lambda theta: parts(theta)[:2], np.zeros(x.shape[1] * 2), jac=True,
                      hess=hessian, method="trust-exact", options={"gtol": 1e-9})
    if max(abs(parts(answer.x)[1])) > 1e-4:
        raise RuntimeError(f"Independent logistic gradient check failed: {answer.message}")
    logits = np.column_stack((check @ answer.x.reshape(x.shape[1], 2), np.zeros(len(check))))
    return np.exp(log_softmax(logits, axis=1))


def verify(rows, csv_rows):
    biggest = 0.
    summary = {}
    for key, observed in rows.items():
        if csv_rows is None:
            continue
        recorded = csv_rows[key]
        for column in ("history", "one_second", "two_seconds"):
            if observed[column] != recorded[column]:
                raise AssertionError((key, column, observed[column], recorded[column]))
        for expected, column in (("hist", "history_bins"), ("future", "future_bins")):
            if observed[expected] != json.loads(recorded[column]):
                raise AssertionError((key, column))
        expected = "" if observed["anchor"] is None else str(observed["anchor"])
        if expected != recorded["anchor_ms"] or observed.get("label", "") != recorded["label"]:
            raise AssertionError((key, "anchor or label mismatch"))

    for date in DATE_TAGS:
        summary[date] = {}
        for target in ("label", "speed"):
            categorical = target == "label"
            train = [row for key, row in rows.items() if key[0] != date and target in row]
            holdout = [(key, row) for key, row in rows.items() if key[0] == date and target in row]
            actual = [row[target] for _, row in holdout]
            scores = {"n": len(actual)}
            if categorical:
                scores["labels"] = {label: actual.count(label) for label in CLASSES}
            if not train or not holdout or (categorical and len({r[target] for r in train}) < 3):
                summary[date][target] = {**scores, "supported": False}
                continue
            targets = np.eye(3)[[CLASSES.index(label) for label in actual]] if categorical else actual
            for model, length in (("baseline", -1), ("full", None), ("reverse", None)):
                if model == "reverse" and not categorical:
                    continue
                features = [row["x"][:length] for _, row in holdout]
                if model == "reverse":
                    features = [row[:-1] + (-row[-1],) for row in features]
                probs = predict([row["x"][:length] for row in train], features,
                                [row[target] for row in train], categorical)
                if model == "reverse":
                    reversed_probabilities = probs
                elif model == "full" and categorical:
                    real_probabilities = probs
                if model == "reverse":
                    rises = [row["x"][-1] > 0 for _, row in holdout]
                    delta = (real_probabilities[:, 0] - real_probabilities[:, 1]
                             - reversed_probabilities[:, 0] + reversed_probabilities[:, 1])
                    scores["brake_minus_reverse"] = float(delta[rises].mean()) if any(rises) else None
                else:
                    errors = probs - targets
                    scores[model] = (float(np.mean(np.sum(errors ** 2, axis=1))) if categorical
                                     else float(np.mean(abs(errors))))
                if csv_rows is not None:
                    column = model if categorical else model + "_speed"
                    expected = np.array([json.loads(csv_rows[key][column]) for key, _ in holdout])
                    biggest = max(biggest, float(np.max(np.abs(probs - expected))))
            summary[date][target] = scores
    if biggest > 2e-6:
        raise AssertionError(f"Scorer and independent fits differ by {biggest:g}")
    return {"marks": len(rows), "maximum_error": biggest, "days": summary}


def pretrial(rows):
    # 2017 endpoints from the named-date UTC clock, in milliseconds.
    clocks = {"sw17_182a": 60953000, "sw17_182b": 62236000,
              "sw17_186a": 61431000, "sw17_186b": 83338000}
    limits = {"2017-07-01": (63360000, 80280000), "2017-07-05": (85200000, 101520000)}
    restricted = {}
    for key, row in rows.items():
        date, tag, _ = key
        item = restricted[key] = row.copy()
        if date not in limits or row["anchor"] is None:
            continue
        start = clocks[tag] + row["anchor"]
        first, last = limits[date]
        if start < first or start + 3000 > last:
            item.pop("speed", None)
        if start < first or start + 4000 > last:
            item.pop("label", None)
    return restricted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cases", type=Path, nargs="?", help="Optional private CSV from score.py")
    args = parser.parse_args()
    rows = extract(args.archive)
    recorded = None
    if args.cases:
        with args.cases.open(newline="", encoding="utf-8") as file:
            reader = list(csv.DictReader(file))
        recorded = {(row["date"], row["tag"], int(row["mark_line"])): row for row in reader}
        if len(recorded) != len(reader) or recorded.keys() != rows.keys():
            raise AssertionError("Scorer and independent mark lists differ")
    result = verify(rows, recorded)
    result["pretrial"] = verify(pretrial(rows), None)["days"]
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
