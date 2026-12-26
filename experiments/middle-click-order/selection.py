"""Post-result check on the comparisons skipped by the disjoint matching."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify
from verify import alt, insist, study


def all_pairs(day, roster, source, raw, hidden):
    edges = {}
    for one, two in combinations(sorted(roster), 2):
        pairs = [tuple(study.masked(source[r]) for r in pair) for pair in (one, two)]
        picked, _ = study.select(pairs)
        check = verify.select(hidden, [one, two])
        insist([i for i, distance in picked] == list(check), (day, one, two))
        if not picked:
            continue
        (ids, dist), = picked
        c = study.reveal(day, source, ids, dist)
        a, x, b, y = [raw[i][2] for i in ids]
        shift, pace = verify.read_contrast(a, x)
        other, trend = verify.read_contrast(b, y)
        insist((c.a, c.b, c.pace_a, c.pace_b) ==
                tuple(map(verify.direction, (shift, other, pace, trend))), ids)
        insist(check[ids] == dist * alt.TICKS and c.small == (abs(shift) <= alt.TICKS//250), ids)
        edges[c] = (Fraction(500*abs(shift), alt.TICKS), Fraction(500*abs(other), alt.TICKS))
    return edges


def exchange(selected, c, edges):
    kept = {e for e in selected if set(e.ids).isdisjoint(c.ids)}
    removed = len(selected) - len(kept)
    insist(removed in (1, 2), "maximal matching")
    kept.add(c)
    if removed == 2:
        used = {v for e in kept for v in e.ids}
        choices = [e for e in edges if c.section == e.section and used.isdisjoint(e.ids)]
        if not choices:
            return False
        kept.add(min(choices, key=lambda e: e.ids))
    insist(kept <= edges.keys() and len({i for e in kept for i in e.ids}) == 4*len(kept),
           "disjoint and eligible")
    insist(Counter(e.section for e in kept) == Counter(e.section for e in selected),
           "same section sizes")
    return sum(e.agreement for e in kept), len(kept)


def main(path, details):
    rosters, primary = study.build(path)
    rows, _ = study.clock.read_table(path)
    source = {r.number: r for tag in rows.values() for r in tag}
    raw = alt.load(path)
    hidden = verify.mask(raw)
    for date, shifts in rosters.items():
        edges = all_pairs(date, shifts[0], source, raw, hidden)
        selected = {e for e in primary if e.date == date}
        insist(selected <= edges.keys(), "selected outside roster")
        unused = edges.keys() - selected
        for label, group in (("selected", selected), ("unused", unused), ("all", edges)):
            study.table(date+" "+label, group)
            study.table(" A <=2 ms", [c for c in group if c.small])
        counts = Counter()
        for c in sorted(unused, key=lambda e: e.ids):
            if c.agreement == 1:
                continue
            kind = "opposite" if c.agreement == 0 else "tie"
            result = exchange(selected, c, edges)
            counts[kind, bool(result)] += 1
            x, y = edges[c]
            print(kind, "A/B contrasts in ms", float(c.a*x), float(c.b*y),
                  "replacement points and pairs for this date", result)
            if details:
                print("local", c.ids, "abs contrasts in ms", float(x), float(y))
        print("local substitutions", dict(counts))


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--details" in sys.argv[2:])
