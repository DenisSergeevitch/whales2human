"""Which listeners of clocks.py would hear the same if the clicks that come later were not there yet?

python3 -I ahead.py example          a made-up train: marks at 0 to 7 s, then at 9.0 or 9.2 s
python3 -I ahead.py count FOLDER     FOLDER as for heard.py fetch; ten random moments for every whale with a known place, a minute

At each moment a clock made from the whole train is compared with the same clock made from the marks up to that moment only.
No second whale is looked at and nothing is scored. Needs numpy. The output is results/ahead.txt.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clocks  # noqa: E402
import heard as h  # noqa: E402

NAMES, MOMENTS, SEED = ("beats", "kept", "gaps", "marks"), 10, 381100
SAME = .01                               # of a cycle


def running(c, u):
    """The beat of a clock that is running at the moment u, by the rule of heard.pushed, or None."""
    j = int(np.searchsorted(c.beats, u, "right")) - 1
    return j if j >= 0 and u - c.beats[j] < c.beat[j] else None


def whale(t):
    return h.Whale(np.asarray(t, float), np.zeros(len(t)), [])


def example():
    for last in (9.0, 9.2):
        A = whale([*range(8), last, last + 1, last + 2, last + 3]); say = []
        for n in NAMES:
            c = clocks.clock(A, n); j = running(c, 8.05); say.append(f"{n} {'no phase' if j is None else f'a phase of {(8.05 - c.beats[j]) / c.beat[j]:.2f}'}")
        print(f"marks at 0 to 7, {last} and every second after it. At 8.05 s:", ", ".join(say))


def count(folder):
    rng, seen, trains = np.random.default_rng(SEED), {n: dict.fromkeys(("same", "other", "lacking", "begun", "rest", "new"), 0) for n in NAMES}, 0
    for name, _, W in h.load(folder):
        for A in W.values():
            if not A.at or len(A.beats) == 0: continue
            trains += 1; whole = {n: clocks.clock(A, n) for n in NAMES}; first = A.t[A.n == 0]
            for u in 60 * (rng.choice(sorted(A.at), MOMENTS) + rng.random(MOMENTS)):
                past = whale(A.raw[A.raw <= u])
                for n in NAMES:
                    a, b = whole[n], clocks.clock(past, n); i, j = running(a, u), running(b, u) if len(b.beats) else None
                    if i is None and j is None: continue
                    if i is None: what = "new"
                    elif j is not None: what = "same" if abs((u - a.beats[i]) / a.beat[i] - (u - b.beats[j]) / b.beat[j]) <= SAME else "other"
                    elif a.beats[i] not in A.t: what = "lacking"                                        # a beat put between two marks by the fit
                    else: what = "begun" if ((A.t >= first[first <= u][-1]) & (A.t <= u)).sum() < 4 else "rest"   # the fit asks for three alike gaps
                    seen[n][what] += 1
    print(f"{trains:,} whales, {trains * MOMENTS:,} moments. How often a clock has a phase in the whole train or in the marks up to the moment, and of these:")
    for n, x in seen.items():
        some = sum(x.values()); pc = lambda *k: f"{sum(x[q] for q in k) / some:.1%}"
        print(f"{n}: {some:,}. The same phase in both {pc('same')}, another one {pc('other')}, only with later marks {pc('lacking', 'begun', 'rest')} (the last beat is one that our list lacks {pc('lacking')}, "
              f"fewer than four marks since the run of beats began {pc('begun')}, else {pc('rest')}), only without them {pc('new')}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or "--help" in sys.argv or sys.argv[1] not in ("example", "count") or (sys.argv[1] == "count") != (len(sys.argv) == 3): sys.exit(__doc__)
    example() if sys.argv[1] == "example" else count(Path(sys.argv[2]))
