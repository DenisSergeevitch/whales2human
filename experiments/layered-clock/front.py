"""Exploratory timing challenge. Aggregate failure diagnostics, no geometry export."""

from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import correlate, hilbert, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from calibration import FILTER, SHORT, case, metrics, peak, trace
from calibration_data import digest
from angle import angles
from layer import Model, veto
from study import load

CASES = ("top", "real", "envelope")
PIN = "ca91d7a5e63882dc189f4f381a5a469d2302aedb3a74cd0357770441e9273070"


def local_maxima(x):
    return np.nonzero((x >= 0.15) & (x > np.r_[-1.0, x[:-1]]) & (x >= np.r_[x[1:], -1.0]))[0]


def earliest(peaks):
    for k in peaks[0]:
        if sum(np.any(abs(other - k) <= 45) for other in peaks[1:]) >= 2:
            return int(k)
    return None


def scores(u, y):
    window = u[12000:32000].copy()
    window -= np.mean(window)
    values = y[12000:97000]

    def moving(v):
        p = np.r_[0.0, np.cumsum(v)]
        return p[20000:] - p[:-20000]

    var = moving(values**2) - moving(values) ** 2 / 20000
    norm = np.sqrt(np.maximum(0, var) * np.dot(window, window))
    cc = correlate(values, window, "valid", method="fft")

    def normalize(z):
        return np.divide(abs(z), norm, out=np.zeros_like(norm), where=norm > 0)

    return normalize(cc), normalize(hilbert(cc))


def long_peaks(x, pressure):
    estimates = [scores(x, y) for y in pressure]
    top = estimates[0][0]
    best = int(np.argmax(top)) if np.max(top) >= 0.15 else None
    return best, *(earliest([local_maxima(z[m]) for z in estimates]) for m in (0, 1))


def find_short(x, y, t, radius):
    def read(z):
        res = [peak(x, y, offset, 2000, z - radius, z + radius) for offset in SHORT]
        return (
            min(a for a, _ in res) >= 0.15,
            tuple(10 * b + offset for (_, b), offset in zip(res, (0, 30000))),
        )

    passed, times = read(t)
    shifted, _ = read(t + 13700)
    return times if passed else None, shifted


def measurements(root, operation=long_peaks, short=find_short):
    assert digest(root) == (1071, PIN)
    volts = [trace(root, f"u{i}") for i in range(129, 180)]
    meta = []
    for index in (16, 33, 50):
        v = volts[index]
        meta.append(
            dict(
                file=index // 17 + 1,
                maximum=round(float(abs(v).max()), 7),
                sd=round(float(v.std()), 7),
                identical=sum(np.array_equal(u, v) for u in volts),
            )
        )
    summary = dict(
        unique=len({sha256(v.astype("<f4").tobytes()).hexdigest() for v in volts}),
        last=meta,
        other_range_sd=list(
            map(
                lambda x: round(float(x), 7),
                np.percentile([v.std() for i, v in enumerate(volts) if i % 17 != 16], [0, 100]),
            )
        ),
    )
    drive = [sosfiltfilt(FILTER, x) for x in volts]
    matrix = {}
    positions = {}
    for i, u in enumerate(drive):
        v = drive[(i // 17) * 17 + (i + 1) % 17]
        for j, s in enumerate("ABCD"):
            key = str(129 + i) + s
            sound = [sosfiltfilt(FILTER, trace(root, f"p{key}{k}")) for k in range(4)]
            pos = np.fromfile(root / f"x{key}.f64", dtype="<f8").reshape(3, 4)
            positions[i, j] = pos
            first = operation(u, sound)
            wrong = operation(v, sound)
            range_m = math.dist(pos[0, :3], pos[1, :3])
            matrix[i, j] = {}
            for label, lag, decoy in zip(CASES, first, wrong):
                for radius in (800, 100):
                    name = label + ("_tight" if radius == 100 else "")
                    record = dict(decoy=decoy is not None, lag=lag)
                    if lag is not None and decoy is None:
                        times, shift = short(u, sound[0], lag, radius)
                        record.update(
                            error=(lag - 95) * 0.014691 - range_m, times=times, sham=shift
                        )
                    matrix[i, j][name] = record
    return matrix, positions, summary


def tabulate(matrix, positions, summary):
    out = {"voltage": summary}

    def select(k):
        return {q for q in matrix if "error" in matrix[q][k]}

    old = select("top")
    desc = lambda a: metrics([matrix[q]["top"]["error"] for q in sorted(a)])
    original = set()
    for label in matrix[0, 0]:
        assigned = select(label)
        shared = old & assigned
        errors = {q: matrix[q][label]["error"] for q in sorted(assigned)}
        kept = set()
        complete = Counter()
        diagnoses = []
        for i in range(51):
            obs = [matrix[i, j][label] for j in range(4)]
            if all(x.get("sham", False) for x in obs):
                complete["shift"] += 1
            if not all(x.get("times") for x in obs):
                continue
            kept.add(i)
            p = [positions[i, j] for j in range(4)]
            t = [x["times"] for x in obs]
            why = case(p, t)[0]
            complete[why] += 1
            if why != "open":

                def status(chosen):
                    tt = [
                        (10 * x["lag"], 10 * x["lag"] + 30000) if j in chosen else x["times"]
                        for j, x in enumerate(obs)
                    ]
                    return case(p, tt)[0]

                diagnoses.append(
                    dict(
                        file=i // 17 + 1,
                        entry=i % 17 + 1,
                        why=why,
                        single=[status([j]) for j in range(4)],
                        all=status(range(4)),
                    )
                )
        if label == "top":
            original = kept
        out[label] = dict(
            assigned=len(assigned),
            complete=len(kept),
            lost=len(original - kept),
            seconds=sum(bool(x[label].get("times")) for x in matrix.values()),
            wrong=sum(o[label]["decoy"] for o in matrix.values()),
            last_hits=sum(i % 17 == 16 for i, j in assigned),
            outcomes=dict(complete),
            diagnoses=diagnoses,
            errors=metrics(list(errors.values())),
            ceiling=math.ceil(max(map(abs, errors.values()))),
            retained=len(shared),
            before_common=desc(shared),
            after_common=metrics([errors[p] for p in sorted(shared)]),
        )
    p = out["real"]
    out["met"] = (
        p["retained"] == 190
        and p["lost"] == 0
        and p["wrong"] == 0
        and p["outcomes"] == {"open": p["complete"]}
        and p["after_common"]["rms_m"] <= 0.75 * p["before_common"]["rms_m"]
    )
    largest = sorted(old, key=lambda x: -abs(matrix[x]["top"]["error"]))[:2]
    out["largest"] = []
    for pair in largest:
        z = matrix[pair]
        out["largest"].append(
            dict(
                original_m=round(z["top"]["error"], 6),
                savings_ms=[
                    (z["top"]["lag"] - z[k]["lag"]) / 100 if "error" in z[k] else None
                    for k in ("real", "envelope")
                ],
            )
        )
    return out


def stress(report, parent, nav, audio):
    rows = load(parent, nav)
    seven, all47, checks = angles(rows, audio, parent, nav)
    five = {
        i
        for i in seven
        if len(checks["primary"][i][1]) >= 2
        and all(y is False and not z for _, y, z in checks["primary"][i][1])
    }
    assert len(five) == 5
    for label in CASES:
        pos = max(2, report[label]["ceiling"])
        m = Model(position=1000 * pos)
        kept = {i for i in all47 if veto(rows[i].score(m))}
        report[label]["stress_counts"] = [pos, len(kept), len(kept & seven), len(kept & five)]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 6:
        raise SystemExit("front.py PARENT NAVIGATION AUDIO CALIBRATION EXTERNAL_JSON")
    p, n, w, s, o = map(Path, sys.argv[1:])
    if o.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use an output outside the checkout")
    r = tabulate(*measurements(s))
    assert r["top"]["assigned"] == 190 and r["top"]["complete"] == 46
    stress(r, p, n, w)
    with o.open("x") as f:
        f.write(json.dumps(r, sort_keys=True, indent=2) + "\n")
    print("Early-peak forecast", r["met"])
    for name in CASES:
        print(name, r[name]["outcomes"], r[name]["stress_counts"])
