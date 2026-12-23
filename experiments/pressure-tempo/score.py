"""Does the same whale make the same rhythm at a different length when deeper? See plan.md.

Usage: python3 -I experiments/pressure-tempo/score.py S19A.csv S06_DIR
Needs NumPy and SciPy.
"""
import collections
import csv
import hashlib
import itertools
import pathlib
import re
import sys

import numpy as np
import scipy.io
import scipy.stats

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTH = {"מרץ": "03", "מאי": "05"}


def disputed(rows):
    """Rows of one coda credited to the wearers of two tags on one date. Both copies go.

    Copies have the same clicks within 2 ms and one clock offset per pair of tags.
    """
    own, pairs = collections.defaultdict(list), collections.defaultdict(list)
    for i, r in enumerate(rows):
        if r["Tag"] != "sw133b" and r["Focal"] and float(r["Focal"]) == 1:
            gaps = np.array([float(r[f"ICI{k}"] or 0) for k in range(1, 41)])
            own[r["Tag"][:-1]].append((r["Tag"], i, r["nClicks"], gaps))
    for calls in own.values():
        for n, (tag, i, count, gaps) in enumerate(calls):
            for other, j, size, more in calls[n + 1:]:
                if tag != other and count == size and np.abs(gaps - more).max() < .002:
                    pairs[tag, other].append((float(rows[i]["TsTo"]) - float(rows[j]["TsTo"]), i, j))
    skip = set()
    for found in pairs.values():
        clock = np.median([p[0] for p in found])
        skip |= {k for p in found if abs(p[0] - clock) < 1 for k in p[1:]}
    return skip


def read(path, folder):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    depth, out = {}, collections.defaultdict(list)
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    skip = disputed(rows)
    for i, r in enumerate(rows):
        if i in skip:
            continue
        kind = r["guy_coda_type"]
        if r["Tag"] == "sw133b" or not r["Focal"] or kind.endswith("i"):
            continue
        tag = r["Tag"]
        if tag not in depth:
            m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
            depth[tag] = m["p"].ravel(), float(m["fs"].squeeze())
        p, fs = depth[tag]
        t = float(r["TsTo"])
        k = int(round(t * fs))
        if k >= len(p):
            continue
        d, m, y = r["Date"].split("-")
        rhythm = re.sub(r"R\d$", "R", kind)
        voice = "own" if float(r["Focal"]) == 1 else "other"
        out[voice, f"{y}-{MONTH.get(m, m)}-{d}", tag, rhythm].append((t, max(p[k], 0), np.log(float(r["Duration"]))))
    return {k: np.array(v) for k, v in sorted(out.items())}


def strata(table, voice, shallow=0, drop=None):
    """Centered pressure, length and time of each stratum that qualifies."""
    for (v, date, tag, rhythm), a in table.items():
        a = a[a[:, 1] >= shallow]
        if v == voice and date != drop and len(a) >= 8:
            x = np.log10(1 + a[:, 1] / 10)
            if x.std(ddof=1) >= .1:
                yield date, tag, rhythm, x - x.mean(), a[:, 2] - a[:, 2].mean(), a[:, 0] - a[:, 0].mean()


def slopes(rows, timed=False):
    top, bottom = collections.Counter(), collections.Counter()
    for date, _, _, x, y, t in rows:
        if timed:
            x, y = (v - t * (v @ t) / (t @ t) for v in (x, y))
        top[date] += x @ y
        bottom[date] += x @ x
    return {d: top[d] / bottom[d] for d in sorted(top)}


def flips(v):
    v = np.asarray(v)
    signs = np.array(list(itertools.product((-1, 1), repeat=len(v))))
    return np.mean(np.abs(signs @ v) >= abs(v.sum()) - 1e-12)


def report(name, s):
    v = np.array(list(s.values()))
    half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    print(f"{name}: mean slope {v.mean():+.4f}  95% {v.mean() - half:+.4f} to {v.mean() + half:+.4f}  "
          f"p {flips(v):.4f}  dates {len(v)}  negative {np.sum(v < 0)}")
    return v.mean()


def main():
    table = read(*sys.argv[1:3])
    own = list(strata(table, "own"))
    s = slopes(own)
    report("P1 own calls", s)
    print("  by date", {d: round(float(v), 3) for d, v in s.items()})
    for date, tag, rhythm, x, y, _ in own:
        print(f"  {date} {tag} {rhythm:6} n {len(x):3}  slope {x @ y / (x @ x):+.3f}")
    report("P2 with call time", slopes(own, True))
    o = slopes(strata(table, "other"))
    report("P3 other voices", o)
    both = sorted(set(s) & set(o))
    report("P3 own minus other", {d: s[d] - o[d] for d in both})
    before = after = 0
    for d in s:
        slope = np.mean([v for e, v in s.items() if e != d])
        rows = [(x, y) for date, _, _, x, y, _ in own if date == d]
        before += sum(y @ y for _, y in rows) / sum(len(y) for _, y in rows)
        after += sum(((y - slope * x) ** 2).sum() for x, y in rows) / sum(len(y) for _, y in rows)
    print(f"P4 squared error {before / len(s):.6f} to {after / len(s):.6f}, change {100 * (after / before - 1):+.2f}%")
    size = collections.Counter()
    for date, _, _, x, _, _ in own:
        size[date] += len(x)
    big = max(size, key=size.get)
    report(f"without {big}", {d: v for d, v in s.items() if d != big})
    report("calls at 5 m or deeper", slopes(strata(table, "own", 5)))
    for rhythm in ("1+1+3", "5R"):  # added after the result
        rows = [r for r in own if r[2] == rhythm]
        report(f"post hoc, {rhythm} only", slopes(rows))
        report(f"post hoc, {rhythm} with call time", slopes(rows, True))
    print(f"spread of ln length inside strata {(before / len(s)) ** .5:.3f}")
    print("calls", sum(size.values()), "strata", len(own))


if __name__ == "__main__":
    main()
