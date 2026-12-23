"""Post-score direct ranking of six learned-filter peaks."""
from collections import Counter
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf

here = Path(__file__).parent
direct = runpy.run_path(str(here / "id_stitch_direct.py"))
auto = runpy.run_path(str(here / "id_stitch_auto.py"))
files, peaks = auto["files"], auto["arms"]["learned"]
c, h, d, s = [auto[k] for k in ("c", "h", "d", "s")]
train, ref = auto["train"], auto["ref"]
training = list(s["windows"](train, np.zeros((len(train), 1), int),
                             {r["name"]: {r["name"]} for r in train}))
x, y = direct["dataset"](h, auto["root"], False, training)
query = c["assemble"](files, peaks, h, auto["cuts"])
pred = h["predict"](train, query)[:, 2]
aligned = d["audit"](files, peaks, query, ref)[0]
index = {(r["name"], r["k"]): i for i, r in enumerate(query)}
features, targets, groups, old, pairs = [], [], [], [], []
previous = None
for (file, k), i in sorted(index.items()):
    j = index.get((file, k+2))
    if j is None:
        continue
    if file != previous:
        audio, fs = sf.read(files[file][".wav"], always_2d=True)
        assert fs == 96000
        previous = file
    times = peaks[file][k:k+6]
    pulses = [h["pulse"](audio[:, 0], t, 96) for t in times]
    features.append(direct["features"](pulses, times, 96))
    groups.append(min(auto["blocks"][file]))
    old.append(s["extend"](pred[i], pred[j]))
    a, b = aligned[i], aligned[j]
    key = None
    if a >= 0 and b >= 0 and ref[b]["k"] == ref[a]["k"] + 2:
        key = (file, ref[a]["k"])
    if key in auto["positive"]:
        labels = ref[a]["rows"] + ref[b]["rows"][2:]
        targets.append(tuple(int(t != labels[0]) for t in labels))
        pairs.append(auto["positive"][key]["pair"])
    else:
        targets.append(None)
        pairs.append(None)

z = np.stack(features)
baseline = {i for i, p in enumerate(old) if p and p == targets[i]}
assert len(z) == 2753 and len(baseline) == 44 and sum(bool(p) for p in old) == 130
assert sum(bool(p) for p in targets) == 134
for name, cols in [("T", slice(4)), ("L", slice(4,8)), ("TL", slice(8)), ("TLS", slice(12))]:
    scores = direct["rank"](x[:, :, cols], y, z[:, :, cols])
    for grouped in (False, True):
        group = groups if grouped else ["all"] * len(z)
        remaining = Counter(g for g, call in zip(group, old) if call)
        hit = set()
        for i in np.argsort(-scores.max(axis=1), kind="stable"):
            if not remaining[group[i]]:
                continue
            remaining[group[i]] -= 1
            if tuple(direct["patterns"][scores[i].argmax()]) == targets[i]:
                hit.add(i)
        assert sum(remaining.values()) == 0
        print("ranking", name, grouped, "hit pairs gained lost", len(hit),
              len({pairs[i] for i in hit}), len(hit-baseline), len(baseline-hit))
        if grouped:
            print("omit gain", [(g, sum(groups[i] != g for i in hit) -
                                 sum(groups[i] != g for i in baseline)) for g in auto["groups"]])
