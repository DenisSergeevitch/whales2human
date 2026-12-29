"""Recount order on #2322 picks. No audio, detector or third-party packages."""
import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "hydropool-trace": "478026bb964bce40a6dc9460fbe47301363af1c36b1eb34a94aeed8ea852b7a8",
    "hydropool-clocks": "796a3db38cfbc2cece7abcc448933e9d8c495ecddcf90ceee6d5f054154a8242",
    "hydrocontext-decisions": "e8876feb3327c8b9c8de0cc4e54a97b7afa3842b549357aea6829ddc3646c235",
}
SHIFTS = (0, -500, -250, 250, 500)
CLOCKS = ("fixed", "local")


def read(name):
    data = (ROOT / f"id-{name}.csv").read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f"{name} changed")
    return csv.DictReader(data.decode().splitlines())


def observations():
    offsets = {r["stamp"]: tuple(int(r[c]) for c in CLOCKS)
               for r in read("hydropool-clocks")}
    rows = {shift: {} for shift in SHIFTS}
    for r in read("hydropool-trace"):
        stamp, a, shift = r["stamp"], int(r["query"]), int(r["shift"])
        assert 23*48000 <= a < 52*48000 and (stamp, a) not in rows[shift]
        links, gaps = [], []
        for clock, offset in zip(CLOCKS, offsets[stamp]):
            lag, d = int(r[clock+"_lag"]), int(r[clock+"_delta"])
            assert lag == offset*48
            b = a + lag + shift*48 + d
            assert 22*48000 <= b < 53*48000 and (4*b + 2)//4 == b
            assert (4*int(r["winner"]) + 2)//4 == int(r["winner"])
            link = b if abs(d) <= 144 else None
            assert link == (int(r[clock+"_ref"]) if r[clock+"_ref"] else None)
            assert (link is not None) == (r[clock] in ("winner", "rival"))
            assert r[clock] != "outside"
            links.append(link)
            gaps.append(d)
        rows[shift][stamp, a] = (*links, *gaps)
    assert all(len(part) == 638 and part.keys() == rows[0].keys() for part in rows.values())
    return rows


def recount(rows):
    # Independent reference columns, using exact seconds and plan offsets.
    offsets = {"092800": (5, 4), "093200": (5, 4), "095700": (6, 7),
               "100500": (6, 7), "125800": (-304, -303), "130400": (-304, -305)}
    prior = {}
    for r in read("hydrocontext-decisions"):
        if r["stage"] != "later":
            continue
        key = r["stamp"], int(r["query"])
        refs = tuple(int(r[c]) if r[c] else None for c in CLOCKS)
        assert prior.setdefault(key, refs) == refs
    assert prior.keys() == rows.keys()
    for (stamp, a), refs in prior.items():
        fixed, local, d, e = rows[stamp, a]
        assert refs == (fixed, local)
        for b, lag, gap in zip(refs, offsets[stamp[-6:]], (d, e)):
            if b is not None:
                seconds = Fraction(4*b, 192000) - Fraction(a, 48000) - Fraction(lag, 1000)
                assert abs(seconds) <= Fraction(3, 1000) and seconds*48000 == gap


def rounding_error(tick, phase):
    return ((tick + phase + 24)//48)*48 - phase - tick


def report(rows, group, shift):
    counts, phases = Counter(), [0]*48
    for (stamp, a), (b, other, d, e) in rows.items():
        if not stamp.startswith(group):
            continue
        counts["n"] += 1
        if not shift:
            # b may be missing, but the trace still gives the nearest delta.
            # The fixed offset is a whole number of milliseconds.
            for label, both in (("mixed", False), ("both", True)):
                exported = d + rounding_error(a+d, 0) - both*rounding_error(a, 0)
                counts[label+"Gate"] += (abs(d) <= 144) != (abs(exported) <= 144)
        if b is None or other is None or b != other:
            category = ("changed" if b and other else "fixed" if b else
                        "local" if other else "none")
            counts[category] += 1
            continue
        counts["same"] += 1
        counts["A"] += min(d, e) > 1
        counts["B"] += max(d, e) < -1
        counts["tie"] += d == 0 or e == 0
        counts["flip"] += d*e < 0
        counts["strict"] += d*e < 0 and min(abs(d), abs(e)) > 1
        counts["open"] += min(d, e) <= 1 and max(d, e) >= -1
        counts["fixedOpen"] += abs(d) <= 1
        counts["localOpen"] += abs(e) <= 1
        if shift:
            if not group and d*e < 0:
                print("shift-case", shift, stamp, a, b, d, e)
            continue
        for phase in range(48):
            mixed = d + rounding_error(b, phase)
            both = mixed - rounding_error(a, phase)
            assert d*both >= 0
            phases[phase] += d*mixed < 0
            if phase == 0:
                counts["mixedTie"] += d != 0 and mixed == 0
                counts["bothTie"] += d != 0 and both == 0
                counts["mixedFlip"] += d*mixed < 0
        if group == "" and (d*e < 0 or d*(d+rounding_error(b, 0)) < 0):
            print("case", stamp, a, b, d, e, d+rounding_error(b, 0))
    keys = "n same fixed local changed none tie flip strict open A B fixedOpen localOpen"
    if not shift:
        keys += " mixedFlip mixedTie bothTie mixedGate bothGate"
    print(group or "all", shift, *(counts[k] for k in keys.split()),
          *([] if shift else [min(phases), max(phases)]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so validation is enabled")
    panel = observations()
    recount(panel[0])
    files = sorted({stamp for stamp, _ in panel[0]})
    for shift in SHIFTS:
        header = ("group shift n same fixedOnly localOnly changed neither tie flip strict "
                  "open A B fixedOpen localOpen")
        print(header if shift else header+" mixedFlip mixedTie bothTie mixedGate bothGate min max")
        for group in [*files, "20240512", "20240613", ""]:
            report(panel[shift], group, shift)
