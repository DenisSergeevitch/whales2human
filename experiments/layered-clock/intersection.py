"""Predeclared sensitivity intersections. No acoustic identifiers or coordinates."""

from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
from statistics import median
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from angle import angles, last_h
from audit import audit
from check_audio import independent
from layer import Model, veto
from slices import centres, digest, segments
from acoustic import slice4
from study import ALL, CHECKS, describe, load
from rival import alternatives

WORST = Model(horizon_us=15000, ear_mm=20000, late_us=25000, position=5000, pick=3000)
SURFACE = Model(surface=True, sorted_marks=True, position=5000, pick=3000)


def independent_offset(trace):
    from scipy.signal import butter, filtfilt

    b, a = butter(4, [0.04, 0.40], btype="bandpass")
    x = filtfilt(b, a, trace[1:], axis=1, padlen=27)
    amp = np.linalg.norm(x.reshape(3, 160, 50), axis=2)
    ok = []
    for row in amp:
        back = np.median([r for j, r in enumerate(row) if abs(j - 79.5) >= 10])
        i = max(range(77, 83), key=row.__getitem__)
        if back > 0 and row[i] >= 3 * back:
            ok.append(500 * i - 39750)
    return round(median(ok)) if ok else None


def checked(row, m, keep=ALL):
    result = row.score(m, keep)
    assert result == audit(row.positions, row.motion, row.times, m, keep)
    return veto(result)


def all_drops(row, m):
    return all([checked(row, m, tuple(x for x in ALL if x != j)) for j in ALL])


def screen5(r, audio):
    slots = [slice4(audio, *key) for key in centres(r)]
    values = [independent_offset(x) for x in slots]
    assert all(x is not None for x in values)
    assert values == [alternatives(x)[1] for x in slots]
    shifted = replace(
        r,
        times=[
            [z + values[2 * j + t] for j, z in enumerate(times)] for t, times in enumerate(r.times)
        ],
    )
    h = last_h(r)
    if h >= 0:
        assert checked(r, Model(horizon_us=h * 1000, ear_mm=20000))
    if h < 2000:
        assert not checked(r, Model(horizon_us=(h + 1) * 1000, ear_mm=20000))
    flags = {k: checked(r, m) for k, m in CHECKS.items()}
    flags.update(
        surface_wide=checked(r, SURFACE),
        every_drop=all_drops(r, Model()),
        side_time=checked(shifted, Model()),
        joint=checked(r, WORST),
        joint_every_drop=all_drops(r, WORST) and checked(r, WORST),
    )
    flags["all_sides"] = all(independent(x)[0]["all"] for x in slots)
    flags["high_level"] = all(independent(x)[0]["strict"] for x in slots)
    flags["last_ms"] = h
    return flags


def run(rows, parent, data, audio):
    seven, all47, check = angles(rows, audio, parent, data)
    pattern = Counter()
    selected = {}
    for i in sorted(all47):
        r = rows[i]
        stations = check["primary"][i][1]
        angle_class = (
            "contradiction"
            if any(y or z for _, y, z in stations)
            else "sparse"
            if len(stations) < 2 or any(y is None for _, y, _ in stations)
            else "compatible"
        )
        evidence = [independent(slice4(audio, *key))[0]["sides"] for key in centres(r)]
        n = sum(a and b for a, b in zip(evidence[::2], evidence[1::2]))
        blocked = veto(r.score())
        assert (n == 4 and blocked) == (i in seven)
        pattern[(blocked, n, angle_class)] += 1
        if i in seven and angle_class == "compatible":
            selected[i] = screen5(r, audio)
    assert len(selected) == 5
    keys = sorted(next(iter(selected.values())).keys())
    stats = {
        k: describe(rows, {i for i, x in selected.items() if x[k]}) for k in keys if k != "last_ms"
    }
    return dict(
        summary=stats,
        five=sorted(selected.values(), key=lambda x: x["last_ms"]),
        all47=[
            dict(timing=b, receivers=n, angle=a, count=m)
            for (b, n, a), m in sorted(pattern.items())
        ],
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("intersection.py PARENT NAVIGATION AUDIO EXTERNAL_JSON")
    p, n, w, o = map(Path, sys.argv[1:])
    if o.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Use an output outside the checkout")
    rows = load(p, n)
    assert digest(segments(rows), w) == (
        1224,
        "3da3b72c3540686d69b9f74eb9077e0296ee5e1aa0e11492c43bf01cfbfb462c",
    )
    result = run(rows, p, n, w)
    with o.open("x") as f:
        f.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print({k: v["n"] for k, v in result["summary"].items()})
