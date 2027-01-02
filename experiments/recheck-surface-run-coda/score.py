"""Reconstruct prior coda timing on the frozen T-3000 pressure clock."""
import csv
import hashlib
import io
import json
import math
import os
from collections import defaultdict
from pathlib import Path
import subprocess
import sys

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

import numpy as np
from scipy.io import loadmat

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
INVENTORY = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
COMPONENTS = (
    ("14-106",), ("14-114", "16-133"), ("14-119", "15-091", "15-097"),
    ("15-061",), ("15-078", "15-085", "15-090"), ("15-100", "16-134"),
    ("16-103",), ("16-115",),
)
GROUPS = {date: ",".join(group) for group in COMPONENTS for date in group}
MARGINS = {"1hz_1s": 1.0, "1hz_0s": 0.0, "1hz_0.1s": 0.1, "1hz_2s": 2.0,
           "native_1s": 1.0}


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:experiments/{path}"])


def digest(path, expected):
    with path.open("rb") as data:
        if hashlib.file_digest(data, "sha256").hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {path.name}")


def number(text):
    try:
        return float(text)
    except ValueError:
        return math.nan


def inputs(root):
    table = root / "retag.csv"
    digest(table, RETAG)
    archive = {}
    for panel in ("next-move", "next-move-again"):
        for line in pinned(f"{panel}/inputs.sha256").decode().splitlines():
            checksum, name = line.split()
            path = Path(name)
            if path.suffix == ".mat":
                archive[path.name[:9]] = checksum, root / path
    assert len(archive) == 23 and set(tag[2:8].replace("_", "-") for tag in archive) == GROUPS.keys()
    archive.pop("sw16_133b")
    for tag, (checksum, path) in archive.items():
        if tag == "sw15_061c" and not path.exists():
            print("Inventory-only 061c pressure absent; no corresponding S19A rows expected.")
            continue
        digest(path, checksum)
    inv = pinned("behaviour-labels/deployments.csv")
    if hashlib.sha256(inv).hexdigest() != INVENTORY:
        raise ValueError("Deployment table checksum mismatch")
    inventory = {r["tag"]: r for r in csv.DictReader(io.StringIO(inv.decode()))}
    calls = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            a, duration, focal = (number(row[key]) for key in ("TsTo", "Duration", "Focal"))
            calls[row["Tag"]].append((line, a, duration, focal))
    if "sw061c" in calls:
        raise ValueError("061c unexpectedly has local S19A rows")
    archive.pop("sw15_061c")
    return archive, inventory, calls


def pressure(path):
    mat = loadmat(path, variable_names=["fs", "p"])
    return mat["p"].ravel(), float(mat["fs"].item())


def cuts(tag, row):
    lo, hi = int(row["on_whale_s"]), int(row["off_whale_s"])
    if tag == "sw15_078c":
        hi = min(hi, 16346)
    return (lo, 6433, hi) if tag == "sw15_091a" else (lo, hi)


def issue(shallow, depth):
    deep_start = returned = last_wet = None
    peak = -math.inf
    for i, is_shallow in enumerate(shallow):
        if not is_shallow:
            if deep_start is None:
                deep_start, peak = i, depth[i]
            else:
                peak = max(peak, depth[i])
            last_wet = i
            continue
        if deep_start is not None:
            if deep_start > 60 and peak >= 200:
                returned = i
            deep_start = None
        t = i + 1
        if returned is not None and 300 <= t < len(shallow):
            age = t - returned
            if 60 <= age <= 2400 and age % 10 == 0:
                yield t, returned, last_wet + 1


def call_phase(a, dur, e, lower, upper, margin):
    if lower is None or not math.isfinite(a) or a < 0 or not math.isfinite(dur) or dur < 0:
        return "unresolved"
    if a - margin >= upper:
        return "current"
    if e + margin <= lower:
        return "earlier"
    return "unresolved"


def cue_phase(calls):
    if "current" in calls:
        return "current"
    if calls and all(item == "earlier" for item in calls):
        return "earlier"
    return "ambiguous" if calls else "unlisted"


def segment(tag, lo, hi, raw, fs, local):
    sample = np.rint(np.arange(int((len(raw)-1)/fs)) * fs).astype(int)
    depth = raw[sample]
    hi = min(hi, len(depth))
    if not np.isfinite(depth).all() or not 0 <= lo < hi:
        raise ValueError(f"Invalid pressure or attachment coverage: {tag}")
    z, depth_native = depth[lo:hi], raw[sample[lo]:sample[hi-1]+1]
    if not np.isfinite(depth_native).all():
        raise ValueError(f"Missing native pressure: {tag}")
    discontinuities = np.flatnonzero((depth_native[:-1] >= 10) & (depth_native[1:] < 10))
    shallow = z < 10
    edges = np.flatnonzero(np.diff(np.r_[False, ~shallow, False]))
    starts, stops = edges[::2], edges[1::2]
    deep_soon = {int(a) for a, b in zip(starts, stops)
                 if a > 0 and max(z[a:min(b, a + 601)]) >= 200}
    starts = [int(i) for i in starts if i > 0]
    calls = sorted((e, line, a, dur, focal == 0) for line, native_a, dur, focal in local
                   for a in [native_a - lo] for e in [a + dur] if 0 <= e < len(z))
    ends = np.asarray([c[0] for c in calls])
    date = tag[2:8].replace("_", "-")
    for t, returned, u in issue(shallow, z):
        i, j = ends.searchsorted([t-61, t-1], side="right")
        bin_calls = calls[i:j]
        native_sample = sample[lo + t - 1] - sample[lo]
        idx = discontinuities.searchsorted(native_sample, side="left") - 1
        if idx < 0:
            native = (None, None)
        else:
            prev = int(discontinuities[idx]) + sample[lo]
            native = (prev / fs - lo, (prev + 1) / fs - lo)
        by_margin = {}
        call_details = {}
        for label, align in MARGINS.items():
            lower, upper = native if label.startswith("native") else (u - 1, u)
            phases = [call_phase(a, dur, e, lower, upper, align)
                      for e, _, a, dur, _ in bin_calls]
            by_margin[label] = cue_phase(phases)
            call_details[label] = phases
        bins = None if t + 609 >= len(z) else [a for a in starts if t <= a < t + 10]
        yield {
            "group": GROUPS[date], "tag": tag, "lo": lo, "t": lo + t,
            "returned": lo + returned, "u": lo + u,
            "native": list(native),
            "cross": None if bins is None else [lo + a for a in bins],
            "deep": None if bins is None else [lo + a for a in bins if a in deep_soon],
            "calls": [line for _, line, _, _, _ in bin_calls],
            "exclusive": bool(bin_calls) and all(flag for _, _, _, _, flag in bin_calls),
            "phase": by_margin, "call_phase": call_details,
        }


def counts(rows):
    return {
        "issued": len(rows),
        "followed": sum(r["cross"] is not None for r in rows),
        "H_ticks": sum(bool(r["cross"]) for r in rows),
        "D_ticks": sum(bool(r["deep"]) for r in rows),
        "H_crossings": len({(r["tag"], r["lo"], a) for r in rows for a in r["cross"] or []}),
        "D_crossings": len({(r["tag"], r["lo"], a) for r in rows for a in r["deep"] or []}),
        "H_periods": len({period_key(r) for r in rows if r["cross"]}),
        "D_periods": len({period_key(r) for r in rows if r["deep"]}),
    }


def period_key(row):
    return row["tag"], row["lo"], row["returned"]


def comparison(rows, margin, target="cross"):
    positive = defaultdict(list)
    for row in rows:
        if row[target]:
            positive[period_key(row)].append(row)
    lost = [period for period, ticks in positive.items()
            if all(r["phase"][margin] == "earlier" for r in ticks)]
    groups = sorted({positive[p][0]["group"] for p in lost})
    return {"parent_periods": len(positive), "lost_periods": len(lost),
            "lost_groups": groups, "material": len(lost) >= 2 and len(groups) >= 2}


def report(rows):
    cues = [r for r in rows if r["calls"]]
    strata = {"all": cues, "exclusive_nonfocal": [r for r in cues if r["exclusive"]]}
    assert len({(r["tag"], r["lo"], r["t"]) for r in rows}) == len(rows)
    overview, parent = counts(rows), counts(cues)
    assert (overview["issued"], overview["followed"], parent["followed"],
            parent["H_ticks"], parent["D_ticks"]) == (7726, 7661, 255, 9, 0)
    period_frequency = defaultdict(int)
    for row in cues:
        if row["cross"]:
            period_frequency[period_key(row)] += 1
    dominant = min(period_frequency, key=lambda key: (-period_frequency[key], key))
    by_margin = {}
    for label in MARGINS:
        by_margin[label] = {}
        for name, sub in strata.items():
            current = [r for r in sub if r["phase"][label] == "current"]
            ambiguous = [r for r in sub if r["phase"][label] == "ambiguous"]
            earlier = [r for r in sub if r["phase"][label] == "earlier"]
            by_margin[label][name] = {
                "parent": counts(sub), "current": counts(current),
                "ambiguous": counts(ambiguous), "earlier_only": counts(earlier),
                "admit_ambiguous": counts(current + ambiguous),
                "H_comparison": comparison(sub, label),
                "D_comparison": comparison(sub, label, "deep"),
            }
    groups = sorted(set(GROUPS.values()))
    return {
        "overview": overview, "margins": by_margin,
        "phase_reversals": {label: counts([r for r in cues if
                             r["phase"][label] != r["phase"]["1hz_1s"]])
                            for label in MARGINS if label != "1hz_1s"},
        "exclusive_exclusions": counts([r for r in cues if not r["exclusive"]]),
        "by_group": {g: {name: comparison([r for r in sub if r["group"] == g], "1hz_1s")
                         for name, sub in strata.items()} for g in groups},
        "drop_group": {g: {name: comparison([r for r in sub if r["group"] != g], "1hz_1s")
                           for name, sub in strata.items()} for g in groups},
        "dominant_tag": dominant[0],
        "dominant_H_ticks": period_frequency[dominant],
        "drop_dominant": {name: comparison([r for r in sub if period_key(r) != dominant], "1hz_1s")
                          for name, sub in strata.items()},
    }


def main(root, output):
    output.mkdir(exist_ok=True)
    archive, inventory, calls = inputs(root)
    records = []
    for tag, (_, path) in sorted(archive.items()):
        p, fs = pressure(path)
        bounds = cuts(tag, inventory[tag])
        for lo, hi in zip(bounds, bounds[1:]):
            records.extend(segment(tag, lo, hi, p, fs, calls["sw" + tag[-4:]]))
    (output / "ticks.jsonl").write_text(
        "".join(json.dumps(row, allow_nan=False) + "\n" for row in records), encoding="utf-8")
    summary = json.dumps(report(records), indent=2, allow_nan=False) + "\n"
    (output / "summary.json").write_text(summary, encoding="utf-8")
    primary = json.loads(summary)["margins"]["1hz_1s"]
    for name, row in primary.items():
        print(name, row["H_comparison"], "H ticks",
              [row[key]["H_ticks"] for key in ("parent", "current", "ambiguous", "earlier_only")])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
