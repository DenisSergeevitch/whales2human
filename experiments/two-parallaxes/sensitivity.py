"""T-4535 reference check (separate from the independent proof), date influence.

Requires a reviewed, pinned two-clocks tree, the software environment stated in
T-4535, and an offline replay folder. Run with -IB. Does not change the replay.
"""

import hashlib
import json
import tempfile
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_check import AXES, axis10, DAYS
from certificate import GAPS, PRIMARY, down, load_picks, lower, margin, scan, long_gap
from parallax import collect, best_grid, NEAR

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def original(path, run, data):
    # Load just the two pinned source files. Do not add the supplied directory
    # to the Python import path or use its bytecode caches.
    with tempfile.TemporaryDirectory(prefix="two clocks ") as folder:
        tmp = Path(folder).resolve()
        for file, digest in FILES.items():
            code = (path / file).read_bytes().replace(b"\r\n", b"\n")
            if hashlib.sha256(code).hexdigest() != digest:
                raise ValueError(f"Changed T-4535 source {file}")
            (tmp / file).write_bytes(code)
        saved = sys.path.copy()
        try:
            sys.path.insert(0, str(tmp))
            import layers

            assert Path(layers.__file__).resolve() == tmp / "layers.py"
            assert Path(sys.modules["verify"].__file__).resolve() == tmp / "verify.py"
        finally:
            sys.path[:] = saved
    main, extra, ticks = (
        {r["index"]: r for r in read(run / s) if r["group"] == "close"}
        for s in ("fits/main.json", "extra/readings.json", "corrected.json")
    )
    matched = 0
    for i in GAPS:
        assert extra[i]["world"] and main[i]["stable"] and extra[i]["difference"] <= 5
        for label, rows in scan(data, i, "parent"):
            vectors = (
                extra[i]["alt"] if label == "P" else main[i]["rays" if label == "B24" else "second"]
            )
            clock = extra[i]["ticks"] if label == "P" else ticks[i]["ticks"]
            for r in rows:
                j = int(r["way"] == "AB")
                n = int(r["receiver"] == 705)
                D, K = layers.coefficients(vectors, j)[n]
                # The cap at 1 is inactive here. Undo only the old slant penalty.
                h = layers.direction(vectors[2 * n + j])
                upper = layers.interval(h, 5)[1]
                factor = layers.sine(90000 - upper)[0]
                H = K + (1 - layers.M) / (layers.M * factor)
                assert 0 < H < 1 and r["R_m"] == D and r["H"] == H
                dt = clock[2 * n + j] - clock[2 * n + 1 - j]
                assert dt == r["ticks"] and margin(D * K, dt) == r["legacy_D25"]
                assert margin(D * H, dt) == r["D25"]
                matched += 1
            assert min(
                max(r["legacy_D25"] for r in rows if r["way"] == w) for w in ("AB", "BA")
            ) == layers.test(vectors, clock, late=25)
    assert matched == 24
    print(matched, "exact R,H,gap,legacy,transferred terms match T-4535 replay")


def report(i, picks, mode, base=250, line=10000):
    direct = lower(scan(picks, i, mode, line, base))
    # Use a horizontal projection enclosure for all admitted rays.
    # The 6-degree/30-degree assumption has its own 12-degree sensitivity.
    bundle = collect(
        picks,
        i,
        None,
        width=12000 if mode == "wide" else 6000,
        line=line,
        tilt=10000 if mode == "wide" else 5000,
    )
    target = best_grid(bundle)
    broad = min(margin(base * target, min(GAPS[i].values()) + 64), long_gap(i))
    return direct, broad


def shifted_azimuth(data, case, heads):
    # Same yaw within each frame. All rays remain in the same open half-plane.
    # x,y cells represent the old frame and are used only for separation within a station.
    copy = data.copy()
    for k, tags in data.items():
        i, d, w = k
        if i != case:
            continue
        delta = 100 * (AXES[i, d] - heads[d])
        assert all(0 < r.az + delta < 179999 for r in tags.values())
        copy[k] = {
            tag: replace(r, az=r.az + delta, beta=r.beta + (delta if d == 384 else -delta))
            for tag, r in tags.items()
        }
    return copy


def sensitivity(run, data):
    model = read(run / "cal.json")
    days = sorted({r["day"] for r in model})
    assert len(days) == 9
    for i in GAPS:
        print("case", i)
        for name, mode, base, line in [
            ("main", "parent", 250, 10000),
            ("short", "parent", 89, 10000),
            ("yaw15", "parent", 250, 15000),
            ("ray10", "wide", 250, 10000),
            ("combined", "wide", 250, 15000),
        ]:
            print(
                " ",
                name,
                "original readings / coupled enlarged",
                *[down(k, 5) for k in report(i, data, mode, base, line)],
            )
        folds = []
        pooled = {d: axis10(model, d, None) for d in (384, 705)}
        for date in days:
            if date == DAYS[i]:
                continue
            training = [z for z in model if z["day"] != date]
            heads = {d: axis10(training, d, DAYS[i]) for d in (384, 705)}
            assert all(abs(heads[d] - pooled[d]) <= 100 for d in heads)
            shifted = shifted_azimuth(data, i, heads)
            a, b = report(i, shifted, "parent")
            c = lower(scan(shifted, i, "project"))
            original = min(
                margin(
                    250 * best_grid(collect(shifted, i, tag)),
                    GAPS[i][NEAR[i]]
                    + shifted[i, NEAR[i], "B"][tag].shift
                    - shifted[i, NEAR[i], "A"][tag].shift,
                )
                for tag in PRIMARY
            )
            folds.append((a, c, original, b))
            print(
                "  minus",
                date,
                heads[384],
                heads[705],
                "direct projected joint-primary joint-enlarged",
                *[down(x, 4) for x in folds[-1]],
            )
        for label, col in zip(
            ("direct", "project", "joint-primary", "joint-enlarged"), zip(*folds), strict=True
        ):
            print(
                label,
                "range",
                down(min(col), 6),
                down(max(col), 6),
                "passed",
                sum(x > 15 for x in col),
            )
        if i == 9:
            trimmed = [r for r in model if not r["overlap"]]
            heads = {d: axis10(trimmed, d, DAYS[i]) for d in (384, 705)}
            assert all(abs(heads[d] - pooled[d]) <= 100 for d in heads)
            sh = shifted_azimuth(data, i, heads)
            print("without T3198, case 9 only", heads, *[down(k) for k in report(i, sh, "parent")])
        else:
            print("without T3198 this case is absent")
        assert next(
            r["hum"]
            for r in read(run / "fits/main.json")
            if r["group"] == "close" and r["index"] == i
        )
        print("without hum files this case is absent")


FILES = {
    "layers.py": "38e5b19ec9624b3f8c2d0774d463136c325f1a2c35bee06d4833353c9432ab28",
    "verify.py": "5ef63c3b92a76fa847c961ef20b9db4e864307e1e635531bc95026a96e758ffc",
}

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parent, run = map(Path, sys.argv[1:])
    data = load_picks(HERE / "lags.csv")
    original(parent, run, data)
    sensitivity(run, data)
