"""Readers for two tables of marmoset calls, in the shape that the program of T-2637 takes. Python 3.11+ and NumPy.

`types="hidden"` (the default) replaces every call type by one letter, so that counts and trials cannot see an outcome."""
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "same-call-again"), str(HERE.parent / "known-callers")]
import mat5  # noqa: E402
import score as S  # noqa: E402  T-2637, unchanged

WILD = ("marmoset-hallmarks-2026/Data_Hallmarks.xlsx", "47435d9e0f54d719e4474a8cd19f4bc2273954a50029bd23b9851ce7967af550")
CAGE = ("marmoset-pairs-osf-pswqd/annotations.zip", "a0af8817303a653a3375a93b36e0ae7f3dda515a75da7fc7384eb9575abb65b2")
USED = ("Begin_Time", "End_Time", "Vocalization", "Group", "ID", "File")     # no other column is read
# The animal followed in a recording: three letters in the file name. One code to one animal, the match with the most calls.
FOLLOWED = dict(BLA="Male_2", PIR="Male_5", OLI="Female_8", GRA="Female_3", LIN="Female_6", LEI="Female_5",
                VER="Male_9", SPO="Female_9", REY="Male_6", EST="Female_2", HAN="Male_3", NAL="Female_10",
                SCA="Male_7", SIM="Male_8", ANA="Male_1", LUK="Male_4", MON="Female_7")
X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def checked(root, item):
    path = Path(root) / item[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != item[1]:
        sys.exit(f"{path.name}: checksum mismatch")
    return zipfile.ZipFile(path)


def rows(root):
    z = checked(root, WILD)
    words = ["".join(t.text or "" for t in s.iter(X + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    head = None
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(X + "row"):
        d = {}
        for c in r:
            v = c.find(X + "v")
            if v is not None:
                d[re.match("[A-Z]+", c.get("r"))[0]] = words[int(v.text)] if c.get("t") == "s" else v.text
        if head is None:
            head = {k: v for k, v in d.items() if v in USED}
        else:
            yield {head[k]: v for k, v in d.items() if k in head}


def day_of(name):
    d = re.search(r"_(\d{5,8})_", name)[1]
    if len(d) == 8:                       # 19092022: day, month, year
        return f"{d[4:]}-{d[2:4]}-{d[:2]}"
    if len(d) == 5:                       # 22922: 22 September 2022
        return "2022-09-22"
    if d in ("010822", "020822"):         # day first; every other name of six digits has the year first
        return f"2022-08-{d[:2]}"
    if d == "170922":
        return "2022-09-17"
    return f"20{d[:2]}-{d[2:4]}-{d[4:]}"


def wild(root, types="hidden", callers="followed", unknown="another", lost=None):
    """One list of calls per recording and caller. callers: "followed" or "named" (every named animal).
    unknown: "another" (an unknown voice is not hers), "left out" (a pair with one inside is dropped)."""
    rec = defaultdict(list)
    for r in rows(root):
        rec[r["File"]].append((float(r["Begin_Time"]) / 1000, float(r["End_Time"]) / 1000, r["ID"].strip(), r["Vocalization"], r["Group"]))
    out, lost, serial = {}, Counter() if lost is None else lost, 0
    for name in sorted(rec):
        v = sorted(rec[name])
        code = {FOLLOWED[c] for c in re.findall(r"(?<![A-Za-z])([A-Z]{3})(?![A-Za-z])", name) if c in FOLLOWED}
        ids = {x[2] for x in v} - {"Unk"}
        if callers == "followed":
            if len(code) != 1:
                lost["recordings without a code of a followed animal"] += 1
                continue
            ids &= code
            if not ids:
                lost["recordings in which the followed animal has no call"] += 1
        for who in sorted(ids):
            run = []
            for a, b, i, kind, group in v:
                serial += 1               # as number of clicks: no two calls are ever taken for one
                c = S.Coda(a, b, i == who, kind if types == "real" else "x", serial, day_of(name), np.zeros(40),
                           f"{name}|{who}", i == "Unk" and unknown == "left out")
                run.append(c)
            out[f"{name}|{who}"] = run
    return out


def cage(root, types="hidden", partner_only=True, condition=(0, 1, 2)):
    """One list of calls per pair of cage mates, condition and caller. The "day" is the pair and the condition."""
    items = mat5.load(checked(root, CAGE).read("annotations.mat"))["dataset"]["items"]
    out, serial = {}, 0
    for k, p in enumerate(items):
        pair, cond = k % 10 + 1, k // 10
        if cond not in condition:
            continue
        v = {}
        for a in (1, 2):
            kinds = words(p[f"animal{a}_type"])
            t, e = np.ravel(p[f"animal{a}_ts"]["x"]), np.ravel(p[f"animal{a}_tstp"]["x"])
            if not len(kinds) == len(t) == len(e):
                sys.exit("lengths differ")
            v[a] = [(float(x), float(y), z) for x, y, z in zip(t, e, kinds)]
        far = [] if partner_only else [(float(x), float(y), "o") for x, y in zip(p["others_ts"]["x"], p["others_tstp"]["x"])]
        for a in (1, 2):
            run = []
            for own, calls in ((True, v[a]), (False, v[3 - a] + far)):
                for t, e, kind in calls:
                    serial += 1
                    run.append(S.Coda(t, e, own, kind if types == "real" else "x", serial, f"pair {pair:02} {'together 2-out 1-out'.split()[cond]}",
                                      np.zeros(40), f"{pair}|{cond}|{a}"))
            out[f"{pair}|{cond}|{a}"] = sorted(run, key=lambda c: c.start)
    return out


def words(cell):
    return [w if isinstance(w, str) else "" for w in cell["cells"]]


def data(tags):
    return S.Data(S.sessions(tags))
