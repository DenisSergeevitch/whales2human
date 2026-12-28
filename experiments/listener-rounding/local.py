"""Local tests. Match each printed sector within six degrees inclusive."""
from collections import Counter

from search import difference, distance


def match(leaf, target, j):
    nearby = [(c, row[j]) for c, row in leaf.roster if distance(c, target) <= 6]
    assert len(nearby) <= 1  # accepted centres are separated by at least 13
    if not nearby:
        return None, 0, 0
    c, word = nearby[0]
    return c, difference(word), word


def both(values):
    return min(values) < 0 < max(values)


def local(data):
    counts = Counter()
    examples, signed = [], []
    for f, leaves in data:
        zero, full = leaves[0], leaves[-1]
        assert zero.on == 0 and (full.on | full.free) == f.full
        for j, split in enumerate(f.splits):
            total = [sum(difference(row[j]) for _, row in q.roster) for q in leaves]
            counts["starts"] += 1
            counts["start both"] += both(total)
            counts["start from zero"] += any(total[0]*x < 0 for x in total)
            for target, _ in f.printed:
                rows = [match(q, target, j) for q in leaves]
                base, end = rows[0], rows[-1]
                values = [d for _, d, _ in rows]
                centres = {c for c, _, _ in rows if c is not None}
                same = any(both([d for c, d, _ in rows if c == centre])
                           for centre in centres)
                if both(values):
                    def first(sign):
                        return min((q.on.bit_count(), q.on, c, d)
                                   for q, (c, d, _) in zip(leaves, rows) if d*sign > 0)
                    signed.append((f.stamp, split, target, values[0], values[-1],
                                   first(-1), first(1)))
                flips = [i for i, d in enumerate(values) if d*base[1] < 0]
                uniform = base[1] * end[1] < 0
                counts["pairs"] += 1
                counts["near zero"] += base[0] is not None
                counts["near all fillings"] += all(c is not None for c, _, _ in rows)
                counts["both"] += both(values)
                counts["both at one centre"] += same
                counts["zero to opposite"] += bool(flips)
                counts["zero to opposite same centre"] += any(rows[i][0] == base[0]
                                                             for i in flips)
                counts["uniform opposite"] += uniform
                counts["missed from zero"] += bool(flips) and not uniform
                counts["missed same strict endpoints"] += bool(flips) and base[1]*end[1] > 0
                for i in flips:
                    m = leaves[i].on
                    examples.append((m.bit_count(), f.stamp, split, rows[i][0],
                                     m, target, j, base, rows[i], end))
    return counts, sorted(examples), signed


def print_example(f, ex):
    cost, stamp, split, _, mask, target, _, base, new, end = ex
    print("  stamp, split, printed centre, cost, mask", stamp, split, target, cost, mask)
    for label, (c, d, w) in zip(("none", "witness", "all"), (base, new, end)):
        bits = f"{w:024b}"[::-1]
        print(" ", label, "centre D before after", c, d, bits[:12], bits[12:])
    for t, z, b, flag in zip(f.times, f.angles, f.bits(), f.flags):
        if b & mask:
            print("  optional bit, second, microdegrees, flags", b.bit_length()-1,
                  float(t), int(z), int(flag))
