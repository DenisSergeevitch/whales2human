"""T01. Audit the March 31 partner-call threshold crossings from #76."""
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, filtfilt, find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_fluke as parent

HASH = {"sw090a": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
        "sw090b": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8"}


def acceleration(path, digest):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Check S06 " + path.name)
    z = loadmat(path, variable_names=["Aw"])["Aw"][:, 2].astype(float)
    b, a = butter(2, [.1, 1.], btype="band", fs=10)
    return filtfilt(b, a, np.where(np.isfinite(z), z, 0.))


def first(z, issue, crossing, height, size):
    lo, hi = max(issue+1, crossing-25), crossing+120
    # One sample on either side to test local maxima at the boundaries.
    peaks = find_peaks(z[lo-1:hi+2], height=height)[0]+lo-1
    for j in range(len(peaks)-size+1):
        run = peaks[j:j+size]
        if all(10 <= y-x <= 100 and min(z[x:y+1]) <= -height
               for x, y in zip(run, run[1:])):
            return [int(x-issue) for x in run]
    return []


def audit(tag, z, i):
    if i+450 >= tag.end or not tag.usable[i-300:i+451].all():
        return None
    moving = tag.stroking
    after = np.flatnonzero(moving[i+1:i+301])
    if not len(after) or moving[i-20:i+1].any():
        return 0, [], [], []
    lag = int(after[0])+1
    return (lag, first(z, i, i+lag, tag.threshold, 3),
            first(z, i, i+lag, tag.threshold, 2),
            first(z, i, i+lag, tag.threshold/2, 3))


def active(tag, k):
    if k < 100 or k >= tag.end or not tag.usable[k-100:k+1].all():
        return None
    return bool(tag.stroking[k-100:k+1].any())


def run(table, folder):
    z = {t: acceleration(folder/f"sw15_{t[2:]}prh10.mat", h) for t, h in HASH.items()}
    rows = parent.load_table(table)
    groups = parent.collect(rows, [("2015-03-31", "sw090a", "sw090b")], folder)
    for kind, (original, abst) in parent.score(groups, 30).items():
        print(kind, "parent", len(original), sum(r["y"] for r in original),
              sum(r["p"] for r in original), dict(abst))
        totals = [[], []]
        pooled = [set(), set()]
        for r in original:
            g = next(x for x in groups if x["listener"] == r["listener"])
            c = next(x for x in g["cues"] if x["row"]["line"] == r["line"])
            i, k = [round(10*(x["t"]+x["dur"])) for x in (c["row"], c["crow"])]
            tag, caller = g["tag"], g["ctag"]
            a = active(caller, k)
            result = audit(tag, z[r["listener"]], i)
            print("cue", r["line"], c["crow"]["line"], r["listener"], i, k, a, result)
            if result is None:
                continue
            end = c["row"]["t"]+c["row"]["dur"]
            own = min(((x["t"]-end, x["line"]) for x in rows
                       if x["tag"] == r["listener"] and x["focal"]
                       and end <= x["t"] <= end+30), default=None)
            print("own", own)
            if result[0]:
                j = i+result[0]
                print("depth changes", tag.p[j]-tag.p[j-100], tag.p[j+100]-tag.p[j])
            moments = [round(10*x["t"]) for x in g["cues"]]
            old, sets = [], [[], []]
            triples = [set(), set()]
            for j in range(i-6000, i+6001, 50):
                if j == i or any(abs(j-q) <= 300 for q in moments) or tag.eligible(j, 30):
                    continue
                old.append(tag.onset(j, 30))
                ctrl = audit(tag, z[r["listener"]], j)
                if ctrl is None:
                    continue
                flags = list(map(bool, ctrl))
                sets[0].append(flags)
                if ctrl[1]:
                    triples[0].add(j+ctrl[0])
                if a is not None and active(caller, k+j-i) == a:
                    sets[1].append(flags)
                    if ctrl[1]:
                        triples[1].add(j+ctrl[0])
            assert np.isclose(np.mean(old), r["p"])
            print("original controls", len(old), sum(old))
            for j, controls in enumerate(sets):
                if controls:
                    totals[j].append(np.mean(controls, axis=0))
                pooled[j].update((r["listener"], s) for s in triples[j])
                print("controls", j, len(controls), np.sum(controls, axis=0),
                      "different crossings", len(triples[j]))
        for j, rates in enumerate(totals):
            print("expected", kind, j, len(rates), np.sum(rates, axis=0),
                  "different crossings", len(pooled[j]))


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
