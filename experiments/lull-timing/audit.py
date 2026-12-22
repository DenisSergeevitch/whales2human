"""Post-score checks on T-931 --rows output, with all forecasts held fixed."""
import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path
from statistics import mean


def ceiling(samples, side=None):
    # Tuples hold (sign, observation minus history estimate). Preserve date weights.
    terms = [(s*e, 1/len(day)) for day in samples.values() for s, e in day
             if side is None or s == side]
    mass = sum(w for _, w in terms)
    if mass == 0:
        return 0.
    m = sum(v*w for v, w in terms)/mass
    a = min(.10, max(0., m))
    if side is not None:
        print("  sign", side, "mass", mass/len(samples), "signed residual", m)
    return max(0., mass/len(samples) * (2*a*m-a*a))


def audit(transcript, calls):
    dates, recs, lines = defaultdict(list), defaultdict(list), {}
    clicks = 0
    for row in transcript.read_text(encoding="utf-8-sig").splitlines():
        f = row.split()
        if not f[0].isdigit():
            continue
        i, tag, s = int(f[0]), f[1], int(f[3])
        y, p, q = map(float, f[6:9])
        obs = s, y-p
        rec = calls[i]["REC"]
        if i in lines or rec[2:6] != tag or abs(q-p-.05*s) > 1e-9:
            raise ValueError(f"Bad decision at {i}")
        dates[tag].append(obs)
        recs[rec].append(obs)
        lines[i] = tag, (y-p)**2-(y-q)**2
        clicks += int(calls[i]["nClicks"])
    print(transcript.name, len(lines), "calls", clicks, "declared clicks", len(recs), "REC")
    actual, rotated = {}, {}
    for tag, day in dates.items():
        actual[tag] = mean(.1*s*e-.0025 for s, e in day)
        # The mean over all circular shifts is the product of the two means.
        total = 0.
        for rec, block in recs.items():
            if rec[2:6] != tag:
                continue
            signs, residuals = zip(*block)
            expected = .1*mean(signs)*mean(residuals)-.0025
            # Direct local enumeration double-checks the identity.
            gains = [mean(.1*signs[i-k]*e-.0025 for i, e in enumerate(residuals))
                     for k in range(len(block))]
            if abs(mean(gains) - expected) > 1e-12:
                raise ArithmeticError(rec)
            total += len(block)*expected
        rotated[tag] = total/len(day)
        print(tag, "gain vs shift mean", round(actual[tag], 9), round(rotated[tag], 9))
    gaps = [actual[t]-rotated[t] for t in dates]
    print("timing excess", mean(gaps), "mean shift", mean(rotated.values()),
          "omitting a date", [(sum(gaps)-x)/(len(dates)-1) for x in gaps])
    print("per call", mean(v for _, v in lines.values()))
    mixed_rec = {k: v for k, v in recs.items() if len({s for s, e in v}) == 2}
    print("REC with both signs", len(mixed_rec), "calls", sum(map(len, mixed_rec.values())))
    mixed = {t: v for t, v in dates.items() if len({s for s, e in v}) == 2}
    print("mixed dates", len(mixed), "gain", mean(actual[t] for t in mixed),
          "best common", ceiling(mixed), "best separate", ceiling(mixed, 1)+ceiling(mixed, -1))
    drops = {}
    for i, (t, change) in lines.items():
        n = len(dates[t])
        rest = [actual[k] for k in dates if k != t]
        if n > 1:
            rest.append((actual[t]*n-change)/(n-1))
        drops[i] = mean(rest)
    print("one line removed", min(drops.values()), max(drops.values()),
          "nonpositive", [i for i, v in drops.items() if v <= 0],
          "below target", sum(v < .002 for v in drops.values()))
    for i, (tag, change) in lines.items():
        if len(dates[tag]) == 1:
            time = float(calls[i]["TsTo"])
            near = [(round(float(r["TsTo"])-time, 4), j) for j, r in calls.items()
                    if r["Tag"] == calls[i]["Tag"] and abs(float(r["TsTo"])-time) <= 7]
            print("singleton", i, "gain", change, "starts within 7 s (offset, line)", sorted(near))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("transcripts", nargs="+", type=Path)
    args = parser.parse_args()
    path = args.root / "retag.csv"
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Check S19A")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = dict(enumerate(csv.DictReader(stream), 2))
    for file in args.transcripts:
        audit(file, table)
