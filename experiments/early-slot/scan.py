"""Measure two fixed short-third slots against marked examples in S04."""
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import io
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf
import xlrd


FS = 60_000
NS = 10**9
PAD = 1200
SEARCH = 120
HALF = 30
INPUTS = Path(__file__).resolve().parents[1] / "coda-in-progress" / "inputs.tsv"
PIN = "c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0"
EXTRA = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
TARGETS = {"sw140b_Coda_13": 18, "sw140b_Coda_25": 62}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root):
    data = INPUTS.read_bytes()
    require(sha256(data).hexdigest() == PIN, "Unexpected input ledger")
    names = set()
    for row in csv.DictReader(io.StringIO(data.decode()), delimiter="\t"):
        path = Path(row["path"])
        if path.parts[0] != "S04" or path.stem in EXTRA:
            continue
        file = root / path
        require(file.stat().st_size == int(row["bytes"]) and
                sha256(file.read_bytes()).hexdigest() == row["sha256"], f"Mismatch in {path}")
        names.add(path.name)
    sheets = sorted(name[:-4] for name in names if name.endswith(".xls"))
    require(len(sheets) == 27 and names == {s + ext for s in sheets for ext in (".xls", ".flac")},
            "Incomplete pairs")
    return sheets


def rows(book, name):
    if name in DISPUTED:
        return {}, "disputed"
    series = {}
    for i in range(1, book.nrows):
        row = book.row_values(i)
        if row[1] not in (0, 1):
            return {}, "unknown role"
        times = [round(Decimal(str(x)) * NS) for x in row[4:] if x != ""]
        if not times or any(b <= a for a, b in zip(times, times[1:])):
            return {}, "invalid series"
        series[i + 1] = (row[1], times)
    return series, None


def day(name):
    return 23 if name.startswith("sw143a_") else 20


def short(a, b, c):
    return 2 * (b - a) <= 5 * (c - b) <= 3 * (b - a)


def sample(t):
    return round(Fraction(t * FS, NS))


def slot(a, b, pilot=False):
    low = Fraction((5 * b + 2 * (b - a)) * FS, 5 * NS)
    high = Fraction((5 * b + 3 * (b - a)) * FS, 5 * NS)
    if pilot:
        return math.ceil(low) - SEARCH, math.floor(high) + SEARCH
    return math.floor(low) - SEARCH, math.ceil(high) + SEARCH


class Unmeasurable(ValueError):
    pass


def peak(filtered, time):
    j = sample(time)
    if not SEARCH <= j < len(filtered) - SEARCH:
        raise Unmeasurable("Truncated peak search")
    return j - SEARCH + int(np.argmax(abs(filtered[j - SEARCH:j + SEARCH + 1])))


@dataclass
class Span:
    level: np.ndarray  # filtered and raw, independently maximized
    flagged: bool
    constant: int


def measure(filtered, raw, lo, hi):
    """All integer centers lo through hi, including both ends."""
    start, stop = lo - HALF, hi + HALF
    if not (lo <= hi and start >= PAD and stop + PAD <= len(raw)):
        raise Unmeasurable("Truncated span")
    flag = bool(np.max(abs(raw[start - PAD:stop + PAD])) >= 0.999)
    f, r = [np.lib.stride_tricks.sliding_window_view(x[start:stop], 2 * HALF)
            for x in (filtered, raw)]
    constant = int(np.count_nonzero(np.ptp(r, axis=1) == 0))
    centered = r - r.mean(axis=1, keepdims=True)
    levels = np.array([np.linalg.norm(w, axis=1).max() for w in (f, centered)])
    return Span(levels, flag, constant)


def bound(ratio):
    """Necessary upper bound on cosine for a filtered component >= R/2."""
    require(math.isfinite(ratio) and ratio >= 0, "Invalid Y/R")
    return -math.sqrt(1 - (2 * ratio)**2) if ratio < 0.5 else None


def target(name, times, filtered, raw, ref, flags):
    lo, hi = slot(*times[:2])
    if sample(times[2]) - SEARCH <= hi + HALF - 1:
        raise Unmeasurable("Third mark too close")
    span = measure(filtered, raw, lo, hi)
    ratio = span.level / ref
    pilot = measure(filtered, raw, *slot(*times[:2], pilot=True))
    replay = pilot.level[0] / ref[0]
    expected = {"sw140b_Coda_13": (0.003141, False), "sw140b_Coda_25": (0.000290, True)}
    require(not pilot.flagged and (round(float(replay), 6), flags) ==
            (expected[name][0], [expected[name][1]] * 2), "Pilot target mismatch")
    upper = None if span.flagged or span.constant else bound(ratio[0])
    print(name, "centers", hi - lo + 1, "flags C1 C2 slot", *flags, span.flagged,
          "constant", span.constant, "pilot", f"{replay:.10f}")
    print("  filtered raw ratios", *[f"{r:.12g}" for r in ratio], "cosine upper", upper)
    return ratio


@dataclass
class Control:
    sheet: str
    ratio: np.ndarray
    flagged: bool


def collect(name, series, raw, filtered, targets, counts):
    controls = []
    for row, (role, times) in series.items():
        if role != 1 or len(times) < 3:
            counts["other role" if role != 1 else "fewer than 3"] += 1
            continue
        is_target = TARGETS.get(name) == row
        if not is_target and not short(*times[:3]):
            counts["outside timing"] += 1
            continue
        try:
            centers = [peak(filtered, t) for t in times[:2 if is_target else 3]]
            marks = [measure(filtered, raw, i, i) for i in centers]
            ref = np.minimum(marks[0].level, marks[1].level)
            if not (ref > 0).all():
                raise Unmeasurable("Zero reference")
            flags = [m.flagged for m in marks]
            if is_target:
                targets[name] = target(name, times, filtered, raw, ref, flags)
                counts["target"] += 1
            else:
                lo, hi = slot(*times[:2])
                if not lo <= centers[2] <= hi:
                    raise Unmeasurable("Third peak outside slot")
                controls.append(Control(name, marks[2].level / ref, any(flags)))
                counts["control"] += 1
        except Unmeasurable as exc:
            counts["unmeasurable"] += 1
            print("Unmeasurable", name, "row", row, exc)
    return controls


def quotient(low, high):
    if high == 0:
        return math.inf if low > 0 else 0.0
    return low / high


def summary(controls, maxima):
    if not controls:
        return "n=0 unavailable"
    ratios = np.array([c.ratio for c in controls])
    lows = ratios.min(axis=0)
    score = min(quotient(a, b) for a, b in zip(lows, maxima))
    strong = (ratios >= 0.5).sum(axis=0)
    return (f"n={len(controls)} half={strong[0]},{strong[1]} "
            f"min={lows[0]:.10g},{lows[1]:.10g} score={score:.10g} separate={score > 1}")


def primary(controls, maxima):
    missing = {20, 23} - {day(c.sheet) for c in controls}
    if missing:
        return f"inconclusive, no eligible controls on {sorted(missing)} May"
    return summary(controls, maxima)


def main(root):
    sheets = verify(root)
    print("Verified 27 S04 pairs, alternate views omitted", *sorted(EXTRA))
    kept, controls, targets = [], [], {}
    counts = {20: Counter(), 23: Counter()}
    sos = butter(4, (2000, 25000), btype="bandpass", fs=FS, output="sos")
    for name in sheets:
        file = root / "S04" / name
        book = xlrd.open_workbook(str(file.with_suffix(".xls"))).sheet_by_index(0)
        series, reason = rows(book, name)
        if reason:
            print("Excluded", name, reason, "rows", book.nrows - 1)
            continue
        kept.append(name)
        raw, rate = sf.read(file.with_suffix(".flac"), dtype="float64")
        require(rate == FS and raw.ndim == 1 and np.isfinite(raw).all(), "Expected mono 60 kHz")
        filtered = sosfiltfilt(sos, raw)
        require(np.isfinite(filtered).all(), "Invalid filter output")
        controls.extend(collect(name, series, raw, filtered, targets, counts[day(name)]))
    if any(n["unmeasurable"] for n in counts.values()):
        for date, n in counts.items():
            print(date, "May", dict(n))
        raise ValueError("Incomplete measurement, comparison unavailable")
    require(targets.keys() == TARGETS.keys(), "Missing target")
    pilot = [c for c in controls if day(c.sheet) == 20]
    require((len(pilot), sum(c.ratio[0] >= 0.5 for c in pilot)) == (42, 41), "Pilot mismatch")
    maxima = np.max(list(targets.values()), axis=0)
    print("Unmeasurable 0. Columns in pairs are filtered,raw. Both targets fixed.")
    for date, n in counts.items():
        print(date, "May", sum(day(s) == date for s in kept), "sheets", sum(n.values()), "rows", dict(n))
    print("Primary", primary(controls, maxima))
    print("Descriptive subsets only. Omit removes the named sheet from controls only.")
    for label, group in (("available", controls), ("unflagged", [c for c in controls if not c.flagged])):
        print(label, summary(group, maxima))
        for date in counts:
            print(label, date, "May", summary([c for c in group if day(c.sheet) == date], maxima))
        for sheet in kept:
            print(label, sheet, summary([c for c in group if c.sheet == sheet], maxima),
                  "omit", summary([c for c in group if c.sheet != sheet], maxima))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I -B scan.py DATA_ROOT")
    try:
        main(Path(sys.argv[1]))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Inconclusive: {exc}") from exc
