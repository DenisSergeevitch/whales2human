"""Post hoc check for T-131: what S05 SegmentWhale labels A and B carry in the
selected opportunities. See theories/failed/matched-reply.md#why-s05-was-withdrawn-correction-after-the-plan."""
import argparse
import importlib.util
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location("continuation", Path(__file__).with_name("continuation.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
load_s05, opportunities = _mod.load_s05, _mod.opportunities

EPS = 1e-9  # ties at 1 ns, as in the #159 overlap-order rule


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    a = ap.parse_args()
    recs = load_s05(a.root)
    ops = opportunities(recs, Counter())
    index = {}
    for key, calls in recs.items():
        calls = sorted(calls)
        ends = [s + sum(g) for s, _, g, _ in calls]
        for j, (s, lab, g, row) in enumerate(calls):
            index[row] = (key, calls, ends, j)
    c, pairs = Counter(), Counter()
    for o in ops:
        key, calls, ends, j = index[o["row"]]
        A, B = calls[j][1], calls[j-1][1]
        sb = calls[j-1][0]
        over = any(ends[k] > sb - EPS for k in range(j-1))
        c["n"] += 1
        c["B label >= 2"] += B >= 2
        c["A label 1"] += A == 1
        c["B started while an earlier coda was active (1 ns ties)"] += over
        pairs[A, B] += 1
    print("S05 opportunities", dict(c))
    print("(A, B) label pairs", dict(sorted(pairs.items())))


if __name__ == "__main__":
    main()
