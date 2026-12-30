"""After the score: what lay in the 21 host minutes where the search found a train with nothing planted.

    python3 experiments/second-recorder/unplanted.py CLICKS WORK"""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import run
from tracks import angle, recordings

gate, train = run.gate, run.train
clicks, work = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
C = {n: (t, u) for n, t, u, *_ in recordings(clicks, run.NAME)}
print("recording,donor_pace,clicks,median_interval,score,table_clicks_within_6_degrees")
for h in run.HALVES:
    L = json.load(open(work / f"{h}.json"))
    for r in gate.rows(run.HERE / "results" / h / "planted.csv.gz"):
        if r["level"] or float(r["score"]) < 3.6 or float(r["off"]) > 5: continue
        H = L["hosts"][int(r["host"])]; d = L["donors"][H["donor"]]
        v = train.axes(np.array(d["direction"]), d["recording"])
        s, on, _ = train.find(gate.before(work / h, H), v, d["pace"])
        t, u = C[H["recording"]]; q = (t >= H["begin"] - 60) & (t < H["begin"] - 10)
        near = int((angle(u[q], train.table(v, H["recording"])) < 6).sum())
        print(f"{r['recording']},{d['pace']:.2f},{len(on)},{np.median(np.diff(on)):.2f},{s:.1f},{near}")
