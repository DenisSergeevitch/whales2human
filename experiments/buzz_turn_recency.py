"""T-300. Compare reversed feeding histories before a companion turns."""
import argparse
from io import BytesIO
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata

from . import buzz_ffi as ffi
from . import buzz_level as level

sys.path.insert(0, str(Path(__file__).resolve().parent / "buzz-marks"))
import plots

PAGES = {"244a": [218, 220, 222, 225, 228], "255b": [298, 300, 303, 306, 309]}


def variants(path, pdf, original):
    raw = rdata.read_rda(path)
    table = raw["mtab"]
    table["base"] = raw["fitBool_baseline"]
    columns = "datetime depth_first BUZZ_pres base".split()
    data = {key: tuple(g[c].to_numpy(float, na_value=np.nan) for c in columns)
            for key, g in table.groupby(table["ind"].astype(str))}
    panels = {}
    for group in PAGES.values():
        for n in group:
            _, buzz, line, info = plots.page((pdf, n))
            panels.update({f"{n}_line": line, f"{n}_buzz": buzz, f"{n}_info": info})
    buf = BytesIO()
    np.savez(buf, **panels)
    buf.seek(0)
    reader = plots.Plots(buf, data)
    filled, dropped = original.copy(), original.copy()
    for tag, count in (("244a", 140), ("255b", 117)):
        key = "sw19_"+tag
        fill, drop = reader.lost(key), plots.hit_dives(reader, key)
        t, d, f, z, row, ready = original[tag]
        if (sorted(p["n"] for p in reader.of(key)) != PAGES[tag] or fill.sum() != count
                or not np.array_equal(t, np.rint(data[key][0]*1000))):
            raise ValueError("Unexpected repair")
        print("repair", tag, count, (drop & np.isfinite(d)).sum())
        filled[tag] = t, d, f, np.where(fill, 1., z), row, ready
        # Baseline must cover this boundary and five preceding minutes.
        clean = np.convolve(drop.astype(int), np.ones(6), "full")[:len(t)] == 0
        dropped[tag] = t, np.where(drop, np.nan, d), f, z, row, ready & clean
    return {"original": original, "filled": filled, "dropped": dropped}


def compare(data, tracks, label, details):
    parts = []
    for key, test in data.groupby("pair"):
        train = data[data.pair != key]
        parts.append(level.forecast(train.assign(both=train.own), test.assign(both=test.own)))
    out = pd.concat(parts, ignore_index=True)
    marks = {i: z for _, _, _, flags, rows, _ in tracks.values() for i, z in zip(rows, flags)}
    flags = np.array([[marks[i-k] for k in range(4, -1, -1)] for i in out.cue_row])
    np.testing.assert_array_equal(flags[:, -1], out.z)
    order = flags @ np.arange(-2, 3)/6
    fraction = flags.mean(axis=1)
    all_orders = flags @ np.array(list(permutations(range(-2, 3)))).T/6
    values = np.column_stack((flags[:, -1], flags[:, 1], fraction, fraction+order,
                              fraction-order, fraction[:, None]+all_orders))
    logits = out.base.to_numpy()[:, None]+level.WEIGHT*(values-out.q.to_numpy()[:, None])
    loss = np.logaddexp(0, logits)-out.y.to_numpy()[:, None]*logits
    scores = np.column_stack((out.B_only_loss, loss[:, :5], loss[:, 5:].mean(axis=1)))
    np.testing.assert_allclose(scores[:, 1], out.cue_loss, atol=1e-12, rtol=0)
    print("version", label)
    for name, g in [*out.groupby("pair"), ("all", out)]:
        s = order[g.index]
        print("score", name, len(g), g.y.sum(), int(g.z.sum()), (s < 0).sum(), (s > 0).sum(),
              g.y[s != 0].sum(), *(level.weights(g).to_numpy() @ scores[g.index]).round(9))
    slope = (level.logistic(logits[:, 2])-out.y.to_numpy())*level.WEIGHT*order
    print("derivative", level.weights(out).to_numpy() @ slope)
    savings = scores[:, 3]-scores[:, 4]
    for key in sorted(out.pair.unique()):
        g = out[out.pair != key]
        w = level.weights(g).to_numpy()
        print("omit", key, w @ savings[g.index])
        print("derivative without", key, w @ slope[g.index])
    if details:
        for i, r in enumerate(out.itertuples()):
            print("row", r.pair, r.B, r.b_row, r.cue_row, r.y,
                  "".join(str(int(z)) for z in flags[i]), r.base, r.q, *scores[i])
    return out, scores


def run(path, pdf, details):
    original = level.load(path, True, level.TEST+[("255d",)])
    curves = ffi.load(pdf, original)
    samples = variants(path, pdf, original)
    seen = {}
    for name, tracks in samples.items():
        frames = level.cases(tracks, level.TEST)
        for gap, black, offset in [(6.1, True, 0), (3, False, 0), (6.1, True, -3), (6.1, True, 3)]:
            if offset and name != "filled":
                continue
            label = "black" if black else "combined"
            print("sample", name, label, offset)
            data = ffi.analyze(tracks, frames, curves, gap, black, offset, False)
            keys = list(zip(data.b_row, data.cue_row, data.y, data.pre))
            if name == "original":
                seen[label] = keys
            elif name == "filled" and not offset and seen[label] != keys:
                raise ValueError("Repair changed opportunities or outcomes")
            compare(data, tracks, f"{name}-{label}{offset}", details)
            if black and not offset:
                compare(data[data.pre], tracks, name+"-prior", details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(args.path, args.pdf, args.rows)
