"""Frozen T01 comparison of within-opening slowing and the wearer's roll."""
import argparse
import csv
import hashlib
import os
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from math import log, sqrt
from pathlib import Path
from runpy import run_path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.spatial.transform import Rotation

PARENT = Path(__file__).resolve().parents[1]
BASE = run_path(str(PARENT / "incoming" / "score.py"))
TAGS = BASE["DEV"] + BASE["LATER"]
FLAGGED = {"114b", "119b", "134a"}
D = Decimal
HALF = D(".5")
TENTH = D(".1")


@dataclass(frozen=True)
class Window:
    history: tuple
    target: float
    repeat: float


@dataclass(frozen=True)
class Case:
    call: object
    wearer: str
    cue: float
    start_index: int
    windows: dict
    shallow_pitch: bool


def sensor_slice(values, fs, start, end):
    if start < 0:
        return None
    lo, hi = int(start * fs), int(end * fs)
    if hi >= len(values) or not np.isfinite(values[lo:hi+1]).all():
        return None
    return values[lo:hi+1]


def rates(samples, twist=False):
    _, head, pitch, roll = samples.T
    axes = np.column_stack((np.cos(head) * np.cos(pitch),
                            np.sin(head) * np.cos(pitch), np.sin(pitch)))
    angle = 2 * np.arcsin(np.clip(np.linalg.norm(np.diff(axes, axis=0), axis=1) / 2, 0, 1))
    if twist:
        pose = Rotation.from_euler("ZYX", samples[:, 1:] * [1, -1, 1])
        delta = (pose[:-1].inv() * pose[1:]).as_rotvec()[:, 0]
    else:
        delta = (np.diff(roll) + np.pi) % (2 * np.pi) - np.pi
    return np.degrees(delta) * 2, np.degrees(angle) * 2


def stats(speed):
    return float(np.log1p(np.sqrt(np.mean(speed**2))))


def measure(values, fs, q, context, span, twist=False):
    previous = [int((q + HALF * k) * fs) for k in range(-16, 1)]
    next_ticks = [int((q + HALF * k) * fs) for k in range(1, 10)]
    history = values[previous]
    d, _, pitch, roll = history[-1]
    bank, forward = rates(history, twist)
    motion = [stats(rate[k:k+4]) for rate in (bank, forward) for k in range(0, 16, 4)]
    features = (d, pitch, np.sin(roll), np.cos(roll),
                d - history[-5, 0], d - history[0, 0],
                pitch - history[-5, 2], pitch - history[0, 2],
                *motion, *context, log(span))
    target = stats(rates(values[next_ticks], twist)[0])
    return Window(features, target, stats(bank[-8:]))


def blocked(marks, row, t, q):
    lo = bisect_left(marks, (t - TENTH, 0))
    hi = bisect_right(marks, (q, float("inf")))
    return any(i != row for _, i in marks[lo:hi])


def select(root):
    calls, wearers, disputed = BASE["calls_by_tag"](root, TAGS)
    cases = []
    for tag in TAGS:
        fs, values = BASE["sensors"](root, tag)
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        starts = [[c.t for c in seq if c.other == other] for other in (False, True)]
        marks = sorted((u, c.row) for c in seq
                       for u in accumulate(filter(bool, c.gaps), initial=c.t))
        ready = D("-Infinity")
        counts = Counter(rows=len(seq), excerpts=len({c.rec for c in seq}))
        for c in seq:
            t, q = c.t, c.t + 2
            first = c.gaps[:4]
            span = sum(first)
            if not c.other:
                counts["own"] += 1
                continue
            if min(first) < D(".015") or span > D("1.9"):
                counts["prefix"] += 1
                continue
            visible = marks[:bisect_right(marks, (q, float("inf")))]
            collision = blocked(marks, c.row, t, q)
            assert collision == blocked(visible + [(q + D(".0001"), -1)], c.row, t, q)
            if collision:
                counts["competition"] += 1
                continue
            history = sensor_slice(values, fs, t - 18, q)
            if history is None:
                counts["history"] += 1
                continue
            if abs(history[-1, 2]) > np.pi / 3:
                counts["pitch"] += 1
                continue
            if t < ready:
                counts["spacing"] += 1
                continue
            ready = t + 5
            cue = log(float(sum(first[2:]) / sum(first[:2])))
            sign = "positive" if cue > 0 else "negative" if cue < 0 else "zero"
            counts["issued"] += 1
            counts["issued_" + sign] += 1
            followup = sensor_slice(values, fs, q, q + D("4.5"))
            if followup is None:
                counts["lost"] += 1
                counts["lost_" + sign] += 1
                continue
            context = BASE["past"](starts, t)
            prior_starts = [role[:bisect_right(role, q)] for role in starts]
            assert context == BASE["past"](prior_starts, t)
            windows = {
                "primary": measure(values, fs, q, context, float(span)),
                "twist": measure(values, fs, q, context, float(span), twist=True),
                "before": measure(values, fs, q - 8, BASE["past"](starts, t - 8), float(span)),
            }
            for label, offset in (("earlier", -TENTH), ("later", TENTH)):
                if sensor_slice(values, fs, q + offset - 8, q + offset + D("4.5")) is not None:
                    windows[label] = measure(values, fs, q + offset, context, float(span))
            shallow_pitch = bool(np.max(np.abs(followup[:, 2])) <= np.pi / 3)
            cases.append(Case(c, wearers[tag], cue, int((q + HALF) * fs), windows, shallow_pitch))
            counts["scored"] += 1
            counts["continues_past_issue"] += sum(c.gaps) > 2
            counts["wearer_mark_in_target"] += (
                bisect_right(starts[0], q + D("4.5")) > bisect_right(starts[0], q))
            counts["disputed_wearer_in_context"] += any(
                p.row in disputed and t - 10 <= p.t < t for p in seq)
        assert counts["rows"] == sum(counts[k] for k in
                                     ("own", "prefix", "competition", "history", "pitch", "spacing", "issued"))
        assert counts["issued"] == counts["scored"] + counts["lost"]
        print(tag, dict(counts))
    return cases


def designs(cases, label):
    data = [case.windows[label] for case in cases]
    x = np.array([w.history for w in data])
    y = np.array([w.target for w in data])
    repeat = np.array([w.repeat for w in data])
    cue = np.array([case.cue for case in cases])
    return x, y, repeat, cue


def folds(cases):
    tag = np.array([case.call.tag for case in cases])
    wearer = np.array([case.wearer for case in cases])
    splits = {}
    for d in dict.fromkeys(tag):
        test = tag == d
        train = ~test
        focal = wearer[test][0]
        if focal.strip().lower() not in {"", "unk", "unknown", "nan", "0", "-1", "9999"}:
            train &= wearer != focal
        if train.any():
            splits[d] = train, test
    return splits


def predict(x, y, splits):
    p = np.full(len(y), np.nan)
    for train, test in splits.values():
        p[test] = BASE["ridge"](x, y, train, test)[0]
    return p


def mean_loss(loss, splits):
    return np.mean([loss[test].mean(axis=0) for _, test in splits.values()], axis=0)


def evaluate(cases, label="primary"):
    x, y, repeat, cue = designs(cases, label)
    splits = folds(cases)
    history = predict(x, y, splits)
    full = np.column_stack((x, cue))
    acoustic = predict(full, y, splits)
    all_rows = np.ones(len(y), dtype=bool)
    slope = BASE["ridge"](full, y, all_rows, all_rows)[1]
    predictions = np.column_stack((repeat, history, acoustic))
    loss = (predictions - y[:, None])**2
    return splits, predictions, loss, mean_loss(loss, splits), slope


def roll_null(cases, splits, observed):
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.call.tag, c.call.rec].append(i)
    indexes = [np.array(groups[key]) for key in sorted(groups)]
    x, y, _, cue = designs(cases, "primary")
    rng = np.random.default_rng(1353)
    fixed_loss = mean_loss((predict(x, y, splits) - y)**2, splits)
    tails = 0
    for _ in range(999):
        shifted = cue.copy()
        for scope in indexes:
            shifted[scope] = np.roll(cue[scope], rng.integers(len(scope)))
        updated = predict(np.column_stack((x, shifted)), y, splits)
        gain = fixed_loss - mean_loss((updated - y)**2, splits)
        tails += gain >= observed
    return tails


def show(label, cases, channel="primary"):
    _, _, _, value, slope = evaluate(cases, channel)
    print(f"{label}: {len(cases)} rows, repeat history cue",
          *(f"{v:.9f}" for v in value), f"gain={value[1]-value[2]:+.9f}", f"slope={slope:+.9f}")
    return value[1] - value[2]


def write_rows(path, cases, predictions):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("tag", "rec", "row", "wearer", "start_index", "cue", "observed",
                         "repeat", "history", "acoustic", "history_loss", "acoustic_loss",
                         *[f"x{i}" for i in range(len(cases[0].windows["primary"].history))]))
        for case, p in zip(cases, predictions):
            w = case.windows["primary"]
            writer.writerow((case.call.tag, case.call.rec, case.call.row, case.wearer,
                             case.start_index, case.cue, w.target, *p,
                             (p[1] - w.target)**2, (p[2] - w.target)**2, *w.history))


def main(root, rows, release_only=False):
    if rows.resolve().is_relative_to(PARENT.parent.resolve()):
        raise ValueError("Put the local row trace outside the public tree")
    cases = select(root)
    if release_only:
        released = set(BASE["DEV"])
        cases = [case for case in cases if case.call.tag in released]
        print("post hoc W02-release subset", ", ".join(BASE["DEV"]))
    splits, predictions, loss, overall, slope = evaluate(cases)
    write_rows(rows, cases, predictions)
    cue = np.array([c.cue for c in cases])
    support = 0
    for tag, (_, test) in splits.items():
        print(tag, int(test.sum()), int(sum(cue[test] > 0)), int(sum(cue[test] < 0)),
              *(f"{v:.9f}" for v in loss[test].mean(axis=0)),
              "cue wins", int((loss[test, 2] < loss[test, 1]).sum()))
        support += test.sum() >= 8 and (cue[test] > 0).any() and (cue[test] < 0).any()
    gain = overall[1] - overall[2]
    print("primary total", len(cases), "dates", len(splits), "supported", support,
          "repeat history cue", *(f"{v:.9f}" for v in overall),
          f"relative={gain/overall[1]:+.6%}", f"slope={slope:+.9f}",
          "cue wins", int((loss[:, 2] < loss[:, 1]).sum()))
    deletion = np.array([show(f"omit {tag}", [c for c in cases if c.call.tag != tag])
                         for tag in splits])
    print("delete-date range, jackknife SE", deletion.min(), deletion.max(),
          sqrt((len(deletion) - 1) * np.var(deletion)))
    null = roll_null(cases, splits, gain)
    print("rotation", null, "/999; add-one tail", (1 + null) / 1000)
    print("prior roll speed >= target",
          sum(w.repeat >= w.target for c in cases if (w := c.windows["primary"])))
    show("before cue", cases, "before")
    show("body-axis rotation", cases, "twist")
    show("pitch stays within 60 degrees", [c for c in cases if c.shallow_pitch])
    show("omit flagged orientations", [c for c in cases if c.call.tag not in FLAGGED])
    for label in ("earlier", "later"):
        paired = [c for c in cases if label in c.windows]
        show("paired primary " + label, paired)
        show("shift " + label, paired, label)
    print("checked S19A digest", BASE["RETAG"])
    print("checked S06 pins manifest SHA-256",
          hashlib.sha256((PARENT / "translator/sensors.sha256").read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--rows", type=Path, required=True)
    parser.add_argument("--release-only", action="store_true",
                        help="post hoc subset to the seven tags with supplied W02 cuts")
    args = parser.parse_args()
    main(args.inputs, args.rows, args.release_only)
