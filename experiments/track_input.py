"""Reconstruct local tracks and occupied cells from the two pinned CSV files."""
from collections import defaultdict
from csv import DictReader
from datetime import date
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

DATES = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
CODAS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "106a 114b 119a 061b 078a 085a 090b".split()
STOP = dict(zip(DEV, (30625, 23360, 33440, 26800, 35570, 34230, 32455)))
LATER = "091a 097a 100a 103a 115b 133a 134a".split()
ALT = ["091b", "097a", "100b", *LATER[3:]]
PS = 10**12


def read(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Check file revision")
    for row in DictReader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True):
        assert None not in row and None not in row.values()
        yield row


def sections(data, keyed=False):
    data = Path(data)
    calendar = {}
    for row in read(data / "S01/DominicaCodas.csv", DATES):
        d, m, y = map(int, row["Date"].replace("-", "/").split("/"))
        day = date(y, m, d).isoformat()
        known = calendar.setdefault(row["codaNUM2018"], day)
        assert known == day
    votes, groups = defaultdict(set), defaultdict(list)
    for row in read(data / "S19A/retagged.csv", CODAS):
        tag = row["Tag"].removeprefix("sw")
        if tag not in DEV + LATER + ALT:
            continue
        if row["codaNUM2018"] in calendar:
            votes[tag].add(calendar[row["codaNUM2018"]])
        t = round(Fraction(row["TsTo"]) * PS)
        track = Fraction(row["Whale"])
        assert track.denominator == 1
        role = {"0.0": 1, "1.0": 2, "": None}[row["Focal"]]
        groups[tag, row["REC"]].append((t, int(track), role))

    # Restore the three parts before applying the earlier recording limit.
    merged = sorted(groups.pop(("061b", "sw061b00")))
    assert len(merged) == 838
    assert [merged[i][0] - merged[i-1][0] for i in (74, 798)] == [629011800000000, 2734990700000000]
    for i, row in enumerate(merged):
        part = 2 + int(i >= 74) + int(i >= 798)
        groups["061b", f"sw061b00{part}"].append(row)
    result = {}
    for (tag, rec), marks in groups.items():
        day, = votes[tag]
        seq = sorted(x for x in marks if x[2] and x[0] < STOP.get(tag, 10**9)*PS)
        if not seq:
            continue
        a = {n for t, n, r in seq if r == 1}
        b = {n for t, n, r in seq if r == 2}
        assert len(b) <= 1 and not a & b
        choices = list(b) + sorted(a) if b else [None]
        result[day, tag, rec] = seq, choices
    out, dates = {}, {}
    for label, tags in (("dev", DEV), ("later", LATER), ("alt", ALT)):
        out[label] = [(key if keyed else key[0], *result[key])
                      for key in sorted(result) if key[1] in tags]
        dates[label] = {key[0] if keyed else key for key, _, _ in out[label]}
        assert len(dates[label]) == 7
    assert dates["later"] == dates["alt"]
    assert dates["dev"].isdisjoint(dates["later"])
    return out


def episodes(seq, who, step, shift=0):
    """Right-closed cells. Ticks are tenths of a second, shift in picoseconds."""
    width = step * (PS // 10)
    cells = {}
    for t, n, r in seq:
        tick = step * ((t - shift + width - 1) // width)
        mask = 2 if n == who else 1
        cells[tick] = cells.get(tick, 0) | mask
    chunks = []
    for t, mask in sorted(cells.items()):
        if not chunks or t - chunks[-1][-1][0] > 100:
            chunks.append([])
        chunks[-1].append((t, mask))
    return chunks


def test():
    u = PS // 10
    seq = [(0, 7, 2), (1, 4, 1), (u, 7, 2), (2*u, 9, 1), (103*u, 7, 2)]
    assert episodes(seq, 7, 1) == [[(0, 2), (1, 3), (2, 1)], [(103, 2)]]
    assert episodes(seq, 9, 1)[0] == [(0, 1), (1, 1), (2, 2)]
    assert episodes(seq, 7, 1, 1)[0][0] == (0, 3)
    print("Occupied-cell checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) != 2:
        raise SystemExit("Pass --test or the root of the data directory")
    else:
        for key, items in sections(sys.argv[1]).items():
            print(key, len(items), sum(len(seq) for _, seq, _ in items),
                  sum(len(c) > 1 for _, _, c in items))
