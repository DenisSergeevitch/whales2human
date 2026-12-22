"""T-1535. Run with the S01/S07 data root as the only argument."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from hashlib import sha256
import io
from pathlib import Path
import random
import runpy
import sys

import numpy as np
from scipy.signal import resample_poly

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
source = here / "id_pulse.py"
manifest = here / "lead-runs/more.sha256"
assert sha256(source.read_bytes()).hexdigest() == "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e"
assert sha256(manifest.read_bytes()).hexdigest() == "41eea99b6c0e224c830f05b1f56cd8b0906f3336305af23de855a10f70965f3f"
pins = dict(reversed(s.split()) for s in manifest.read_text().splitlines())
sys.argv.append(str(here / "id_waveform.py"))
with redirect_stdout(io.StringIO()):
    pulse = runpy.run_path(str(source))
g = pulse["g"]
dc = g["dc"]
clips = range(777, 817)


def blind(i, t, dur):
    ranks = sorted(((g["anchored"]([t], g["pattern"](r["ici"])), j)
                    for j, r in dc.items() if r["ok"]
                    and abs(r["dur"]+1-dur)*96000 <= 1.00001), reverse=True)
    if not ranks:
        return "duration", None
    hits, line = ranks[0]
    row = dc[line]
    if row["n"] < 5:
        return "short", None
    if hits < .9*row["n"]:
        return "weak", None
    if hits-(ranks[1][0] if len(ranks) > 1 else 0) < 2:
        return "margin", None
    pool = [r for r in g["by_count"][row["n"]] if r["date"] != row["date"]]
    decoys = random.Random(1600+i).sample(pool, 40)
    if sum(g["anchored"]([t], g["pattern"](r["ici"])) >= .8*r["n"] for r in decoys) > 10:
        return "decoys", None
    return "pass", line


def components(audio):
    # A nonconstant aligned 25 ms block in either channel must match
    # a sliding window in either channel of another clip, sample for sample.
    w = 2400
    blocks = defaultdict(list)
    for key, x in audio.items():
        for k in range(0, len(x)-w+1, w):
            b = x[k:k+w]
            if np.ptp(b):
                blocks[b @ b].append((key, k))
    keys = np.array(sorted(blocks))
    edges = set()
    for key, x in audio.items():
        s = np.r_[0, np.cumsum(x*x)]
        energy = s[w:]-s[:-w]
        idx = np.searchsorted(keys, energy)
        for k in np.flatnonzero(np.r_[keys, -1][idx] == energy):
            for other, h in blocks[energy[k]]:
                if key[0] != other[0] and np.array_equal(x[k:k+w], audio[other][h:h+w]):
                    edges.add(tuple(sorted((key[0], other[0]))))
    comp = {i: i for i in clips}
    for i, j in sorted(edges):
        lo, hi = sorted((comp[i], comp[j]))
        comp = {k: lo if v == hi else v for k, v in comp.items()}
    print("shared PCM", sorted(edges), "components", len(set(comp.values())))
    return comp


audio, times, linked = {}, {}, {}
for i in clips:
    path = f"S07/{i}.wav"
    assert sha256((root/path).read_bytes()).hexdigest() == pins[path]
    fs, dur, ts, _, live = g["clip_detections"](str(root/path))
    assert fs == 96000 and len(ts) == 2
    x = g["read_pcm"](str(root/path))[0]
    tests = []
    for c in (0, 1):
        audio[i, c] = x[:, c].astype(np.int64)
        times[i, c] = np.sort(ts[c])
        tests.append(blind(i, times[i, c], dur) if live[c] else ("inactive", None))
    print("gate", i, *tests)
    if tests[0] == tests[1] and tests[0][0] == "pass":
        linked[i] = tests[0][1]
counts = Counter(linked.values())
labels = {}
for i, line in linked.items():
    if counts[line] > 1 or g["proposed"][i] != line or g["ids"][line] in ("", "0"):
        print("exclude", i, line, counts[line], g["proposed"][i], g["ids"][line])
    else:
        labels[i] = g["ids"][line]
        assert dc[line]["date"] == "2007-02-15"
corr = [np.corrcoef(audio[i, 0], audio[i, 1])[0, 1] for i in clips]
print("channel r min median max", np.percentile(corr, [0, 50, 100]))
comp = components(audio)
groups = sorted({comp[i] for i in labels})
print("support", len(labels), Counter(labels.values()), len(groups))
if len(labels) < 12 or len(set(labels.values())) < 2 or len(groups) < 6:
    sys.exit("Insufficient support")


def peak(x, t, line, rate):
    pred = g["pattern"](dc[line]["ici"])
    offsets = np.arange(.495, .505125, .00025)
    _, scale, offset = max((int(n), s, o) for s in g["SCALES"]
                           for n, o in zip(g["match_counts"](
                               t, pred*s, offsets, g["TOL"]), offsets))
    anchors = []
    for q in pred*scale + offset:
        a = t[np.argmin(abs(t-q))]
        if abs(a-q) <= g["TOL"]:
            anchors.append(round(float(a)*rate))
    assert len(set(anchors)) == len(anchors) >= .9*len(pred)
    size = rate//100
    lags = np.arange((rate+499)//500, rate//200+1)
    curves = []
    for k in anchors:
        start = k-round(rate/500)
        v = x[start:start+size]
        assert len(v) == size
        v = v-v.mean()
        ac = np.correlate(v, v, "full")[size-1:]
        curves.append(abs(ac[lags])/ac[0] if ac[0] else np.zeros(len(lags)))
    return int(lags[np.mean(curves, axis=0).argmax()])


y = g["y"]
assert not set(labels.values()).intersection(y)
print("reference", Counter(y), sorted(set(g["days"])))
print("units", {dc[g["links"][i][0]]["unit"] for i in g["idx"]},
      {dc[linked[i]]["unit"] for i in labels})
refs = {label: Fraction(float(np.median(pulse["peak"][y == label])))/44100 for label in sorted(set(y))}
print("reference ms", {k: float(v*1000) for k, v in refs.items()})
for rate in (96000, 44100):
    results, endpoints = {}, set()
    for i in labels:
        outcomes = []
        for c in (0, 1):
            x = audio[i, c]
            if rate == 44100:
                x = resample_poly(x.astype(float), 147, 320)
            lag = peak(x, times[i, c], linked[i], rate)
            dist, name = min((abs(Fraction(lag, rate)-v), int(k)) for k, v in refs.items())
            if c == 0 and lag in ((rate+499)//500, rate//200):
                endpoints.add(i)
            outcomes.append(name if dist <= Fraction(1, 10000) else None)
            print(rate, i, comp[i], labels[i], c+1, lag, name, float(dist*1000), outcomes[-1])
        results[i] = outcomes + [outcomes[0] if outcomes[0] == outcomes[1] else None]
    for j in range(3):
        hit = {i: v[j] is not None for i, v in results.items()}
        means = [np.mean([h for i, h in hit.items() if comp[i] == k]) for k in groups]
        omit = [np.mean([h for i, h in hit.items() if comp[i] != k]) for k in groups]
        print(rate, j+1, "issued", sum(hit.values()), Counter(labels[i] for i in hit if hit[i]),
              "component mean", np.mean(means), "omit", min(omit), max(omit))

    # Post hoc diagnostics requested after independent scoring.
    mixed = {comp[i] for i in labels for k in labels if comp[i] == comp[k] and labels[i] != labels[k]}
    print("endpoints", sorted(endpoints), "mixed components", sorted(mixed))
    for label, rows in [("interior", [i for i in labels if i not in endpoints]),
                        ("unmixed", [i for i in labels if comp[i] not in mixed])]:
        print(label, "issued / remaining", sum(results[i][0] is not None for i in rows),
              len(rows), Counter(labels[i] for i in rows))
