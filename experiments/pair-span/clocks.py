"""File-clock bounds, never acoustic exposure or collection-rate estimates."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import parent, panel, real, write

S94 = "d351e0a23fc39c2761058f2fd000b4d56c92b973af639eeab09df66ce32d279e"
T2 = "71ebb24a1c571dc862165ef97cfc51cf1e87cfc851c9f083cb22efc680253c2a"


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(path)
    with path.open(newline="") as s:
        return list(csv.DictReader(s))


def main(src, data, clocks, out):
    out.mkdir(exist_ok=True, parents=True)
    early = checked(clocks/"departure-events.csv", S94)
    late = checked(clocks/"windows.csv", T2)
    assert len(early) == 87 and len(late) == 134
    seconds, days = defaultdict(F), {}
    for row in early:
        tag = row["tag"][2:]
        if tag in src.EARLY:
            # W02 tags, 10 Hz, sample is zero-based. S94 requires follow-up.
            assert days.setdefault(tag, row["date"]) == row["date"]
            seconds[tag] = max(seconds[tag], F(row["sample"])/10+300)
    assert set(days) == set(src.EARLY)
    for row in late:
        tag = row["tag"]
        if tag in src.LATE:
            assert days.setdefault(tag, row["recording_date"]) == row["recording_date"]
            seconds[tag] = max(seconds[tag], F(row["end_seconds_exclusive"]))
    assert len(set(days.values())) == len(days)
    assert set(src.EARLY+src.LATE)-set(seconds) == {"115b"}
    edges = panel(src, data)
    counts = Counter(e.tag for e in edges if e.frozen)
    unequal = Counter(e.tag for e in edges if e.frozen and e.contrast)
    trimmed = Counter(e.tag for e in edges if e.frozen and not e.flag)
    tags = src.EARLY+src.LATE
    write(out, "clocks.csv",
          [dict(tag=t, panel="early" if t in src.EARLY else "late",
                evidence="S94" if t in src.EARLY else "T2" if t in days else "none",
                min_sensor_s=real(seconds[t]), fixed=counts[t], unequal=unequal[t],
                trimmed_fixed=trimmed[t]) for t in tags])
    rows = []
    for label, chosen in (("early", src.EARLY), ("late", src.LATE), ("both", tags)):
        for omit in [None]+chosen:
            z = [t for t in chosen if t != omit]
            hours = sum(seconds[t] for t in z)/3600
            n = sum(counts[t] for t in z)
            keep = sum(trimmed[t] for t in z)
            rows.append(dict(panel=label, omitted=omit or "none", tags=len(z),
                             lower_sensor_hours=real(hours), fixed=n, trimmed=keep,
                             upper_per_sensor_h=real(n/hours),
                             upper_trimmed_per_sensor_h=real(keep/hours),
                             fraction_at_048=real(n/F(".48")/hours),
                             fraction_at_08075=real(n/F(".8075")/hours)))
    write(out, "rates.csv", rows)


if __name__ == "__main__":
    main(parent(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
