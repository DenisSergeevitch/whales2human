"""Independent study 191 aggregation. Run python verify.py estimates.csv.
Optionally append comma-separated row lists, one per date to omit.
Checks the shortlist counts only. Waveform controls are external.
"""
import csv
import sys
from decimal import Decimal as D
from itertools import product

ROWS = set(range(1, 18))
TRACKS = (1, 2)


def read(path):
    data = {}
    with open(path, newline="", encoding="utf-8-sig") as src:
        for record in csv.DictReader(src):
            key = (int(record["row"]), int(record["channel"]), int(record["track"]),
                   record["receiver"], int(record["block"]))
            n, q, value = int(record["n"]), D(record["q"]), record["ipi_ms"].strip()
            assert key not in data and n >= 0 and q.is_finite(), (key, n, q)
            if value:
                assert n >= 10 and D("2.2") <= D(value) <= 10, (key, n, value)
            data[key] = (q, D(value)) if value else None
    expected = set(product(ROWS, TRACKS, TRACKS, "AB", (0, 1)))
    assert data.keys() == expected, (expected - data.keys(), data.keys() - expected)
    return data


def assignment(data, row, channel, cutoff, swap):
    pairs = []
    for track in TRACKS:
        candidates = []
        for early in (0, 1):
            a = data[row, channel, track, "A", early]
            b = data[row, channel, 3 - track if swap else track, "B", 1 - early]
            if a and b:
                candidates.append((min(a[0], b[0]), a[1], b[1]))
        # max keeps the first equal maximum, hence A early on a tie.
        pairs.append(max(candidates, key=lambda x: x[0], default=None))
    covered = [bool(p and p[0] >= cutoff) for p in pairs]
    hits = [ok and abs(p[1] - p[2]) <= D("0.15") for ok, p in zip(covered, pairs)]
    passed = False
    if all(hits):
        da, db = (pairs[0][i] - pairs[1][i] for i in (1, 2))
        passed = min(abs(da), abs(db)) > D("0.30") and da * db > 0
    return dict(four=all(pairs), four_q=all(covered), usable=sum(covered),
                link1=hits[0], link2=hits[1], links=sum(hits), both=all(hits), passes=passed)


def main(path, *omissions):
    data = read(path)
    groups = {"all": ROWS, "unshared": ROWS - {3, 4, 5, 8}, "row8": {8}}
    for omit in omissions:
        skip = set(map(int, omit.split(",")))
        assert skip <= ROWS
        groups["omit_" + omit] = ROWS - skip
    for name, rows in groups.items():
        only = {}
        for channel, q in [(1, D(2)), (2, D(2)), (1, D("1.5"))]:
            winners = []
            for swap in (False, True):
                scores = {i: assignment(data, i, channel, q, swap) for i in rows}
                totals = {k: sum(s[k] for s in scores.values()) for k in next(iter(scores.values()), {})}
                winners.append({i for i, s in scores.items() if s["passes"]})
                print(name, channel, q, "swapped" if swap else "original", totals)
            orig, rival = winners
            only[channel, q] = orig - rival
            print("original_only", sorted(orig - rival), "swapped_only", sorted(rival - orig),
                  "ambiguous", sorted(orig & rival))
            if (channel, q) == (1, 2):
                no_swap_only = not (rival - orig)
        repeated = sorted(only[1, 2] & only[2, 2])
        print(name, "original_only_both_channels", repeated, "no_swapped_only_ch1", no_swap_only)


if __name__ == "__main__":
    main(*sys.argv[1:])
