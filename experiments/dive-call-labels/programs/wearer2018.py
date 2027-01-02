"""Echo depth of T-2054 joined to calls through the caller column of the worksheets (Focal = 1), not through loudness.
python wearer2018.py -> wearer2018.csv. Worksheets: S04, hashes checked. W2H = folder of this repository.
Rule, one for tags and echoes: diving = sinking, not diving = not faster than .2 m/s. T-2054 calls a call deeper from .5 m/s, over up to the next minute;
so echo calls at .5 or more are diving, at .2 or less not diving, and those between have no label."""
import sys, os, csv, glob, json, collections; H = os.path.dirname(os.path.abspath(__file__)); W = os.environ["W2H"]+"/experiments"; sys.path.insert(0, W)
from s04_biff import read_first_sheet
import soundfile as sf
sec = collections.defaultdict(list); O = []
for r in csv.DictReader(open(W+"/fast-call-deeper/second.csv")): sec[r["clip"]].append(r)
for c, S in sec.items():
    X = read_first_sheet(f"{H}/../../cache/s04_sheets/xls/{c}.xls"); p = f"{H}/../../one-detector-high/raw/s04/{c}.flac"
    if not os.path.exists(p): continue   # b19, b21, b26: other views, not in our table
    F = [t for i in range(1, max(a for a, _ in X)+1) if X.get((i, 1)) == 1 and len(t := sorted(v for (a, b), v in X.items() if a == i and b >= 4 and isinstance(v, float) and v > 0)) >= 5 and t[-1] <= sf.info(p).duration-.4]
    assert ["fast" if t[4]-t[0] < .5 else "slower" for t in F] == [r["start"] for r in S], c
    for t, r in zip(F, S):
        v = float(r["rate_m_per_s"]) if r["state"] in ("deeper", "not deeper") else None
        O.append(dict(file=c+".flac", t=round(t[0], 4), n=len(t), state=r["state"], rate=r["rate_m_per_s"], label="" if v is None else "diving" if v >= .5 else "not diving" if v <= .2 else ""))
with open(H+"/wearer2018.csv", "w", newline="") as f: w = csv.DictWriter(f, O[0]); w.writeheader(); w.writerows(O)
print(collections.Counter((o["state"], o["label"]) for o in O), len(O))
