"""Reconstruct W02 calls, then compare the motion information clocks."""
import argparse
import ast
import csv
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import subprocess

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = "experiments/dive-events.csv"
DIALOGUES = "sperm-whale-dialogues.csv"
DIALOGUE_HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
MANIFEST_HASH = "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429"
MODELS = {
    "stale": (0, 1), "first": (2, 3), "fifth": (4, 5),
    "first_tempo": (2, 3, 6), "fifth_tempo": (4, 5, 6),
}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def verify(data, expected, name):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {name}")


def inputs(directory):
    manifest = pinned(MANIFEST)
    verify(manifest, MANIFEST_HASH, MANIFEST)
    rows = list(csv.DictReader(io.StringIO(manifest.decode())))
    if len(rows) != 45:
        raise ValueError("Unexpected manifest length")
    source = (directory / DIALOGUES).read_bytes()
    verify(source, DIALOGUE_HASH, DIALOGUES)
    calls = list(csv.DictReader(io.StringIO(source.decode("utf-8-sig"))))
    pins = dict(line.split()[::-1] for line in pinned("experiments/inputs.sha256").decode().splitlines()
                if len(line.split()) == 2 and line.split()[1].startswith("S06/"))
    pressure_config = {}
    for node in ast.parse(pinned("tools/s06.py")).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in {"FAULTS", "END"}:
                pressure_config[name] = ast.literal_eval(node.value)
    traces = {}
    for date, tag in sorted({(row["date"], row["tag"]) for row in rows}):
        full = f"sw{date[2:4]}_{tag[2:]}"
        name = f"S06/{full}prh10.mat"
        mat_bytes = (directory / name).read_bytes()
        verify(mat_bytes, pins[name], name)
        fields = loadmat(io.BytesIO(mat_bytes), squeeze_me=True, variable_names=["p", "fs"])
        raw = np.asarray(fields["p"], dtype=float)
        if float(fields["fs"]) != 10 or raw.ndim != 1:
            raise ValueError(f"Invalid pressure series: {name}")
        end = pressure_config["END"].get(full, len(raw) / 10)
        if full == "sw15_078c":
            end = min(end, 16346)
        traces[tag] = raw[:round(10 * end)], pressure_config["FAULTS"].get(full, [])
    return rows, calls, traces


def reconstruct(rows, calls, traces):
    depths = {}
    for tag, (raw, intervals) in traces.items():
        depth = raw.copy()
        for start, end in intervals:
            depth[round(10 * start):round(10 * end) + 1] = np.nan
        windows = np.lib.stride_tricks.sliding_window_view(depth, 5)
        depths[tag] = np.r_[np.full(4, np.nan), np.median(windows, axis=1)]

    accepted, rejected = [], []
    for row in rows:
        number = int(row["dialogue_row"])
        call = calls[number - 2]
        tag = row["tag"]
        depth = depths[tag]
        if call["Whale"] != "1" or call["REC"][:6] != tag or int(call["nClicks"]) < 5:
            raise ValueError(f"Unexpected attribution or click count: {number}")
        first = float(call["TsTo"])
        gaps = [float(call[f"ICI{k}"]) for k in range(1, 5)]
        if not math.isfinite(first) or first < 0 or any(not math.isfinite(g) or g <= 0 for g in gaps):
            rejected.append((number, "invalid click clock"))
            continue
        span = sum(gaps)
        fifth = first + span
        decision = math.floor(10 * fifth)
        endpoints = round(10 * (first - 1)), math.ceil(10 * first) - 1, math.ceil(10 * fifth) - 1
        lo, stop = min(endpoints) - 50, decision + 12050
        if lo < 0 or stop > len(depth) or not np.isfinite(depth[lo:stop]).all():
            rejected.append((number, "pressure coverage"))
            continue
        if depth[decision] <= 10:
            rejected.append((number, "depth at click five"))
            continue
        motion = [value for endpoint in endpoints
                  for value in (depth[endpoint], (depth[endpoint] - depth[endpoint - 50]) / 5)]
        visits = np.convolve((depth[decision:stop] <= 10).astype(int), np.ones(50, int), "valid")
        away = int(not (visits[:12000] == 50).any())
        fast = int(span < 0.5)
        if (fast, int(motion[1] >= 0.9), away) != tuple(int(row[k]) for k in ("fast", "descending", "away")):
            raise ValueError(f"Manifest decision mismatch: {number}")
        accepted.append((row["date"], number, away, [*motion, fast]))
    return accepted, rejected


def design(train, test):
    mean = train[:, :2].mean(axis=0)
    sd = train[:, :2].std(axis=0)
    sd[sd == 0] = 1

    def matrix(values):
        motion = (values[:, :2] - mean) / sd
        return np.column_stack([np.ones(len(values)), motion, values[:, 2:]])

    return matrix(train), matrix(test)


def predict(train, outcome, test):
    def objective(coef):
        logits = train @ coef
        ridge = np.r_[0, coef[1:]]
        loss = (np.logaddexp(0, logits) - outcome * logits).sum() + 0.5 * (ridge @ ridge)
        gradient = train.T @ (expit(logits) - outcome) + ridge
        return loss, gradient

    fit = minimize(objective, np.zeros(train.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-9})
    if np.max(np.abs(fit.jac)) > 1e-7:
        raise ValueError(f"Logistic optimizer did not converge: {fit.message}")
    return expit(test @ fit.x)


def evaluate(rows, fitter=predict):
    dated = np.array([row[0] for row in rows])
    outcome = np.array([row[2] for row in rows])
    features = np.array([row[3] for row in rows])
    folds = {}
    for date in sorted(set(dated)):
        keep = dated == date
        if len(set(outcome[~keep])) < 2:
            continue
        record = {"n": int(keep.sum()), "away": int(outcome[keep].sum()), "loss": {}, "miss": {}}
        for name, columns in MODELS.items():
            X = features[:, columns]
            train, test = design(X[~keep], X[keep])
            probabilities = fitter(train, outcome[~keep], test)
            record["loss"][name] = float(np.mean((probabilities - outcome[keep]) ** 2))
            numbers = [row[1] for row in rows if row[0] == date]
            record["miss"][name] = [num for num, miss in zip(numbers, (probabilities >= 0.5) != outcome[keep])
                                    if miss]
        folds[date] = record
    return folds


def average(folds):
    return {name: float(np.mean([fold["loss"][name] for fold in folds.values()])) for name in MODELS}


def gains(loss):
    return [loss["stale"] - loss["first"], loss["stale"] - loss["fifth"],
            loss["first"] - loss["first_tempo"], loss["fifth"] - loss["fifth_tempo"]]


def report(rows, rejected, manifest, fitter=predict):
    if not rows:
        return {"verdict": "UNRESOLVED", "eligible": 0, "excluded": rejected}
    folds = evaluate(rows, fitter)
    per_date = {d: gains(fold["loss"]) for d, fold in folds.items()}
    loss = average(folds)
    delta = gains(loss)
    remove_disputed = gains(average(evaluate([r for r in rows if r[1] not in {2100, 2152}], fitter)))
    deletions = {d: gains(average(evaluate([r for r in rows if r[0] != d], fitter)))
                 for d in sorted({r[0] for r in rows})}
    verdict = "UNRESOLVED"
    if len(folds) >= 5:
        if min(delta[:2]) >= 0.01 and max(delta[2:]) < 0.01:
            verdict = "TIMING_SUPPORTED"
        elif (min(delta[2:]) >= 0.01 and min(remove_disputed[2:]) > 0
              and all(sum(g[i] > 0 for g in per_date.values()) >= 4 for i in (2, 3))
              and all(min(g[2:]) > 0 for g in deletions.values())):
            verdict = "RESIDUAL_CUE_SUPPORT"
    return {"eligible": len(rows), "excluded": rejected, "verdict": verdict, "folds": folds,
            "brier": loss, "gains": delta, "gains_without_disputed": remove_disputed,
            "gains_without_date": deletions,
            "w02_disagreements": [{k: r[k] for k in ("dialogue_row", "date", "fast", "descending", "away")}
                                  for r in manifest if r["fast"] != r["descending"]]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    manifest, calls, traces = inputs(args.data)
    rows, excluded = reconstruct(manifest, calls, traces)
    print(json.dumps(report(rows, excluded, manifest), indent=2, allow_nan=False))
