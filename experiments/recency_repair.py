"""T-746 correction. Apply the T-2964 plot reader to 2019 only."""
import argparse
from dataclasses import replace
from pathlib import Path
from statistics import mean
import sys
import warnings

import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "buzz-marks")]
import buzz_recency_746 as study
import plots


def versions(path, pages):
    original = study.read(path)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        obj = rdata.read_rda(path)
    table = obj["mtab"]
    table["base"] = obj["fitBool_baseline"]
    data = {}
    for name, g in table.groupby(table["ind"].astype(str)):
        data[name] = tuple(g[col].to_numpy(float, na_value=np.nan)
                           for col in ("datetime", "depth_first", "BUZZ_pres", "base"))
    reader = plots.Plots(pages, data)
    filled, dropped = original.copy(), original.copy()
    baseline = 0
    for tag, expected in [("244a", 140), ("255b", 117)]:
        key, old = "sw19_"+tag, original[tag]
        t, depth, flags, base = data[key]
        np.testing.assert_array_equal(np.rint(t*10), old.t)
        np.testing.assert_array_equal(flags, old.mark)
        np.testing.assert_array_equal(depth, old.z)
        np.testing.assert_array_equal(base, old.base)
        lost = reader.lost(key)
        omit = plots.hit_dives(reader, key)
        if lost.sum() != expected:
            raise ValueError(f"Check Appendix B alignment for {tag}")
        baseline += (lost & old.base).sum()
        filled[tag] = replace(old, mark=np.where(lost, 1., old.mark))
        dropped[tag] = replace(old, base=old.base & ~omit)
        print("repair", tag, lost.sum(), (lost & old.base).sum(), (omit & old.base).sum(),
              "pages", [p["n"] for p in reader.of(key)])
    if baseline != 220:
        raise ValueError("Check baseline masks")
    return original, filled, dropped


def pooled(matches, pair):
    return [v for (recipient, *_), v in matches.items() if recipient in pair]


def contrast(original, changed):
    for tag in sorted(t for pair in study.LATE.values() for t in pair):
        a, b = [{k for k in data if k[0] == tag} for data in (original, changed)]
        for name, keys, data in [("kept", a & b, changed), ("lost", a-b, original),
                                 ("added", b-a, changed)]:
            print("pairs", tag, name, len(keys), sum(data[k] for k in keys))


def roles(original, filled):
    # Each affected deployment has one repaired tag. Choose the full
    # direction from the run in which the requested role was repaired.
    rates = []
    for label, recipients in [("original", set()), ("A", {"245a", "255c"}),
                              ("B", {"244a", "255b"}),
                              ("both", {"244a", "245a", "255b", "255c"})]:
        groups = []
        for pair in study.LATE.values():
            wins = [w for b in pair for w in pooled(filled if b in recipients else original, [b])]
            groups.append(mean(wins))
        rates.append(mean(groups))
        print("roles", label, *groups, rates[-1])
    base, a, b, both = rates
    print("changes A B interaction", a-base, b-base, both-a-b+base)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("pages", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    results = []
    for name, tags in zip(("original", "filled", "dropped"), versions(args.file, args.pages)):
        print("version", name)
        matches = {}
        study.run(tags, args.rows, matches)
        if results:
            contrast(results[0], matches)
        results.append(matches)
    roles(*results[:2])
