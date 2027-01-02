#!/usr/bin/env python3
"""After the count, without a vote: which way do deep callers go, fast and slower? Every readable call with an echo and a known way,
and first a blind look at each: is it a call? Mixed with as many calls without an echo, drawn by lot.

    python3 deep.py draw KEEP FOLDER           pictures in an order drawn by lot, without place, date, echo or way
    python3 deep.py join FOLDER words.txt      writes the words, "17 call" or "18 not", into deep.csv
    python3 deep.py                            the count
"""
import csv, pathlib, sys
from collections import Counter
import numpy as np
from score import HERE, encounters, heard, key, load, readable

R = [r for r in encounters(load(HERE / "calls.csv")) if readable(r)]; eye = {r["call"]: r["eye"] for r in csv.DictReader(open(HERE / "looks.csv"))}; way = {r["call"]: r["way"] for r in csv.DictReader(open(HERE / "ways.csv"))}
DEEP = [r for r in R if heard(r) and way.get(key(r)) in ("down", "level", "up")]


def draw(keep, folder):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from cards import call
    g = np.random.default_rng(20261225); D = [r for r in DEEP if key(r) not in eye]; N = [r for r in R if not heard(r) and key(r) not in eye]; D += [N[i] for i in g.choice(len(N), len(D), replace=False)]; D = [D[i] for i in g.permutation(len(D))]; folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "key.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["number", "call"]); w.writerows((i + 1, key(r)) for i, r in enumerate(D))
    for a in range(0, len(D), 24):
        fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75)
        for q in ax.ravel(): q.set_visible(False)
        for k in range(a, min(a + 24, len(D))): q = ax[(k - a) % 8, (k - a) // 8]; q.set_visible(True); call(q, D[k], keep, k + 1)
        fig.tight_layout(pad=.3); fig.savefig(folder / f"deep{a // 24 + 1:02d}.png"); plt.close(fig)
    print(len(D), "calls to look at")


def join(folder, words):
    said = dict(l.split(None, 1) for l in open(words).read().split("\n") if l.strip())
    with open(HERE / "deep.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["call", "eye"]); w.writerows([r["call"], said[r["number"]].strip()] for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv")))


def shares(C):
    """For each kind: callers that go down, level, up, 95% limits of the share going down from 10,000 resamplings of encounters, number of encounters."""
    g = np.random.default_rng(1); out = {}
    for k in ("fast", "slower"):
        X = [r for r in C if r["kind"] == k]; c = Counter(way[key(r)] for r in X); E = {}
        for r in X: E.setdefault(r["encounter"], []).append(way[key(r)] == "down")
        E = [(sum(e), len(e)) for e in E.values()]; B = [a / n for a, n in (np.sum([E[i] for i in g.integers(0, len(E), len(E))], 0) for _ in range(10000))]
        out[k] = (c["down"], c["level"], c["up"], np.percentile(B, 2.5), np.percentile(B, 97.5), len(E))
    return out


def said(): return {r["call"]: r["eye"] for r in csv.DictReader(open(HERE / "deep.csv"))} | eye


def count():
    say = said(); near = [k for k in say if k not in eye and k not in {key(r) for r in DEEP}]; print("struck out by the eye:", sum(say[key(r)] != "call" and key(r) not in eye for r in DEEP), "of", sum(key(r) not in eye for r in DEEP), "deep ones and", sum(say[k] != "call" for k in near), "of", len(near), "without an echo")
    for name, C in (("every readable call with an echo and a known way", DEEP), ("only those that the eye takes for a call", [r for r in DEEP if say[key(r)] == "call"])):
        print(name)
        for k, (d, l, u, lo, hi, n) in shares(C).items(): print(f"   {k}: {d} of {d + l + u} go down ({d / (d + l + u):.0%}, {lo:.0%} to {hi:.0%} from resampled encounters), {l} level, {u} up, in {n} encounters")


if __name__ == "__main__": draw(*sys.argv[2:4]) if sys.argv[1:2] == ["draw"] else join(*sys.argv[2:4]) if sys.argv[1:2] == ["join"] else count()
