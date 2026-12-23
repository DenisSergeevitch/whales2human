"""Replay four examples or audit all 54 missed continuations. No network access."""
import argparse
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
LANDER = HERE.parent / "adeon" / "lander.py"
if hashlib.sha256(LANDER.read_bytes()).hexdigest() != "05c8b96bbc307f11a2cdb5f7b092a93283eb67accde51f1aeabd9d45162df556":
    raise ValueError("use lander.py from the base of T-2105")
sys.path[:0] = [str(HERE), str(LANDER.parent)]
import lander
import score


def angle_gap(a, b):
    return abs((a - b + 180) % 360 - 180)


def thin(arrivals):
    kept = []
    for t in arrivals:
        if not kept or t - kept[-1] >= .25:
            kept.append(t)
    return np.array(kept)


def activity(times, k):
    counts = np.diff(np.searchsorted(times, np.arange(k-3, k+5)*5, side="left"))
    return "".join(str(int(v >= 2)) for j, v in enumerate(counts) if j != 3)


def extract(path, spec, cal):
    with path.open("rb") as f:
        if (path.stat().st_size != int(spec["bytes"]) or
                hashlib.file_digest(f, "sha256").hexdigest() != spec["sha256"]):
            raise ValueError("audio version mismatch")
    x, rate = sf.read(path, dtype="float32")
    if rate != 16000 or x.shape[1] != 4:
        raise ValueError("unexpected rate or channels")
    if lander.quiet(x.T, lander.SOS)[0]:
        raise ValueError("unexpected quiet recording")
    d = lander.usable(lander.detect(x.T)[0]).astype("f4")
    d, u = lander.directions(d, cal, 11.8)
    az = lander.azel(u, cal["up"])[0]
    t = d[:, 0].astype(float)
    return x, t, az


def sector(r, bouts, t, az):
    near = t[angle_gap(az, r.a.angle) < 6] - r.a.start/100
    offset = min(near, key=abs, default=float("nan"))
    b_mask = angle_gap(az, r.b.angle) < 6
    for a in bouts:
        b_mask &= angle_gap(az, a.angle) > 15
    b = np.sort(t[b_mask])
    return offset, b


def flags(r, k):
    s = r.b.active
    return s[k-3:k] + s[k+1:k+4]


def replay(r, bouts, x, t, az):
    span = x[(r.k-3)*5*16000:(r.k+4)*5*16000, :]
    clipped = np.count_nonzero(np.abs(span) >= .999)
    offset, b = sector(r, bouts, t, az)
    target = flags(r, r.k)
    found, spaced = activity(b, r.k), activity(thin(b), r.k)
    print(r.season, "lines", r.a.row, r.b.row, f"residual={1000*offset:+.3f}ms",
          f"clipped={clipped}", "table/replayed/thinned", target, found, spaced,
          "bins disagreeing", sum(a != b for a, b in zip(target, found)))


def overdue(b, t, k, gap=1.6):
    edge = round(t - gap - .02, 2)  # all inputs are in whole hundredths
    end = round(t + .02, 2)
    value = bool(np.any((5*k-15 <= b) & (b < edge)) and
                 not np.any((edge <= b) & (b <= end)))
    # Independent formulation: locate the last arrival up to t + 20 ms.
    stop = np.searchsorted(b, end, side="right")
    check = bool(stop and 5*k-15 <= b[stop-1] < edge)
    if check != value:
        raise ValueError("overdue classification disagrees")
    return int(value)


def audit(r, bouts, x, times, az):
    t, k = r.a.start/100, r.k
    offset, b = sector(r, bouts, times, az)
    wide = np.sort(times[angle_gap(az, r.b.angle) < 12])
    bits, thinned = activity(b, k), activity(thin(b), k)
    agree = flags(r, k) == bits
    near = round(abs(offset), 12) < .02
    usable = near and agree
    following = b[(b > round(t+.02, 2)) & (b < round(t+15, 2))]
    gaps = np.diff(following)
    pair = int(np.any((gaps > .25) & (gaps < 1.6)))
    if pair != any(.25 < v-u < 1.6 for u, v in zip(following, following[1:])):
        raise ValueError("pair check disagrees")
    earlier = [j for j, y in r.past if not y]
    controls = [overdue(b, t+5*(j-k), j) for j in earlier if activity(b, j) == flags(r, j)]
    values = (overdue(b, t, k), overdue(wide, t, k), overdue(b, t, k, 3.2), pair)
    # Keep failed cases in the audit table. Never promote them into the order count.
    return dict(a_ok=int(near), b_ok=int(agree), usable=int(usable),
                clipped=int(np.max(np.abs(x[(k-3)*80000:(k+4)*80000])) >= .999),
                lost=int(thinned[:3].count("1") < 2),
                target_flip=int(("1" in bits[3:]) != ("1" in thinned[3:])),
                overdue=values[0] if usable else None, wide=values[1] if usable else None,
                double=values[2] if usable else None, pair=values[3] if usable else None,
                tried=len(earlier), controls=len(controls), control_overdue=sum(controls))


def report(audits):
    for label in [*score.MAIN, "main"]:
        items = [(r, a) for r, a in audits if label == "main" or label == r.season]
        print(label, "misses, files, dates", len(items), len({r.name for r, _ in items}),
              len({r.day for r, _ in items}))
        if not items:
            continue
        print({k: sum(a[k] or 0 for _, a in items) for k in items[0][1]})
        good = [(r, a) for r, a in items if a["usable"]]
        if not good:
            continue
        dates = {r.day for r, _ in good}
        leave = [fmean(a["overdue"] for r, a in good if r.day != day)
                 for day in sorted(dates)] if len(dates) > 1 else []
        if leave:
            print("omit one date, overdue %", score.points([min(leave), max(leave)]))
        pairs = [(r.week, a["overdue"], a["control_overdue"]/a["controls"])
                 for r, a in good if a["controls"]]
        if pairs:
            diff = [(w, y-p) for w, y, p in pairs]
            print("paired n, weeks, overdue, expected", len(pairs), len({w for w, _, _ in pairs}),
                  sum(y for _, y, _ in pairs), f"{sum(p for _, _, p in pairs):.5f}",
                  "D and 95% (pp)", score.points([fmean(v for _, v in diff), *score.interval(diff)]))
        if label == "main" and leave:
            print("prior-activity overdue usable")
            for history in ("011", "101", "110", "111"):
                values = [a["overdue"] for r, a in good if flags(r, r.k)[:3] == history]
                print(history, sum(values), len(values))
            print("date overdue usable overdue-without-date(%)")
            for day, excluded in zip(sorted(dates), leave):
                on_day = [a["overdue"] for r, a in good if r.day == day]
                print(day, sum(on_day), len(on_day), score.points([excluded]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("sound", type=Path, nargs="?", help="omit to list required audio paths")
    parser.add_argument("--misses", action="store_true", help="post-score diagnostic instead")
    parser.add_argument("--rows", type=Path, help="new local CSV for the diagnostic")
    args = parser.parse_args()
    score.verify(args.data)
    with (args.data / "sha256.csv").open() as f:
        manifest = {r["recording"]: r for r in csv.DictReader(f)}
    arrays = json.loads((args.data / "array.json").read_text())
    audits = []
    for season in score.MAIN:
        records = list(score.read(args.data, season))
        all_bouts = {name: a for _, name, _, a, _ in records}
        rows, _ = score.cases(records)
        cal = {k: np.array(v) for k, v in arrays[season].items()}
        if args.misses:
            chosen = [r for r in rows if r.past and not r.y]
        else:
            chosen = [min((r for r in rows if r.past and r.y == y),
                          key=lambda r: (r.name, r.a.start, r.b.angle)) for y in (0, 1)]
        per_file = defaultdict(list)
        for r in chosen:
            per_file[r.name].append(r)
        for name, group in per_file.items():
            spec = manifest[name]
            if args.sound is None:
                print(spec["file"])
                continue
            x, t, az = extract(args.sound / Path(spec["file"]).name, spec, cal)
            for r in group:
                if args.misses:
                    audits.append((r, audit(r, all_bouts[name], x, t, az)))
                else:
                    replay(r, all_bouts[name], x, t, az)
    if audits:
        report(audits)
        if args.rows:
            with args.rows.open("x", newline="") as f:
                out = csv.writer(f)
                out.writerow(["season", "bout_line", "listener_line", *audits[0][1].keys()])
                for r, values in audits:
                    out.writerow([r.season, r.a.row, r.b.row, *values.values()])


if __name__ == "__main__":
    main()
