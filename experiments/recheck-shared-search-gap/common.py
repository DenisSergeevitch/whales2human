from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
from collections import Counter
from pathlib import Path
from statistics import mean

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
from scipy.io import loadmat

PAIRS = (
    ("2014-04-29", "sw14_119a", "sw14_119b", 1870.17),
    ("2015-03-02", "sw15_061b", "sw15_061c", 3833.84),
    ("2015-03-19", "sw15_078a", "sw15_078b", 1224.22),
    ("2015-03-31", "sw15_090a", "sw15_090b", 1449.72),
    ("2015-04-01", "sw15_091a", "sw15_091b", 2011.47),
)
SHIFTS = (-43, -31, -23, -17, 17, 23, 31, 43)
HERE = Path(__file__).resolve().parent
CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FAULTS = {
    "sw14_119a": [(0, 1.2)],
    "sw14_119b": [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)],
    "sw15_061b": [(0, 1.1)],
    "sw15_078a": [(0, 1.2), (3999.1, 3999.1)],
    "sw15_078b": [(0, 1.2), (3524.0, 3527.6)],
    "sw15_090b": [(0, 1.0)],
}


class Sensor:
    def __init__(self, tag, addition, pressure, lo, hi):
        self.tag = tag
        self.addition = addition
        self.pressure = pressure
        self.bad_prefix = np.r_[0, np.cumsum(~np.isfinite(pressure) | (pressure < 20))]
        self.lo = lo
        self.hi = hi

    def covers(self, begin, end):
        lo = begin - self.addition
        hi = end - self.addition
        if self.tag == "sw15_091a":
            if lo > 6473.23:
                lo -= 11.23
                hi -= 11.23
            elif hi >= 6402:
                return False
        first, last = int(np.floor(lo * 10)), int(np.floor(hi * 10))
        if lo < self.lo or hi >= self.hi or first < 0 or last + 1 >= len(self.bad_prefix):
            return False
        if any(hi >= fault_lo - 1 and lo <= fault_hi + 1
               for fault_lo, fault_hi in FAULTS.get(self.tag, ())):
            return False
        return self.bad_prefix[last + 1] == self.bad_prefix[first]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(expected, observed, name):
    if observed != expected:
        raise ValueError(f"Unexpected input version for {name}")


def inputs(args):
    require(CLALL, sha(args.clall), "clall.txt")
    wear = args.wear.read_bytes().replace(b"\r\n", b"\n")
    require(WEAR, hashlib.sha256(wear).hexdigest(), "wear table")
    spans = {row["tag"]: row for row in csv.DictReader(io.StringIO(wear.decode()))}
    pins = dict(line.split()[::-1] for line in
                (HERE / "inputs.sha256").read_text().splitlines()
                if len(line.split()) == 2)
    additions = {tag: shift for _, a, b, seconds in PAIRS
                 for tag, shift in [(a, 0), (b, seconds)]}
    labels = {f'"{tag}"'.encode(): tag for tag in additions}
    clicks = {tag: set() for tag in additions}
    with args.clall.open("rb") as stream:
        next(stream)
        for row in stream:
            tokens = row.split()
            tag = labels.get(tokens[2])
            if tag is not None and tokens[1] != b"NA":
                seconds = float(tokens[1])
                if np.isfinite(seconds):
                    clicks[tag].add(seconds)
    sensors = {}
    for tag, addition in additions.items():
        name = f"{tag}prh10.mat"
        paths = [where / name for where in dict.fromkeys((args.s06, args.second))]
        files = [path for path in paths if path.is_file()]
        if not files:
            raise ValueError(f"Missing S06 file {name}")
        for file in files:
            require(pins[f"S06/{name}"], sha(file), name)
        mat = loadmat(files[0], squeeze_me=True, variable_names=["fs", "p"])
        if mat["fs"] != 10:
            raise ValueError(f"Expected 10 Hz for {name}")
        limits = spans[tag]
        sensors[tag] = Sensor(tag, addition, mat["p"], float(limits["on_whale_s"]) + 30,
                              float(limits["off_whale_s"]) - 30)
        clicks[tag] = np.array(sorted(clicks[tag])) + addition
    return clicks, sensors


def stretch_labels(rows):
    ordered = sorted(rows, key=lambda row: (row["date"], row["midpoint"], row["tag"]))
    previous = None
    stretch = 0
    for row in ordered:
        date, midpoint = row["date"], row["midpoint"]
        if previous is None or previous[0] != date:
            stretch = 1
        elif midpoint - previous[1] > 60:
            stretch += 1
        row["stretch"] = stretch
        previous = date, midpoint


def make_summary(data, pooled=False):
    rows, plants = data["real"], data["calibration"]
    dates = {}
    for date, first, second, _ in PAIRS:
        for tag in (first, second):
            key = f"{date}/{tag}"
            rc = [row for row in rows if row["tag"] == tag]
            pc = [row for row in plants if row["tag"] == tag]
            dates[key] = {
                "real": dict(Counter(row["status"] for row in rc)),
                "supported_stretches": len({row["stretch"] for row in rc if "flanks" in row and "stretch" in row}),
                "shift_eligible": sum(sum(x is not None for x in row.get("shifts", [])) >= 4 for row in rc),
                "real_shift_hits": sum(x is True for row in rc for x in row.get("shifts", [])),
                "real_shifts": sum(x is not None for row in rc for x in row.get("shifts", [])),
                "plant": dict(Counter(row["status"] for row in pc)),
                "plant_supported": sum("one" in row for row in pc),
                "plant_one": sum(row.get("one") is True for row in pc),
                "plant_two": sum(row.get("two") is True for row in pc),
                "plant_shift_hits": sum(x is True for row in pc for x in row.get("shifts", [])),
                "plant_shifts": sum(x is not None for row in pc for x in row.get("shifts", [])),
            }

    contrasts, shift_rates = {}, {}
    for rows_, outcome, by_date in ((rows, "status", contrasts), (plants, "one", shift_rates)):
        for row in rows_:
            shifts = [v for v in row.get("shifts", []) if v is not None]
            if len(shifts) >= 4:
                date = row["date"]
                if pooled and date == "2015-04-01":
                    date = "2015-03-31"
                value = (float(row["status"] == "bridge") - mean(shifts) if outcome == "status"
                         else mean(shifts))
                by_date.setdefault(date, []).append(value)
    date_diff = {k: mean(v) for k, v in contrasts.items()}
    paired_n = sum(map(len, contrasts.values()))
    drop = {k: mean(y for x, y in date_diff.items() if x != k)
            for k in date_diff if len(date_diff) > 1}
    labelled = [row for row in plants if "one" in row]
    calibration_dates = {row["date"] for row in labelled}
    one = sum(row["one"] for row in labelled)
    two = sum(row["two"] for row in labelled)
    shifted_n = sum(map(len, shift_rates.values()))
    shifted_plant = mean(v for values in shift_rates.values() for v in values) if shifted_n else None
    plant_ok = (len(labelled) >= 20 and len(calibration_dates) >= 2 and one / len(labelled) >= .8
                and not two and all(row["status"] == "centre_labelled" for row in labelled)
                and shifted_n * 2 >= len(labelled) and shifted_plant is not None
                and shifted_plant <= .05)
    bridges = [row for row in rows if row["status"] == "bridge"]
    bridge_stretches = {(row["date"], row["stretch"]) for row in bridges}
    bridge_dates = {date for date, _ in bridge_stretches}
    direct_ok = (len(bridges) >= 3 and len(bridge_dates) >= 2 and len(bridge_stretches) >= 2
                 and len(date_diff) >= 2 and mean(date_diff.values()) > 0 and min(drop.values()) > 0)
    if plant_ok and direct_ok:
        verdict = "supported"
    elif plant_ok and paired_n >= 20 and len(date_diff) >= 2:
        verdict = "prediction not supported"
    else:
        verdict = "unresolved"
    return {
        "by_direction": dates,
        "real": dict(Counter(row["status"] for row in rows)),
        "calibration_funnel": dict(Counter(row["status"] for row in plants)),
        "labelled_centres": len(labelled),
        "one_deleted_recovered": one, "both_deleted_recovered": two,
        "shifted_plant_samples": shifted_n, "shifted_plant_mean": shifted_plant,
        "plant_by_group_omission": {
            date: {"n": len(others), "one": sum(row["one"] for row in others),
                   "two": sum(row["two"] for row in others)}
            for date in sorted(calibration_dates)
            if (others := [row for row in labelled if row["date"] != date])
        },
        "real_shift_eligible": paired_n, "real_contrast_by_group": date_diff,
        "equal_group_real_contrast": mean(date_diff.values()) if date_diff else None,
        "real_group_omission": drop, "bridge_stretches": len(bridge_stretches),
        "calibration_usable": plant_ok, "direct_gate_passed": direct_ok,
        "verdict": verdict,
    }


def run(analyze, check=False):
    parser = argparse.ArgumentParser(description="Audit a putatively absent search click.")
    for field in ("clall", "wear", "s06", "second"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--compare" if check else "--cases", type=Path)
    args = parser.parse_args()
    dataset = analyze(*inputs(args))
    if check and args.compare:
        expected = json.loads(args.compare.read_text(encoding="utf-8"))
        for field, rows in dataset.items():
            if expected[field] != rows:
                for old, new in zip(expected[field], rows):
                    if old != new:
                        raise ValueError(f"{field} mismatch at {new['date']} {new['tag']} "
                                         f"source-rank {new['rank']}")
                raise ValueError(f"{field} record counts differ")
        print("Independent case comparison matched.")
    elif not check and args.cases:
        args.cases.write_text(json.dumps(dataset, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"original": make_summary(dataset), "pooled": make_summary(dataset, True)},
                     indent=2, allow_nan=False))
