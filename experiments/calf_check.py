"""T-291. Recount from PDF operators. Optionally compare chart with tag pressure."""

import argparse
import csv
import hashlib
from pathlib import Path
from statistics import mean

import numpy as np
import pypdf

# S06 v2. Day of year 115 in leap year 2016 and day 133.
TAGS = {
    "A": ("sw16_115aprh10.mat",
          "e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d"),
    "J": ("sw16_133bprh13.mat",
          "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}


def profiles(pdf):
    """Decode first three long black strokes and the cyan strokes beneath each."""
    data = pdf.read_bytes()
    if hashlib.sha256(data).hexdigest() != (
            "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"):
        raise ValueError("Wrong PDF")
    page = pypdf.PdfReader(pdf).pages[3]
    x, y, rgb = 0, float(page.mediabox.height), ()
    stack, paths, marks = [], [], []
    for args, op in page.get_contents().operations:
        if op == b"q":
            stack.append((x, y, rgb))
        elif op == b"Q":
            x, y, rgb = stack.pop()
        elif op == b"cm" and args[:4] == [1, 0, 0, 1]:
            x += float(args[4])
            y -= float(args[5])
        elif op in (b"SC", b"SCN"):
            rgb = tuple(round(float(c), 3) for c in args)
        elif op in (b"m", b"l", b"c", b"v", b"y"):
            if op == b"m":
                points = {}
            points[round(x + float(args[-2]), 3)] = round(y - float(args[-1]), 3)
        elif op == b"S":
            if rgb == (0, 0, 0) and len(points) > 1000:
                if len(paths) == 3:
                    break
                paths.append(points)
                marks.append([])
            elif rgb == (.302, .745, .933):
                marks[-1].append(min(points))

    def clock(xs):
        return (np.array(sorted(xs)) - 217.894) * (6 * 3600 / 305.8)

    for name, pts, xs, zero, span, scale in zip(
            "JRA", paths, marks, [61.794, 131.482, 200.497],
            [53.794, 53.794, 48.415], [400, 400, 800], strict=True):
        yield name, clock(pts), (np.array(list(pts.values())) - zero) * scale / span, clock(xs)


def recount(times, depths, cues, audit):
    previous = -np.inf
    results = []
    for s, r in zip(cues, audit, strict=True):
        t = s + 15
        i = np.searchsorted(times, t, side="right") - 1
        j = np.searchsorted(times, t + 60)
        if s - previous < 60:
            status = "locked"
        elif i < 0 or times[i] - times[0] < 60 or t - times[i] > 30:
            status = "no-history"
        else:
            previous = s
            if j == len(times) or (times[j] > t + 60 and times[j] - times[j - 1] > 60):
                status = "no-follow-up"
            else:
                status = "ok"
        if r["status"] != status or abs(s - float(r["onset"])) > .1:
            raise ValueError(f"Decision disagreement at {s}")
        if status == "ok":
            old = np.interp(times[i] - 60, times[:i + 1], depths[:i + 1])
            value = max(0., depths[i] + (depths[i] - old) * ((t + 60 - times[i]) / 60))
            obs = np.interp(t + 60, times, depths)
            expected = [float(r[k]) for k in ("history", "cue", "target")]
            np.testing.assert_allclose([value, value + 10, obs], expected, atol=.1, rtol=0)
            results.append((value, obs))
    report("second reading", *np.array(results).T)


def report(label, prediction, actual):
    miss = np.abs(actual - prediction)
    update = np.abs(actual - prediction - 10)
    print(f"  {label}: n={len(miss)} {mean(miss):.4f} -> {mean(update):.4f}"
          f" improved={sum(update < miss)}")


def pressure(folder, name, times, depth, starts, rows):
    from scipy.io import loadmat

    filename, digest = TAGS[name]
    source = folder / filename
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong S06 file {filename}")
    data = loadmat(source, variable_names=["p", "fs"], squeeze_me=True)
    p, fs = data["p"], float(data["fs"])

    def at(t):
        index = np.floor(t * fs).astype(int)
        if index.min() < 0 or index.max() >= len(p):
            raise ValueError("Outside pressure recording")
        return p[index]

    def error(t):
        return np.mean(np.abs(at(times + t) - depth))

    stop = (len(p) - 1) / fs - times[-1]
    offsets = range(int(np.ceil(max(0, -times[0]))), int(stop) + 1)
    errors = {t: error(t) for t in offsets}
    coarse = min(errors, key=errors.get)
    offset = min((coarse + j / 10 for j in range(-10, 11)
                  if 0 <= times[0] + coarse + j / 10 and coarse + j / 10 <= stop), key=error)
    other = min(v for t, v in errors.items() if abs(t - offset) > 30)
    print(f"  {fs:g} Hz, origin {offset:.1f}s, chart MAE {error(offset):.3f} m,"
          f" outside 30s {other:.3f} m")
    if error(offset) > 2 or other < error(offset) + 3:
        residual = at(times + offset) - depth
        for lo, hi in [(0, 100), (500, 600)]:
            part = residual[(depth > lo) & (depth < hi)]
            if len(part):
                print(f"  {lo}-{hi} m median tag minus plot {np.median(part):.3f} m")
        print("  abstain on alignment")
        return
    issued = [s for s, r in zip(starts, rows, strict=True) if r["status"] == "ok"]
    fresh = []
    for s in starts:
        if 60 <= s + 15 <= times[-1] - 60 and (not fresh or s >= fresh[-1] + 60):
            fresh.append(s)
    for group, events in (("same", issued), ("reselected", fresh)):
        for dt in (0, -2, 2):
            t = np.asarray(events) + offset + 15 + dt
            forecast = np.maximum(0, 2 * at(t) - at(t - 60))
            report(f"{group} {dt:+d}s", forecast, at(t + 60))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("audit", type=Path)
    ap.add_argument("--later", action="store_true")
    ap.add_argument("--sensors", type=Path, help="optional S06 v2 folder for A and J")
    args = ap.parse_args()
    with args.audit.open(newline="", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    names = "RAJ" if args.later else "R"
    if sorted(set(r["calf"] for r in rows)) != sorted(names):
        raise ValueError("Wrong audit groups")
    for name, t, d, starts in profiles(args.pdf):
        if name in names:
            group = [r for r in rows if r["calf"] == name]
            print(name, len(t), "positions,", len(starts), "starts")
            recount(t, d, starts, group)
            if args.sensors and name in TAGS:
                pressure(args.sensors, name, t, d, starts, group)


if __name__ == "__main__":
    main()
