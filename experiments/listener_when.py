"""When does the T-1816 exchange rule admit a moment? No movement outcomes."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path

import numpy as np
from scipy.io import loadmat


HERE = Path(__file__).parent
US = 1_000_000
BIG = "2015-03-02"
EXTRA = "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6"


def checked(path, expected):
    b = path.read_bytes()
    if sha256(b).hexdigest() != expected:
        raise ValueError(f"Different version of {path.name}")
    return b


def dates():
    for line in (HERE / "listener-when-plan.md").read_text().splitlines():
        if line.startswith("| 20"):
            date, tag, *nums = line.strip("|").split("|")
            yield date.strip(), tag.strip(), *map(int, nums)


def read_calls(table, hashes):
    raw = checked(table, hashes["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    calls = {tag: [] for _, tag, *_ in dates()}
    for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        tag = r["Date"][-2:] + "_" + r["Tag"][2:]
        if tag not in calls or not r["Focal"]:
            continue
        s = Decimal(r["TsTo"])
        e = s + sum(Decimal(r[f"ICI{i}"] or 0) for i in range(1, 41))
        name, k = r["guy_coda_type"], int(Decimal(r["nClicks"]))
        kind = next(i for i, ok in enumerate((name.startswith("1+1+3"), name.startswith("5R"),
                                              k == 4, k >= 6, True)) if ok)
        a, b = [int((x*US).to_integral_value(rounding=ROUND_HALF_UP)) for x in (s, e)]
        calls[tag].append((a, b, int(Decimal(r["Focal"])), kind))
    for _, tag, on, off, other, own, _ in dates():
        rows = np.array(sorted(calls[tag]), dtype=np.int64)
        clean = np.r_[True, np.diff(rows[:, 0]) >= 10000]
        rows = rows[clean & (rows[:, 0] >= on*US) & (rows[:, 1] < off*US)]
        a, b = [rows[rows[:, 2] == i, :2] for i in (0, 1)]
        assert (len(a), len(b)) == (other, own) and len(rows) == other+own
        calls[tag] = a, np.sort(b[:, 1])
    return calls


def screens(folder, hashes, tag, on, off):
    name = "sw" + tag + ("prh13.mat" if tag == "16_134a" else "prh10.mat")
    keys = ["p", "pitch", "roll", "head"]
    m = loadmat(BytesIO(checked(folder / name, hashes["S06/" + name])), variable_names=keys+["fs"])
    f, size = m["fs"].item(), m["p"].size
    j = np.rint(np.arange(int(size/f*10))*f/10).astype(int)
    j = j[j < size]
    n = len(j)//10
    j = j[:n*10].reshape(n, 10)
    valid = np.logical_and.reduce([np.isfinite(m[k].ravel()[j]) for k in keys])
    deep = np.flatnonzero(valid[:, 0] & (m["p"].ravel()[j[:, 0]] > 5))
    until = min(off-5, int(deep[-1]) if len(deep) else 0)
    # Fine at r-25 through r+59 is equivalent to complete samples
    # from r-35 through r+69 inside the stated bounds.
    missing = np.r_[0, (~valid.all(axis=1)).cumsum()]
    r = np.arange(40, min(n-12, until)-60)
    before = np.zeros(n, bool)
    before[r] = missing[r-35] == missing[r+70]
    t = np.arange(n)
    after = (t >= on+45) & (t+65 < until)
    if tag == "15_078a":
        after &= (t-10 > 3999) | (t+31 < 3999)
    return before, after


def schedule(ends, before, after):
    breaks = np.flatnonzero(np.diff(ends) > 60*US)
    first = ends[np.r_[0, breaks+1]] // US
    last = ends[np.r_[breaks, len(ends)-1]] // US
    sizes = (last-first)//5 + 1
    # Build all candidate steps at once, retaining the exchange index.
    group = np.repeat(np.arange(len(sizes)), sizes)
    offset = np.arange(len(group)) - (sizes.cumsum()-sizes)[group]
    raw = first[group] + 5*(offset+1)
    ok = (raw < len(before)) & before[np.minimum(raw, len(before)-1)]
    r, g = raw[ok], group[ok]
    counts = np.bincount(g, minlength=len(sizes))
    start = counts.cumsum()-counts
    keep = (counts[g] >= 16) & after[r//5*5]
    sixteenth = r[start[g[keep]]+15]
    r = r[keep]
    threshold = (np.maximum(r, sixteenth)-5)*US
    witness = ends[np.searchsorted(ends, threshold)]
    t = r//5*5
    # Different exchanges are more than 60 s apart; no snapped ties.
    assert np.all(np.diff(t) > 0)
    return t, witness, (r-5)*US


def forward(ends, before, after):
    t = np.flatnonzero(before & after)
    t = t[t % 5 == 0]
    first = np.maximum.accumulate(np.where(np.r_[True, np.diff(ends) > 60*US], ends, -1))
    i = np.searchsorted(ends, t*US)-1
    return t[(i >= 0) & (ends[i] >= (t-60)*US) & (first[i] <= (t-80)*US)]


def recent(ends, t):
    return np.searchsorted(ends, t*US) > np.searchsorted(ends, (t-5)*US)


def measure(rows, other, own):
    t, w, lower = rows
    heard, mine = recent(other, t), recent(own, t)
    # An earlier witness at or after (r-5) must lie in [t-5,t).
    assert np.all((w >= t*US) | heard | mine)
    ends = np.sort(np.r_[other, own])
    needs_end = ends[np.searchsorted(ends, lower)] >= t*US
    wait = w-t*US
    assert np.all(~needs_end | (wait >= 0))
    return np.column_stack((t, heard, mine, wait, needs_end))


def totals(rows):
    t, h, m, wait, end = rows.T
    cell = 2*h + m
    bins = np.searchsorted([0, 10*US, 60*US], wait, side="right")
    return np.column_stack([np.bincount(4*cell+bins, minlength=16).reshape(4, 4),
                            np.bincount(cell[wait == 0], minlength=4),
                            np.bincount(cell[end == 1], minlength=4)])


def gap(table):
    by_cue = table[:, :4].reshape(2, 2, 4).sum(axis=1)
    bases = by_cue.sum(axis=1)
    if min(bases) == 0:
        return np.nan
    return by_cue[1, 0]/bases[1] - by_cue[0, 0]/bases[0]


def copies(date, calls, own, masks, on, off, cap, details):
    rng = np.random.default_rng([20270101, int(date.replace("-", "")), 0])
    out = []
    for _ in range(5994):
        for _ in range(200):
            step = int(rng.integers(60*US, 600*US+1))
            if not rng.integers(0, 2):
                step = -step
            moved = calls+step
            moved = moved[(moved[:, 0] >= on*US) & (moved[:, 1] < off*US)]
            if len(moved) >= 3 and 10*len(moved) >= 7*len(calls):
                break
        else:
            raise RuntimeError("No acceptable shift")
        other = np.sort(moved[:, 1])
        rows = schedule(np.sort(np.r_[other, own]), *masks)
        n = len(rows[0])
        if n < 16:
            continue
        a = int(rng.integers(0, max(n-cap, 0)+1))
        sample = measure([x[a:a+cap] for x in rows], other, own)
        tab = totals(sample)
        out.append(tab)
        if details:
            print("copy", date, len(out), step, n, a, *tab.ravel())
        if len(out) == 999:
            return np.array(out)
    raise RuntimeError("Not enough copies")


def main(folder, table, details):
    hashes = {s.split()[1]: s.split()[0] for s in (HERE/"inputs.sha256").read_text().splitlines()
              if len(s.split()) == 2 and len(s.split()[0]) == 64}
    hashes["S06/sw16_134aprh13.mat"] = EXTRA
    calls = read_calls(table, hashes)
    observed, displaced, waits = {}, {}, []
    for date, tag, on, off, _, _, cap in dates():
        masks = screens(folder, hashes, tag, on, off)
        c, own = calls[tag]
        other = np.sort(c[:, 1])
        ends = np.sort(np.r_[other, own])
        rows = measure(schedule(ends, *masks), other, own)
        assert len(rows) == cap, (tag, len(rows), cap)
        t = rows[:, 0]
        live = forward(ends, *masks)
        shared = np.intersect1d(t, live)
        new = np.setdiff1d(live, t)
        print("grid", date, len(t), *[n for x in (shared, new)
                                     for n in (len(x), recent(other, x).sum())])
        if details:
            for row in rows:
                print("row", date, *row)
            for u, h in zip(live, recent(other, live)):
                print("live", date, u, int(h))
        waits.extend((-w, date, u) for u, _, _, w, _ in rows)
        observed[date] = totals(rows)
        displaced[date] = copies(date, c, own, masks, on, off, cap, details)
    assert len(waits) == 1923 and len(observed) == 13
    w, date, t = min(waits)
    print("longest", date, t, -w)
    all_dates = sum(observed.values())
    for date, tab in observed.items():
        print("date", date, *tab.ravel(), f"{gap(tab):.9f}", f"{gap(all_dates-tab):.9f}")
    for label, keep in (("all", list(observed)), ("without", [d for d in observed if d != BIG])):
        tab = sum(observed[d] for d in keep)
        for i, row in enumerate(tab):
            print("cell", label, i//2, i%2, *row)
        delta = gap(tab)
        values = np.sort([gap(x) for x in sum(displaced[d] for d in keep)])
        assert np.isfinite(values).all() and np.isfinite(delta)
        print("gap", label, *(f"{v:.9f}" for v in [delta, *values[[24, 499, 974]]]),
              (values >= delta).sum(), len(values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use assertions")
    main(args.folder, args.table, args.details)
