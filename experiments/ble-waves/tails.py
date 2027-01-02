"""Extract per-minute tail summaries without weather information."""

import csv, hashlib, importlib.util, sys
from itertools import groupby
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

root = Path(sys.argv[1])
code = root / "regroup.py"
if (
    hashlib.sha256(code.read_bytes()).hexdigest()
    != "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
):
    raise ValueError(code)
spec = importlib.util.spec_from_file_location("regroup", code)
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
mod = g.original(root)
cases = g.cases(root)
pins = {v: k for k, v in (s.split() for s in (root / "noaa.sha256").read_text().splitlines())}
sos = butter(4, [2000, 7500], btype="bandpass", fs=16000, output="sos")


def score(x, power, t):
    pos = np.rint(t * 16000).astype(int)
    ready = pos[(pos >= 32) & (pos + 32 < len(power))]
    peak = ready - 32 + np.argmax(power[ready[:, None] + np.arange(-32, 33)], axis=1)
    p = peak[(peak >= 160) & (peak + 160 < len(power))]
    clean = np.max(np.abs(x[p[:, None] + np.arange(-160, 161)]), axis=(1, 2)) < 0.999
    p = p[clean]

    def mean(i, j):
        return power[p[:, None] + np.arange(i, j)].mean(axis=1)

    noise = mean(-144, -48)
    core = mean(-8, 8) - noise
    ok = core > 0
    ratio = (mean(24, 128) - noise)[ok] / core[ok]
    return [
        len(pos),
        len(pos) - len(clean),
        int(sum(~clean)),
        int(sum(~ok)),
        len(ratio),
        round(float(np.median(ratio)), 10) if len(ratio) >= 12 else "",
    ]


def process(task):
    stamp, rs = task
    name = "AMAR384." + stamp + ".flac"
    path = root / "audio" / name
    g.checked(path, pins[name])
    x, fs = sf.read(path, dtype="float64")
    if fs != 16000 or x.shape[1] != 4:
        raise ValueError(name)
    y = sosfiltfilt(sos, x, axis=0)
    power = np.einsum("ij,ij->i", y, y)
    del y
    v = pq.read_table(
        root / "clicks/BLE2018-384.parquet",
        filters=[("recording", "=", stamp)],
        columns=["second", "echo", "whale"],
    )
    t = v["second"].to_numpy().astype(float)
    echo = v["echo"].to_numpy()
    direct = (~echo) & (v["whale"].to_numpy() >= 0)
    out = []
    for r in rs:
        start = int(r["minute"]) * 60
        active = (t >= start) & (t < start + 60)
        a, b = [g.group(mod, g.marks(root, r, k)) for k in ("A", "B")]
        q = g.pairs(mod, a, b)
        links = q[min(q)] if q else ([], [])
        result = [
            r["start_utc"],
            r["A"],
            r["minute"],
            int(r["full"] == "True"),
            int(bool(q)),
            int(r["priority"] == "True"),
            int(r["outlier280"] == "True"),
        ]
        for ts in [
            t[active & echo],
            t[active & direct],
            *[np.array([pair[0] for pair in link]) / 1e6 + start for link in links],
        ]:
            result.extend(score(x, power, ts))
        out.append(result)
    return out


if __name__ == "__main__":
    fields = "utc A minute original raw priority anomaly".split() + [
        k + "_" + c
        for k in ("echo", "direct", "first", "second")
        for c in ("marks", "edge", "clip", "low", "n", "ratio")
    ]
    tasks = [(a, list(v)) for a, v in groupby(cases, key=lambda r: r["A"])]
    with Path(sys.argv[2]).open("w", newline="") as f, ProcessPoolExecutor(3) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields)
        for batch in pool.map(process, tasks):
            w.writerows(batch)
            f.flush()
