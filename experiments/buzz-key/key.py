"""T-3375. Compare listed feeding buzzes to original, restored and unplotted minutes."""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import ARCHIVE, HERE, archive, minute_files, rebuild, reference

MINUTE = 60_000
BLOCKS = ["241", "243 244 245", "248", "250", "253 254 255", "259"]
BLOCK = {d: b.split()[0] for b in BLOCKS for d in b.split()}


def ms(x):
    x = np.asarray(x, float)
    if not np.isfinite(x).all():
        raise ValueError("Missing timestamp")
    return np.rint(1000 * x).astype(np.int64)


def counts(starts, t, shift=0, pad=0):
    """Sorted millisecond starts + shift against [t - pad, t + 60s + pad)."""
    return (starts.searchsorted(t + MINUTE + pad - shift)
            - starts.searchsorted(t - pad - shift))


def finite(x):
    return np.isfinite(x.to_numpy(float, na_value=np.nan))


def attach(m, events):
    # No substitution of one recorder for another on the same animal.
    tables, links = [], []
    for tag in sorted(set(m.ind) | set(events.Deploy)):
        raw = events[events.Deploy == tag]
        supported = finite(raw.GMTtime).any()
        buzz = raw[raw.label == "BUZZ"].copy()
        buzz["minute_row"] = 0
        g = m[m.ind == tag].copy()
        if len(g):
            t = ms(g.datetime)
            if np.any(np.diff(t) != MINUTE):
                raise ValueError(tag)
            loc = finite(buzz.GMTtime)
            starts = ms(buzz.GMTtime[loc])
            target = (starts - t[0]) // MINUTE
            good = (target >= 0) & (target < len(t))
            buzz.loc[buzz.index[loc][good], "minute_row"] = g.index.to_numpy()[target[good]]
            starts.sort()
            g["supported"] = supported
            # An edge check only. Interior gaps can lack annotation too.
            spans = ms(raw.GMTtime[finite(raw.GMTtime)])
            g["bracketed"] = ((t >= spans.min()) & (t + MINUTE <= spans.max())
                              if supported else False)
            g["block"] = BLOCK[tag[5:8]]
            g["repaired"] = g.BUZZ_pres.mask(g["add"] > 0, 1)
            g["interior"] = g.BUZZ_pres.notna().rolling(3, center=True).sum().eq(3)
            for name, shift, pad in [
                ("count", 0, 0), ("definite", 0, -1000), ("possible", 0, 1000),
                ("early", -1000, 0), ("late", 1000, 0),
                ("prior", -MINUTE, 0), ("next", MINUTE, 0),
            ]:
                g[name] = counts(starts, t, shift, pad) if supported else -1
            if supported and g["count"].sum() != good.sum():
                raise ValueError("Start assignment disagrees with interval count")
            tables.append(g)
        links.append(buzz)
    return pd.concat(tables).sort_index(), pd.concat(links).sort_index()


def summary(g):
    q = g[g.supported & g.BUZZ_pres.notna()]
    y, a, r = q["count"] > 0, q.BUZZ_pres == 1, q.repaired == 1
    added = q[q["add"] > 0]
    stats = dict(
        rows=len(g), finite=g.BUZZ_pres.count(), compared=len(q),
        baseline=q.baseline.sum(), starts=q["count"].sum(), positive=y.sum(),
        original_only=(a & ~y).sum(), event_only=(~a & y).sum(),
        repaired_only=(r & ~y).sum(), extra=(~r & y).sum(),
        baseline_conflicts=((r != y) & q.baseline).sum(),
        unbracketed=(~q.bracketed).sum(),
        unbracketed_conflicts=((r != y) & ~q.bracketed).sum(),
        additions=len(added), with_start=(added["count"] > 0).sum(),
        same_count=(added["count"] == added["add"]).sum(),
        robust=(added.definite > 0).sum(), impossible=(added.possible == 0).sum(),
        untested=q.unchecked.sum(), untested_ones=(q.unchecked & a).sum(),
        untested_extra=(q.unchecked & y & ~a).sum(), untested_lost=(q.unchecked & ~y & a).sum(),
        NA_starts=g.loc[g.BUZZ_pres.isna() & g.supported, "count"].sum(),
    )
    return {k: int(v) for k, v in stats.items()}


def controls(g):
    q = g[g.interior & g.supported]
    print("finite contiguous triples", len(q), "errors for event shifts -60, 0, +60 s")
    for col in ["BUZZ_pres", "repaired"]:
        print(col, *((q[col] != (q[j] > 0)).sum() for j in ["prior", "count", "next"]))
    q = g[g.BUZZ_pres.notna() & g.supported]
    print("all supported flags", len(q), "errors for event shifts -1, 0, +1 s")
    for col in ["BUZZ_pres", "repaired"]:
        print(col, *((q[col] != (q[j] > 0)).sum() for j in ["early", "count", "late"]))
    print("omitted block, compared, original errors, repaired errors")
    for b in sorted(q.block.unique()):
        u = q[q.block != b]
        print(b, len(u), *((u[c] != (u["count"] > 0)).sum() for c in ["BUZZ_pres", "repaired"]))


def clocks(m, events, full):
    print("tag, events, origin span (ms), native audited, tag/UTC count errors,"
          " coincident depths, within 1 cm, common, within 1 cm (-60, 0, +60 s)")
    for tag in sorted(set(m.ind) | set(events.Deploy)):
        e = events[events.Deploy == tag]
        x = full[full.Deploy == tag]
        w = m[m.ind == tag]
        use = finite(e.GMTtime) & finite(e.sfromtot)
        offset = ms(e.GMTtime[use]) - ms(e.sfromtot[use])
        print(tag, len(e), "-" if not len(offset) else np.ptp(offset), end=" ")
        u = x[finite(x.nBUZZ) & (x.audits > 0)]
        print(len(u), end=" ")
        for stamp, col in [("sfromtot", "sfromtot"), ("GMTtime", "datetime")]:
            ok = (e.label == "BUZZ") & finite(e[stamp])
            if not len(offset) or not len(u):
                print("-", end=" ")
            else:
                y = counts(np.sort(ms(e.loc[ok, stamp])), ms(u[col]))
                print((y != u.nBUZZ.to_numpy()).sum(), end=" ")
        dep = pd.Series(x.depth_first.to_numpy(float), index=ms(x.datetime))
        if not dep.index.is_unique:
            raise ValueError("Duplicate UTC")
        t = ms(w.datetime)
        errs = np.abs(np.array([dep.reindex(t + d).to_numpy()
                                for d in [-MINUTE, 0, MINUTE]]) - w.depth_first.to_numpy(float))
        valid = np.isfinite(errs).all(axis=0)
        print(np.isfinite(errs[1]).sum(), (errs[1] <= .01).sum(), valid.sum(),
              *(errs[:, valid] <= .01).sum(axis=1))


def exports(full, small):
    keys = ["ind", "ms", "cm"]

    def prepare(x):
        ok = finite(x.sfromtot) & finite(x.depth_mean) & x.ind.notna()
        q = x.loc[ok, ["ind", "nBUZZ"]].copy()
        q["ms"] = ms(x.sfromtot[ok])
        q["cm"] = np.rint(x.depth_mean[ok] * 100).astype(int)
        dup = q.duplicated(keys, keep=False)
        print("records, no key, ambiguous", len(x), (~ok).sum(), dup.sum())
        return q[~dup]

    a = prepare(full)
    b = prepare(small[small.ind.str.startswith("sw19_")])
    joined = a.merge(b, on=keys, how="outer", validate="1:1", indicator=True)
    q = joined.dropna(subset=["nBUZZ_x", "nBUZZ_y"])
    print("large only, small only, both, finite pairs, differences",
          *((joined._merge == s).sum() for s in ["left_only", "right_only", "both"]),
          len(q), (q.nBUZZ_x != q.nBUZZ_y).sum())


def write(frame, path, index):
    frame.to_csv(path, index_label=index, lineterminator="\n", float_format="%.6f")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--pages", type=Path, help="regenerate the T-2964 reference from plots.py output")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    dest = args.out.resolve()
    if dest.is_relative_to(HERE.parents[1]):
        p.error("Keep working files outside this repository")
    dest.mkdir(exist_ok=True, parents=True)
    m, small = minute_files(args.folder)
    source = HERE / "reference.csv"
    if args.pages:
        fresh = dest / "reference.csv"
        rebuild(args.folder, args.pages, m, fresh)
        if fresh.read_text(encoding="utf-8") != source.read_text(encoding="utf-8"):
            raise ValueError("Rebuilt reference differs from T-3375")
    m = reference(m, source)
    e, full = archive(args.archive or args.folder / ARCHIVE)
    m, buzz = attach(m, e)
    q = buzz[finite(buzz.GMTtime)]
    print("BUZZ rows, UTC missing, elapsed missing, repeated UTC ms, no minute",
          len(buzz), len(buzz) - len(q), (~finite(buzz.sfromtot)).sum(),
          q.assign(ms=ms(q.GMTtime)).duplicated(["Deploy", "ms"]).sum(), (buzz.minute_row == 0).sum())
    print("all", summary(m))
    print("baseline", summary(m[m.baseline]))
    print("BUZZ outside minute tables", buzz[buzz.minute_row == 0].groupby("Deploy").size().to_dict())
    table = pd.DataFrame({k: summary(g) for k, g in m.groupby("ind")}).T
    write(table, dest / "summary.csv", "deployment")
    write(m.drop(columns="depth_first"), dest / "minutes.csv", "minute_row")
    write(buzz.drop(columns=["ind", "label"]), dest / "events.csv", "event_row")
    print("repaired conflicts by minute row",
          *m.index[m.supported & m.repaired.notna() & (m.repaired != (m["count"] > 0))])
    controls(m)
    clocks(m, e, full)
    exports(full, small)


if __name__ == "__main__":
    main()
