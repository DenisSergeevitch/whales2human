"""Post hoc repeated-delay rejection on #1480 learned-filter TLS alerts."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf


def alerts(root, first, second):
    path = Path(__file__).with_name("id_clutter.py")
    assert sha256(path.read_bytes()).hexdigest() == (
        "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7")
    c = runpy.run_path(str(path))
    h = c["pinned"](first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = c["pinned"](second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    train, _, audio, cuts, _ = h["load"](root, False)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    files = h["paths"](root, True)
    raw, lengths = {}, {}
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == 96000
        lengths[name] = len(x)
        raw[name] = d["detect"](np.ascontiguousarray(x[:, 0]))
    arms, groups = c["selections"](files, raw, blocks, d)
    peaks = arms["learned"]
    query = c["assemble"](files, peaks, h, cuts)
    pred = h["predict"](train, query)[:, 2]
    aligned, _, _ = d["audit"](files, peaks, query, ref)
    rows = []
    previous = None
    for i in np.flatnonzero(pred):
        r = query[i]
        name, k = r["name"], r["k"]
        if previous != name:
            x = sf.read(files[name][".wav"], always_2d=True)[0][:, 0].copy()
            previous = name
        t = peaks[name][k:k+4]
        u, v = np.diff(t)[::2]
        db = np.array([h["pulse"](x, j, 96)[0] for j in t])*20/np.log(10)
        delta = abs((db[1]-db[0])-(db[3]-db[2]))
        # Six #1472 similarities begin at 9. Pairs 1–2 and 3–4 are first and last.
        sim = min(r["x"][9], r["x"][14])
        hit = aligned[i] >= 0 and pred[i] == ref[aligned[i]]["y"]
        rows.append(dict(file=name, k=k, group=min(blocks[name]), abab=pred[i] == 1,
                         hit=hit, delay=abs(u-v), gap=max(u, v), db=delta, sim=sim))
    assert len(rows) == 426 and sum(r["hit"] for r in rows) == 131
    assert sum(r["y"] > 0 for r in ref) == 592
    return rows, groups, sum(lengths.values())/(fs*60)


def review(rows, groups, minutes):
    hit = np.array([r["hit"] for r in rows])
    abab = np.array([r["abab"] for r in rows])
    short = np.array([r["gap"] <= 4800 for r in rows]) & abab
    flags = {"none": np.zeros(len(rows), bool),
             "delay": short & [r["delay"] <= 96 for r in rows],
             "short": short, "db": short & [r["db"] <= 3 for r in rows],
             "sim": short & [r["sim"] >= .80 for r in rows]}
    for field in ("gap", "db", "sim"):
        sign = -1 if field == "sim" else 1
        ranked = sorted(np.flatnonzero(short),
                        key=lambda i: (sign*rows[i][field], rows[i]["file"], rows[i]["k"]))
        flags["matched "+field] = np.isin(np.arange(len(rows)), ranked[:flags["delay"].sum()])
    print("pattern counts", Counter((bool(a), bool(b)) for a, b in zip(abab, hit)))
    print("removed hits, removed nonmatches, kept hits, kept, P, retained, R, F1, nonmatches/min")
    for key, reject in flags.items():
        n, c = int(sum(~reject)), int(sum(hit & ~reject))
        print(key, sum(hit & reject), sum(~hit & reject), c, n, c/n, c/sum(hit),
              c/592, 2*c/(592+n), (n-c)/minutes)
    flag = flags["delay"]
    print("group hits, alerts, rejected hits, rejected alerts, omit precision gain, omit retained")
    for g in groups:
        here = np.array([r["group"] == g for r in rows])
        remain = ~here & ~flag
        print(g, sum(here & hit), sum(here), sum(here & flag & hit), sum(here & flag),
              hit[remain].mean()-hit[~here].mean(), sum(remain & hit)/sum(~here & hit))


if __name__ == "__main__":
    rows, groups, minutes = alerts(*(Path(v) for v in sys.argv[1:]))
    review(rows, groups, minutes)
    last, subset = {}, []
    for r in rows:
        if r["k"] >= last.get(r["file"], -4)+4:
            subset.append(r)
            last[r["file"]] = r["k"]
    print("disjoint")
    review(subset, groups, minutes)
