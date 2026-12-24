"""Automatic six-mark falsification after T-1561, using T-1480 arms."""
from pathlib import Path
import runpy
import sys
import numpy as np
from hashlib import sha256

root, seed, detector, filter_script = map(Path, sys.argv[1:])
assert sha256(filter_script.read_bytes()).hexdigest() == (
    "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7")
c = runpy.run_path(str(filter_script))
h = c["pinned"](seed, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
d = c["pinned"](detector, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
s = runpy.run_path(str(Path(__file__).with_name("id_stitch.py")))
train, _, audio, cuts, _ = h["load"](root, False)
ref, blocks, other, signals, lost = h["load"](root, True)
assert not (audio & other or cuts & signals or lost)
trials = list(s["windows"](ref, np.zeros((len(ref), 1), int), blocks))
positive = {(t["pair"][0], t["k"]): t for t in trials if t["positive"]}
assert len(positive) == 449
files, raw, original, lengths = d["proposals"](root, h, cuts)
arms, groups = c["selections"](files, raw, blocks, d)
for name, peaks in arms.items():
    query = original if name == "raw" else c["assemble"](files, peaks, h, cuts)
    predicted = h["predict"](train, query)[:, 2]
    aligned, _, _ = d["audit"](files, peaks, query, ref)
    index = {(r["name"], r["k"]): i for i, r in enumerate(query)}
    eligible = issued = broken = 0
    intact, hits = set(), set()
    for (file, k), i in index.items():
        j = index.get((file, k+2))
        if j is None:
            continue
        eligible += 1
        call = s["extend"](predicted[i], predicted[j])
        issued += call is not None
        a, b = aligned[i], aligned[j]
        if a < 0 or b < 0 or ref[b]["k"] != ref[a]["k"] + 2:
            broken += call is not None
            continue
        key = file, ref[a]["k"]
        if key in positive:
            assert key not in intact
            intact.add(key)
            if call and call == s["extend"](ref[a]["y"], ref[b]["y"]):
                hits.add(key)
    print("automatic", name, "eligible issued broken intact representable hits pairs groups",
          eligible, issued, broken, len(intact), sum(positive[k]["possible"] for k in intact),
          len(hits), len({positive[k]["pair"] for k in hits}),
          len({positive[k]["group"] for k in hits}))
