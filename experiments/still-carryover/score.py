"""Forecast from overlapping 30 s increments on the fixed #5159 opportunities."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "experiments/still-bouts/result.txt": "ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa",
    "experiments/still-bouts/verify.txt": "f86042077e1176f6d6f08aca2f085807fe15383f03e7522d475930763ee5cf32",
    "experiments/s19a-rows/rows.csv": "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
    "tools/shared-clicks.csv": "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "experiments/behaviour-labels/deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
}
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def inputs(source):
    for name, digest in {**FILES, source: SOURCE}.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input: {name}")
    bad = {int(r["line"]) for r in rows("experiments/s19a-rows/rows.csv")}
    for path in ("tools/shared-clicks.csv", "tools/coda-pairs.csv"):
        for r in rows(path):
            if r["table"] == "S19A":
                bad.update((int(r["line"]), int(r["other_line"])))
    bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
              for r in rows("experiments/behaviour-labels/deployments.csv") if r["off_whale_s"]}
    calls = defaultdict(dict)
    for i, r in enumerate(rows(source), 2):
        if r["Focal"] and Q(r["nClicks"]) >= 3:
            calls[r["Tag"]][i] = Q(r["TsTo"]) + Q(r["Duration"]), Q(r["Focal"])
    return calls, bounds, bad


def history(marks, t, role, excluded):
    # All times relative to the cutoff, including the window after it.
    intervals = sorted((s-t, s-t+30) for i, (s, label) in marks.items()
                       if i not in excluded and label == role and t-60 < s < t)
    past = future = union = Q(0)
    right = -30
    for a, b in intervals:
        past += min(0, b) - max(-30, a)
        future += max(0, b)
        union += min(0, b) - max(a, right)
        right = min(0, b)
    return len(intervals), 1 + (future-past)/30, 1 - union/30


def test():
    marks = {1: (-30, 0), 2: (-45, 0)}
    assert history({}, 0, 0, set()) == (0, 1, 1)
    assert history(marks, 0, 0, set()) == (2, Q(-1, 2), 0)
    assert history(marks, 0, 1, set()) == (0, 1, 1)
    marks.update({3: (0, 0), 4: (1, 0), 5: (-60, 0)})
    assert history(marks, 0, 0, set()) == (2, Q(-1, 2), 0)


def cases(calls, bounds, excluded):
    dates = {}
    for row in (ROOT / "experiments/still-bouts/result.txt").read_text().splitlines():
        cols = row.split()
        if cols[:1] == ["tag"] and cols[1] != "date":
            dates[cols[2]] = cols[1]
        if cols[:1] != ["case"] or cols[3] != "0":
            continue
        tag, i = cols[1], int(cols[2])
        date = dates[tag]
        t, role = calls[tag][i]
        assert role == 0
        on, off = bounds["sw" + date[2:4] + "_" + tag[2:]]
        if t-60 < on or t+30 >= off or (tag == "sw078c" and t+30 >= 16346):
            print("coverage", tag, i)
            continue
        if i in excluded:
            print("flagged", tag, i)
            continue
        n, c, cap = history(calls[tag], t, 0, excluded)
        m, decoy, _ = history(calls[tag], t, 1, excluded)
        residual = Q(cols[7]) - Q(cols[6])
        coeffs = (Q(0), Q(1), c, decoy, cap)
        print(tag, i, n, m, fmt(residual, c, decoy, cap, *(abs(residual-2*x) for x in coeffs)))
        yield date, tag, residual, coeffs


def fmt(*values):
    return " ".join(f"{float(v):.6f}" for v in values)


def weights(data):
    counts = Counter((d, t) for d, t, _, _ in data)
    tags = Counter(d for d, t in counts)
    return [(Q(1, len(tags)*tags[d]*counts[d, t]), r, c) for d, t, r, c in data]


def challenge(sample, k):
    points = {Q(0)} | {r/c[k] for _, r, c in sample if c[k] and r/c[k] > 0}
    slope = sum(w * (abs(c[k]) if r == 0 else (-c[k] if r > 0 else c[k]))
                for w, r, c in sample)
    gain, neg_h = max((sum(w*(abs(r)-abs(r-h*c[k])) for w, r, c in sample), -h)
                      for h in points)
    return slope, -neg_h, gain


def report(data):
    dates = sorted({d for d, *_ in data})
    print("cases dates tags", len(data), len(dates), len({t for _, t, *_ in data}))
    print("against trend (wins ties losses)")
    for k, label in enumerate(("fixed", "additive", "decoy", "capped"), 1):
        signs = Counter((abs(r) > abs(r-2*c[k])) - (abs(r) < abs(r-2*c[k]))
                        for _, _, r, c in data)
        print(label, signs[1], signs[0], signs[-1])
    print("group n MAE(trend fixed additive decoy capped) gain vs_decoy",
          "additive(slope best_h max_gain) capped(slope best_h max_gain)")
    for name, group in [("all", data)] + [
            (prefix+d, [row for row in data if (row[0] == d) == keep])
            for keep, prefix in ((True, "only:"), (False, "omit:")) for d in dates]:
        sample = weights(group)
        loss = [sum(w*abs(r-2*c[k]) for w, r, c in sample) for k in range(5)]
        print(name, len(group), fmt(*loss, loss[0]-loss[2], loss[3]-loss[2],
                                    *challenge(sample, 2), *challenge(sample, 4)))


if __name__ == "__main__":
    test()
    calls, bounds, bad = inputs(Path(sys.argv[1]).resolve())
    for label, mask in (("original", set()), ("filtered", bad)):
        print(label, "tag line others wearers residual C decoy_C cap_C errors(trend fixed additive decoy capped)")
        report(list(cases(calls, bounds, mask)))
