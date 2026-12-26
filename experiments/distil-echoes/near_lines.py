#!/usr/bin/env python3
"""One whale can draw two lines of echoes. What do the rules say with the shorter one of two near lines left out?

    python3 near_lines.py > near_lines.txt

lengths.py tells whales apart by the line that their surface echo draws in one hour. When the echo moves fast, the pieces of one line can be joined to two lines. And the echo has its own copy off the ground, up to 13.3 ms later. So of two lines of one hour that lie 14 ms apart or less, in the middle over the time that both run, only the longer one stays. Nearness alone decides, so a whale that swims beside another one can go, too: a conservative check, and no count of animals.
Are near lines one whale? Then both should give the same length, within .15 ms.
The rules are counted by judge.py, for the three readings: as planned, with the call finder mended, and with the grounds mended, too. Written on 26 December 2026, after all counts.
"""
import collections, csv, gzip, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
NEAR, STEP, SAME = 14., .25, .15                       # ms from line to line; minutes; ms from length to length
READINGS = (("", "AS PLANNED"), ("mended-", "THE CALL FINDER MENDED"), ("grounds-", "THE GROUNDS MENDED, TOO"))
KEEP = "RULE", "right ground less the echo of another", "DEPTH", "right ground less plain mud"


def key(r): return r["deployment"], r["file"], r["whale"]


def apart(a, b):
    """Median distance of two lines in ms over the time that both run, None if they do not."""
    lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
    if hi < lo: return None
    t = np.arange(lo, hi + .01, STEP); return float(np.median(np.abs(np.interp(t, *a.T) - np.interp(t, *b.T))))


def main():
    folder = tempfile.TemporaryDirectory(); out = pathlib.Path(folder.name); say = {}
    for name, words in READINGS:
        O = list(csv.DictReader(gzip.open(HERE / f"{name}minutes.csv.gz", "rt"))); V = list(csv.DictReader(open(HERE / f"{name}whales.csv"))); W = collections.defaultdict(list); hours = collections.defaultdict(list); own = {key(r): float(r["own"]) for r in V}
        for r in O: W[key(r)].append((float(r["minute"]), float(r["surface"])))
        W = {k: np.array(sorted(v)) for k, v in W.items()}
        for k in W: hours[k[:2]].append(k)
        gone, alike = set(), {True: [], False: []}
        for K in hours.values():
            K.sort(key=lambda k: (-len(W[k]), int(k[2]))); stay = []
            for i, k in enumerate(K):
                if any((d := apart(W[k], W[q])) is not None and d <= NEAR for q in stay): gone.add(k)
                else: stay.append(k)
                for q in K[:i]:
                    d = apart(W[k], W[q])
                    if d is not None and k in own and q in own: alike[d <= NEAR].append(abs(own[k] - own[q]) <= SAME)
        A = np.array(list(own.values())); day = np.array([k[0] + k[1][:8] for k in own]); other = day[:, None] != day[None]; chance = (np.abs(A[:, None] - A[None]) <= SAME)[other].mean()
        say[name] = f"{words}: {len(W)} lines in {len(hours)} hours, {len(own)} of them read twice. {len(gone)} lie within {NEAR:.0f} ms of a longer line and go, {len(gone & set(own))} of them read twice\n   the same length from both lines: {sum(alike[True])} of {len(alike[True])} near pairs, {sum(alike[False])} of {len(alike[False])} pairs further apart in the same minutes, {100 * chance:.0f} of 100 pairs of different days"
        for f, Q, o in ((f"{name}minutes.csv.gz", O, gzip.open), (f"{name}whales.csv", V, open)):
            with o(out / f, "wt", newline="") as g: w = csv.DictWriter(g, list(Q[0]), lineterminator="\n"); w.writeheader(); w.writerows(r for r in Q if key(r) not in gone)
    count = lambda a: subprocess.run([sys.executable, HERE / "judge.py", a[0] / f"{a[1]}minutes.csv.gz", a[0] / f"{a[1]}whales.csv"], capture_output=True, text=True, check=True).stdout
    with ThreadPoolExecutor(3) as p: R = list(p.map(count, [(where, name) for name, _ in READINGS for where in (HERE, out)]))
    print("Near lines left out, a conservative check and no count of animals. How many single whales draw these lines stays open.")
    for i, (name, _) in enumerate(READINGS):
        print("\n" + say[name])
        for words, text in (("every line, as on the page", R[2 * i]), ("near lines left out", R[2 * i + 1])):
            print(f"   {words}"); text = text[:text.index("LENGTH, whales followed")] + text[text.index("MINUTES that"):]
            for row in text.splitlines():
                if any(k in row for k in KEEP): print("     ", row.strip())


if __name__ == "__main__": main()
