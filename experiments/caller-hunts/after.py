"""Written after the score, no vote: what a count with these calls could have seen, and what the tags say about two things that the score shows.

python3 after.py scored/recordings.csv                        the exact chance, how many hunts it would have taken, and how large an effect this count finds. From the table of recordings alone.
                                                              A made-up study draws one place for every recording, as if calls and hunts had nothing to do with each other. Then every call
                                                              without a hunt gets one with the same chance, so that the wanted excess comes out on average. Nothing is added in the mirror image
python3 after.py tags FOLDER CODAS.csv CLICKS.txt S06_FOLDER  off Dominica: short and long calls apart, and how soon the hunts begin. Counts only. Files as for quieter.py"""
import collections, csv, pathlib, sys
if "--help" in sys.argv or len(sys.argv) not in (2, 6): print(__doc__); raise SystemExit
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); given, sys.argv = sys.argv[1:], ["callers.py", "calls"]
import callers
STUDIES, SEED = 1000, 4223
wide = lambda s: np.repeat(*np.array([[int(k) for k in x.split(":")] for x in s.split()]).T)


def read(path):
    S = [collections.defaultdict(lambda: [0, None, None]) for _ in range(2)]
    for r in csv.DictReader(open(path)):
        x = S[int(r["question"]) - 1][r["recorder"], r["recording"]]; x[0] = int(r["encounter"])
        x[1 + (r["side"] == "ended before")] = (int(r["silent"]), int(r["hunts"]), wide(r["places"]), int(r["pulses_silent"]), int(r["pulses_hunts"]), wide(r["pulses_places"]))
    return [[tuple(x) for x in s.values()] for s in S]


def exact(F):
    """The chance of so many hunts or more if each recording takes any of its places."""
    d = np.ones(1)
    for x in F: d = np.convolve(d, np.bincount(x[2]) / len(x[2]))
    return d[::-1].cumsum()[::-1]


def study(S, share, rng):
    """One made-up study. Which hunts belong to callers with pulses is drawn where a recording has both kinds."""
    made = []
    for e, *sides in S:
        new = []
        for side, x in enumerate(sides):
            if x:
                n, _, places, pn, _, pulses = x; h = int(rng.choice(places)); h += int(rng.binomial(n - h, share)) if side == 0 else 0
                x = n, h, places, pn, int(rng.hypergeometric(h, n - h, pn)) if pn else 0, pulses
            new.append(x)
        made.append((e, *new))
    return callers.judge(made, rng, 999)


def power(path):
    for q, S in enumerate(read(path)):
        F = [x for _, x, _ in S if x]; n, hunts, usual = (sum(f(x) for x in F) for f in (lambda x: x[0], lambda x: x[1], lambda x: x[2].mean())); tail = exact(F); last = max(e for e, _, _ in S) + 1
        print(f"{callers.QUESTIONS[q]}\n  {hunts} of {n} out of silence, usual {usual:.2f}. Exact p {tail[hunts]:.4f}. For .05 or less it takes {int(np.flatnonzero(tail <= .05)[0])} hunts")
        print(f"  {sum(x[1] for x in F if x[2].min() == x[0])} of the {hunts} hunts follow where a hunt begins at every place to which the {("calls", "rows")[q]} of the recording can be moved")
        for excess, times in ((0, 1), (5.4, 1), (10, 1), (15.6, 1), (5.4, 2), (5.4, 4), (5.4, 6)):
            rng = np.random.default_rng([SEED, q, round(10 * excess), times]); more = [(e + k * last, f, m) for k in range(times) for e, f, m in S]; tries = STUDIES if times == 1 else STUDIES // 4
            R = [study(more, excess / 100 * n / (n - usual), rng) for _ in range(tries)]; said = collections.Counter(callers.reading(r, q) for r in R)
            print(f"  {excess:4.1f} in 100 more than usual, {times * n:3d} {("calls", "rows")[q]}{'' if times == 1 else f' ({times} times these encounters)'}: p is .05 or less in {sum(r['p'] <= .05 for r in R) / tries:4.0%} of {tries} made-up studies, all conditions hold in {said['holds'] / tries:4.0%}", flush=True)


def tagged(folder, codas, clicks, depths):
    sys.argv = ["tags.py", codas, clicks, depths, folder, "10"]; import tags      # there is no world 10: everything is made ready and nothing counted
    kinds = collections.defaultdict(list); waits = []
    for tag, some in sorted(tags.own.items()):
        for a, z in tags.bouts(some):
            n = sum(a <= x <= z for x, _ in some); kinds["one coda" if n == 1 else "two or three" if n < 4 else "four or more"].append((tag, a, z)); s = np.flatnonzero(tags.flag[tag][0])
            if tags.beside(tags.flag[tag], a, z - a)[0][[1, 2]].all(): waits.append(s[s >= z + tags.APART][0] - z)
    print("Calls of the wearer, by the number of its codas:"); [tags.count(f"  {k}, {len(kinds[k])} calls", kinds[k], kinds[k]) for k in ("one coda", "two or three", "four or more")]
    print(f"{sum(w <= 9 for w in waits)} of the {len(waits)} hunts begin within 9 s after the end of the call")


if __name__ == "__main__": power(given[0]) if len(given) == 1 else tagged(*given[1:])
