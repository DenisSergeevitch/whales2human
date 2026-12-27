#!/usr/bin/env python3
"""The call of every encounter for the third count: of its two votes, the cleanest readable call of each kind that the eye takes for a call, the cleaner one (rule 1 of ../gulf-fast-start/plan-after.md).
So the calls of an encounter are gone through from the cleanest on, and only as far as needed. Runs in the folder that work.py fills.

    python3 third.py draw KEEP FOLDER        pictures of the calls that still need a look, in an order drawn by lot
    python3 third.py join FOLDER words.txt   lines like "17 call", "18 not". Writes looks.csv. Then draw again, until nothing is left
"""
import csv, pathlib, sys
import numpy as np
from score import ballots, encounters, key, load

LOOKS = pathlib.Path("looks.csv")


def said():
    """Words of this look and of the one for the first two counts: a call is judged once."""
    return {r["call"]: r["eye"] for p in (pathlib.Path("whole-looks.csv"), LOOKS) if p.exists() for r in csv.DictReader(open(p)) if r["eye"]}


def due(eye):
    """In every encounter the cleanest call that has no word yet, if none before it was taken for a call."""
    C = {}
    for (e, _), B in ballots(encounters(load("whole.csv"))).items(): C.setdefault(e, []).extend(B)
    D = [next((r for r in sorted(B, key=lambda r: (r["clutter"], r["clock"])) if eye.get(key(r), "call") == "call"), None) for B in C.values()]; return [r for r in D if r and key(r) not in eye]


def draw(keep, folder):
    import cards; plt = cards.plt; D = due(said()); D = [D[i] for i in np.random.default_rng(len(D)).permutation(len(D))]; folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    for a in range(0, len(D), cards.CALLS):
        fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75)
        for q in ax.ravel(): q.set_visible(False)
        for k, r in enumerate(D[a:a + cards.CALLS]): q = ax[k % 8, k // 8]; q.set_visible(True); cards.call(q, r, keep, a + k + 1)
        fig.tight_layout(pad=.3); fig.savefig(folder / f"third{a // cards.CALLS + 1:02d}.png"); plt.close(fig)
    with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["number", "call"]); W.writerows((i + 1, key(r)) for i, r in enumerate(D))
    print(len(D), "calls to look at")


def join(folder, words):
    W = dict(l.split(None, 1) for l in open(words) if l.strip()); T = {r["call"]: r for r in csv.DictReader(open(LOOKS))} if LOOKS.exists() else {}
    for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv")): T[r["call"]] = dict(call=r["call"], eye=W[r["number"]].strip(), echo="")
    write(T)


def write(T):
    with open(LOOKS, "w", newline="") as f: w = csv.DictWriter(f, ["call", "eye", "echo"], lineterminator="\n"); w.writeheader(); w.writerows(T.values())


def all_words():
    """looks.csv with every word, for leaving.py."""
    eye = said(); write({c: dict(call=c, eye=e, echo="") for c, e in eye.items()}); print(len(eye), "words")


if __name__ == "__main__": {"draw": draw, "join": join, "all": all_words}[sys.argv[1]](*sys.argv[2:])
