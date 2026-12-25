"""T-514: do other whales' codas change how soon a tag wearer leaves the surface?

Implements the frozen plan in surface-chorus-plan.md. Standard library only.

    python3 -I experiments/surface_chorus.py "$D" [--details] [--shifts 1000]

$D holds S19A/dswp-2014-2016-retagged-maor-2025.csv and the 14 S06 files of
lead-runs/motion.tsv. Every input is checked against its SHA-256 first.
"""
import argparse
import bisect
import csv
from array import array
from hashlib import sha256
import math
from pathlib import Path
import random
import struct
import sys
import zlib

HERE = Path(__file__).resolve().parent
S19A = ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
DEV = {"sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
       "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
       "sw090a": "2015-03-31"}
LATER = {"sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
         "sw100b": "2015-04-10", "sw103a": "2016-04-12", "sw134a": "2016-05-13"}
# W02 release flags (s), as in reinforcement_data.py; usable record ends 30 s earlier.
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470,
         "sw119b": 31620}
SURFACE, DEEP, STAY, HOLD, STARTUP = 10.0, 30.0, 20.0, 60.0, 1.0
CUE, PLACEBO, OLDER, OWN = (30, 0), (90, 60), (180, 30), 60
NAMES = ["intercept", "ln_elapsed", "depth", "vspeed10", "pitch5", "own60"]


def verified(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise SystemExit(f"checksum mismatch: {path.name}")
    return data


def mat_vectors(data, wanted=(b"p", b"pitch", b"fs")):
    """Dense numeric vectors from a little-endian MATLAB v5 file."""
    if data[126:128] != b"IM":
        raise ValueError("expected little-endian MATLAB v5")
    pos, out = 128, {}
    while pos < len(data):
        kind, size = struct.unpack_from("<II", data, pos)
        body = data[pos + 8:pos + 8 + size]
        pos += 8 + size
        if kind == 15:
            body = zlib.decompress(body)
            kind, size = struct.unpack_from("<II", body)
            body = body[8:8 + size]
        if kind != 14:
            continue
        rows, cols = struct.unpack_from("<II", body, 24)
        n = struct.unpack_from("<H", body, 34)[0]
        if n:
            name, at = body[36:36 + n], 40
        else:
            n = struct.unpack_from("<I", body, 36)[0]
            name, at = body[40:40 + n], 40 + 8 * ((n + 7) // 8)
        if name not in wanted:
            continue
        dtype, n = struct.unpack_from("<HH", body, at)
        if n:
            raw = body[at + 4:at + 4 + n]
        else:
            dtype, n = struct.unpack_from("<II", body, at)
            raw = body[at + 8:at + 8 + n]
        code = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}[dtype]
        values = array(code)
        values.frombytes(raw)
        if sys.byteorder != "little":
            values.byteswap()
        if len(values) != rows * cols:
            raise ValueError("truncated array")
        out[name.decode()] = values
    return out


def sensors(root, tag):
    hashes = {r[0]: r[1] for r in csv.reader(
        (HERE / "lead-runs" / "motion.tsv").read_text().splitlines(), delimiter="\t")}
    name = next(n for n in hashes if n[5:9] == tag[2:])
    v = mat_vectors(verified(root / "S06" / name, hashes[name]))
    fs = float(v["fs"][0])
    depth = list(v["p"])
    pitch = [math.degrees(x) for x in v["pitch"]]
    if len(depth) != len(pitch):
        raise ValueError("clock mismatch " + tag)
    depth[0] = depth[1]
    end = len(depth)
    if tag in FLAGS:
        end = min(end, int(fs * (FLAGS[tag] - 30)))
    if tag == "sw103a":
        end -= 300
    return name, fs, depth[:end], pitch[:end]


class Track:
    """Depth landmarks for one wearer."""

    def __init__(self, fs, depth, pitch):
        self.fs, self.d, self.pitch, n = fs, depth, pitch, len(depth)
        w = int(round(HOLD * fs))
        # Qualifying 30 m samples: depth >= 30 and every sample in the next 60 s deeper than 20.
        ok, run = [False] * n, 0
        for i in range(n - 1, -1, -1):
            # Here run counts consecutive samples deeper than 20 m from i + 1 on.
            if i + w < n and depth[i] >= DEEP and run >= w:
                ok[i] = True
            run = run + 1 if depth[i] > STAY else 0
        self.cross = [i for i in range(n) if ok[i]]
        self.last_deep, self.last_shallow = [-1] * n, [-1] * n
        a = b = -1
        for i in range(n):
            # Post-hoc correction: the first second holds sensor start-up spikes
            # (100.3 m on 134a), which must not count as an earlier dive.
            if depth[i] >= DEEP and i >= STARTUP * fs:
                a = i
            if depth[i] < SURFACE:
                b = i
            self.last_deep[i], self.last_shallow[i] = a, b

    def departure(self, i0):
        k = bisect.bisect_right(self.cross, i0)
        if k == len(self.cross):
            return None
        return self.last_shallow[self.cross[k] - 1]


def load_calls(root, across=False):
    """Codas per tag as sorted (start, duration, focal, S19A line).

    Duplicates (plan: same tag, start within 10 ms): rows are sorted by start
    within one tag and one Focal class, and a row whose start is within 0.010 s
    of the last kept row is dropped. Corrected in review: the first version
    binned round(start * 100) across classes, which kept pairs 7.5 ms apart and
    merged focal with non-focal rows. across=True is a sensitivity reading that
    applies the same rule to both classes together (earlier file line kept).
    """
    rows = list(csv.DictReader(verified(root / S19A[0], S19A[1]).decode("utf-8-sig").splitlines()))
    groups = {}
    for n, r in enumerate(rows, start=2):  # file line, header is line 1
        tag, focal = r["Tag"], r["Focal"]
        if focal not in ("1.0", "0.0"):
            continue
        key = tag if across else (tag, focal)
        groups.setdefault(key, []).append((float(r["TsTo"]), n, float(r["Duration"]), focal == "1.0"))
    calls = {}
    for key, seq in groups.items():
        kept = []
        for start, n, dur, focal in sorted(seq):
            if kept and start - kept[-1][0] <= 0.010:
                continue
            kept.append((start, n, dur, focal))
        tag = key if across else key[0]
        calls.setdefault(tag, []).extend((start, dur, focal, n) for start, n, dur, focal in kept)
    for v in calls.values():
        v.sort()
    return calls


def count(starts, lo, hi, closed=True):
    """Starts in [lo, hi] (closed) or [lo, hi)."""
    a = bisect.bisect_left(starts, lo)
    b = bisect.bisect_right(starts, hi) if closed else bisect.bisect_left(starts, hi)
    return b - a


def anchors(tag, track, calls, tally):
    fs, d, p = track.fs, track.d, track.pitch
    focal = [c[0] for c in calls if c[2]]
    other = [c[0] for c in calls if not c[2]]
    out = []
    for start, dur, is_focal, line in calls:
        if not is_focal:
            continue
        tally["focal"] += 1
        t0 = start + dur
        i0 = int(math.floor(fs * t0))
        if i0 >= len(d) or i0 < int(10 * fs):
            tally["no sensor"] += 1
            continue
        if d[i0] >= SURFACE:
            tally["deeper than 10 m"] += 1
            continue
        prev = track.last_deep[i0]
        if prev < 0:
            tally["no earlier 30 m dive"] += 1
            continue
        dep = track.departure(i0)
        if dep is None:
            tally["no departure (censored)"] += 1
            continue
        y = max(dep / fs - t0, 0.0)
        f5, f1 = int(5 * fs), int(fs)
        a = {
            "tag": tag, "line": line, "t0": t0, "y": y, "interval": (tag, prev),
            "x": [1.0, math.log(t0 - prev / fs), d[i0], (d[i0] - d[i0 - int(10 * fs)]) / 10,
                  sum(p[i0 - f5 + 1:i0 + 1]) / f5,
                  math.log1p(count(focal, t0 - OWN, t0))],
            "screen": (d[i0] - d[i0 - f5]) / 5 >= .2 or sum(p[i0 - f1 + 1:i0 + 1]) / f1 <= -5,
        }
        out.append(a)
        tally["eligible"] += 1
    set_cues(out, other)
    return out


def set_cues(rows, other):
    for a in rows:
        t0 = a["t0"]
        a["older"] = math.log1p(count(other, t0 - OLDER[0], t0 - OLDER[1], closed=False))
        a["c"] = float(count(other, t0 - CUE[0], t0 - CUE[1]) > 0)
        a["placebo"] = float(count(other, t0 - PLACEBO[0], t0 - PLACEBO[1]) > 0)


def design(a, cue):
    x = a["x"] + [a["older"]]
    return x + [a[cue]] if cue else x


def solve(m, v):
    n = len(v)
    m = [row[:] + [v[i]] for i, row in enumerate(m)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[piv][c]) < 1e-12:
            raise ValueError("singular design")
        m[c], m[piv] = m[piv], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit(rows, cue):
    """Weighted least squares, each surface interval weighted once.

    A predictor that is constant in the training rows, or collinear with the
    columns before it, cannot be fitted and gets coefficient 0 (the cue is
    dropped first). This rule was added after the plan, when shifted cues made
    some training sets singular. It changes no primary, placebo or screened fit.
    """
    size = {}
    for a in rows:
        size[a["interval"]] = size.get(a["interval"], 0) + 1
    xs = [design(a, cue) for a in rows]
    k = len(xs[0])
    keep = [0] + [j for j in range(1, k) if len({x[j] for x in xs}) > 1]
    xtx = [[0.0] * len(keep) for _ in keep]
    xty = [0.0] * len(keep)
    for a, x in zip(rows, xs):
        w, yv = 1 / size[a["interval"]], math.log(a["y"] + 10)
        z = [x[j] for j in keep]
        for i in range(len(keep)):
            xty[i] += w * z[i] * yv
            for j in range(len(keep)):
                xtx[i][j] += w * z[i] * z[j]
    while True:
        try:
            solved = solve(xtx, xty)
            break
        except ValueError:
            # Collinear columns: drop the last one (the cue first), coefficient 0.
            keep.pop()
            xtx = [row[:-1] for row in xtx[:-1]]
            xty = xty[:-1]
    beta = [0.0] * k
    for j, b in zip(keep, solved):
        beta[j] = b
    return beta


def score(rows, beta, cue):
    """Mean over surface intervals of the mean absolute error."""
    per = {}
    for a in rows:
        e = abs(math.log(a["y"] + 10) - sum(b * x for b, x in zip(beta, design(a, cue))))
        per.setdefault(a["interval"], []).append(e)
    return sum(sum(v) / len(v) for v in per.values()) / len(per)


def lodo(rows, cue):
    """Leave one development date out. Returns {date: (m0, m1, coef)}.

    Every fold is fitted and keeps its cue coefficient. A held-out date with no
    eligible anchors has m0 = m1 = None and is left out of the date mean and the
    win count only (corrected in review: empty folds used to be dropped, which
    made the 6/7 sign gate unreachable).
    """
    out = {}
    for date in sorted(set(DEV.values())):
        train = [a for a in rows if DEV[a["tag"]] != date]
        test = [a for a in rows if DEV[a["tag"]] == date]
        b0, b1 = fit(train, None), fit(train, cue)
        if test:
            out[date] = (score(test, b0, None), score(test, b1, cue), b1[-1])
        else:
            out[date] = (None, None, b1[-1])
    return out


def scored(res):
    return [(m0, m1, c) for m0, m1, c in res.values() if m0 is not None]


def gain(res):
    s = scored(res)
    return sum(m0 - m1 for m0, m1, _ in s) / len(s)


def wins(res):
    return sum(m0 > m1 for m0, m1, _ in scored(res))


def show(label, res, rows=None):
    print(f"\n{label}")
    if rows is not None:
        print("anchors (C=1/C=0) and surface intervals by date: " + "; ".join(
            f"{d} {sum(a['c'] == 1 for a in rows if DEV[a['tag']] == d)}/"
            f"{sum(a['c'] == 0 for a in rows if DEV[a['tag']] == d)} in "
            f"{len({a['interval'] for a in rows if DEV[a['tag']] == d})}" for d in res
            if res[d][0] is not None))
    print("date        M0 MAE    M1 MAE    gain       cue coef")
    for date, (m0, m1, c) in res.items():
        if m0 is None:
            print(f"{date}  no eligible anchors (fitted, not scored)  {c:+.6f}")
        else:
            print(f"{date}  {m0:.6f}  {m1:.6f}  {m0 - m1:+.6f}  {c:+.6f}")
    s = scored(res)
    print(f"date mean M0 = {sum(r[0] for r in s) / len(s):.6f}, "
          f"M1 = {sum(r[1] for r in s) / len(s):.6f} over {len(s)} scored dates")
    print(f"date mean gain G = {gain(res):+.6f}; M1 better on {wins(res)}/{len(s)} scored dates; "
          f"coefficient < 0 in {sum(c < 0 for *_, c in res.values())}/{len(res)} folds")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--shifts", type=int, default=1000)
    ap.add_argument("--dedupe-across-classes", action="store_true",
                    help="sensitivity: apply the 10 ms duplicate rule across Focal classes")
    args = ap.parse_args()
    root = args.root.resolve()
    if root.is_relative_to(HERE.parent):
        ap.error("keep inputs outside the repository")
    calls = load_calls(root, args.dedupe_across_classes)
    rows, spans, others, tracks = {}, {}, {}, {}
    print("tag     date        file                 focal  <10m-fail  no-30m  censored  eligible  intervals  C=1  C=0")
    totals = {}
    for tag in list(DEV) + list(LATER):
        name, fs, depth, pitch = sensors(root, tag)
        tally = dict.fromkeys(["focal", "no sensor", "deeper than 10 m", "no earlier 30 m dive",
                               "no departure (censored)", "eligible"], 0)
        tracks[tag] = Track(fs, depth, pitch)
        got = anchors(tag, tracks[tag], calls[tag], tally)
        rows[tag] = got
        starts = [c[0] for c in calls[tag]]
        spans[tag] = (min(starts), max(starts))
        others[tag] = [c[0] for c in calls[tag] if not c[2]]
        for k, v in tally.items():
            totals[k] = totals.get(k, 0) + v
        c1 = sum(a["c"] == 1 for a in got)
        print(f"{tag}  {DEV.get(tag) or LATER[tag]}  {name:20s} {tally['focal']:5d}  "
              f"{tally['deeper than 10 m']:9d}  {tally['no earlier 30 m dive']:6d}  "
              f"{tally['no departure (censored)']:8d}  {tally['eligible']:8d}  "
              f"{len({a['interval'] for a in got}):9d}  {c1:3d}  {len(got) - c1:3d}"
              + (f"  (no sensor {tally['no sensor']})" if tally["no sensor"] else ""))
    print("totals:", totals)
    dev = [a for t in DEV for a in rows[t]]
    later = [a for t in LATER for a in rows[t]]
    print(f"development: {len(dev)} anchors, {len({a['interval'] for a in dev})} surface intervals; "
          f"later: {len(later)} anchors, {len({a['interval'] for a in later})} intervals")
    both = [date for date in sorted(set(DEV.values()))
            if min(sum(a["c"] == v for a in dev if DEV[a["tag"]] == date) for v in (0, 1)) >= 10]
    print(f"development dates with >= 10 anchors in each arm of C: {len(both)} {both}")

    # Post-hoc coverage diagnostic, not part of the frozen decision rule.
    print("\nCOVERAGE (post hoc): seconds in the top 10 m after the first 30 m dive, and how many")
    print("lie within 30 s after any annotated coda start (focal or not) or after a non-focal start")
    for tag in DEV:
        track, starts = tracks[tag], sorted(c[0] for c in calls[tag])
        other = others[tag]
        fs, d = track.fs, track.d
        first = next((i for i in range(len(d)) if d[i] >= DEEP and i >= STARTUP * fs), len(d))
        top = [i for i in range(first, len(d), int(fs)) if d[i] < SURFACE]
        near_any = sum(count(starts, i / fs - 30, i / fs) > 0 for i in top)
        near_other = sum(count(other, i / fs - 30, i / fs) > 0 for i in top)
        print(f"  {tag}: {len(top):6d} s shallow, {near_any:5d} near any coda "
              f"({near_any / max(len(top), 1):.1%}), {near_other:5d} near a non-focal coda")

    print("\nBefore the cue (development): mean at t0 by arm")
    for v in (1.0, 0.0):
        g = [a for a in dev if a["c"] == v]
        if g:
            print(f"  C={int(v)}: n={len(g)} vspeed10={sum(a['x'][3] for a in g) / len(g):+.4f} m/s "
                  f"pitch5={sum(a['x'][4] for a in g) / len(g):+.3f} deg "
                  f"median Y={sorted(a['y'] for a in g)[len(g) // 2]:.1f} s")

    primary = lodo(dev, "c")
    show("PRIMARY: leave one development date out, M1 = M0 + C", primary, dev)
    G = gain(primary)
    plac = lodo(dev, "placebo")
    show("PLACEBO: C' (non-focal start 60-90 s before t0) instead of C", plac)
    screened = [a for a in dev if not a["screen"]]
    strict = lodo(screened, "c")
    show(f"MOVEMENT SCREEN: {len(screened)}/{len(dev)} anchors kept", strict, screened)

    beta0, beta1 = fit(dev, None), fit(dev, "c")
    print("\nFull development fit, M1 coefficients:",
          ", ".join(f"{n}={b:+.4f}" for n, b in zip(NAMES + ["older_other", "C"], beta1)))
    print("\nLATER REUSED DATES (fit on all development dates, scored once)")
    lat = {}
    for date in sorted(set(LATER.values())):
        test = [a for a in later if LATER[a["tag"]] == date]
        if not test:
            print(f"{date}  no eligible anchors")
            continue
        m0, m1 = score(test, beta0, None), score(test, beta1, "c")
        lat[date] = (m0, m1, beta1[-1])
        print(f"{date}  n={len(test):3d} C=1:{sum(a['c'] == 1 for a in test):3d}  "
              f"M0 {m0:.6f}  M1 {m1:.6f}  gain {m0 - m1:+.6f}")
    if lat:
        print(f"later date mean M0 = {sum(r[0] for r in lat.values()) / len(lat):.6f}, "
              f"M1 = {sum(r[1] for r in lat.values()) / len(lat):.6f}")
        print(f"later date mean gain = {gain(lat):+.6f}; M1 better on "
              f"{sum(m0 > m1 for m0, m1, _ in lat.values())}/{len(lat)} dates")

    rng = random.Random(20261221)
    hits, null = 0, []
    saved = [(a["older"], a["c"], a["placebo"]) for a in dev]
    for s in range(args.shifts):
        for tag in DEV:
            a0, b0 = spans[tag]
            span = b0 - a0
            if span <= 1200:
                shifted = others[tag]
            else:
                off = rng.uniform(600, span - 600)
                shifted = sorted(a0 + (t - a0 + off) % span for t in others[tag])
            set_cues(rows[tag], shifted)
        g = gain(lodo(dev, "c"))
        null.append(g)
        hits += g >= G
    for a, (o, c, p) in zip(dev, saved):
        a["older"], a["c"], a["placebo"] = o, c, p
    if args.shifts:
        null.sort()
        print(f"\nCIRCULAR SHIFT NULL: {args.shifts} shifts, seed 20261221; "
              f"p = (shifts with G >= observed) / shifts = {hits}/{args.shifts} = {hits / args.shifts:.3f}; "
              f"null median {null[len(null) // 2]:+.6f}, 95th pct {null[int(.95 * len(null)) - 1]:+.6f}")

    # Frozen decision rule.
    coef = [c for *_, c in primary.values()]
    sign = -1 if sum(c < 0 for c in coef) >= sum(c > 0 for c in coef) else 1
    checks = {
        "G >= 0.03": G >= .03,
        "M1 better on >= 5/7 dates": wins(primary) >= 5,
        "same coefficient sign in >= 6/7 folds": max(sum(c < 0 for c in coef), sum(c > 0 for c in coef)) >= 6,
        "shift p <= 0.05": bool(args.shifts) and hits / args.shifts <= .05,
        "placebo gain <= G/2": gain(plac) <= G / 2,
        "movement screen gain > 0, same sign": gain(strict) > 0 and sign * sum(
            (c > 0) - (c < 0) for *_, c in strict.values()) > 0,
    }
    print("\nDECISION RULE")
    for k, v in checks.items():
        print(f"  [{'x' if v else ' '}] {k}")
    if all(checks.values()):
        verdict = "SUPPORTED (exploratory): " + ("coordination, sooner" if sign < 0 else "socializing, later")
    elif len(both) < 4 or len({a["interval"] for a in dev}) < 40:
        verdict = "INCONCLUSIVE"
    else:
        verdict = "FAILED: the latest call adds nothing usable beyond history and earlier calling"
    print("VERDICT:", verdict)

    if args.details:
        print("\nDETAILS: tag S19A_line t0 Y C placebo screen interval_start_sample " + " ".join(NAMES[1:]) + " older")
        for a in dev + later:
            print(a["tag"], a["line"], f"{a['t0']:.3f}", f"{a['y']:.1f}", int(a["c"]), int(a["placebo"]),
                  int(a["screen"]), a["interval"][1],
                  " ".join(f"{x:.4f}" for x in a["x"][1:]), f"{a['older']:.4f}")


if __name__ == "__main__":
    main()
