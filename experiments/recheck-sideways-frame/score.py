"""Replay T-2532 and compare its published and corrected sensor frames."""

import argparse
import csv
from contextlib import redirect_stdout
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import io
import os
from pathlib import Path
import subprocess
import sys
import types
import json

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
ROOT = Path(__file__).resolve().parents[2]
S = 10**9
CLOCKS = (0, -5, 5)


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def original():
    """Load the inspected frozen scorer without touching sparse checkout."""
    path = "experiments/scan_neighbour.py"
    spec = types.ModuleType("scan_neighbour_at_base")
    spec.__file__ = str(ROOT / path)
    sys.modules[spec.__name__] = spec
    exec(compile(pinned(path), path, "exec"), spec.__dict__)
    return spec


def read_inputs(old, clicks_path, folder):
    pins = dict((name, digest) for digest, name in
                map(str.split, pinned("experiments/behaviour-labels/inputs.sha256").decode().splitlines()))
    wear_bytes = pinned("experiments/behaviour-labels/deployments.csv").replace(b"\r\n", b"\n")
    if sha256(wear_bytes).hexdigest() != "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee":
        raise ValueError("Wear-table checksum")
    wear = {r["tag"]: r for r in csv.DictReader(wear_bytes.decode().splitlines())}
    names = [name for a, b, _, _ in old.PAIRS for name in (a, b)]
    codes = {f'"sw15_{name}"'.encode(): name for name in names}
    marks = {name: [] for name in names}
    digest = sha256()
    with clicks_path.open("rb") as source:
        for line in source:
            digest.update(line)
            fields = line.split()
            if len(fields) == 4 and fields[2] in codes:
                marks[codes[fields[2]]].append(round(Decimal(fields[1].decode()) * S))
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Click-table checksum")
    stay_bytes = pinned("experiments/nose-axis/stays.csv")
    blob = subprocess.check_output(["git", "hash-object", "--stdin"], input=stay_bytes, cwd=ROOT)
    if blob.strip() != b"e7b6d9cfd95042b86cf9f62e65ba70e046f88e4f":
        raise ValueError("Frame-table checksum")
    corrections = {name: [] for name in names}
    for entry in csv.reader(stay_bytes.decode().splitlines()[1:]):
        tag, lo, hi, _, drift, off, *matrix = entry
        if tag[5:] in corrections and (drift == "1" or float(off) >= 20):
            if not tag.startswith("sw15_"):
                raise ValueError(tag)
            corrections[tag[5:]].append((int(lo) * 10, int(hi) * 10,
                                         np.array(matrix, dtype=float).reshape(3, 3)))
    result = {}
    for name in names:
        tag = "sw15_" + name
        path = folder / (tag + "prh10.mat")
        if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
            raise ValueError(f"MAT checksum: {path.name}")
        m = loadmat(path, variable_names=["fs", "p", "Aw", "Mw", "A", "M"], squeeze_me=True)
        if m["fs"] != 10:
            raise ValueError(f"Sample rate: {name}")
        states = np.column_stack([m[k] for k in ("p", "Aw", "Mw")]).astype(float)
        if states.shape[1] != 7 or m["A"].shape != m["M"].shape or m["A"].shape != (len(states), 3):
            raise ValueError(f"Sensor shape: {name}")
        limits = wear[tag]
        raw = old.Tag(name, np.sort(marks[name]).astype(np.int64), states,
                      (int(limits["on_whale_s"]) + 30) * S, (int(limits["off_whale_s"]) - 30) * S)
        result[name] = (raw, m["A"], m["M"], corrections[name])
    return result


def corrected(old, raw, acceleration, magnetism, stays):
    samples = raw.samples.copy()
    for start, end, matrix in stays:
        samples[start:end, 1:4] = acceleration[start:end] @ matrix.T
        samples[start:end, 4:7] = magnetism[start:end] @ matrix.T
    return old.Tag(raw.name, raw.marks, samples, raw.on, raw.off)


@dataclass(frozen=True)
class Paired:
    raw: object
    whole: object
    regions: tuple
    applies: bool

    @property
    def key(self):
        return self.raw.b, self.raw.t

    @property
    def group(self):
        return GROUP[self.raw.b[:3]]

    @property
    def crosses(self):
        return any(self.regions)


GROUP = {"061": 1, "078": 2, "090": 3, "091": 3, "100": 4}
REGIONS = ("A first", "A last", "A joint", "B first", "B last",
           "B target", "B history joint", "B target joint")


def components(a, b, u, t, data):
    regions = []
    applies = False
    for tag, end, n in ((a, u, 2), (b, t, 3)):
        starts = [tag.index(end + (j - 2) * 20 * S, end + (j - 1) * 20 * S) for j in range(n)]
        bounds = {k for lo, hi, _ in data[tag.name][3] for k in (lo, hi)}
        regions.extend(any(i < k < i + 200 for k in bounds) for i in starts)
        regions.extend(any(i + 199 < k <= j for k in bounds) for i, j in zip(starts, starts[1:]))
        applies |= any(i < hi and i + 200 > lo for i in starts
                       for lo, hi, _ in data[tag.name][3])
    return tuple(regions), applies


def reconstruct(old, data, whole, shift):
    raw = {name: entry[0] for name, entry in data.items()}
    with redirect_stdout(io.StringIO()):
        original_rows = old.records(raw, shift)
    records, missing = [], []
    pairs = {name: (other, delta) for a, b, d, _ in old.PAIRS
             for name, other, delta in ((a, b, -d), (b, a, d))}
    for row in original_rows:
        partner, centis = pairs[row.b]
        t = row.t * S
        u = t + centis * (S // 100) - (10 + shift) * S
        a, b = whole[partner], whole[row.b]
        xa, xb = old.history(a, u), old.history(b, t)
        target = old.motion(b, t)
        if xa is None or xb is None or target is None:
            missing.append((row.b, row.t))
            continue
        regions, applies = components(a, b, u, t, data)
        records.append(Paired(row, old.Row(row.b, row.t, xb + row.x[5:7] + xa, row.cue, target[0]),
                              regions, applies))
    return original_rows, records, missing


def fit(old, records, history, target):
    rows = []
    for r in records:
        a = getattr(r, history)
        b = getattr(r, target)
        rows.append(old.Row(a.b, a.t, a.x, a.cue, b.y))
    with redirect_stdout(io.StringIO()):
        *_, forecasts, errors = old.losses(rows)
    return forecasts, errors


def means(values, records):
    days = {code: [] for code in GROUP}
    for value, r in zip(values, records):
        days[r.raw.b[:3]].append(value)
    groups = {}
    for day, rows in days.items():
        if rows:
            groups.setdefault(GROUP[day], []).append(np.mean(rows, axis=0))
    if groups:
        return np.mean([np.mean(rows, axis=0) for rows in groups.values()], axis=0)
    return np.full(5, np.nan)


def snapshot(results, key, rows, losses):
    assert key not in results
    active = [i for i, r in enumerate(rows) if r.raw.cue is not None]
    result = {}
    for suffix, candidates in [
        ("active", active), ("all", list(range(len(rows)))),
        *[(day, [i for i in active if rows[i].raw.b.startswith(day)]) for day in GROUP],
        *[(f"omit {g}", [i for i in active if rows[i].group != g]) for g in range(1, 5)],
    ]:
        sample = [rows[i] for i in candidates]
        result[suffix] = (len(sample), tuple(means(losses[candidates], sample)))
    results[key] = result


def analyze(old, data, whole, reconstruct_rows=reconstruct, fit_rows=fit):
    reports, cases, coverage, by_clock = {}, {}, {}, {}
    combinations = (("raw", "raw"), ("whole", "raw"), ("raw", "whole"), ("whole", "whole"))
    for offset in CLOCKS:
        original_rows, rows, missing = reconstruct_rows(old, data, whole, offset)
        coverage[offset] = {"original": len(original_rows), "shared": len(rows), "missing": missing,
                            "days": {
                                day: {
                                    "complete": sum(r.raw.b.startswith(day) for r in rows),
                                    "active": sum(r.raw.b.startswith(day) and r.raw.cue is not None for r in rows),
                                    "active_affected": sum(r.raw.b.startswith(day) and r.raw.cue is not None and r.applies for r in rows),
                                    "active_crossing": sum(r.raw.b.startswith(day) and r.raw.cue is not None and r.crosses for r in rows),
                                    "crossing": sum(r.raw.b.startswith(day) and r.crosses for r in rows),
                                    "regions": dict(zip(REGIONS, map(int, np.sum(
                                        [r.regions for r in rows if r.raw.b.startswith(day)],
                                        axis=0, initial=0)))) if any(r.raw.b.startswith(day) for r in rows) else {},
                                    "active_mean_absolute_target_shift": float(np.mean(
                                        [abs(r.whole.y-r.raw.y) for r in rows
                                         if r.raw.b.startswith(day) and r.raw.cue is not None])),
                                } for day in GROUP
                            }}
        by_clock[offset] = {}
        for history, target in combinations:
            name = f"{history}/{target}"
            predictions, errors = fit_rows(old, rows, history, target)
            snapshot(reports, (offset, name, "all keys"), rows, errors)
            cases[offset, name] = {r.key: (list(predictions[i]), list(errors[i]),
                                           r.raw.y, r.whole.y, r.raw.cue, r.regions)
                                   for i, r in enumerate(rows)}
            if history != target:
                continue
            x = np.array([getattr(r, history).x for r in rows])
            cue = np.array([r.raw.cue for r in rows], dtype=float)
            no_prior = np.isfinite(cue) & ((x[:, 1]-x[:, 0])*cue <= 0)
            snapshot(reports, (offset, name, "no matching prior"), [r for r, flag in zip(rows, no_prior) if flag],
                     errors[no_prior])
            by_clock[offset][name] = {r.key: (r, error) for r, error in zip(rows, errors) if r.raw.cue is not None}
            mask = np.array([not r.crosses for r in rows])
            clean = [r for r, flag in zip(rows, mask) if flag]
            snapshot(reports, (offset, name, "clean evaluation"), clean, errors[mask])
            if len({r.group for r in clean}) >= 2:
                _, clean_errors = fit_rows(old, clean, history, target)
                snapshot(reports, (offset, name, "clean refit"), clean, clean_errors)
            if history == "raw":
                alternate = np.array([r.whole.y for r in rows])
                snapshot(reports, (offset, name, "alternate target with fixed forecasts"), rows,
                         (predictions - alternate[:, None])**2)
    common = set.intersection(*(set(result["raw/raw"]) for result in by_clock.values()))
    for offset, modes in by_clock.items():
        for label, entries in modes.items():
            rows, errors = zip(*(entries[key] for key in sorted(common)))
            snapshot(reports, (offset, label, "all clocks intersection"), rows, np.array(errors))
    return reports, cases, coverage


def report(reports, coverage):
    for shift, report_ in coverage.items():
        print("coverage", shift, json.dumps(report_))
    print("clock | history/target | comparison | subset | n | B | context | update | rotate | opposite | gain")
    for (offset, label, comparison), stats in reports.items():
        for subset, (n, values) in stats.items():
            if n:
                print(offset, label, comparison, subset, n,
                      *(f"{v:.8f}" for v in values), f"{values[1] - values[2]:+.8f}", sep=" | ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("s06", type=Path)
    parser.add_argument("--cases", type=Path, help="Optional path outside the worktree for the detailed audit")
    args = parser.parse_args()
    if args.cases and args.cases.resolve().is_relative_to(ROOT):
        parser.error("Case output must be outside the worktree")
    old = original()
    data = read_inputs(old, args.clicks, args.s06)
    whole = {name: corrected(old, *entry) for name, entry in data.items()}
    raw = {name: entry[0] for name, entry in data.items()}
    saved = {}
    print("raw verdicts", [old.run(raw, shift, saved) for shift in CLOCKS])
    old.diagnose(saved)
    reports, cases, coverage = analyze(old, data, whole)
    report(reports, coverage)
    if args.cases:
        details = [{"clock": clock, "mode": mode, "tag": tag, "seconds": time,
                    "prediction": p, "loss": err, "raw_target": raw_y, "whole_target": whole_y,
                    "cue": cue, "boundary_regions": regions}
                   for (clock, mode), rows in cases.items()
                   for (tag, time), (p, err, raw_y, whole_y, cue, regions) in rows.items()]
        args.cases.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
