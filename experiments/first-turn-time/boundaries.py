"""Post hoc boundary diagnostics. Keep the published reference throughout."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import verified_source


def choices(t, L, width):
    n, ends = t["n"], t["calls"]
    starts = np.array(sorted(a for a, b, own, *_ in t["codas"]
                             if not own and t["start"] <= a+b < n))
    past = L.after(ends, n, 30)
    before = L.after(n-1-ends, n, 30)[::-1]
    reference = ~(before | past | L.after(t["unlisted"], n, 30))
    s = np.arange(n)
    # Requiring a margin to the next start alone can retain an ongoing coda.
    next_start = np.r_[starts, np.inf][np.searchsorted(starts, s)]
    next_end = np.r_[ends, np.inf][np.searchsorted(ends, s, side="right")]
    for a, anchor in [(starts, "onset"), (ends, "end")]:
        base = L.after(n-1-a, n, 30)[::-1] & ~past
        for w in [10, width]:
            for cut, first in [("next onset", next_start), ("next end", next_end)]:
                yield (anchor, w, cut), base & (s+w <= first), reference
            # A later coda can qualify even if a nearer call crosses the score.
            any_call = np.zeros(n, bool)
            for onset, end in [(a, a+b) for a, b, own, *_ in t["codas"]
                               if not own and t["start"] <= a+b < n]:
                last = end if anchor == "end" else onset
                left = max(0, int(np.ceil(last))-30)
                right = max(0, int(np.floor(onset))-w+1)
                any_call[left:right] = True
            yield (anchor, w, "any onset"), any_call & ~past, reference


def run(codas, folder):
    _, parent = verified_source(codas, folder)
    import after_review as ar
    L = parent.L
    tags = L.load(codas, [folder])
    for act, width in [("turns sharply", 11), ("swims harder", 15)]:
        print(act, "30 s anchor, lead in s, guard")
        groups = {}
        for t in tags:
            for label, mask, ref in choices(t, L, width):
                rows = ar.cells([t], act, lambda _: mask, lambda _: ref)
                groups.setdefault(label, []).extend(rows)
        for label, rows in groups.items():
            print(*label, L.show(L.ratio(rows)))


if __name__ == "__main__":
    run(*sys.argv[1:])
