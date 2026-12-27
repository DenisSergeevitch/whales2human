"""The calls of the ten caged marmoset pairs that enter the score, as a small table for review.

    python3 -I cage_calls.py DATA cage-calls.csv          write the table from the authors' annotations.zip
    python3 -I cage_calls.py DATA cage-calls.csv --score  planned measures from the table alone (about a minute)

Source: Landman and others 2020, https://doi.org/10.17605/OSF.IO/PSWQD, MIT licence, Copyright (c) 2019 Rogier Landman; the notice
is in cage-calls-LICENSE.txt. Condition "together". Start and end in seconds are copied as they are. Animals are 1 and 2 as in the source.
For each pair: every annotated call that starts no later than the 200th call of the animal under test, the one with more calls in the
whole file (column under_test). Column scale: whale seconds in one second, from all calls of the ten pairs. Calls of one animal that touch are joined by the program before counting (readers.py, tidy)."""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readers as R  # noqa: E402
import score as S  # noqa: E402

root, path = sys.argv[1:3]
if "--score" in sys.argv:
    voices, test, scale = {}, {}, None
    for r in csv.DictReader(open(path)):
        voices.setdefault(r["pair"], {1: [], 2: []})[int(r["animal"])].append((float(r["start_s"]), float(r["end_s"])))
        test[r["pair"]] = int(r["under_test"])
        scale = float(r["scale"])
    sets = {}
    for p, v in voices.items():
        v = {k: R.tidy(c) for k, c in v.items()}
        t = test[p]
        sets[f"cage {p}"] = S.cut([(int(k != t), s * scale, e * scale) for k in v for s, e in v[k]])
    S.show("marmosets in one cage, from the table", S.measure(sets, detail=True))
else:
    groups, _ = R.marmoset_pairs(root)
    scale = S.scale_of(groups)
    d = R.mat5.load(R.pack(root, "marmoset-pairs-osf-pswqd/annotations.zip").read("annotations.mat"))["dataset"]["items"][:10]
    rows = []
    for i, (g, p) in enumerate(zip(groups, d)):
        v = g["voices"]
        t = max(v, key=lambda k: (len(v[k]), -list(v).index(k)))
        start, end = v[t][min(len(v[t]), S.FOCAL_MAX) - 1]        # its 200th call; pieces that touch it belong to it
        for k in (1, 2):
            for s, e in sorted(zip(p[f"animal{k}_ts"]["x"], p[f"animal{k}_tstp"]["x"])):
                if s <= (end if k == t else start):
                    rows.append((i + 1, k, t, repr(s), repr(e), repr(scale)))
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["pair", "animal", "under_test", "start_s", "end_s", "scale"])
        w.writerows(rows)
    print(len(rows), "annotated calls of", len(groups), "pairs; scale", scale)
