"""Cross the training and test repairs of T-442, then test sustained search."""
import argparse
import sys
import warnings
from collections import Counter
from copy import deepcopy
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "buzz-layer"), str(ROOT)]
import score as layer
import lull_repair as repair

MODELS = ["H", "C", "F", "phase", "Hplus"]


def sources(folder):
    new = folder / "Supplementary_data.Rdata"
    old = folder / "Manuscript_mtab_etab.Rd"
    pdf = folder / "plots.pdf"
    late = layer.read(new, layer.PRIMARY, layer.PRIMARY_SHA)
    early = layer.read(old, layer.TRANSFER, layer.TRANSFER_SHA)
    repair.plots.pinned(pdf, "plots")
    pages = {}
    for ids in repair.PAGES.values():
        for n in ids:
            _, buzz, line, info = repair.plots.page((pdf, n))
            pages.update({f"{n}_buzz": buzz, f"{n}_line": line, f"{n}_info": info})
    buf = BytesIO()
    np.savez(buf, **pages)
    buf.seek(0)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        raw = repair.repair(new, buf)
        minutes = rdata.read_rda(old)["mtab"]
    versions = {"published": late}
    for key in ["filled", "dropped", "overview"]:
        copy = deepcopy(late)
        rows = raw["filled" if key == "overview" else key]
        for tag in repair.PAGES:
            for i, t in enumerate(copy[tag].time):
                pos, row, use = rows[tag][t]
                value = row.BUZZ_pres
                if key == "overview" and pos in (5379, 14429):
                    assert value == int(pos == 14429)
                    value = 1 - value
                copy[tag].mark[i] = value
                copy[tag].base[i] = use
        versions[key] = copy
    minutes.index = minutes.index.astype(int)
    return versions, early, minutes


def runs(tag):
    return np.cumsum(~tag.base | ~np.isfinite(tag.depth) | (tag.depth < 15))


def select(tags, pairs, offset=0, minutes=None):
    rows = []
    for group, pair in pairs.items():
        counts = Counter()
        for a, b in (pair, pair[::-1]):
            A, B = tags[a], tags[b]
            starts = A.time + 10 * offset
            ra, rb = runs(A), runs(B)
            for i, t in enumerate(B.time):
                counts["total"] += 1
                if not B.covered(i):
                    counts["history"] += 1
                    continue
                if B.depth[i] < 100 or B.mark[i - 1]:
                    counts["depth/recent"] += 1
                    continue
                j = starts.searchsorted(t - 300, side="right") - 1
                if not A.covered(j) or t - starts[j] >= 900 or A.depth[j - 1] < 100:
                    counts["donor"] += 1
                    continue
                x = int(A.mark[j - 1])
                if not B.base[i] or not np.isfinite(B.mark[i]):
                    reason = "outside" if not B.base[i] else "unknown"
                    counts[f"{reason}/{x}"] += 1
                    continue
                before = B.time.searchsorted(starts[j - 1], side="right") - 2
                lag = (t - starts[j]) / 10
                z = np.interp(starts[j] - 300, B.time[i - 2:i + 1], B.depth[i - 2:i + 1])
                gap = abs(A.depth[j - 1:j + 1].mean() - z)
                own = B.history(i)
                both = own + A.history(j, caller=True) + [lag, gap, 100 / (100 + gap)]
                state = "unmeasured"
                if minutes is not None:
                    prev = minutes.loc[B.row[i - 1]]
                    rc, busy = prev.RC_prop, prev.BUZZ_prop
                    if pd.isna(rc) or pd.isna(busy):
                        state = "missing"
                    elif busy == 0 and abs(rc - 60) <= 1e-6:
                        state = "search"
                    else:
                        state = "other"
                rows.append((group, a, A.row[j - 1], b, B.row[i], ra[j - 1], rb[i],
                             lag, gap, x, B.mark[before], B.mark[i], state, own, both))
                counts["kept"] += 1
        print("screen", group, dict(counts))
    f = pd.DataFrame(rows, columns="pair a ar b br ra rb lag gap x prior y state own both".split())
    assert not f.duplicated(["b", "br"]).any()
    return f


def predict(train, test):
    f = test.copy()
    for pair, target in f.groupby("pair"):
        source = train[train.pair != pair]
        frame = pd.concat([source, target], ignore_index=True)
        for name, field, response in (("H", "own", "y"), ("C", "both", "y"), ("q", "both", "x")):
            f.loc[target.index, name] = layer.predict(
                frame[field], frame[response].to_numpy(), frame.pair.to_numpy() == pair
            )
    residual = f.x - f.q
    scale = 50 / (100 + f.gap)
    f["F"] = f.C + scale * f.C * (1 - f.C) * residual
    f["Hplus"] = f.H + scale * f.H * (1 - f.H) * residual
    shifted = np.arange(len(f))
    for ids in f.groupby(["a", "b", "ra", "rb"]).indices.values():
        shifted[ids] = np.roll(ids, len(ids) // 2)
    f["phase"] = f.C + scale * f.C * (1 - f.C) * residual.to_numpy()[shifted]
    f["changed"] = f.x.to_numpy()[shifted] != f.x
    return f


def report(label, f):
    if f.empty:
        print(label, "no cases")
        return
    loss = f[MODELS].sub(f.y, axis=0).pow(2).groupby(f.pair).mean()
    loss["H-F"] = loss.H - loss.F
    loss["C-F"] = loss.C - loss.F
    loss["phase-F"] = loss.phase - loss.F
    print(label, "N", len(f), "starts", int(f.y.sum()), "lag", min(f.lag), max(f.lag))
    print(loss.to_string(float_format=lambda n: f"{n:.8f}"))
    print("equal", label, " ".join(f"{n:.8f}" for n in loss.mean()))
    for pair, z in f.groupby("pair"):
        print(pair, "changed", z.changed.sum(), "pre/start/n by x=0,1",
              [(int(g.prior.sum()), int(g.y.sum()), len(g)) for _, g in z.groupby("x")],
              "misses", list(map(int, z[MODELS].ge(.5).ne(z.y, axis=0).sum())),
              "omit", " ".join(f"{n:.8f}" for n in loss.drop(pair).mean().iloc[-3:]))
    return loss.mean()


def describe(panels):
    """Post hoc attribution, keeping the already scored forecasts fixed."""
    frame = pd.concat(panels)

    def gain(rows):
        diff = (rows.H - rows.y) ** 2 - (rows.F - rows.y) ** 2
        return diff.groupby(level="pair").mean().mean()

    for training in ("published", "filled"):
        old, new = [frame[frame.run == f"{training}/0/{key}"].set_index(["pair", "br"])
                    for key in ("published", "filled")]
        shared = old.loc[new.index]
        removed = old.drop(new.index)
        relabel = shared.assign(y=new.y)
        print(training, "removed", len(removed), "including", removed.y.sum(), "starts",
              "cue flips", sum(new.x != shared.x), "target flips", sum(new.y != shared.y))
        print("selection, outcomes, inputs", gain(shared) - gain(old),
              gain(relabel) - gain(shared), gain(new) - gain(relabel))
    for key in ("filled", "transfer"):
        z = frame[frame.run == f"filled/0/{key}"]
        if key == "transfer":
            z = z[z.state == "search"]
        saved = (z.C - z.y) ** 2 - (z.F - z.y) ** 2
        for x in (0, 1):
            part = z[z.x == x]
            print(key, "x", x, "prior / target / cases", part.prior.sum(), part.y.sum(),
                  len(part), "contribution", (saved * (z.x == x)).groupby(z.pair).mean().mean())
        print(z.loc[[saved.idxmin(), saved.idxmax()], ["a", "ar", "b", "br", "x", "y", "C", "F"]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    versions, early, minutes = sources(args.folder)
    panels = []
    for shift in (0, -15, 15):
        transfer = select(early, layer.TRANSFER, shift, minutes)
        pools = {k: select(v, layer.PRIMARY, shift) for k, v in versions.items()
                 if shift == 0 or k == "filled"}
        results = {}
        for name, train in pools.items():
            label = f"{name}/{shift}"
            for key, test in pools.items():
                if key != name and {key, name} != {"published", "filled"}:
                    continue
                f = predict(train, test)
                results[name, key] = report(label + "/" + key, f)
                panels.append(f.assign(run=label + "/" + key))
            f = predict(train, transfer)
            panels.append(f.assign(run=label + "/transfer"))
            report(label + "/transfer", f)
            for state in ("search", "other", "missing"):
                report(label + "/" + state, f[f.state == state])
        if shift == 0:
            oo, of, fo, ff = (results[a, b] for a in ("published", "filled")
                              for b in ("published", "filled"))
            print("training contribution", ((fo - oo + ff - of) / 2).to_dict())
            print("test contribution", ((of - oo + ff - fo) / 2).to_dict())
    describe(panels)
    if args.ledger:
        pd.concat(panels).drop(columns=["own", "both"]).to_csv(args.ledger, index=False)


if __name__ == "__main__":
    main()
