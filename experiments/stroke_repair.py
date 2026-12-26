"""T-170 correction. Separate buzz flags used as cues and as history."""
import argparse
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from statistics import mean
import sys

import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "buzz-marks")]
import plots
import stroke_restart as study

PAGES = {"244a": [218, 220, 222, 225, 228], "255b": [298, 300, 303, 306, 309]}


def masks(path, pages, tags):
    """Use the ten pages assigned in #3334, fitting against all of 2019."""
    with np.load(pages) as z:
        subset = BytesIO()
        np.savez(subset, **{f"{n}_{k}": z[f"{n}_{k}"] for ns in PAGES.values()
                            for n in ns for k in ("line", "buzz", "info")})
    subset.seek(0)
    obj = rdata.read_rda(path)
    table = obj["mtab"]
    table["base"] = obj["fitBool_baseline"]
    columns = "datetime depth_first BUZZ_pres base".split()
    data = {key: tuple(g[c].to_numpy(float, na_value=np.nan) for c in columns)
            for key, g in table.groupby(table["ind"].astype(str))}
    reader = plots.Plots(subset, data)
    restore, exclude = set(), set()
    for tag, expected in [("244a", (140, 136)), ("255b", (117, 84))]:
        name = "sw19_"+tag
        lost, drop = reader.lost(name), plots.hit_dives(reader, name)
        baseline = data[name][3].astype(bool)
        if (sorted(p["n"] for p in reader.of(name)) != PAGES[tag]
                or (lost.sum(), (lost & baseline).sum()) != expected):
            raise ValueError(f"Check Appendix B alignment for {tag}")
        print("repair", tag, lost.sum(), (lost & baseline).sum(), (drop & baseline).sum())
        for t, fill, omit in zip(data[name][0], lost, drop, strict=True):
            row = tags[tag][round(t*10)].row
            if fill:
                restore.add(row)
            if omit:
                exclude.add(row)
    return restore, exclude


def changed(tags, fill, drop):
    return {k: {t: r._replace(buzz=1 if r.row in fill else r.buzz,
                              base=r.base and r.row not in drop)
                for t, r in series.items()} for k, series in tags.items()}


def gain(results):
    groups = defaultdict(list)
    for r, errors in results:
        groups[r.exp].append(errors[0]-errors[1])
    if len(groups) == len(study.PAIRS):
        return mean(map(mean, groups.values()))


def run(path, pages, details):
    tags = study.read(path)
    restore, exclude = masks(path, pages, tags)
    pools = {}
    for name, fill, drop in [("published", set(), set()), ("filled", restore, set()),
                             ("dropped", set(), exclude)]:
        print("pool", name)
        pools[name] = study.sample(changed(tags, fill, drop))
    old, full = pools["published"], pools["filled"]
    if [(r.b, r.a, r.target) for r in old] != [(r.b, r.a, r.target) for r in full]:
        raise ValueError("Unexpected case change")
    pools["cue"] = [r._replace(cue=s.cue) for r, s in zip(old, full)]
    pools["history"] = [s._replace(cue=r.cue) for r, s in zip(old, full)]
    for name, rows in pools.items():
        print("version", name, len(rows))
        results = list(study.forecast(rows, details))
        study.diagnostics(tags, results)
        print("gain", name, gain(results))

    # Each minute can occur in multiple roles, including on training rows.
    by_row = {r.row: (k, t) for k, series in tags.items() for t, r in series.items()}
    links = defaultdict(list)
    for q in old:
        for row, offsets in [(q.a, (0, 1)), (q.b, (1, 2, 3))]:
            k, t = by_row[row]
            for back in offsets:
                minute = tags[k][t-600*back].row
                if minute in restore:
                    links[minute].append((q.b, "cue" if not back else "history"))
    for row in sorted(links):
        values = []
        for mark in ({row}, restore-{row}):
            rows = study.sample(changed(tags, mark, set()))
            values.append(gain(study.forecast(rows, False)))
        print("influence", row, *values, links[row])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("pages", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.file, args.pages, args.details)
