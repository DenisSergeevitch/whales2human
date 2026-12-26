"""T-340. Separate recipient, cue and matching changes in the Azores comparison."""
import argparse
from itertools import product
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "buzz-marks")]
import plots
import azores_decoys as study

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
    return {k: {t: r._replace(flag=1 if r.row in fill else r.flag,
                              base=r.base and r.row not in drop)
                for t, r in series.items()} for k, series in tags.items()}



def run(archive, tab, pages, details):
    tags = study.norway(archive)
    external = study.azores(tab)
    fill, drop = masks(archive, pages, tags)
    samples = []
    for name, data in [('original', tags), ('filled', changed(tags, fill, set())),
                       ('dropped', changed(tags, set(), drop))]:
        print('version', name)
        samples.append(study.replay(external, data, details))

    # All changes preserve binary eligibility before matching. We need
    # both versions even for minutes excluded by one of the match rules.
    for e, pair in study.PAIRS.items():
        full = changed(tags, fill, set())
        before = {r.b for r, _ in samples[0][e]}
        after = {r.b for r, _ in samples[1][e]}
        common = before & after
        print('membership', e, len(common), len(before-after), len(after-before))
        pools = []
        for data in (tags, full):
            pools.append({r.b: r for k in (0, 1)
                          for r in study.select(pair[k], data[pair[k]],
                                                data[pair[1-k]], external)})
        if pools[0].keys() != pools[1].keys():
            raise ValueError('Eligibility changed before matching')
        # Post hoc breakdown of the cue-only change on original trials.
        for tag in pair:
            added = [r for r, _ in samples[0][e]
                     if r.tag == tag and r.flag != pools[1][r.b].flag]
            if added:
                print('new alerts', tag, len(added), sum(r.y for r in added))
                for r in added:
                    print('alert', r.tag, r.b, r.a, r.y, r.p,
                          (r.p + .05 - r.y)**2 - (r.p - r.y)**2)
        for recipient, cue, match in product(range(2), repeat=3):
            code = f'{recipient}{cue}{match}'
            rows = [r._replace(flag=pools[cue][i].flag, matches=pools[match][i].matches)
                    for i, r in pools[recipient].items()]
            cases = list(study.sample(rows))
            if {r.b for r, _ in cases} != (after if match else before):
                raise ValueError('Unexpected membership')
            study.score(f'roles-{e}-{code}', cases)
            study.score(f'common-{e}-{code}', [(r, q) for r, q in cases if r.b in common])
            for tag in pair:
                study.score(f'direction-{tag}-{code}', [(r, q) for r, q in cases if r.tag == tag])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('tab', type=Path)
    parser.add_argument('pages', type=Path)
    parser.add_argument('--rows', action='store_true')
    args = parser.parse_args()
    run(args.archive, args.tab, args.pages, args.rows)
