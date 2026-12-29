"""Minute-by-minute verification with five-bit suffixes and sets of changed rows."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import score


def properties(bits):
    ages = [j for j in range(6) if bits & (1 << j)]
    return len(ages), min(ages, default=6), sum(ages), (bits & (bits >> 1)).bit_count()


def verify(stream, mode):
    # Each state stores two independent quantities: best count on any one path,
    # and the union of row IDs changed on at least one path with that suffix.
    states = {0: (0, 0)}
    for minute in sorted({end-j for end in stream for j in range(6)}):
        following = {}
        for suffix, (best, union) in states.items():
            for bit in (0, 1):
                word = 2*suffix + bit
                hits = 0
                if minute in stream:
                    k, age, lag, cue = properties(word)
                    if any(n != k or (mode in ('both', 'age') and a != age)
                           or (mode in ('both', 'lag') and l != lag)
                           for _, (n, a, l, _) in stream[minute]):
                        continue
                    hits = sum(1 << i for i, obs in stream[minute] if obs[-1] != cue)
                key = word & 31
                top, seen = following.get(key, (0, 0))
                following[key] = max(top, best + hits.bit_count()), seen | union | hits
        assert following
        states = following
    possible = 0
    for _, union in states.values():
        possible |= union
    return possible.bit_count(), max(best for best, _ in states.values())


def check(name, data, table):
    rows = score.select(data)[0]
    streams = []
    for tag in {r['a'] for r in rows}:
        ids = np.flatnonzero(data['tag'] == tag)
        ids = ids[np.argsort(data['datetime'][ids], kind='stable')]
        stream = defaultdict(list)
        for i, r in enumerate(rows):
            if r['a'] != tag:
                continue
            end, = np.flatnonzero(data['row'][ids] == r['arow'])
            bits = data['BUZZ_pres'][ids[end-5:end+1]]
            observed = properties(int(''.join(str(int(v)) for v in bits), 2))
            assert observed[-1] == r['cue']
            stream[int(end)].append((i, observed))
        streams.append(stream)
    for mode in ('both', 'age', 'lag', 'count'):
        counts = [verify(stream, mode) for stream in streams]
        assert (len(rows), *map(sum, zip(*counts))) == table[name, mode]
    print(name, 'PASS')


if __name__ == '__main__':
    text = Path(__file__).with_name('constraints.txt').read_text().splitlines()
    table = {(a, c): (int(b), int(d), int(e))
             for a, b, c, d, e in (line.split() for line in text[1:])}
    for name, opts in [('primary', {}), ('original', {'original': True}),
                       ('omit_fault_windows', {'omit': True})]:
        check(name, score.load(*sys.argv[1:3], **opts), table)
