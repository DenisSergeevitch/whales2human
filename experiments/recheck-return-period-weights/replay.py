"""Offline replay of the T-2863 forward recipe on the frozen T-3000 subset."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import types

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.special import expit


BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
NO_PRESSURE = "sw16_133b"
NO_TABLE = "sw15_061c"
FEATURES = "age depth slope w60 w300 w5 duration maximum dry older".split()
TAG_KEYS = ["group", "date", "tag"]
PERIOD_KEYS = TAG_KEYS + ["segment", "returned"]
SCORES = ["binary", "cross", "given", "joint"]


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"])


def check(path, expected):
    with path.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
            raise ValueError(f"Digest mismatch: {path}")


def clock():
    # The pinned module contains only the reviewed pressure clock and labels.
    path = "experiments/dive-risk/risk.py"
    module = types.ModuleType("dive_risk_clock")
    exec(compile(pinned(path), f"{BASE}:{path}", "exec"), module.__dict__)
    return module


def inputs(root, table):
    check(table, RETAG_SHA)
    roster = {}
    for folder in ("next-move", "next-move-again"):
        for line in pinned(f"experiments/{folder}/inputs.sha256").decode().splitlines():
            digest, name = line.split()
            if name.endswith(".mat"):
                tag = Path(name).name[:9]
                if tag != NO_PRESSURE:
                    check(root / name, digest)
                roster[tag] = root / name
    if len(roster) != 23 or NO_PRESSURE not in roster:
        raise ValueError("Incorrect frozen input roster")
    annotations = pd.read_csv(table, usecols=["TsTo", "Duration", "Tag", "Focal", "IDN"],
                              dtype={"Focal": str})
    raw = pinned("experiments/behaviour-labels/deployments.csv")
    if hashlib.sha256(raw).hexdigest() != DEPLOY_SHA:
        raise ValueError("Deployment inventory digest mismatch")
    deployments = pd.read_csv(io.BytesIO(raw), index_col="tag")
    ids = {
        tag: set(annotations.loc[
            (annotations.Tag == "sw" + tag[-4:]) & (annotations.Focal == "1.0"), "IDN"
        ].dropna()) - {9999}
        for tag in roster
    }
    groups = {tag: tag[:8] for tag in roster}
    for tag in roster:
        for peer in roster:
            if ids[tag] & ids[peer]:
                a, b = sorted((groups[tag], groups[peer]))
                groups = {k: a if value == b else value for k, value in groups.items()}
    return roster, annotations, deployments, groups


def segments(path, tag, deployments):
    mat = loadmat(path, variable_names=["fs", "p"])
    fs = float(mat["fs"].item())
    depth = mat["p"].ravel().astype(float)
    seconds = np.arange(int((len(depth) - 1) / fs))
    depth = depth[np.rint(seconds * fs).astype(int)]
    if not np.isfinite(depth).all():
        raise ValueError(f"Nonfinite pressure: {tag}")
    lo, hi = deployments.loc[tag, ["on_whale_s", "off_whale_s"]]
    if tag == "sw15_078c":
        hi = min(hi, 16346)
    edges = [lo] + ([6433] if tag == "sw15_091a" else []) + [hi]
    for start, end in zip(edges, edges[1:]):
        yield start, depth[start:end]


def rows(clock_module, tag, group, start, depth, annotations):
    issued = np.asarray([key for key in clock_module.issue(depth) if key[0] < len(depth)])
    if not issued.size:
        return None
    t, prior_start, returned, peak, dry = issued.T
    t, returned = t.astype(int), returned.astype(int)
    ends = (annotations.TsTo.to_numpy() - start) + annotations.Duration.to_numpy()
    ends = np.sort(ends[(ends >= 0) & (ends < len(depth))])

    def count(earliest, latest):
        return (ends.searchsorted(t - latest, side="right")
                - ends.searchsorted(t - earliest, side="right"))

    def wet(window, threshold):
        totals = np.r_[0, np.cumsum(depth >= threshold)]
        return (totals[t] - totals[t - window]) / window

    # Reissue with a cut after the last input sample and compare the exact prefix.
    for i in sorted({0, len(t) // 2, len(t) - 1}):
        cut = t[i]
        prefix = np.asarray(list(clock_module.issue(depth[:cut])))
        np.testing.assert_array_equal(prefix, issued[:i + 1])
        end_prefix = ends[ends <= cut - 1]
        last_minute = np.count_nonzero(end_prefix > cut - 61)
        if last_minute != count(61, 1)[i]:
            raise ValueError("Coda prefix differs from archived features")

    h, d = clock_module.targets(depth, t)
    return pd.DataFrame(dict(
        tag=tag, date=tag[:8], group=group, segment=start, returned=returned + start,
        t=t + start, H=h, D=d, age=np.log((t - returned) / 600),
        depth=depth[t - 1] / 10, slope=(depth[t - 1] - depth[t - 31]) / 30,
        w60=wet(60, 2), w300=wet(300, 2), w5=wet(60, 5),
        duration=np.log((returned - prior_start) / 1800), maximum=peak / 500,
        dry=np.log1p(dry), older=np.minimum(10, count(301, 61)) / 10,
        cue=count(61, 1) > 0,
    ))


def fit(x, y, test):
    if len(np.unique(y)) != 2:
        raise ValueError("Both outcome classes are required within each training stage")
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 1e-6
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        p = expit(x @ beta)
        step = np.linalg.solve(x.T @ ((p * (1 - p))[:, None] * x) + penalty,
                               x.T @ (y - p) - penalty @ beta)
        beta += np.clip(step, -1, 1)
        if abs(step).max() < 1e-10:
            return expit(test @ beta)
    raise ArithmeticError("Fit did not converge")


def predictions(frame):
    x = np.c_[np.ones(len(frame)), frame[FEATURES + ["cue"]].to_numpy(float)]
    h, d = frame.H.to_numpy(), frame.D.to_numpy()
    for i, features in enumerate((x[:, :-1], x)):
        for group in sorted(frame.group.unique()):
            test = (frame.group == group).to_numpy()
            train = ~test & frame.D.notna().to_numpy()
            hit = train & (h == 1)
            frame.loc[test, f"h{i}"] = fit(features[train], h[train], features[test])
            frame.loc[test, f"r{i}"] = fit(features[hit], d[hit], features[test])
    probabilities = frame[["h0", "h1", "r0", "r1"]]
    if not ((probabilities > 0) & (probabilities < 1)).all().all():
        raise ValueError("Invalid forecast probability")


def gains(frame):
    def gain(p0, p1, y):
        return np.log2(np.where(y == 1, p1 / p0, (1 - p1) / (1 - p0)))

    frame["binary"] = gain(frame.h0 * frame.r0, frame.h1 * frame.r1, frame.D)
    frame["cross"] = gain(frame.h0, frame.h1, frame.H)
    frame["given"] = frame.H * gain(frame.r0, frame.r1, frame.D)
    frame["joint"] = frame["cross"] + frame["given"]


def aggregate(frame, by_period):
    keys = PERIOD_KEYS if by_period else TAG_KEYS
    units = frame.groupby(keys)[SCORES].mean()
    if by_period:
        units = units.groupby(level=TAG_KEYS).mean()
    return 1000 * units.groupby(level=TAG_KEYS[:2]).mean().groupby(level="group").mean()


def parent_aggregate(frame):
    return (1000 * frame.groupby(TAG_KEYS)[SCORES].mean()
            .groupby(level=[0, 1]).mean().groupby(level=0).mean())


def top_period(frame):
    weights = (
        frame.groupby(TAG_KEYS)["joint"].transform("size")
        * frame.groupby(TAG_KEYS[:2])["tag"].transform("nunique")
        * frame.groupby("group")["date"].transform("nunique")
        * frame.group.nunique()
    )
    frame = frame.assign(weight=1 / weights, contribution=1000 * frame.joint / weights)
    periods = frame.groupby(PERIOD_KEYS).agg(
        weight=("weight", "sum"), contribution=("contribution", "sum"),
        ticks=("t", "size"), cue=("cue", "sum"), H=("H", "sum"), D=("D", "sum"),
    )
    p = periods.reset_index()
    p["absolute"] = p.contribution.abs()
    top = p.sort_values(["absolute", "tag", "segment", "returned"],
                        ascending=[False, True, True, True]).iloc[0]
    retained = frame[~((frame.tag == top.tag) & (frame.segment == top.segment)
                       & (frame.returned == top.returned))]
    return top, retained, periods


def summarize(frame):
    original = aggregate(frame, False)
    period = aggregate(frame, True)
    np.testing.assert_allclose(original, parent_aggregate(frame), atol=1e-10, rtol=0)
    for scores in (original, period):
        np.testing.assert_allclose(scores.joint, scores.cross + scores.given, atol=1e-10, rtol=0)
    return {
        "tick": original.mean().round(12).to_dict(),
        "period": period.mean().round(12).to_dict(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root", required=True, type=Path)
    parser.add_argument("--retag", required=True, type=Path)
    parser.add_argument("--private-output", required=True, type=Path)
    args = parser.parse_args()
    roster, annotations, deployments, groups = inputs(args.input_root, args.retag)
    risk = clock()
    frames = []
    for tag, path in sorted(roster.items()):
        if tag in (NO_TABLE, NO_PRESSURE):
            continue
        calls = annotations[annotations.Tag == "sw" + tag[-4:]]
        for start, depth in segments(path, tag, deployments):
            frame = rows(risk, tag, groups[tag], start, depth, calls)
            if frame is not None:
                frames.append(frame)
    issued = pd.concat(frames, ignore_index=True)
    if issued.duplicated(["tag", "segment", "t"]).any():
        raise ValueError("Duplicate issued key")
    predictions(issued)
    issued[["tag", "date", "group", "segment", "t", "returned", "cue", "H", "D",
            "h0", "h1", "r0", "r1"]].to_csv(args.private_output, index=False)
    scored = issued[issued.D.notna()].copy()
    gains(scored)
    top, retained, periods = top_period(scored)
    report = summarize(scored)
    joint = report["tick"]["joint"]
    report.update(
        issued=len(issued), followed=len(scored), eligible_periods=issued.groupby(PERIOD_KEYS).ngroups,
        followed_periods=len(periods), cue_periods=int((periods.cue > 0).sum()),
        scored_tick_span=[int(periods.ticks.min()), int(periods.ticks.max())],
        cue_ticks=int(scored.cue.sum()), H=int(scored.H.sum()), D=int(scored.D.sum()),
        cue_H=int(scored.loc[scored.cue, "H"].sum()), cue_D=int(scored.loc[scored.cue, "D"].sum()),
        cut_cue=int(issued.loc[issued.D.isna(), "cue"].sum()),
        cut_no_cue=int((~issued.loc[issued.D.isna(), "cue"]).sum()),
        no_issued_tags=sorted(set(roster) - set(issued.tag) - {NO_TABLE, NO_PRESSURE}),
        roster_groups={group: sorted({tag[:8] for tag in roster if groups[tag] == group})
                       for group in sorted(set(groups.values()))},
        decision=("abstain" if joint <= 0 else
                  "pass" if report["period"]["joint"] <= joint / 2 else "fail"),
        top_period=top.drop(["segment", "returned", "absolute"]).to_dict(),
        minus_top_period=summarize(retained),
        groups={basis: aggregate(scored, by_period).round(12).to_dict(orient="index")
                for basis, by_period in [("tick", False), ("period", True)]},
        minus_group={group: summarize(scored[scored.group != group])
                     for group in sorted(scored.group.unique())},
    )
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
