"""Independent #3644 check via #2887 selection and Cartesian enumeration."""
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E / "near-start-bound"))
import run as R

with (E / "behaviour-labels/bouts.csv").open() as f:
    bouts = list(csv.DictReader(f))


@lru_cache(None)
def phase(w):
    return next((r["phase"] for r in bouts if r["tag"].endswith(w.tag)
                 and float(r["start_s"]) <= w.t < float(r["end_s"])), "")


@lru_cache(None)
def tally(seq, end):
    d = e = o = f = 0
    for w in seq:
        if not w.own or phase(w) not in ("descent", "shallow", "ascent", "surface"):
            continue
        for a in seq:
            if a.own:
                continue
            n = abs(a.t-w.t) < .15
            m = R.expected(w, a, seq[0].t, end)
            if phase(w) == "descent":
                d, e = d+n, e+m
            else:
                o, f = o+n, f+m
    return d, e, o, f


def totals(calls):
    groups = R.select({0: calls})
    return tuple(map(sum, zip(*(tally(tuple(seq), end) for seq, end in groups))))


def variants(calls):
    stereo = {10, 20, 31, 33, 94, 117, 142, 172, 183}
    free = [(w, a) for seq, _ in R.select({0: calls}) for w in seq if w.own
            and phase(w) == "descent" for a in seq if not a.own and abs(a.t-w.t) < .15
            and a.line not in stereo and not R.witness(*R.ordered(w, a))]
    for bits in product([0, 1], repeat=len(free)):
        changed = dict.fromkeys(calls)
        for bit, (w, a) in zip(bits, free):
            if bit:
                del changed[a]
                times = tuple(sorted(w.clicks+a.clicks))
                changed[w] = R.Call(w.tag, w.rec, w.line, True, len(times), times)
        d, e, o, f = totals([v or k for k, v in changed.items()])
        assert e*f > 0
        yield sum(bits), (d*f-2.2*o*e)/(f+2.2*e), (d*f-o*e)/(f+e)


streams = R.archive(Path(sys.argv[1]))[1]
panel = [cs for cs in streams.values() if (v := totals(cs)) and v[1]*v[3] > 0]
assert len(panel) == 7
counts = {}
for choice in product(*(variants(cs) for cs in panel)):
    k, threshold, unity = zip(*choice)
    counts.setdefault(sum(k), [0, 0, 0, 0])
    if sum(k) == 4 and sum(threshold) < 0:
        print("four-edit allocation", [(cs[0].tag, i) for cs, i in zip(panel, k) if i])
    n = counts[sum(k)]
    n[0] += 1
    n[1] += sum(threshold) < 0
    n[2] += sum(unity) <= max(unity)
    n[3] += sum(unity) <= 0
assert sum(row[0] for row in counts.values()) == 16384
print("edits total below-2.2 any-omission-at-most-one full-at-most-one")
for k in sorted(counts):
    print(k, *counts[k])
