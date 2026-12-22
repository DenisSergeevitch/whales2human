"""One conditional rejection check. No identity assigned from tag ownership."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys
import wave

import numpy as np
from scipy.signal import resample_poly

root, source = map(Path, sys.argv[1:])
here = Path(__file__).parent
sys.argv = ["replay", str(root), str(here / "id_waveform.py")]
from hashlib import sha256


def load(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    return runpy.run_path(str(path))


v = load(source, "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
st = load(here / "stereo_caller_label.py",
          "6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e")
cp = load(here / "id_cepstrum.py",
          "9644ed24c744e12b6032eec70715c1648a02153f8788d841e7e4a5f122730126")
p = load(here / "id_pulse.py",
         "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
st["verify"](root)
table = root / st["S19A_NAME"]
with table.open(encoding="utf-8-sig") as f:
    ids = {i: row["IDN"] for i, row in enumerate(csv.DictReader(f), 2)}
codas = st["load_rows"](table)
st["clusters"](codas)
joined = st["join_clips"](codas)
component, end = 0, -np.inf
for _, row in sorted(joined, key=lambda z: z[1]["start"]):
    if row["start"] - .5 > end:
        component += 1
    row["component"] = component
    end = max(end, row["reach"] + .5)
times = np.concatenate([r["t"] for r in codas])
owners = np.concatenate([np.full(len(r["t"]), r["line"]) for r in codas])
x = v["features"](p)
z = x.copy()
z[:, 9:39] = [cp["profile"](p, i, -88) for i in p["g"]["idx"]]
assert "5586" not in p["y"]


def measure(raw, r):
    y = resample_poly(raw, 147, 400)
    marks = []
    for t in r["t"]:
        if np.any((owners != r["line"]) & (abs(times-t) <= .010)):
            continue
        k = int(round((t-r["start"]+.5)*44100))
        j = k-88 + abs(y[k-88:k+89]).argmax()
        a = int(round(j * 400 / 147))
        if abs(raw[a-240:a+960]).max() >= .999:
            continue
        marks.append(j)
    if len(marks) < 4:
        return None
    d = np.diff(marks)
    assert d.min() > 0
    rhythm = np.pad(d/d.sum(), (0, 9-len(d)))
    waves = [y[j-88:j+353] for j in marks]
    ac = np.mean([p["curve"](w) for w in waves], axis=0)
    ce = np.mean([cp["cepstrum"](w)[p["lags"]] for w in waves], axis=0)
    peak = p["lags"][ac.argmax()]
    return [np.r_[rhythm, np.maximum.reduceat(q, p["starts"]), peak] for q in (ac, ce)]


for channel in (0, 1):
    queries, rows = [], []
    counts = Counter()
    for clip, r in joined:
        if not (r["complete"] and 5 <= len(r["t"]) <= 10):
            continue
        label = ids[r["line"]]
        assert (r["role"], label) in (("W", "5586"), ("O", "0"))
        counts[label] += 1
        if np.diff(r["t"]).min() <= .006:
            assert label == "0"
            print("invalid control", clip, r["line"])
            continue
        with wave.open(str(root / "S07" / f"{clip}.wav")) as f:
            assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (120000, 2, 2)
            assert abs(f.getnframes()-120000*(1+r["duration"])) <= 2.5
            raw = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
        q = measure(raw[:, channel].astype(float)/32768, r)
        if q is not None:
            queries.append(q)
            rows.append((clip, label, r["component"], r["cluster"]))
    print("screen", channel, counts)
    predictions = [v["verify"](model, p["y"], p["days"], test)[0]
                   for model, test in zip((x, z), np.array(queries).transpose(1, 0, 2))]
    consensus = [a if a == b else None for a, b in zip(*predictions)]
    for row, name in zip(rows, consensus):
        print(channel, *row, name)
    for label in ("5586", "0"):
        subset = [i for i, r in enumerate(rows) if r[1] == label]
        print("label", label, len(subset))
        for preds in predictions + [consensus]:
            print(Counter(preds[i] for i in subset))
        issued = np.array([consensus[i] is not None for i in subset])
        group = np.array([rows[i][2] for i in subset])
        cluster = np.array([rows[i][3] for i in subset])
        means = [issued[group == a].mean() for a in sorted(set(group))]
        print("components", len(means), np.mean(means) if means else None)
        print("clusters", len(set(cluster)), "omissions",
              [(a, issued[cluster != a].mean()) for a in sorted(set(cluster)) if len(set(cluster)) > 1])
