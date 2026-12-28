"""Exhaustive small examples. No input files."""
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contractions
import roles
import trails


def key(seq):
    return seq[0], tuple(sorted(zip(seq[:-1], seq[1:])))


def small():
    panels = defaultdict(list)
    for length in range(1, 8):
        for seq in product(range(3), repeat=length):
            if all(a != b for a, b in zip(seq, seq[1:])):
                for width in sorted({length, 3}):
                    parts = tuple(key(seq[i:i+width]) for i in range(0, length, width))
                    panels[width, parts].append(seq)
    for (width, parts), seqs in panels.items():
        ref = Counter(trails.returns(s) for s in seqs)
        assert trails.histogram(seqs[0], width) == ref
        if len(parts) == 1:
            assert contractions.moments(seqs[0]) == trails.moments(ref)
    print("Full and blocked histograms checked", len(panels))

    # Symbols 0 and 3 mean the same count on different roles.
    projected = defaultdict(list)
    for length in range(1, 7):
        for seq in product(range(4), repeat=length):
            if all(a % 3 != b % 3 for a, b in zip(seq, seq[1:])):
                projected[key(seq)].append(seq)
    for sequences in projected.values():
        observed = sum(trails.returns([x % 3 for x in s]) for s in sequences)
        assert roles.mean(sequences[0], lambda x: x % 3) == Fraction(observed, len(sequences))
    print("Role-conditioned means checked", len(projected))


if __name__ == "__main__":
    small()
