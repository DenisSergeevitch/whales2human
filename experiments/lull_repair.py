"""T-175. Rebuild the training and test pools independently."""
import argparse
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "buzz-marks")]
import paired_lull as study
import plots

PAGES = {"244a": [218, 220, 222, 225, 228], "255b": [298, 300, 303, 306, 309]}


def repair(path, pages):
    original = study.read(path)
    # Only the ten Appendix B pages linked to these tags in #3334.
    selected = BytesIO()
    with np.load(pages) as z:
        np.savez(selected, **{k: z[k] for ns in PAGES.values() for n in ns
                              for k in (f"{n}_line", f"{n}_info", f"{n}_buzz")})
    selected.seek(0)
    obj = rdata.read_rda(path)
    table = obj["mtab"]
    table["baseline"] = obj["fitBool_baseline"]
    data = {name: tuple(g[c].to_numpy(float, na_value=np.nan)
                        for c in ("datetime", "depth_first", "BUZZ_pres", "baseline"))
            for name, g in table.groupby(table["ind"].astype(str))}
    reader = plots.Plots(selected, data)
    filled, dropped = original.copy(), original.copy()
    for tag, expected in [("244a", (140, 136)), ("255b", (117, 84))]:
        name = "sw19_"+tag
        if sorted(p["n"] for p in reader.of(name)) != PAGES[tag]:
            raise ValueError("Page assignment changed")
        lost = reader.lost(name)
        remove = plots.hit_dives(reader, name)
        baseline = data[name][3].astype(bool)
        if (lost.sum(), (lost & baseline).sum()) != expected:
            raise ValueError("Check lost marks")
        print("repair", tag, lost.sum(), (lost & baseline).sum(), (remove & baseline).sum())
        filled[tag], dropped[tag] = {}, {}
        for t, mark, omit in zip(data[name][0], lost, remove, strict=True):
            tick = round(t*10)
            i, row, keep = original[tag][tick]
            filled[tag][tick] = (i, row._replace(BUZZ_pres=1) if mark else row, keep)
            dropped[tag][tick] = (i, row, keep and not omit)
    return {"published": original, "filled": filled, "dropped": dropped}


def changes(old, new):
    for exp in study.PAIRS:
        a, b = [{q.row: q for q in pool if q.exp == exp} for pool in (old, new)]
        both = a.keys() & b.keys()
        print("membership", exp, len(both), len(a)-len(both), len(b)-len(both),
              sum(a[k].cue != b[k].cue for k in both),
              sum(a[k].target != b[k].target for k in both),
              sum(a[k].features != b[k].features for k in both))


def boundaries(tags, baseline, details):
    # One-based S160W positions from the two overview readings in #3355.
    for label, flips in [("5379", {5379: 1}), ("14429", {14429: 0}),
                         ("both", {5379: 1, 14429: 0})]:
        modified = {name: rows.copy() for name, rows in tags.items()}
        found = set()
        for name in ("244a", "255b"):
            for tick, (i, row, keep) in tags[name].items():
                if i in flips:
                    if row.BUZZ_pres != 1-flips[i]:
                        raise ValueError("Unexpected boundary flag")
                    modified[name][tick] = i, row._replace(BUZZ_pres=flips[i]), keep
                    found.add(i)
        if found != flips.keys():
            raise ValueError("Missing boundary")
        print("boundary", label)
        pool = [q for exp, pair in study.PAIRS.items() for b, a in (pair, pair[::-1])
                for q in study.select(exp, b, modified[b], modified[a])]
        changes(baseline, pool)
        before, after = [{q.row for q in cases} for cases in (baseline, pool)]
        print("added and removed", sorted(after-before), sorted(before-after))
        for which, train, test in [("both", pool, pool), ("train", pool, baseline),
                                   ("test", baseline, pool)]:
            study.report(which, list(study.predict(test, details, training=train)))


def run(path, pages, details, blocks, edges=False):
    versions = repair(path, pages)
    pools = {}
    for name, tags in versions.items():
        print("pool", name)
        pools[name] = [q for exp, pair in study.PAIRS.items() for b, a in (pair, pair[::-1])
                       for q in study.select(exp, b, tags[b], tags[a])]
        if name != "published":
            changes(pools["published"], pools[name])
    if edges:
        boundaries(versions["filled"], pools["filled"], details)
        return
    for train, test in [("published", "published"), ("filled", "filled"),
                        ("dropped", "dropped"), ("filled", "published"),
                        ("published", "filled")]:
        print("training test", train, test)
        results = list(study.predict(pools[test], details, training=pools[train]))
        study.report("all", results)
        if test == "filled":
            original_ids = {q.row for q in pools["published"]}
            for exp in study.PAIRS:
                extra = [(q, e) for q, e in results if q.exp == exp and q.row not in original_ids]
                if extra:
                    print("added", exp, len(extra), sum(e[0]-e[1] for q, e in extra)/len(extra))
        if train == test:
            study.report("guard", [(q, e) for q, e in results if q.features[-1]])
            study.report("later", [(q, e) for q, e in results if q.later is not None])
            if blocks:
                study.sensitivity(pools[test], versions[test])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("pages", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--blocks", action="store_true")
    parser.add_argument("--edges", action="store_true")
    args = parser.parse_args()
    run(args.file, args.pages, args.details, args.blocks, args.edges)
