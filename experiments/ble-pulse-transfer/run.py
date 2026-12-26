import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


import soundfile as sf
from scipy.signal import butter, sosfiltfilt
from itertools import groupby, product
from concurrent.futures import ProcessPoolExecutor

pins = {
    name: sha
    for sha, name in (
        l.split() for l in (root / "noaa.sha256").read_text().splitlines()
    )
}


def read_signal(r, k):
    name = ("AMAR384." if k == "A" else "AMAR705.") + r[k] + ".flac"
    path = root / "audio" / name
    g.checked(path, pins[name])
    x, fs = sf.read(path)
    assert fs == 16000 and x.shape[1] == 4
    y = sosfiltfilt(
        butter(4, [2000, 7500], btype="bandpass", fs=fs, output="sos"), x, axis=0
    )
    return abs(x).max(axis=1), y, np.einsum("ij,ij->i", y, y)


def mark(sig, t):
    clip, y, power = sig
    j = round(t * 16000 / 1e6)
    if j < 32 or j + 32 >= len(y):
        return
    k = j - 32 + int(np.argmax(power[j - 32 : j + 33]))
    if k < 160 or k + 160 > len(y) or clip[k - 160 : k + 160].max() >= 0.999:
        return
    peak = power[k - 16 : k + 16].mean()
    if peak <= 0 or peak < 8 * power[k - 144 : k - 48].mean():
        return
    return y[k - 160 : k + 160]


def eligible(r, signals):
    links = original(r)[-1]
    sel = links[min(links)]
    offsets = [g.offset(r, key) for key in "AB"]
    cleaned = []
    for link in sel:
        keep = []
        for t in link:
            v = [mark(s, x + y) for s, x, y in zip(signals, t, offsets)]
            if all(a is not None for a in v):
                keep.append((t, v))
        cleaned.append(keep)
    return cleaned


def features(y):
    p = (abs(np.fft.rfft(y, 640, axis=0)) ** 2).sum(axis=1)
    corr = np.fft.irfft(p)
    shape = abs(corr[32:129]) / corr[0]
    bands = (
        ((abs(np.fft.rfft(y, axis=0)) ** 2).sum(axis=1)[40:150])
        .reshape(11, 10)
        .sum(axis=1)
    )
    return shape, np.sqrt(bands / bands.sum())


def compare(tpl):
    unit = tpl / np.linalg.norm(tpl, axis=-1, keepdims=True)
    scores = []
    for src, dst in [(0, 1), (1, 0), (0, 0), (1, 1)]:
        v = unit[:, 0, src] @ unit[:, 1, dst].T
        # cosine distances of crossed minus assigned, positive favours assigned
        dif = v.trace() - v[::-1].trace()
        assert (
            abs(
                dif
                - (unit[0, 0, src] - unit[1, 0, src])
                @ (unit[0, 1, dst] - unit[1, 1, dst])
            )
            < 1e-10
        )
        scores.append(int(dif > 1e-12) - int(dif < -1e-12))
    return scores


def pulse(r, signals):
    t = r["start_utc"]
    z = eligible(r, signals)
    sets = [
        [
            [pair for times, pair in link if int(times[0] >= 30000000) == half]
            for half in [0, 1]
        ]
        for link in z
    ]
    counts = [len(part) for link in sets for part in link]
    row = dict(
        utc=t,
        short=int(t in short),
        **dict(zip(["firstEarly", "firstLate", "secondEarly", "secondLate"], counts)),
        ok=int(min(counts) >= 6),
    )
    if not row["ok"]:
        return row
    desc = [
        [[[features(w) for w in pair] for pair in part] for part in link]
        for link in sets
    ]
    for f, key in enumerate(("pulse", "spectrum")):
        tpl = np.array(
            [
                [
                    np.median([[s[f] for s in pair] for pair in part], axis=0)
                    for part in link
                ]
                for link in desc
            ]
        )
        score = compare(tpl)
        for name, x in zip(["AB", "BA", "AA", "BB"], score):
            row[key + name] = x
        if not f:
            peaks = tpl.argmax(axis=-1).reshape(2, 4) + 32
            row["lags"] = " ".join(map(str, peaks.ravel()))
            row["split"] = int(
                np.ptp(peaks, axis=1).max() <= 2
                and abs(peaks[0, :, None] - peaks[1]).min() >= 5
            )
    return row


def process(rs):
    signals = [read_signal(rs[0], k) for k in "AB"]
    return [pulse(r, signals) for r in rs]


def analyze(out):
    print(
        "short dates minutes eligible pulse_AB BA AA BB both spectrum_AB BA AA BB both split"
    )
    for b in (1, 0):
        sub = [r for r in out if r["short"] == b]
        dates = sorted({r["utc"][:10] for r in sub})
        rates = []
        for day in ["all"] + dates:
            rows = [r for r in sub if day == "all" or r["utc"].startswith(day)]
            good = [r for r in rows if r["ok"]]
            vals = []
            for lab in ["pulse", "spectrum"]:
                vals.extend(
                    [
                        sum(r[lab + k] == 1 for r in good)
                        for k in ["AB", "BA", "AA", "BB"]
                    ]
                )
                vals.append(sum(r[lab + "AB"] == r[lab + "BA"] == 1 for r in good))
            if good and day != "all":
                rates.append(vals[0] / len(good))
            print(b, day, len(rows), len(good), *vals, sum(r["split"] for r in good))
            if day == "all":
                print("pulse AB ties", sum(r["pulseAB"] == 0 for r in good))
        if len(rates) > 1:
            u = np.array(rates)
            null = np.array(list(product([-1, 1], repeat=len(u)))) @ (u - 0.5)
            print(
                "equal dates %.5f lowest omission %.5f sign p %.5f"
                % (
                    u.mean(),
                    (u.sum() - max(u)) / (len(u) - 1),
                    np.mean(null >= (u - 0.5).sum() - 1e-10),
                )
            )


def execute(fn, report, name):
    import multiprocessing

    tasks = [
        list(v)
        for k, v in groupby(
            [r for r in g.cases(root) if r["group"]], key=lambda r: (r["A"], r["B"])
        )
    ]
    with ProcessPoolExecutor(
        int(sys.argv[3]), mp_context=multiprocessing.get_context("fork")
    ) as pool:
        out = [r for batch in pool.map(fn, tasks) for r in batch]
    assert len(out) == 143 and sum(r["short"] for r in out) == 17
    with (Path(sys.argv[2]) / name).open("w") as f:
        w = csv.DictWriter(
            f,
            fieldnames=list(dict.fromkeys(k for r in out for k in r)),
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(out)
    report(out)


if __name__ == "__main__":
    for k in (40, 76, 114):
        v = np.zeros((320, 4))
        v[120] = 1
        v[120 + k] = 0.4
        assert np.argmax(features(v)[0]) + 32 == k
    execute(process, analyze, "pulse.csv")
