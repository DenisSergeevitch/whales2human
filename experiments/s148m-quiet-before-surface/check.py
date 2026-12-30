"""Independently rebuild S148M landmarks and held-block Brier losses."""

import argparse
from itertools import combinations
import hashlib
from math import isclose, isfinite
from pathlib import Path
import runpy
import warnings

EXPECTED = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
NOT_PRE_SONAR = {"sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a"}


def regroup(frames):
    link = {tag: {tag} for tag in frames}
    spans = {}
    for tag, frame in frames.items():
        span = [int(x // 86400) for x in frame.Start_UTC if isfinite(x)]
        spans[tag] = (min(span), max(span))
    for a, b in combinations(frames, 2):
        near = a[:4] == b[:4] and abs(int(a[5:8]) - int(b[5:8])) <= 1
        same_utc_day = max(spans[a][0], spans[b][0]) <= min(spans[a][1], spans[b][1])
        if near or same_utc_day:
            merged = link[a] | link[b]
            for tag in merged:
                link[tag] = merged
    return {tag: min(companions) for tag, companions in link.items()}


def opportunities(frame):
    frame = frame[frame.sfromtot.notna()].copy()
    phase = frame.Session.fillna("")
    before = frame.loc[~phase.isin(["Baseline", "Tagging", "Post Tagging", ""]), "sfromtot"]
    cut = min(before, default=float("inf"))
    minute_offset = (frame.sfromtot - frame.sfromtot.min()) / 60
    frame["minute"] = minute_offset.round().astype(int)
    frame = frame[(minute_offset - frame.minute).abs() <= 0.5 / 60]
    frame = frame[~frame.minute.duplicated(keep=False)]
    frame = frame[(frame.Session == "Baseline") & (frame.sfromtot < cut)]
    frame = frame[frame.depth_first.map(isfinite) & (frame.depth_first >= 0)].sort_values("minute")
    minute = list(frame.minute)
    depth = dict(zip(minute, frame.depth_first))
    prop = dict(zip(minute, frame.RC_prop))
    for t in minute:
        if t % 5 or depth[t] < 2 or not all(i in depth for i in range(t - 10, t + 6)):
            continue
        age = 1
        while t - age in depth and depth[t - age] >= 2:
            age += 1
        if t - age not in depth:
            continue
        flags = [prop[i] for i in range(t - 10, t)]
        if not all(isfinite(value) and 0 <= value <= 60 for value in flags):
            continue
        trend = depth[t] - depth[t - 5]
        classification = (
            sum(depth[t] >= edge for edge in (20, 100, 400, 800)),
            sum(trend >= edge for edge in (-25, 25)),
            sum(age >= edge for edge in (20, 40, 60)),
            max(flags) == 0,
        )
        yield t, classification, min(depth[i] for i in range(t + 1, t + 6)) < 2


def held_loss(records):
    import numpy as np

    blocks = sorted({r[0] for r in records})
    x = np.asarray([r[1] for r in records], dtype=int)
    y = np.asarray([r[2] for r in records], dtype=int)
    labels = np.asarray([r[0] for r in records])
    out = []
    for block in blocks:
        test = labels == block
        train_x, train_y = x[~test], y[~test]
        target = y[test]
        base = (train_y.sum() + 1) / (len(train_y) + 2)
        pred = np.empty((len(target), 3))
        for i, vals in enumerate(x[test]):
            matches = (train_x == vals).cumprod(axis=1).astype(bool)
            prior = base
            for width, shrinkage in ((2, 20), (3, 20), (4, 10)):
                selected = train_y[matches[:, width - 1]]
                prior = (selected.sum() + shrinkage * prior) / (selected.size + shrinkage)
                if width >= 3:
                    pred[i, width - 2] = prior
            pred[i, 0] = base
        loss = ((pred - target[:, None]) ** 2).mean(axis=0)
        misses = ((pred < 0.5) & target[:, None].astype(bool)).sum(axis=0)
        quiet = x[test, 3] == 1
        out.append((block, len(target), target.sum(), quiet.sum(), target[quiet].sum(), loss, misses))
    return out


def check_boundary(score):
    # A submerged landmark at t=15 with a complete 10-minute click prefix,
    # one later shallow mark, and a click mark in the landmark's own minute.
    import pandas as pd

    fixture = pd.DataFrame({
        "sfromtot": [float(60 * i) for i in range(21)],
        "Start_UTC": [float(1000 + 60 * i) for i in range(21)],
        "depth_first": [1.] + [100.] * 18 + [1., 100.],
        "RC_prop": [0.] * 15 + [60.] + [0.] * 5,
        "Session": ["Baseline"] * 21,
    })
    tag = "sw16_001a"
    variants = [(True, {}), (False, {"RC_prop": 60.}), (None, {"RC_prop": float("nan")})]
    for quiet, edit in variants:
        expected = [] if quiet is None else [(15, (2, 1, 0, quiet), True)]
        # t=5 misses the depth prefix, t=10 has a complete window and no late event.
        trial = fixture.copy()
        for col, value in edit.items():
            trial.loc[7, col] = value
        obs = list(opportunities(trial))
        fields = ["Start_UTC", "sfromtot", "depth_first", "RC_prop", "Session"]
        records = {tag: [(utc, sec, d, prop / 60, phase)
                         for utc, sec, d, prop, phase in trial[fields].itertuples(index=False, name=None)]}
        other, _ = score["risk_set"](records, {tag: tag})
        late = [r for r in obs if r[0] == 15]
        assert late == expected
        assert obs == [(r.time, (*r.history, r.quiet), r.visit) for r in other]


def main():
    import numpy as np
    import rdata

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    assert hashlib.sha256(args.input.read_bytes()).hexdigest() == EXPECTED
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        data = rdata.read_rda(args.input)["mtab"]
    frames = {str(k): v for k, v in data.groupby("Tag_ID")}
    labels = regroup(frames)
    records = []
    check_rows = set()
    for tag, frame in frames.items():
        if tag in NOT_PRE_SONAR:
            continue
        for t, history, visit in opportunities(frame):
            records.append((labels[tag], history, visit))
            check_rows.add((tag, t, labels[tag], history, visit))
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    check_boundary(score)
    raw = score["read_records"](args.input)
    assert labels == score["group_tags"](raw), "block mismatch"
    rows, rejected = score["risk_set"](raw, labels)
    other = {(r.tag, r.time, r.block, (*r.history, r.quiet), r.visit) for r in rows}
    assert check_rows == other and len(rows) == len(records), "risk-set mismatch"
    reference, _ = score["run"](rows, rejected)
    rebuilt = held_loss(records)
    assert len(rebuilt) == len(reference["blocks"])
    for calc, ref in zip(rebuilt, reference["blocks"]):
        assert calc[:5] == tuple(ref[k] for k in ("block", "n", "events", "quiet", "quiet_events"))
        assert np.allclose(calc[5], np.asarray(ref["loss"], dtype=float), rtol=0, atol=1e-12)
        assert np.array_equal(calc[6], ref["misses"])
    averaged = np.asarray([v[5] for v in rebuilt]).mean(axis=0)
    assert np.allclose(averaged, np.asarray(reference["loss"], dtype=float), rtol=0, atol=1e-12)
    if len(rebuilt) >= 3:
        largest = min(rebuilt, key=lambda row: (-row[1], row[0]))[0]
        omit = held_loss([row for row in records if row[0] != largest])
        delta_omit = np.mean([v[5][1] - v[5][2] for v in omit])
        assert largest == reference["largest_block"]
        assert isclose(delta_omit, reference["largest_refit_delta"], abs_tol=1e-12, rel_tol=0)
    print(f"CHECK PASS: {len(records)} landmarks, {sum(r[2] for r in records)} visits, {len(rebuilt)} blocks")
    print(f"Brier base={averaged[0]:.8f} behavior={averaged[1]:.8f} cue={averaged[2]:.8f}")


if __name__ == "__main__":
    main()
