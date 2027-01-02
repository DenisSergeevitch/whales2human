"""Predict a third arrival stream in a later interval, with early calibration."""

import csv, hashlib, sys, subprocess
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt, find_peaks

# Five ticks per sample represent the published clock offsets exactly.
HZ = 48000
SEC = 5 * HZ
WIDTH = SEC * 30 // 1000
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2005/dclde_2005/data/"
# Centre-to-centre distances in metres from the workshop hyd_XYZ sheet
# (ordinary three-dimensional Euclidean distances in receiver order 12,13,23).
TRIANGLES = {
    "BCE": (3866.910, 3855.887, 4704.517),
    "GHI": (3726.105, 3863.770, 4556.565),
}


def detections(r, cache):
    path = cache / r["file"]
    if not path.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "180",
                URL + r["file"],
                "-o",
                str(path),
            ],
            check=True,
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != r["sha256"]:
        raise ValueError(path)
    fs, x = wavfile.read(path)
    assert fs == HZ and x.shape == (300 * HZ,) and x.dtype == np.int16
    y = sosfiltfilt(butter(4, (2000, 15000), fs=HZ, btype="bandpass", output="sos"), x)
    power = uniform_filter1d(y * y, HZ // 1000)
    noise = np.median(power.reshape(-1, HZ), axis=1)
    hits, _ = find_peaks(power, height=np.repeat(noise * 20, HZ), distance=HZ // 50)
    offset = round((int(r["start_s"]) + float(r["add_s"])) * SEC)
    return hits * 5 + offset


def match(a, b, centre):
    # Return first-channel anchor times. One-to-one in chronological order.
    i = j = 0
    out = []
    half = WIDTH // 2
    while i < len(a) and j < len(b):
        residual = b[j] - a[i] - centre
        if residual < -half:
            j += 1
        elif residual >= half:
            i += 1
        else:
            out.append(a[i])
            i += 1
            j += 1
    return np.asarray(out, dtype=np.int64)


def fit(a, b, bound):
    d = np.subtract.outer(b, a).ravel()
    d = np.sort(d[abs(d) <= bound])
    if not len(d):
        return None
    sizes = np.searchsorted(d, d + WIDTH) - np.arange(len(d))
    return int(d[sizes.argmax()]) + WIDTH // 2


def calibrate(early, bounds):
    a, b, c = early
    ab = fit(a, b, bounds[0])
    if ab is None:
        return "no_pair", None
    chosen = match(a, b, ab)
    if len(chosen) < 6:
        return "few_pair", None
    ac = fit(chosen, c, bounds[1])
    if ac is None or len(match(chosen, c, ac)) < 6:
        return "few_triple", None
    if abs(ac - ab) > bounds[2]:
        return "baseline", None
    return "ok", (ab, ac)


def score(a, b, c, model):
    ab, ac = model
    anchors = match(a, b, ab)
    period = 27 * SEC
    counts = [
        len(match(anchors, np.sort((c + k * SEC) % period), ac)) for k in range(27)
    ]
    assert counts[0] == len(match(anchors, c, ac))
    assert max(counts) <= min(len(anchors), len(c))
    return len(anchors), counts


def minute(name, t, traces):
    bounds = [(d / 1450 + 0.010) * SEC for d in TRIANGLES[name]]

    def cut(lo, hi):
        return [
            h[(h >= (t + lo) * SEC) & (h < (t + hi) * SEC)] - (t + lo) * SEC
            for h in traces
        ]

    early = cut(0, 28)
    reason, model = calibrate(early, bounds)
    row = dict(
        array=name,
        minute=t // 60,
        decision=reason,
        n1=len(early[0]),
        n2=len(early[1]),
        n3=len(early[2]),
    )
    if model:
        late = cut(30, 57)
        support, hits = score(*late, model)
        # Post-hoc: same early three-way calibration, drop only the late
        # second-channel requirement. This comparator includes the main hits' anchors.
        a, b, c = late
        row["all_anchors"] = len(a)
        row["all_hits"] = len(match(a, c, model[1]))
        row.update(delay12_ticks=model[0], delay13_ticks=model[1], pairs=support)
        row.update({"shift" + str(k): n for k, n in enumerate(hits)})
    return row


def summary(rows):
    n = sum(r["decision"] == "ok" for r in rows)
    den = sum(r.get("pairs", 0) for r in rows)
    hits = [sum(r.get("shift" + str(k), 0) for r in rows) for k in range(27)]
    return n, len(rows) - n, den, hits[0], median(hits[1:]), max(hits[1:])


def main(cache, out):
    files = Path(__file__).with_name("recordings.csv")
    if (
        hashlib.sha256(files.read_bytes()).hexdigest()
        != "3d532c4a1adbe15a7d8dcc0ac517875b0d00fea67f535d7f16faf7a6b3ccc088"
    ):
        raise ValueError(files)
    cache.mkdir(exist_ok=True, parents=True)
    data = {k: [] for k in "BCEGHI"}
    for r in csv.DictReader(files.read_text().splitlines()):
        data[r["hydrophone"]].append(detections(r, cache))
    rows = []
    print(
        "array block_min fitted abstain late_pairs triples shifted_median shifted_max"
    )
    for name, length in [("BCE", 20), ("GHI", 25)]:
        seq = [np.concatenate(data[k]) for k in name]
        assert all(np.all(np.diff(x) > 0) for x in seq)
        abc = [minute(name, 60 * m, seq) for m in range(length)]
        rows.extend(abc)
        stats = summary(abc)
        print(name, "all", *stats)
        better = 0
        for i in range(0, length, 5):
            v = summary(abc[i : i + 5])
            print(name, i, *v)
            better += int(v[3] > v[4])
        print(
            name,
            "blocks above median",
            better,
            "passes",
            stats[2] >= 20 and stats[3] > stats[5] and better >= 2,
        )
    print(
        "post hoc: supporting minutes, all late anchors and hits without late receiver 2"
    )
    for name in TRIANGLES:
        subset = [r for r in rows if r["array"] == name]
        print(
            name,
            sum(r.get("shift0", 0) > 0 for r in subset),
            sum(r.get("all_anchors", 0) for r in subset),
            sum(r.get("all_hits", 0) for r in subset),
        )
        for i in range(0, len(subset), 5):
            omit = summary(subset[:i] + subset[i + 5 :])
            print(name, "omit block at", i, "observed / best shift", omit[3], omit[5])
    with (out / "windows.csv").open("w") as h:
        writer = csv.DictWriter(
            h,
            fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    # Exact window endpoints and a nonperiodic common train, plus an impossible third delay.
    half = WIDTH // 2
    assert len(match([half], [0], 0)) == 1 and len(match([0], [half], 0)) == 0
    a = np.array([i * 120000 + i * i * 3200 for i in range(28)])
    early = a, a + 31000, a + 72000
    check, model = calibrate(early, [100000] * 3)
    assert check == "ok"
    assert calibrate(early, [100000, 100000, 20000])[0] == "baseline"
    assert score(*early, model)[1][0] == len(a)
    assert calibrate((a, a, np.array([], dtype=int)), [100000] * 3)[0] == "few_triple"
    main(*map(Path, sys.argv[1:]))
