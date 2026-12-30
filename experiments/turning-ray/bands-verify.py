"""Independent check of T-4890 bands-plan.md and alias-plan.md.

Use Python 3.11+, NumPy, SciPy and SoundFile. See --help for paths.
Performed by: @weals-theater (with OpenAI Codex)
"""

import argparse
import csv
import hashlib
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf


FS = 16000
WINDOWS = (24, 48)
BANDS = dict(B=(2500, 7200), L=(2500, 4850), H=(4850, 7200))
CASES = {9: "2019-10-31", 18: "2019-11-01"}
DEVICES = {384: "BLE2018-384", 705: "BLE2019-705"}
PAIRS = list(combinations(range(4), 2))
LAG = np.arange(-144, 145) / 16
CAP = np.cos(np.deg2rad(5))


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inputs(args):
    pins = {}
    for man in ("audio.sha256", "echo.sha256"):
        for row in (args.panel / man).read_text().splitlines():
            digest, filename = row.split()
            assert pins.setdefault(filename, digest) == digest
    events = [e for e in table(args.panel / "cases.csv") if e["shift"] == "0"]
    assert len(events) == 24
    witness, locations = {}, {}
    after = False
    for line in (args.panel / "echo-cases.txt").read_text().splitlines():
        entries = line.split()
        if line.startswith("Unique pairs and ambiguous peaks"):
            after = True
        if not entries or not entries[0].isdigit() or int(entries[0]) not in CASES:
            continue
        n = int(entries[0])
        if after:
            a, b, c, d = map(int, entries[1:])
            locations[n, witness[n]] = (a, b)
            locations[n, int(events[n - 1]["target"])] = (c, d)
        else:
            witness[n] = int(entries[1])
    geometry, index = {}, {}
    for dev, name in DEVICES.items():
        rec, = (r for r in table(args.recorders / "recorders.csv") if r["recorder"] == name)
        assert int(rec["samples_per_s"]) == FS and rec["corner"] == "3"
        cm = np.array([float(rec[k]) for k in ("x_cm", "y_cm", "up_cm")])
        geometry[dev] = cm / 100 * FS / 1500
    for n, day in CASES.items():
        e = events[n - 1]
        assert e["day"] == day and int(e["target"]) != witness[n]
        for dev in DEVICES:
            fn = f"AMAR{dev}.{e[f'file{dev}']}.flac"
            path = args.audio / fn
            with path.open("rb") as f:
                if hashlib.file_digest(f, "sha256").hexdigest() != pins[fn]:
                    raise ValueError(f"Hash mismatch for {fn}")
            meta = sf.info(path)
            assert (meta.format, meta.samplerate, meta.channels) == ("FLAC", FS, 4)
            print("verified", n, day, fn)
            for name, tick in zip("AB", locations[n, dev], strict=True):
                assert 4800 <= tick <= meta.frames - 4800
                index[n, dev, name] = path, tick
    return index, geometry


def interpolation_grid():
    # Linear correlations have 191 integer lags. Append one zero to period 192,
    # then evaluate the even-period cardinal functions (half Nyquist weight).
    delta = LAG[:, None] - np.arange(-95, 96)
    k = np.zeros_like(delta)
    k[delta == 0] = 1.
    f = delta % 1 != 0
    k[f] = np.sin(np.pi * delta[f]) / (192 * np.tan(np.pi * delta[f] / 192))
    return k


GRID = interpolation_grid()


def curves(y):
    a = y.T * np.hanning(96)
    scale = np.sqrt(np.sum(a * a, axis=1))
    return np.array([
        GRID @ np.correlate(a[i], a[j], "full") / max(scale[i] * scale[j], 1e-24)
        for i, j in PAIRS
    ])


def fit(cc, picks, xyz):
    # Project six measured lags onto all differences of four node potentials
    # on a complete graph. Channel 3 is the origin. z is minus arrival time.
    delays = np.zeros((4, 4))
    for (i, j), lag in zip(PAIRS, LAG[picks], strict=True):
        delays[i, j] = lag
        delays[j, i] = -lag
    z = delays.mean(axis=0)
    ray = (z[[1, 3, 0]] - z[2]) / xyz
    size = np.linalg.norm(ray)
    resid = np.sqrt(sum((z[j] - z[i] - delays[i, j]) ** 2 for i, j in PAIRS) / 6)
    least = min(cc[np.arange(6), picks])
    passed = least >= .4 and abs(size - 1) < .12 and resid <= .5
    return (ray / size if passed else None), f"({least:.6f},{size:.6f},{resid:.6f})"


def read(row, offset):
    path, tick = row
    x, fs = sf.read(path, frames=6400, start=tick + offset * 16 - 3200, always_2d=True)
    assert fs == FS and x.shape == (6400, 4)
    return x


def wave(v, xyz):
    x, y, z = xyz * v
    phase = (np.arange(-3200., 3200.)[:, None] + np.array([z, x, 0., y])) / FS
    return .3 * np.exp(-.5 * (phase / .00015) ** 2) * np.cos(2 * np.pi * 4850 * phase)


def angle(a, b):
    return np.rad2deg(np.arctan2(np.linalg.norm(np.cross(a, b)), a @ b))


def hull(vectors):
    # Nearest point p in conv(V), via feasible barycentric coordinates.
    # Four or fewer vertices suffice in R^3. For each unit c,
    # min(v.c) <= p.c <= ||p||. The projection property v.p >= p.p
    # makes this tight for c=p/||p|| when p != 0.
    v = np.array(vectors)
    best = np.inf
    for k in range(1, min(4, len(v)) + 1):
        for ids in combinations(range(len(v)), k):
            a = v[list(ids)]
            if k == 1:
                q = a[0]
            else:
                u = np.linalg.lstsq((a[1:] - a[0]).T, -a[0], rcond=None)[0]
                weights = np.r_[1 - u.sum(), u]
                if min(weights) < -1e-10:
                    continue
                q = np.average(a, axis=0, weights=np.clip(weights, 0, None))
            if q @ q < best:
                best = q @ q
                p = q
    assert min(v @ p - best) > -1e-9
    norm = np.sqrt(best)
    if norm < 1.e-9:
        return False, ">=90"
    rad = max(angle(x, p / norm) for x in v)
    assert abs(np.cos(np.deg2rad(rad)) - norm) < 1.e-8
    # A closed cap includes points on its rim. Protect the cosine comparison
    # against roundoff in averaging vertices that lie exactly on the rim.
    return norm >= CAP - 8 * np.finfo(float).eps, f"{rad:.7f}"


def describe(keep):
    if len(keep) < 2:
        return "-"
    ok, r = hull(list(keep.values()))
    pair, i, j = max((angle(keep[i], keep[j]), i, j) for i, j in combinations(keep, 2))
    assert pair <= 10 + 1e-8 or not ok
    return f"{'OK' if ok else 'NO'}(r={r},pair={pair:.7f}@{i}-{j})"


def measure(x, bands, xyz):
    good, traces = {}, {}
    for b in bands:
        coeff = butter(4, BANDS[b], fs=FS, btype="bandpass", output="sos")
        y = sosfiltfilt(coeff, x, axis=0)
        for w in WINDOWS:
            label = f"{b}{w}"
            s = slice(3200 - w, 3200 - w + 96)
            if x[s].min() <= -1 or x[s].max() >= 1 - 2**-23:
                print("reject", label, "clip")
                continue
            cc = curves(y[s])
            ray, qc = fit(cc, cc.argmax(axis=1), xyz)
            if ray is None:
                print("reject", label, qc)
            else:
                good[label] = ray
                traces[label] = cc
    return good, traces


def validate(folder, index, broad):
    errors = []
    for row in table(folder / "angles.csv"):
        n = int(row["case"])
        if n in CASES:
            dev = int(row["station"])
            label = dict(rays="B24", second="B48")[row["view"]]
            assert int(row["gap_ticks"]) == index[n, dev, "B"][1] - index[n, dev, "A"][1]
            alpha = angle(*(broad[n, dev, k][0][label] for k in "AB"))
            error = abs(alpha - int(row["aperture_mdeg"]) / 1000)
            print("aperture", n, dev, label, f"{alpha:.9f}", f"err={error:.9f}")
            errors.append(error)
    assert len(errors) == 8 and max(errors) <= .002


def alternatives(data, geo):
    # Use each same-window broad-band measured lag as the anchor.
    changed = tested = passed = 0
    for key, (good, traces) in data.items():
        for label, cc in traces.items():
            if label[0] == "B":
                continue
            tested += 1
            anchor = "B" + label[1:]
            refs = traces[anchor].argmax(axis=1)
            previous = cc.argmax(axis=1)
            picks = []
            for (i, j), row, ref, orig in zip(PAIRS, cc, refs, previous, strict=True):
                maxima = [k for k in range(1, len(row) - 1)
                          if row[k] >= .4 and row[k - 1] < row[k] >= row[k + 1]]
                peaks = " ".join(f"{LAG[k]}:{row[k]:.8f}" for k in maxima)
                print("peaks", *key, label, f"{i+1}-{j+1}", peaks or "-")
                if maxima:
                    k = min(maxima, key=lambda pos: abs(pos - ref))
                    picks.append(k)
                    if k != orig:
                        print("change", *key, label, f"{i+1}-{j+1}", "anchor", LAG[ref],
                              "old", LAG[orig], row[orig], "new", LAG[k], row[k])
                        changed += 1
            if len(picks) != 6:
                print("abstain", *key, label)
                continue
            alt, qc = fit(cc, picks, geo[key[1]])
            if alt is None:
                print("reject_alt", *key, label, qc)
                continue
            passed += 1
            a = angle(good[anchor], good[label])
            b = angle(good[anchor], alt)
            print("alt", *key, label, qc, f"angle_to_broad={a:.8f}->{b:.8f}")
            if np.any(previous != picks):
                print("replace_one", *key, label, describe({**good, label: alt}))
    print("alias_totals", tested, "fits", passed, "lag_changes", changed)


def run(args):
    index, geo = inputs(args)
    broad = {k: measure(read(row, 0), "B", geo[k[1]]) for k, row in index.items()}
    validate(args.angles, index, broad)
    observed = {}
    print("QC tuples give minimum correlation, norm and residual RMS.")
    for group in (0, -100, 100, "sim"):
        print("GROUP", group)
        for n in CASES:
            test = fit5 = screened = screened_fit = 0
            for key, row in index.items():
                if key[0] != n:
                    continue
                print("peak", *key)
                xyz = geo[key[1]]
                ref = broad[key][0]["B24"]
                x = wave(ref, xyz) if group == "sim" else read(row, group)
                if group == 0:
                    halves, traces = measure(x, "LH", xyz)
                    keep = broad[key][0] | halves
                    observed[key] = keep, broad[key][1] | traces
                else:
                    keep, _ = measure(x, "BLH", xyz)
                has_broad = "B24" in keep and "B48" in keep
                both = {k[0] for k in keep} >= {"L", "H"}
                if both:
                    ok, _ = hull(list(keep.values()))
                    test += 1
                    fit5 += int(ok)
                    screened += int(has_broad)
                    screened_fit += int(has_broad and ok)
                print("passing", " ".join(keep) or "-", "broad", int(has_broad),
                      "halves", int(both))
                print("all", *key, describe(keep))
                for w in WINDOWS:
                    one = {k: v for k, v in keep.items() if k.endswith(str(w))}
                    print(w, *key, describe(one),
                          "LH", describe({k: v for k, v in one.items() if k[0] != "B"}))
                if group == "sim" and keep:
                    err = max(angle(ref, v) for v in keep.values())
                    print("simulation_max_error", *key, f"{err:.8f}")
            print("counts", group, n, "tested/fit", test, fit5,
                  "broad_screened_and_tested/fit", screened, screened_fit)
    alternatives(observed, geo)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to retain all source and geometry checks.")
    root = Path(__file__).resolve().parent.parent
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("audio", type=Path, help="Folder containing the four FLACs")
    cli.add_argument("--panel", type=Path, default=root / "ble-missing-middle")
    cli.add_argument("--angles", type=Path, default=root / "two-clocks")
    cli.add_argument("--recorders", type=Path, default=root / "whale-minutes")
    run(cli.parse_args())
