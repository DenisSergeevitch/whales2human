"""Recompute Norway counts from norway.tsv, Python 3.10+ standard library."""
import csv
import math
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


LEVELS = (10, 50, 200)
CHANNELS = ("A1", "A2", "A3", "A4")
METHODS = ("main", "shift", "single", "wide", "narrow")
WINDOWS = range(1, 9)


def channels(method):
    return ("single",) if method == "single" else CHANNELS


def category(gap):
    if 11 <= gap <= 15.5:
        return "target"
    if 15.5 < gap <= 20:
        return "next"
    if 20 < gap <= 24.5:
        return "far"
    return "other"


@dataclass
class Trial:
    rms: float
    level_rms: float
    gap: float | None
    status: str


def read(row):
    col = row["peaks_samples_height"]
    peaks = () if col == "-" else tuple(tuple(map(float, p.split(","))) for p in col.split())
    assert len(peaks) <= 3 and tuple(sorted(peaks)) == peaks
    assert all(0 < lag < 20000 and .08 <= h for lag, h in peaks)
    gap = float(row["first_gap_samples"]) if len(peaks) >= 2 else None
    if gap is None:
        assert row["first_gap_samples"] == "-"
    else:
        assert abs(gap - (peaks[1][0]-peaks[0][0])) < 2e-9
    rms = float(row["window_rms_mV"])
    if not .8 <= rms / int(row["mV"]) <= 1.2:
        status = "drive"
    elif not peaks:
        status = "no_peak"
    elif gap is None:
        status = "one_peak"
    elif not 85 <= peaks[0][0] <= 130:
        status = "early_gate"
    else:
        status = category(gap)
    return Trial(rms, float(row["level_rms_mV"]), gap, status)


def load(path):
    data = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = (int(r["mV"]), r["method"], r["channel"], int(r["j"]))
            assert key not in data
            data[key] = read(r)
    expected = {(lv, m, i, j) for lv in LEVELS for m in METHODS
                for i in channels(m) for j in WINDOWS}
    assert set(data) == expected
    for level, m, ch, j in data:
        ref = "shift" if m == "shift" else "main"
        assert data[level,m,ch,j].rms == data[level,ref,"A1",j].rms
        assert data[level,m,ch,j].level_rms == data[level,"main","A1",1].level_rms
    return data


def counts(data):
    print("Drive RMS in mV. Level, whole interval, original min max, shifted min max")
    for lv in LEVELS:
        nums = [data[lv,"main","A1",1].level_rms]
        for m in ("main", "shift"):
            a = [data[lv,m,"A1",j].rms for j in WINDOWS]
            nums.extend((min(a), max(a)))
        print(lv, *(f"{x:.5f}" for x in nums))
    labels = ("target", "next", "far", "other", "early_gate", "one_peak", "no_peak", "drive")
    print("Each row totals eight")
    print("mV method channel", *labels)
    totals = {}
    for lv in LEVELS:
        for m in METHODS:
            for i in channels(m):
                c = Counter(data[lv, m, i, j].status for j in WINDOWS)
                totals[lv,m,i] = c
                print(lv, m, i, *(c[k] for k in labels))
    print("Recurrent channels at both 10 and 50 mV, then without A1")
    for m in METHODS:
        for k in (labels[:3] if m == "main" else ("target",)):
            q = [i for i in channels(m) if all(totals[lv,m,i][k] >= 6 for lv in LEVELS[:2])]
            print(m, k, ",".join(q) or "-", ",".join(i for i in q if i!="A1") or "-")
    for lv in LEVELS:
        rows = [totals[lv,"main",i] for i in CHANNELS]
        print(lv, "mV main hits in 32, in 24 excluding A1",
              sum(c["target"] for c in rows), sum(c["target"] for c in rows[1:]))


def bandwidth(data):
    print("Primary gap matches only. Keep earliest two, same early gate in other band")
    print("mV band hits retained omitted within2 fixed scaled tie still_target")
    for lv in LEVELS:
        for m, width in (("wide", 12), ("narrow", 8)):
            hits = within = still = 0
            fit = Counter()
            for i in CHANNELS:
                for j in WINDOWS:
                    a = data[lv,"main",i,j]
                    b = data[lv,m,i,j]
                    if a.status != "target":
                        continue
                    hits += 1
                    if b.status in ("drive", "no_peak", "one_peak", "early_gate"):
                        continue
                    still += b.status == "target"
                    d = abs(b.gap - a.gap)
                    scaled = abs(b.gap - a.gap*10/width)
                    within += d <= 2
                    if math.isclose(d, scaled, abs_tol=2e-10, rel_tol=0):
                        fit["tie"] += 1
                    else:
                        fit["fixed" if d < scaled else "scaled"] += 1
            print(lv, m, hits, fit.total(), hits-fit.total(), within,
                  fit["fixed"], fit["scaled"], fit["tie"], still)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    assert [category(t) for t in [10.99,11,15.5,20,24.5,24.51]] == [
        "other","target","target","next","far","other"]
    assert len(sys.argv) <= 2
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("norway.tsv")
    data = load(path)
    counts(data)
    bandwidth(data)
