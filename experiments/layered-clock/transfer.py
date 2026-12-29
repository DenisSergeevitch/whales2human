"""Other-date checks with the same lag windows. Use only aggregated diagnostics."""

import json
from pathlib import Path
import math
import sys

import numpy as np
from scipy.signal import sosfiltfilt, correlate

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration import FILTER, metrics, trace
from front import earliest, local_maxima
from transfer_data import VIEW, available, digest

GROUPS = [
    ("2023-11-26", (67, 68, 69, 70, 71)),
    ("2023-11-27", (78, 79, 80, 81)),
    ("2023-11-30", (82, 83)),
    ("2023-12-01", (87,)),
    ("2023-12-28", (113, 114, 115)),
]
EXCLUDED = "2023-11-27"


def pressure(root, k, s, wide=False):
    def data(c):
        if k >= 129:
            return trace(root, f"p{k}{s}{c}")
        return np.concatenate([trace(root, f"p{k}{s}{c}_{j}") for j in range(3 if wide else 1)])

    ids = available(k, s)
    if 0 not in ids:
        raise ValueError("No Top recording for this view")
    return [sosfiltfilt(FILTER, data(c)) for c in ids]


def signal_volt(folder, k):
    return sosfiltfilt(FILTER, trace(folder, f"u{k}"))


class Search:
    def __init__(self, signals, width):
        self.y = [s[12000 : 32000 + width] for s in signals]
        self.scale = []
        for v in self.y:

            def rolling(x):
                a = np.cumsum(np.r_[0.0, x])
                return a[20000:] - a[:-20000]

            self.scale.append(np.sqrt(np.maximum(0, rolling(v * v) - rolling(v) ** 2 / 20000)))

    def __call__(self, template):
        window = template[12000:32000]
        n = window - np.mean(window)
        if not np.any(n):
            return (None, None)
        n = n / np.linalg.norm(n)

        def value(c):
            result = abs(correlate(self.y[c], n, mode="valid", method="fft"))
            return np.divide(
                result, self.scale[c], out=np.zeros_like(result), where=self.scale[c] > 0
            )

        top = value(0)
        if top.max() < 0.15:
            return (None, None)
        peaks = [local_maxima(top)] + [local_maxima(value(k)) for k in range(1, len(self.y))]
        return int(np.argmax(top)), earliest(peaks)


def inventory(extra, speaker):
    other = [signal_volt(extra, j) for j in range(129)]
    all_drives = other + [signal_volt(speaker, j) for j in range(129, 180)]
    assert len(all_drives) == 180
    return all_drives


def measure(extra, drives, wide=False):
    readings = {}
    days = {}
    by_key = {}
    for day, keys in GROUPS:
        for key in keys:
            for station in VIEW[key]:
                tag = key, station
                x = np.fromfile(extra / f"x{key}{station}.f64", dtype="<f8").reshape(2, 4)
                length = math.dist(x[0, :3], x[1, :3])
                if 0 not in available(key, station):
                    readings[tag] = length, (None, None), (None, None)
                    days[tag] = day
                    continue
                alg = Search(pressure(extra, key, station, wide), 265000 if wide else 65000)
                match = alg(drives[key])
                fake = alg(drives[(key + 1) % 129])
                readings[tag] = length, match, fake
                days[tag] = day
                if day == EXCLUDED:
                    by_key[tag] = [j for j in keys if alg(drives[j])[1] is not None]
    return readings, days, by_key


def summarize(records):
    readings, days, by_key = records
    keep = {k for k in readings if days[k] != EXCLUDED}
    labels = sorted(set(days[t] for t in keep))
    beyond = {t for t in keep if readings[t][0] / 1469.1 + 0.00095 > 0.65}

    def error(t, idx):
        length, correct, wrong = readings[t]
        if correct[idx] is not None and wrong[idx] is None:
            return (correct[idx] - 95) * 0.014691 - length

    common = {t for t in keep if all(error(t, i) is not None for i in (0, 1))}

    def stats(subset):
        return {
            name: metrics([error(t, i) for t in sorted(subset & common)])
            for i, name in enumerate(("strongest", "earliest"))
        }

    parts = {day: stats({t for t in keep if days[t] == day}) for day in labels}
    gains = sum(
        0 < item["strongest"]["n"] and item["earliest"]["rms_m"] < item["strongest"]["rms_m"]
        for item in parts.values()
    )
    totals = stats(keep)
    by_rule = {}
    for idx, key in enumerate(("strongest", "earliest")):
        by_rule[key] = dict(
            correct=sum(error(t, idx) is not None for t in keep),
            decoy=sum(readings[t][2][idx] is not None for t in keep),
        )
    misses = [(k, s) for k, s in sorted(keep - common)]
    largest = set()
    if common:
        largest.add(max(sorted(common), key=lambda t: abs(error(t, 0))))
    count = sum(entry["strongest"]["n"] > 0 for entry in parts.values())
    passed = (
        count >= 2
        and gains >= 2
        and totals["earliest"]["rms_m"] <= 0.75 * totals["strongest"]["rms_m"]
        and by_rule["strongest"]["correct"] == len(common)
        and not any(m["decoy"] for m in by_rule.values())
    )
    return dict(
        n=len(keep),
        missing_top=sum(0 not in available(i, j) for i, j in keep),
        coverage=by_rule,
        common=len(common),
        aggregate=totals,
        dates=parts,
        days_improved=gains,
        beyond650ms=len(beyond),
        far=stats(beyond),
        without_worst=stats(keep - largest),
        delete={k: stats({t for t in keep if days[t] != k}) for k in labels},
        key_control_27={str(k): [by_key[k, s] for s in VIEW[k]] for k in range(78, 82)},
        unpaired=misses,
        met=passed,
        underpowered=count < 2,
    )


def full_scan(extra, speaker, drives):
    answer = {}
    for key in (78, 79, 80, 81, 145, 162, 179):
        sites = {}
        for s in "ABCD":
            search = Search(pressure(extra if key < 129 else speaker, key, s), 65000)
            sites[s] = [i for i, t in enumerate(drives) if search(t)[1] is not None]
        answer[str(key)] = sites
        print("Catalog control", key, sites, flush=True)
    return answer


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("transfer.py EXTRA CALIBRATION EXTERNAL_JSON")
    extra, speaker, output = map(Path, sys.argv[1:])
    if output.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use output outside the checkout")
    report = {"inputs": digest(extra)}
    drives = inventory(extra, speaker)
    for w, name in [(False, "fixed"), (True, "longer")]:
        result = summarize(measure(extra, drives, w))
        print(
            name, result["coverage"], result["aggregate"], "prediction", result["met"], flush=True
        )
        report[name] = result
    report["catalog"] = full_scan(extra, speaker, drives)
    with output.open("x") as f:
        f.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
