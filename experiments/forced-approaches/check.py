"""Independent Decimal reconstruction and explicit matching for rule 4."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


def matching(options):
    """Try to assign distinct donors, reassigning earlier slots as needed."""
    owner = {}

    def place(slot, seen):
        for donor in options[slot]:
            if donor in seen:
                continue
            seen.add(donor)
            if donor not in owner or place(owner[donor], seen):
                owner[donor] = slot
                return True
        return False

    return all(place(i, set()) for i in sorted(options, key=lambda k: len(options[k])))


def rebuild(file):
    digest = (Path(__file__).parents[1] / "audience-identity.sha256").read_text()
    assert hashlib.sha256(file.read_bytes()).hexdigest() == next(
        line.split()[0] for line in digest.splitlines() if "S19A/" in line)
    tags = set("sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw106a "
               "sw114b sw115b sw119a sw133b sw134a".split())
    by_rec = defaultdict(list)
    t, length, count, role, bout = {}, {}, {}, {}, {}
    with file.open() as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["Tag"] not in tags:
                continue
            by_rec[row["Tag"], row["REC"]].append(i)
            role[i], bout[i] = row["Whale"], row["Bout"]
            count[i] = int(row["nClicks"])
            t[i] = Decimal(row["TsTo"]).quantize(Decimal("1e-9"))
            if count[i] <= 40:
                gaps = [Decimal(row["ICI" + str(k)]).quantize(Decimal("1e-9"))
                        for k in range(1, count[i])]
                if all(x > 0 for x in gaps):
                    length[i] = sum(gaps)

    groups = defaultdict(dict)
    for rec, ids in by_rec.items():
        for b in ids:
            earlier = [j for j in ids if role[j] == role[b] and (t[j], j) < (t[b], b)]
            if not earlier:
                continue
            p = max(earlier, key=lambda j: (t[j], j))
            if not 0 < t[b] - t[p] <= 60 or p not in length or t[p] + length[p] > t[b]:
                continue
            other = [j for j in ids if role[j] != role[b] and t[p] <= t[j] <= t[b]]
            if any(t[j] in (t[p], t[b]) or j not in length for j in other):
                continue
            cutoff = t[b] - Decimal(".25")
            ends = {j: t[j] + length[j] for j in other if t[j] + length[j] <= cutoff}
            if not ends:
                continue
            a = max(ends, key=ends.get)
            if list(ends.values()).count(ends[a]) > 1 or count[p] == count[a]:
                continue
            scope = bout[b] if bout[p] == bout[b] == bout[a] and bout[b] else b
            key = rec, role[b], role[a], count[p], scope
            groups[key][p, a, b] = (cutoff, [end for j, end in ends.items() if j != a])

    for group in groups.values():
        options, hits, actual = {}, {}, {}
        for slot, (cutoff, competitors) in group.items():
            p, a, b = slot
            options[slot] = [j for _, j, _ in group if t[a] + length[j] <= cutoff
                             and all(t[a] + length[j] > x for x in competitors)]
            # Approach iff the donor lies on B's side of the midpoint.
            hits[slot] = {j for j in options[slot]
                          if (count[b] - count[p]) * (2*count[j] - count[b] - count[p]) > 0}
            actual[slot] = a in hits[slot]
        change = {}
        for slot, donors in options.items():
            opposite = [j for j in donors if (j in hits[slot]) != actual[slot]]
            change[slot] = bool(opposite) and matching({**options, slot: opposite})
            yield (*slot, int(actual[slot]), int(change[slot]))
        # On these data even the individual extrema can be achieved together.
        for goal in (False, True):
            assert matching({s: [j for j in donors if not change[s] or (j in hits[s]) == goal]
                             for s, donors in options.items()})


cases = sorted(rebuild(Path(sys.argv[1])))
saved = sorted(tuple(map(int, line.split()[1:6])) for line in Path(sys.argv[2]).read_text().splitlines()
               if line.startswith("case "))
assert cases == saved and cases
print("verified rows, hits, forced, flippable:", len(cases), sum(r[3] for r in cases),
      sum(r[3] and not r[4] for r in cases), sum(r[4] for r in cases))
