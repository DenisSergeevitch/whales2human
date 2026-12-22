"""T-789. Challenge dated runs with the FULL catalogue and exact waveform links."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import ceil
from pathlib import Path
import sys
import wave
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_order import candidates, catalogue, scan, wham
from quietjoin_tail import PIN28, shared

OUTSIDE = (1492, 1494, 1499)


def full(path):
    if sha256(path.read_bytes()).hexdigest() != PIN28:
        raise ValueError("Expected S28V rsos211737_si_002.xlsx")
    counts = Counter()
    calls = {}
    with ZipFile(path) as f:
        strings = ["".join(e.itertext()) for e in ET.fromstring(f.read("xl/sharedStrings.xml"))]
        for _, row in ET.iterparse(f.open("xl/worksheets/sheet2.xml")):
            if not row.tag.endswith("}row"):
                continue
            line = int(row.get("r"))
            fields = {}
            for c in row:
                raw = c.findtext("{*}v")
                if raw:
                    key = c.get("r").rstrip("0123456789")
                    fields[key] = strings[int(raw)] if c.get("t") == "s" else raw
            row.clear()
            if line == 1:
                names = fields
                continue
            v = {names[k]: x for k, x in fields.items()}
            try:
                day = date(*(int(v[k]) for k in ("Year", "Month", "Day")))
            except (KeyError, ValueError):
                counts["bad date"] += 1
                continue
            n = int(v["NumClicks"])
            gaps = [Fraction(v.get(f"ICI{k}", "0")) for k in range(1, n)]
            if n < 2 or min(gaps) <= 0:
                counts["too short or incomplete"] += 1
                continue
            calls[line] = day.isoformat(), 1+sum(gaps)
            counts["used"] += 1
    assert sum(counts.values()) == 18063
    print("FULL", counts, "dates", len({d for d, _ in calls.values()}))
    return calls


def lengths(calls, rates, wav):
    # Keep every decimal place of the workbook intervals.
    lookup = sorted((t, line) for line, (_, t) in calls.items())
    times = [t for t, line in lookup]
    frames = defaultdict(set)
    for rate in set(rates.values()):
        for t, line in lookup:
            num, den = t.numerator*rate, t.denominator
            for n in range(num//den-2, num//den+3):
                if abs(n*den-num) <= 2*den:
                    frames[rate, n].add(line)
    pairs = set()
    for i, rate in rates.items():
        with wave.open(str(wav / f"{i}.wav")) as f:
            n = f.getnframes()
        a = bisect_left(times, Fraction(n-2, rate))
        b = bisect_right(times, Fraction(n+2, rate))
        lines = {k for t, k in lookup[a:b]}
        assert lines == frames[rate, n]
        pairs.update((i, k) for k in lines)
    return pairs


def placed(label, pool, rates, pairs):
    mapped = scan(pool, rates, pairs, 1) | scan(pool, rates, pairs, -1)
    freq = Counter(i for i, k in mapped)
    index = {i: k for i, k in mapped if freq[i] == 1}
    dates = {i: pool[k][0] for i, k in index.items()}
    print(label, "unique, multiple, unplaced", len(index), len(freq)-len(index), len(rates)-len(freq))
    print(label, "March 31", sorted(i for i, d in dates.items() if d == "2015-03-31"))
    for i in (493, 494, *OUTSIDE):
        print(label, i, index.get(i), dates.get(i), "all raw fits",
              sorted((k, pool[k][0]) for j, k in pairs if i == j))
    return dates


def challenge(groups, dates, label):
    counts = Counter()
    for g in groups.values():
        if len(g) < 2:
            continue
        days = [dates[i] for i in g if i in dates]
        if len(set(days)) > 1:
            print("conflict", label, [(i, dates.get(i)) for i in g])
            counts["conflict"] += 1
        else:
            counts[min(len(days), 2)] += 1
    print(label, "linked groups by placements (2 means 2+ agreeing)", counts)


def direct(wav, groups, older, extended):
    for i in OUTSIDE:
        rate, x = wham.pcm(wav, i)
        assert x.shape[1] == 2
        n = ceil(rate*.05)
        group, = [g for g in groups.values() if i in g]
        print(i, "group", sorted((j, older.get(j), extended.get(j)) for j in group))
        found, aligned = set(), set()
        for j in range(1, 1502):
            other, y = wham.pcm(wav, j)
            if j == i or rate != other or y.shape[1] != 2:
                continue
            # Exhaust both prefixes, including files outside the proposed component.
            for shift, size in shared(x, y, n):
                found.add((j, shift, size))
            if j in group:
                shift = group[j]-group[i]
                a, b = max(0, shift), min(len(x), len(y)+shift)
                if b-a >= n and len(set(x[a:b, 0])) >= 16:
                    assert x[a:b].tobytes() == y[a-shift:b-shift].tobytes()
                    aligned.add((j, shift, b-a))
        assert found == aligned
        print(i, "verified direct links", sorted(found))


def main(path, retag, wav, workbook):
    s01, march, _ = catalogue(path, retag)
    rates, pairs = candidates(s01, wav)
    older = placed("S01", s01, rates, pairs)
    assert set(OUTSIDE) == {i for i, k in pairs if k in march and i not in older}
    s28 = full(workbook)
    extended = placed("S28V", s28, rates, lengths(s28, rates, wav))
    common = older.keys() & extended.keys()
    conflicts = sorted((i, older[i], extended[i]) for i in common if older[i] != extended[i])
    added = Counter(extended[i] for i in extended.keys() - older.keys())
    print("both", len(common), "contradictions", conflicts, "new", added)
    groups = wham.components(wav)
    challenge(groups, older, "S01")
    challenge(groups, extended, "S28V")
    direct(wav, groups, older, extended)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
