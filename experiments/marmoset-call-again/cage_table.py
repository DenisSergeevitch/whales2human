"""The calls of the caged marmosets behind the score, as one small table. Added after the score, at the request of @DenisSergeevitch.

    python3 -I cage_table.py --score          the planned counts and effect from the table alone (about a minute, NumPy)
    python3 -I cage_table.py --write DATA     how cage-kinds.csv.gz was made from the authors' annotations.zip
    python3 -I cage_table.py --compare DATA   is every call that the score uses the same in both?

Source: Landman and others 2020, https://doi.org/10.17605/OSF.IO/PSWQD, MIT licence, Copyright (c) 2019 Rogier Landman, notice in
cage-kinds-LICENSE.txt. One row per call, in the order of the source: pair of animals 1 to 10, setting (together, 2-out or 1-out: which
animal was taken out of the cage), animal 1 or 2, start and end in seconds and the authors' kind of call, all copied as they are.
Calls heard from other cages are not in the table. Only one side reading of the study used them."""
import csv
import gzip
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import marmosets as Q  # noqa: E402
T, S = Q.T, Q.S
TABLE = os.path.join(HERE, "cage-kinds.csv.gz")
SETTING = ("together", "2-out", "1-out")
HEAD = ["pair", "setting", "animal", "start_s", "end_s", "kind"]


def write(root):
    items = T.mat5.load(T.checked(root, T.CAGE).read("annotations.mat"))["dataset"]["items"]
    text = io.StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(HEAD)
    for k, p in enumerate(items):
        for a in (1, 2):
            t, e, kinds = np.ravel(p[f"animal{a}_ts"]["x"]), np.ravel(p[f"animal{a}_tstp"]["x"]), T.words(p[f"animal{a}_type"])
            assert len(t) == len(e) == len(kinds)
            w.writerows((k % 10 + 1, SETTING[k // 10], a, repr(float(x)), repr(float(y)), z) for x, y, z in zip(t, e, kinds))
    with open(TABLE, "wb") as f:
        f.write(gzip.compress(text.getvalue().encode(), 9, mtime=0))


def cage():
    """The same lists of calls as tables.cage(root, "real"), from the table."""
    v, serial, out = {}, 0, {}
    with gzip.open(TABLE, "rt", newline="") as f:
        for r in csv.DictReader(f):
            v.setdefault((SETTING.index(r["setting"]), int(r["pair"])), {1: [], 2: []})[int(r["animal"])].append((float(r["start_s"]), float(r["end_s"]), r["kind"]))
    for (cond, pair), calls in sorted(v.items()):
        for a in (1, 2):
            run = []
            for x in (a, 3 - a):
                for t, e, kind in calls[x]:
                    serial += 1
                    run.append(S.Coda(t, e, x == a, kind, serial, f"pair {pair:02} {SETTING[cond]}", np.zeros(40), f"{pair}|{cond}|{a}"))
            out[f"{pair}|{cond}|{a}"] = sorted(run, key=lambda c: c.start)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--write":
        write(sys.argv[2])
    tags = cage()
    print("calls in the table", sum(c.own for v in tags.values() for c in v))
    if sys.argv[1] == "--compare":
        plain = lambda tags: {k: [(c.start, c.end, c.own, c.type, c.day, c.tag) for c in v] for k, v in tags.items()}
        print("the same as in annotations.zip:", plain(tags) == plain(T.cage(sys.argv[2], "real")))
    if sys.argv[1] == "--score":
        Q.show("CAGE, all three settings, from the table", tags, np.random.default_rng(1))
