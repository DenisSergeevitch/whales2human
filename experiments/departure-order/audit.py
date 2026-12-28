"""Audit the order of the T-1384 pressure crossings. See plan.md."""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / "left-before-click"), str(EXP.parent / "tools")]
import left_before_click as old
from s06 import FAULTS

OFFSET = {t: o for day in old.DATES for g in old.cs.SHARED_CLICKS[day] for t, o in g.items()}
OFFSET.update(sw15_061a=-4986, sw15_090c=4789)


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Digest mismatch: {path.name}")


def inputs(folder):
    pins = {
        line.split()[-1]: line.split()[0]
        for line in (EXP / "inputs.sha256").read_text().splitlines()
        if "prh10.mat" in line
    }
    with (EXP / "behaviour-labels/deployments.csv").open() as f:
        wear = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
    pressure = {}
    for tag, shift in OFFSET.items():
        if tag == "sw15_078d":
            continue
        name = f"S06/{tag}prh10.mat"
        verify(folder / name, pins[name])
        m = loadmat(folder / name, variable_names=["p", "fs"])
        if m["fs"].item() != 10:
            raise ValueError(tag)
        p = m["p"].ravel().astype(float)
        time = np.arange(len(p)) / 10
        on, off = wear[tag]
        valid = (time >= on) & (time <= off) & np.isfinite(p)
        for start, end in FAULTS.get(tag, []):
            valid &= (time < start - 1) | (time > end + 1)
        if tag == "sw15_078c":
            valid &= (time <= 16316) | (time >= 16376)
        if tag == "sw15_091a":
            time[time >= 6432] += 11.23
        pressure[tag] = (time + shift, p, valid)

    verify(folder / "clall.txt", old.cs.SHA256)
    rows = {tag: {} for tag in OFFSET}
    with (folder / "clall.txt").open() as f:
        next(f)
        for line in f:
            if "sw1" not in line:
                continue
            _, s, label, z = line.split()
            tag = label.strip('"')
            if tag in rows:
                rows[tag].setdefault(float(s), float(z) if z != "NA" else np.nan)
    return pressure, {t: np.array(sorted(q.items())).T for t, q in rows.items()}


def covered(track, i, j):
    time, _, valid = track
    return 0 <= i <= j < len(time) and valid[i : j + 1].all() and time[j] - time[i] <= (j - i) / 10 + 1e-7


def crossing(track, mark):
    if track is None:
        return None
    time, p, _ = track
    j = time.searchsorted(mark, side="right") - 1
    if j < 0 or mark - time[j] >= 0.1 or p[j] < 10:
        return None
    up = np.flatnonzero(p[:j] < 10)
    if len(up) and covered(track, up[-1], j):
        return tuple(time[up[-1] : up[-1] + 2])
    return None


def history(track, mark):
    if track is None:
        return "-"
    time, p, _ = track
    i, k, j = time.searchsorted([mark - 65, mark - 15, mark - 5])
    end = time.searchsorted(mark - 5, side="right") - 1
    if not covered(track, i - 1, end) or time[end] < mark - 5.1:
        return "-"
    return f"{p[j - 1] - p[k - 1]:+.2f}/{'up' if max(p[i : end + 1]) < 10 else 'deep'}"


def counts(marks, low, high):
    """N(t) in [t-60,t) changes just after a mark or a mark plus 60."""
    ends = np.r_[marks, marks + 60]
    # At a breakpoint the old count still holds. Just after, both ends move.
    ends = ends[(low <= ends) & (ends < high)]
    n = np.r_[
        marks.searchsorted(low) - marks.searchsorted(low - 60),
        marks.searchsorted(ends, "right") - (marks + 60).searchsorted(ends, "right"),
    ]
    return int(n.min()), int(n.max())


def companion(track, marks, b, skip):
    if track is None:
        return "no wear record"
    time, p, _ = track
    lo, hi = b[0] + skip[0] - 5, b[1] + skip[1] + 5
    i, j = time.searchsorted([lo, hi], side="right") - 1
    if not covered(track, i, j) or hi - time[j] >= 0.1:
        return "uncovered"
    state = "up" if max(p[i : j + 1]) < 10 else "deep" if min(p[i : j + 1]) >= 10 else "mixed"
    if not covered(track, time.searchsorted(lo - 61, "right") - 1, j):
        return state + "/incomplete"
    n, m = counts(marks, lo - 1, hi)
    return f"{state}/{n}..{m}"


def order(b, ref, stress=True, sound=False):
    if b is None or ref is None:
        return "-"
    delta = 5 if stress else 0
    if b[1] < ref[0] - delta:
        return "<"
    if b[0] > ref[1] + delta + int(sound and stress):
        return ">"
    return "?"


def copies(clicks, pair, x, y, second):
    """Post-score check: does either screen touch B's first ten marks?"""

    def series(tag):
        t = clicks[tag][0]
        if tag == "sw15_078c":
            t = t[t >= 16376] if "sw15_078d" in pair else t[t <= 16316]
        return t + OFFSET[tag]

    a, b = series(x), series(y)
    i = b.searchsorted(second)

    def match(displacement, steps):
        for k in range(i, min(i + 10, len(b) - steps)):
            at = b[k] - displacement
            if steps == 4:
                j = a.searchsorted(at)
                js = range(max(0, j - 9), min(len(a) - steps, j + 10))
            else:
                lo, hi = a.searchsorted([at - 15, at + 15])
                js = range(lo, min(len(a) - steps, hi))
            for j in js:
                if steps == 4 and abs(a[j] - at) >= 2.5:
                    continue
                gaps = np.diff(a[j : j + steps + 1]) - np.diff(b[k : k + steps + 1])
                if max(abs(gaps)) < (0.002 if steps == 4 else 0.003):
                    return "1"
        return "0"

    return "/".join("".join(match(d, steps) for d in (-60, 0, 60)) for steps in (4, 3))


def score(pressure, clicks):
    rows = []
    details = []
    print("row A>B flags raw speed B-A B-first B-tenth (nominal/stress) history third")
    for n, (date, pair, first, y, offset, second, depth, shared) in enumerate(old.joint(clicks), 1):
        (x,) = set(pair) - {y}
        a, b = crossing(pressure.get(x), first), crossing(pressure.get(y), second)
        raw = "-"
        if y in pressure:
            q = old.left(pressure[y][1], 10, second - offset) + offset
            raw = "<" if q < first else ">"
        short = False
        for tag, start in [(y, second), (x, first)]:
            times = clicks[tag][0] + OFFSET[tag]
            i = times.searchsorted(start)
            assert times[i] == start
            short |= min(np.diff(times[i : i + 10])) <= 0.25
        tenth = times[i + 9]
        flags = ("S" if shared else ".") + ("Q" if short else ".") + ("F" if second - first <= 5 else ".")
        refs = [a, (first, first), (tenth, tenth)]
        pairs = [order(b, r, False) + order(b, r, True, k > 0) for k, r in enumerate(refs)]
        details.append(
            (
                n,
                second - first,
                b[1] - a[1] if a and b else np.nan,
                b[1] - first if b else np.nan,
                b[1] - tenth if b else np.nan,
                copies(clicks, pair, x, y, second),
            )
        )
        others = []
        if b:
            for t in sorted(OFFSET):
                if not t.startswith(date) or t in pair:
                    continue
                marks = clicks[t][0] + OFFSET[t]
                base = companion(pressure.get(t), marks, b, (0, 0))
                # Convert a late c/d timestamp onto a/b time, or vice versa.
                shift = (9, 17) if "sw15_078d" in pair else (-17, -9) if t == "sw15_078d" else (0, 0)
                corrected = companion(pressure.get(t), marks, b, shift)
                others.append(t[-1] + ":" + (base + "->" if shift != (0, 0) else "") + corrected)
        print(
            f"{n:02}",
            x[-4:] + ">" + y[-1],
            flags,
            raw,
            "<" if second - first < depth / 2 else ".",
            *pairs,
            history(pressure.get(y), first),
            *others,
        )
        if b:
            rows.append((y, b, first, a, flags, pairs[0][1], pairs[1][1]))
    print("post hoc: row mark-gap B-A B-first B-tenth (s) five/four marks (-60,0,+60)")
    for n, gap, delta, one, ten, hits in details:
        print(f"{n:02} {gap:.4f} {delta:.2f} {one:.3f} {ten:.3f} {hits}")
    return rows


def summary(label, rows):
    unique = {}
    for r in sorted(rows, key=lambda x: x[2]):
        unique.setdefault(r[:2], r)
    cases = list(unique.values())

    def tally(index):
        return "/".join(str(sum(r[index] == s for r in cases)) for s in "<>?-")

    later = [(b[1] - t, b[1] - a[1]) for _, b, t, a, _, d, c in cases if d == c == ">"]
    print(
        label,
        len(cases),
        tally(5),
        tally(6),
        len(later),
        sum(x <= 120 for x, _ in later),
        sum(y <= 120 for _, y in later),
    )


if __name__ == "__main__":
    data = score(*inputs(Path(sys.argv[1])))
    print("subset N vs-A vs-first (<,>,?,missing) later-both within120-first within120-A")
    summary("all", data)
    summary("no-SQ", [r for r in data if r[4][:2] == ".."])
    summary("no-SQF", [r for r in data if r[4] == "..."])
    for day in old.DATES:
        summary(day, [r for r in data if r[0].startswith(day)])
    for group in ("119", "061", "078", "090+091"):
        summary("omit-" + group, [r for r in data if r[0][-4:-1] not in group])
