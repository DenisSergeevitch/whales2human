"""What the independent eyes say. Two agents label single sounds of an end (sheets.py): own, unsure, or neither, which means not a click of this whale. This file turns their labels into clicks and a yes or no, and was fixed before the labels of the new ends existed.

A sound counts as a click if both name it, or one names it and the other is unsure. Of two such sounds within 9 ms the first counts, the second is a later pulse of the same click. The end is steady if the last five gaps grow step by step, and nothing is said if there are fewer than six clicks.

python3 eyes.py [labels.csv]                                the numbers about the eyes in the plan
python3 eyes.py join KEY/key.json ANSWERS LABELS.csv        joins the answers of the agents (files lot_1_eyes_1.txt and so on, a line for each sheet: sheet_01 own 1 2 5 unsure 7) with the times of the key. Prints no time and no yes or no"""
import csv
import json
import re
import sys
from pathlib import Path
from collections import defaultdict

import numpy as np

from four import HERE
from reader import rows

PULSE = .009                            # s


def steady(t):
    g = np.diff(t[-6:])
    return None if len(t) < 6 else int((np.diff(g) > 0).all())


def clicks(sheet, is_click):
    """Times of the sounds that count as clicks, in order."""
    out = []
    for r in sorted(sheet, key=lambda r: float(r["time_in_piece_s"])):
        if is_click(r) and (not out or float(r["time_in_piece_s"]) - out[-1] >= PULSE):
            out.append(float(r["time_in_piece_s"]))
    return out


def both(r, end=""):
    two = {r["eyes_1" + end], r["eyes_2" + end]}
    if not two <= {"own", "unsure", ""}:
        raise ValueError(f"not a label: {two}")
    return two in ({"own"}, {"own", "unsure"})


def sheets(path):
    out = defaultdict(list)
    for r in rows(path):
        out[r["id"], r["planted"]].append(r)
    return out


def verdicts(path):
    """{id: 1 steady, 0 not, None cannot say} for the real ends."""
    return {i: steady(clicks(q, both)) for (i, planted), q in sheets(path).items() if not planted}


def join(key, answers, out):
    said = {}
    for path in sorted(Path(answers).glob("lot_*_eyes_[12].txt")):
        for line in path.read_text().splitlines():
            if line.strip():
                m = re.fullmatch(r"(sheet_\d+) own([\d ]*) unsure([\d ]*)", line.strip())
                own, unsure = (set(map(int, m[k].split())) for k in (2, 3))
                assert not own & unsure and (m[1], path.stem[-1]) not in said, line
                said[m[1], path.stem[-1]] = own, unsure
    rows_, sheets_ = [], json.load(open(key))
    for x in sheets_:
        for n in range(1, len(x["sounds"]) + 1):
            eyes = ["own" if n in said[x["name"], e][0] else "unsure" if n in said[x["name"], e][1] else "" for e in "12"]
            truth = "" if not x["truth"] else int(min(abs(x["sounds"][n - 1] - t) for t in x["truth"]) <= .0021)
            rows_.append([x["id"], " ".join(x["planted"] or ""), x["sounds"][n - 1], *eyes, truth])
        assert all(n <= len(x["sounds"]) for e in "12" for q in said[x["name"], e] for n in q), f"{x['name']}: a number that is not on the sheet"
    assert len(said) == 2 * len(sheets_), "answers for sheets that do not exist"
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id planted time_in_piece_s eyes_1 eyes_2 truth".split())
        w.writerows(sorted(rows_, key=lambda r: (r[1] != "", r[0], r[1], r[2])))
    print(f"{len(sheets_)} sheets, {len(rows_)} sounds joined")


if __name__ == "__main__" and sys.argv[1:2] == ["join"]:
    join(*sys.argv[2:5])
elif __name__ == "__main__":
    S = sheets(sys.argv[1] if len(sys.argv) > 1 else HERE / "labels.csv")
    for text, keep in (("real ends", lambda p: not p), ("planted ends", bool)):
        Q = [q for (i, p), q in S.items() if keep(p)]
        L = [r for q in Q for r in q]
        found = [r for r in L if r.get("program") == "1"]
        print(f"{text}: {len(Q)} sheets, {len(L)} sounds" if "program" not in L[0] else f"{text}: {len(Q)} sheets, {len(L)} sounds. The program took {len(found)} of them for clicks. Named by the first eyes {sum(r['eyes_1'] == 'own' for r in found)}, by the second {sum(r['eyes_2'] == 'own' for r in found)}, by both {sum(r['eyes_1'] == r['eyes_2'] == 'own' for r in found)}. Not taken by the program but named by both: {sum(r['program'] == '0' and r['eyes_1'] == r['eyes_2'] == 'own' for r in L)}")
        if "eyes_1_before_advice" in L[0]:
            print(f"   before any advice: {sum(r['eyes_1_before_advice'] == 'own' for r in found)} and {sum(r['eyes_2_before_advice'] == 'own' for r in found)}")
        if keep("x"):
            true = [r for r in L if r["truth"] == "1"]
            print(f"   planted clicks among the sounds {len(true)}, named by both {sum(r['eyes_1'] == r['eyes_2'] == 'own' for r in true)}; other sounds {len(L) - len(true)}, named by both {sum(r['truth'] == '0' and r['eyes_1'] == r['eyes_2'] == 'own' for r in L)}")
        for name, f in ((("the program", lambda r: r["program"] == "1"),) if "program" in L[0] else ()) + (("both eyes together", both), ("first eyes", lambda r: r["eyes_1"] == "own"), ("second eyes", lambda r: r["eyes_2"] == "own")) + ((("first eyes before any advice", lambda r: r["eyes_1_before_advice"] == "own"), ("second eyes before any advice", lambda r: r["eyes_2_before_advice"] == "own")) if "eyes_1_before_advice" in L[0] else ()):
            v = [steady(clicks(q, f)) for q in Q]
            print(f"   steady by {name}: {sum(x == 1 for x in v)} of {len(v)}" + (f", cannot say {sum(x is None for x in v)}" if None in v else ""))
        if keep("x"):
            print(f"   steady in truth: {sum(steady(clicks(q, lambda r: r['truth'] == '1')) == 1 for q in Q)}")
