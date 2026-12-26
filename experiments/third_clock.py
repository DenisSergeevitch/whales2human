"""Audit the two-minute closure labels of T-641 without refitting."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from third_depth import read, windows

ORIGIN = 1568275394.4
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def pressure(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("S429C version")
    data = {}
    count = 0
    with path.open("rb") as stream:
        next(stream)
        for line in stream:
            if b'"sw19_255c"' in line:
                _, time, tag, z = line.split()
                if tag == b'"sw19_255c"' and time != b"NA":
                    count += 1
                    data.setdefault(float(time), np.nan if z == b"NA" else float(z))
    print("listed and unique", count, len(data))
    t, z = np.array(sorted(data.items())).T

    def at(ticks, shift):
        # Work in local seconds. Minute boundaries are exact tenths.
        x = (int(ticks) - round(ORIGIN*10))/10 - shift
        j = t.searchsorted(x)
        if j < len(t) and t[j] == x:
            return z[j]
        if j == 0 or j == len(t) or t[j] - t[j-1] > 3:
            return np.nan
        return z[j-1] + (z[j]-z[j-1])*(x-t[j-1])/(t[j]-t[j-1])
    return at


def losses(rows, tag):
    if len(rows) < 2:
        print(tag, len(rows), "insufficient for rotation")
        return
    old, new, flag, projected, closing = np.array(rows).T
    p = .25 + .5*projected
    rotated = (flag.sum()-flag)/(len(rows)-1)
    for name, y in (("lagged", old), ("aligned", new)):
        base = (p-y)**2
        delta = (p+.05-y)**2 - base
        errors = np.stack((base, base+flag*delta, base+rotated*delta), axis=1)
        for label, keep in (("all", flag >= 0), ("zero", flag == 0), ("start", flag == 1),
                            ("already", closing == 1), ("other", closing == 0)):
            if keep.any():
                print(tag, name, label, int(keep.sum()), int(y[keep].sum()),
                      *errors[keep].mean(axis=0).round(8))


def challenge(primary, outcomes, subset=False):
    # Expected squared error across assignments, with identity allowed.
    for label in (("aligned",) if subset else ("all", "covered", "aligned")):
        cases = [r for r in primary if label == "all" or r.row_a in outcomes]
        blocks = np.array([r.t//6000 for r in cases])
        flag = np.array([r.x[-1] for r in cases])
        local = np.array([flag[blocks == k].mean() for k in blocks])
        mixed = (local > 0) & (local < 1)
        p = np.array([.25 + .5*r.projected for r in cases])
        y = np.array([outcomes[r.row_a] if label == "aligned" else r.y for r in cases])
        base = (p-y)**2
        delta = (p+.05-y)**2 - base
        scores = np.stack([base, base+flag*delta, base+delta, base+local*delta], axis=1)
        for name, mask in (("all", flag >= 0), ("mixed", mixed)):
            if mask.any():
                print("challenge", label, name, mask.sum(), *scores[mask].mean(axis=0).round(8))
        if label == "aligned" and not subset:
            group = np.array([(r.t-primary[0].t)//18000 for r in cases])
            for g in np.unique(group):
                print("keep outside", g, (group != g).sum(),
                      (-flag*delta)[group != g].mean())
    if subset:
        return
    for missing in (0, 1):
        change = [(.1*(outcomes.get(r.row_a, missing)-(.25+.5*r.projected))-.0025)*r.x[-1]
                  for r in primary]
        print("missing as", missing, np.mean(change))


def plot_reader(path):
    sys.path.insert(0, str(Path(__file__).resolve().parent / "buzz-marks"))
    import plots

    plots.pinned(path, "plots")
    _, _, line, _ = plots.page((path, 313), black_only=True)
    t, first, counts = np.unique(line[:, 0], return_index=True, return_counts=True)
    z = line[first, 1]
    for k in np.flatnonzero(counts > 1):
        z[k] = np.median(line[first[k]:first[k]+counts[k], 1])
    print("vertices and unique times", len(line), len(t))

    def at(ticks, shift):
        x = (int(ticks) % 864000)/10 + plots.LAG - shift
        j = t.searchsorted(x)
        if j < len(t) and t[j] == x:
            return z[j]
        if j == 0 or j == len(t) or t[j]-t[j-1] > 6.1:
            return np.nan
        return np.interp(x, t[j-1:j+1], z[j-1:j+1])
    return at


def validate(at, listed, cases, c):
    check = np.abs([at(t, 0)-z for t, z in zip(c.time, c.depth)])
    errors = []
    for r in cases:
        for_t = (r.t, r.t+1200)
        pair = [abs(at(t, 0)-listed(t, 0)) for t in for_t]
        if np.isfinite(pair).all():
            errors.extend(pair)
    print("minute and click checks", np.isfinite(check).sum(), np.nanmedian(check),
          len(errors)//2, np.median(errors), max(errors, default=None))
    if (np.isfinite(check).sum() < 200 or np.nanmedian(check) >= 1
            or len(errors) < 200 or np.median(errors) >= 1):
        raise ValueError("Plot alignment failed")


def run(root, file, details, pdf):
    tracks = read(root, 1)
    b, c = tracks["255b"], tracks["255c"]
    primary = list(windows(tracks, "255d", False))
    swapped = {r.row_a: r.y for r in windows(tracks, "255d", True)}
    if len(primary) != 232 or {r.row_a for r in primary} != swapped.keys():
        raise ValueError("Original sample changed")
    swap = {r.row_a for r in primary if r.y != swapped[r.row_a]}
    print("swap", len(swap), Counter((int(r.x[-1]), r.y) for r in primary))
    listed = pressure(file)
    known = audit(primary, swap, swapped, b, c, listed, details)
    if pdf:
        print("Appendix B")
        trace = plot_reader(pdf)
        validate(trace, listed, primary, c)
        chart = audit(primary, swap, swapped, b, c, trace, details)
        print("disagreements", sorted(k for k in chart if k in known and chart[k] != known[k]))
        extra = {k: v for k, v in chart.items() if k not in known}
        print("extra", len(extra), Counter((int(r.x[-1]), r.y, extra[r.row_a])
                                          for r in primary if r.row_a in extra))
        if extra:
            challenge([r for r in primary if r.row_a in extra], extra, subset=True)


def audit(primary, swap, swapped, b, c, at, details):
    changes, stable, outcomes = [], [], {}
    for shift in (-2, 0, 2):
        err = np.abs([at(t, shift)-z for t, z in zip(c.time, c.depth)])
        good = np.isfinite(err)
        print("check", shift, good.sum(), np.nanmedian(err), np.nanmax(err))
        if shift == 0 and (good.sum() < 50 or np.nanmedian(err) >= 1):
            raise ValueError("C clock failed")
        tally, rows, changed, same = Counter(), [], set(), set()
        for r in primary:
            i = b.time.searchsorted(r.t)
            flag = int(r.x[-1])
            z = np.array([at(r.t, shift), at(r.t+1200, shift)])
            if not np.isfinite(z).all():
                tally[flag, "missing", *np.isfinite(z).astype(int)] += 1
                continue
            gaps = abs(b.depth[[i, i+2]]-z)
            margin = gaps[0]-gaps[1]-10
            y = int(margin >= 0)
            if shift == 0:
                outcomes[r.row_a] = y
            tally[flag, r.y, y] += 1
            (changed if y != r.y else same).add(r.row_a)
            rows.append((r.y, y, flag, r.projected, r.x[2]-r.x[3] >= 10))
            if details:
                print("row", shift, r.row_a, r.row_b, r.row_c, flag, r.y, y,
                      swapped[r.row_a], r.projected, int(rows[-1][-1]), margin)
        changes.append(changed)
        stable.append(same)
        print("coverage", shift, dict(tally))
        print("changes, missed, possible", shift, len(changed), len(changed-swap),
              len(primary)-len(same))
        losses(rows, shift)
    challenge(primary, outcomes)
    certain, unchanged = set.intersection(*changes), set.intersection(*stable)
    print("bounds", len(certain), len(primary)-len(unchanged), "missed", len(certain-swap))
    print("robust rows", sorted(certain))
    blocks = {r.row_a: (r.t-primary[0].t)//18000 for r in primary}
    for block in sorted(set(blocks.values())):
        keep = {k for k, v in blocks.items() if v != block}
        print("omit", block, len(keep), len(keep & certain), len(keep-unchanged))
    return outcomes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("file", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--plots", type=Path, help="optional S300F Appendix B PDF")
    args = parser.parse_args()
    run(args.root, args.file, args.rows, args.plots)
