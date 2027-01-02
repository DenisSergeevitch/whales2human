"""Evidence at the marks. No station coordinates, identifiers or signals in the output."""

from collections import Counter
from pathlib import Path
import json
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from study import load, describe
from layer import veto
from slices import CHANNELS, RATE, SHIFTS, centres, digest, path, segments

SOS = butter(4, (2000, 20000), fs=RATE, btype="bandpass", output="sos")
CODES = ("sides", "all", "strict", "top")
LINKS = ((1, 2), (1, 3), (2, 3), (0, 1), (0, 2), (0, 3))


def slice4(root, name, letter, sample):
    p = sample - 4000
    a, i = divmod(p, RATE)
    traces = []
    for key in CHANNELS:

        def load_channel(sec, start, count):
            f = path(root, name, letter, key, sec)
            out = np.fromfile(f, dtype="<f4", count=count, offset=start * 4)
            assert len(out) == count
            return out

        n = min(8000, RATE - i)
        x = load_channel(a, i, n)
        if n < 8000:
            x = np.concatenate((x, load_channel(a + 1, 0, 8000 - n)))
        traces.append(x)
    return np.asarray(traces, dtype=np.float64)


def corr(x, y):
    """Slide y against fixed x. Use centred 500-sample windows."""
    x = x[3750:4250]
    x = x - x.mean()
    y = y[3705:4295]
    dot = np.correlate(y, x, mode="valid")

    def moving(z):
        a = np.cumsum(np.r_[0.0, z])
        return a[500:] - a[:-500]

    power = moving(y * y) - moving(y) ** 2 / 500
    ok = power > 0
    if not ok.any() or not x.any():
        return -1.0
    return float(np.max(dot[ok] / np.sqrt(power[ok] * np.dot(x, x))))


def features(window):
    if window.shape != (4, 8000):
        raise ValueError("Expected an 80 ms window on four channels")
    valid = np.all(np.isfinite(window), axis=1) & (np.ptp(window, axis=1) > 0)
    y = sosfiltfilt(SOS, np.where(valid[:, None], window, 0.0), axis=1)
    rms = np.sqrt((y.reshape(4, 160, 50) ** 2).mean(axis=2))
    inside = rms[:, 77:83].max(axis=1)
    back = np.median(np.concatenate((rms[:, :70], rms[:, 90:]), axis=1), axis=1)
    ok = valid & (back > 0)
    ratios = np.divide(inside, back, out=np.zeros(4), where=ok)
    pairs = [corr(y[i], y[j]) if ok[i] and ok[j] else -1.0 for i, j in LINKS]
    return ratios, pairs


def assess(level, rhos):
    def passing(cut):
        return tuple(
            bool(min(level[i], level[j]) >= cut and c >= 0.55) for (i, j), c in zip(LINKS, rhos)
        )

    flags = passing(3)
    return dict(
        sides=any(flags[:3]),
        all=all(flags[:3]),
        strict=any(passing(10**0.65)[:3]),
        top=any(flags[3:]),
    )


def aggregate(rows, decision):
    selected = [i for i, r in enumerate(rows) if r.parent]
    assert len(selected) == 47
    assert len({key for i in selected for key in centres(rows[i])}) == 376
    eligible = {i for i in selected if veto(rows[i].score())}
    result = {
        "n": len(selected),
        "screen": len(eligible),
        "dates": sorted(set(r.day for r in rows)),
        "by_sensor_order": "ABCD",
    }
    for delta in SHIFTS:
        reading = {}
        for channel in CODES:
            marks = [0] * 4
            complete = [0] * 4
            days = Counter()
            hits = set()
            enough = set()
            supported = set()
            both = Counter()
            for i in selected:
                r = rows[i]
                mask = [decision[key, delta][channel] for key in centres(r)]
                days[r.day] += sum(mask)
                keep = tuple(j for j in range(4) if mask[2 * j] and mask[2 * j + 1])
                for j in range(4):
                    marks[j] += sum(mask[2 * j : 2 * j + 2])
                    complete[j] += int(j in keep)
                both[len(keep)] += 1
                if len(keep) == 4:
                    hits.add(i)
                if len(keep) >= 2:
                    enough.add(i)
                    if i in eligible and veto(r.score(receivers=keep)):
                        supported.add(i)
            reading[channel] = dict(
                marks=sum(marks),
                per_buoy=marks,
                marks_by_date=[days[x] for x in result["dates"]],
                pairs_per_buoy=complete,
                histogram=[both[i] for i in range(5)],
                complete=describe(rows, hits),
                complete_veto=describe(rows, hits & eligible),
                at_least_two=len(enough),
                subset_veto=describe(rows, supported),
            )
        result[str(delta // 100)] = reading
    central = result["0"]["sides"]["complete_veto"]
    shifts = [result[str(d // 100)]["sides"]["complete_veto"]["n"] for d in SHIFTS if d]
    result["met"] = central["days"] >= 2 and max(shifts) == 0
    return result


def evidence(rows, audio):
    n, pin = digest(segments(rows), audio)
    if n != 1224:
        raise ValueError("Incomplete source")
    decisions = {}
    for row in rows:
        if row.parent:
            for name, s, j in centres(row):
                for d in SHIFTS:
                    y = slice4(audio, name, s, j + d)
                    decisions[(name, s, j), d] = assess(*features(y))
    result = aggregate(rows, decisions)
    result["chunks"] = n
    result["sha256"] = pin
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("Use python -IB acoustic.py PARENT NAVIGATION AUDIO EXTERNAL_JSON")
    parent, data, audio, out = map(Path, sys.argv[1:])
    if out.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose an output outside the checkout")
    results = evidence(load(parent, data), audio)
    with out.open("x") as file:
        file.write(json.dumps(results, indent=2, sort_keys=True) + "\n")
    for delta in SHIFTS:
        subset = results[str(delta // 100)]["sides"]
        print(
            "shift ms",
            delta // 100,
            "marks",
            subset["marks"],
            "complete",
            subset["complete"]["n"],
            "complete veto",
            subset["complete_veto"]["n"],
            "subset veto",
            subset["subset_veto"]["n"],
        )
    print("Forecast", results["met"])
