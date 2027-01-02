"""Remeasure the 48 rows in gaps.tsv on twelve original WhaleSonic channels."""

import csv
import hashlib
from itertools import product
from pathlib import Path
import sys
import numpy as np
from scipy.signal import firwin

HERE = Path(__file__).resolve().parent
NAMES = "BCD"
SIDES = ("A", "B", "C", "Top")
EARLY = (876570, 872280, 882750)
LATE = (877410, 873090, 883580)
FILE = "2023-12-28--17-08-10--01-16-10"
OFFSET = 800000


def channels(source):
    """Read one second per native channel. Relative indices below subtract OFFSET."""
    import h5py

    with h5py.File(source, "r") as root:
        assert root.attrs["recording"] == FILE and root.attrs["sample_rate_hz"] == 100000
        for site, depth in zip(NAMES, (19.1, 19.4, 9.6)):
            group = root["recorders"]["Rec-" + site]
            assert abs(float(group.attrs["array_depth_m"]) - depth) < 1e-5
            for side in SIDES:
                channel = group["channels"]["Tetra-" + side]
                assert (
                    channel.attrs["sample_rate"] == 100000 and channel.attrs["signal_unit"] == "Pa"
                )
                assert channel.attrs["start_time"] == root.attrs["start_time"]
                yield channel.name, channel[OFFSET : OFFSET + 100000].astype("<f4")


def checked(blocks):
    pins = {
        name: sha
        for sha, name in (r.split() for r in (HERE / "inputs.sha256").read_text().splitlines())
    }
    arrays = {}
    for name, x in blocks:
        assert x.shape == (100000,) and x.dtype.str == "<f4" and np.isfinite(x).all()
        assert name in pins and hashlib.sha256(x.tobytes()).hexdigest() == pins.pop(name), name
        arrays[name] = x
    assert len(arrays) == 12 and not pins
    return {
        k: [arrays[f"/recorders/Rec-{k}/channels/Tetra-{side}"] for side in SIDES] for k in NAMES
    }


def independent_extract(arr, tick, band, window, anchor):
    w = firwin(161, np.asarray(band) * 1000, pass_zero=False, fs=100000)
    # Output samples at tick−200 through tick+200, valid-filtered from
    # independent finite raw snippets. Calculate the energy of each candidate
    # centre explicitly rather than convolving the whole clip.
    y = np.stack([np.convolve(x[tick - 280 : tick + 281].astype(float), w, "valid") for x in arr])
    starts = np.arange(145, 256)
    offsets = np.arange(-(window // 2), window // 2 + 1)
    en = np.sum(y[:, starts[:, None] + offsets] ** 2, axis=-1)
    own = starts[np.argmax(en, axis=1)]
    ref = int(np.argmax(en.max(axis=1))) if anchor == "best" else 0
    pos = own[ref]
    refvec = y[ref, pos + offsets]
    shifts = np.arange(-37, 38)
    lag = []
    for i in range(4):
        if i == ref:
            lag.append(0.0)
            continue
        candidate = y[i, pos + shifts[:, None] + offsets]
        cs = (candidate @ refvec) / (np.linalg.norm(candidate, axis=1) * np.linalg.norm(refvec))
        k = int(np.argmax(cs))
        fraction = 0.0
        if 0 < k < len(cs) - 1:
            l, m, r = cs[k - 1 : k + 2]
            if 2 * m - l - r > 0:
                fraction = 0.5 * (r - l) / (2 * m - l - r)
        lag.append(float(shifts[k]) + fraction)
    return dict(own=tick - 200 + own, aligned=tick - 200 + pos + np.asarray(lag))


def marginal(deep, shallow):
    # Separate vectors: same hydrophone on early/late at each buoy, all
    # possible cross-buoy choices. Convert native sample ticks to ms.
    g = (deep[1] - deep[0]) * 0.01
    f = (shallow[1] - shallow[0]) * 0.01
    lead = (shallow[0, :, None] - deep[0, None, :]) * 0.01
    return dict(gmin=g.min(), gmax=g.max(), fmin=f.min(), fmax=f.max(), lead=lead.min())


def replay(arr):
    rows = {}
    for band, width, anchor in product(((2, 24), (3, 15), (10, 24)), (51, 81), ("best", "A")):
        label = f"{band[0]}-{band[1]}"
        obs = {
            r: [
                independent_extract(arr[r], t - OFFSET, band, width, anchor)
                for t in (EARLY[i], LATE[i])
            ]
            for i, r in enumerate(NAMES)
        }
        for mode, deep in product(("aligned", "own"), "BC"):
            u, v = [np.asarray([o[mode] for o in obs[r]]) for r in (deep, "D")]
            rows[(label, width, anchor, mode, deep + "D")] = marginal(u, v)
    with (HERE / "gaps.tsv").open() as f:
        expected = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == len(expected) == 48
    max_error = 0.0
    for r in expected:
        key = (r["band"], int(r["width"]), r["anchor"], r["mode"], r["pair"])
        obs = rows.pop(key)
        for name, val in obs.items():
            err = abs(float(r[name]) - val)
            assert err < 2e-8, (key, name, r[name], val)
            max_error = max(max_error, err)
    assert not rows
    print("12 channels, 48 rows, 240 values verified. Maximum discrepancy in ms", max_error)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Run python3 -IB measure.py path/to/recording.hdf5")
    replay(checked(channels(sys.argv[1])))
