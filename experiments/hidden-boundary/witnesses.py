"""Build and verify all eight reconstructions from ranked hypothetical insertions."""
from fractions import Fraction as F
from itertools import chain
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent import read, split, stats
from roster import load
from solve import Panel, fmt


def encode(panel, day, collected):
    """Number the retained starts consecutively from 1 within a date."""
    ranks = []
    rank = 0
    for c in panel.C[day]:
        actual = list(chain.from_iterable(c.pieces))
        edited = collected[c]
        j = 0
        for i, (t, value) in enumerate(actual):
            assert (t, value) == edited[j]
            j += 1
            rank += 1
            if i + 1 < len(actual) and edited[j] != actual[i+1]:
                at, bit = edited[j]
                assert at == (t + actual[i+1][0])/2
                ranks.append(rank if bit else -rank)
                j += 1
        assert j == len(edited)
    assert rank == panel.N[day]
    return ranks


def repeat(group, ranks, mode):
    """Apply just the signed ranks to an independently parsed date."""
    edits = {abs(r): int(r > 0) for r in ranks}
    assert len(edits) == len(ranks)
    pos = joins = 0
    inner, complete = [], []
    for strand in group:
        short, all_edits = [], []
        for i, point in enumerate(strand):
            pos += 1
            short.append(point)
            all_edits.append(point)
            if pos not in edits:
                continue
            t, rec, _ = point
            u, new_rec, _ = strand[i+1]
            assert rec == new_rec and 0 < u-t <= 20
            new = ((t+u)/2, rec, edits.pop(pos))
            all_edits.append(new)
            if u-t <= 10:
                short.append(new)
            else:
                assert mode == "rejoin"
                joins += 1
        inner.append(short)
        complete.append(all_edits)
    assert not edits
    return joins, inner, complete


def main(raw, register, *options):
    data, _, _ = load(raw, register)
    roster, cut = read(raw, register)
    groups = {i: split(rows, d == cut)
              for i,(d,rows) in enumerate(sorted(roster.items()), 1)}
    for mode in ("fixed", "rejoin"):
        panel = Panel(data, mode)
        for omit in (set(), {max(panel.N, key=panel.N.get)}):
            k, _, scores = panel.run(omit)
            for cost in (k-1, k):
                collected = {}
                used, bridges, blocks, changes, mean, h, daily = panel.certificate(
                    omit, cost, scores, collected)
                assert used == cost
                print(mode, "dates", len(groups)-len(omit), "cost", cost)
                print("day inserts joins changes reference H")
                inside, rebuilt = [], []
                for day in groups:
                    if day in omit:
                        continue
                    ranks = encode(panel, day, collected)
                    j, short, edits = repeat(groups[day], ranks, mode)
                    _, _, s, y = stats(edits)
                    assert y == daily[day]
                    print(day, len(ranks), j, s, fmt(s-y), fmt(y))
                    if "--positions" in options and ranks:
                        print("  after", *(f"{r:+d}" for r in ranks))
                    inside.extend(short)
                    rebuilt.extend(edits)
                a, b, x, y = stats(inside)
                n, p, s, z = stats(rebuilt)
                initial = sum(v for d,v in panel.N.items() if d not in omit)
                assert (n-initial, n-a, b-p, p, s, s-z, z) == (
                    used, bridges, bridges, blocks, changes, mean, h)
                assert (z <= 0) == (cost == k) and z == F(scores[cost], panel.unit)
                print("all", used, bridges, s, fmt(s-z), fmt(z))
                print("adding bridges last: changes, reference, H",
                      s-x, fmt((s-z)-(x-y)), fmt(z-y))


if __name__ == "__main__":
    main(*sys.argv[1:])
