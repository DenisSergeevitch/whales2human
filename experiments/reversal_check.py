"""Rebuild opportunities in SQLite, independently check the printed case scores."""
import csv
import hashlib
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize_scalar

EARLY = "106a 114b 119a 061b 078a 085a 090a".split()
LATE = "091a 097a 100b 103a 115b 133a 134a".split()
RELEASE = dict(zip(EARLY, (30655, 23390, 33470, 26830, 35600, 34260)))
db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
roles, wearers = {}, {}


def rebuild(root, tags):
    files = (Path(__file__).parent/"frame-qc/files.tsv").read_text().splitlines()
    sensors = {}
    for tag in tags:
        name, digest, *_ = next(s.split() for s in files if s[5:9] == tag)
        path = root/"S06"/name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
        data = loadmat(path, variable_names=["fs", "p", "pitch", "roll", "head"], squeeze_me=True)
        speed = float(data["fs"])
        finite = np.isfinite([data[key] for key in ["p", "pitch", "roll", "head"]]).all(axis=0)
        end = min(RELEASE.get(tag, 1e6), len(finite)/speed) - 30
        sensors[tag] = speed, finite, end

    def covered(tag, t, u):
        fs, finite, end = sensors[tag]
        if t < 6 or u >= end:
            return False
        return all(finite[round_index(t-k-1, fs):round_index(t-k, fs)].all() for k in (0, 5))

    def round_index(t, fs):
        return int(np.ceil(t*fs-1e-8))

    db.create_function("covered", 3, covered)
    db.execute("create table r(i, tag, rec, t, finish, b, sign, good)")
    path = root/"S19A/sw103a.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag not in tags:
                continue
            roles[i] = int(r["Whale"])
            if r["Whale"] == "1":
                wearers[tag] = r["IDN"]
            t, x, y = [float(r[k] or 0) for k in ["TsTo", "ICI1", "ICI2"]]
            n = int(r["codaNUM2018"])
            disputed = any(lo <= n <= hi for lo, hi in [(7284, 7288), (7452, 7454),
                           (7564, 7569), (8533, 8544), (8566, 8573), (8610, 8626)])
            good = not disputed and .010 <= min(x, y) <= max(x, y) <= .600
            db.execute("insert into r values(?,?,?,?,?,?,?,?)",
                       (i, tag, r["REC"], t, t+x+y, int(float(r["Focal"])), (y>x)-(x>y), good))
    db.executescript("""
    create temp table calls as
      select *, row_number() over(partition by rec order by t,i) idx,
             count(*) over(partition by rec,t) ties from r;
    create index ix on calls(rec,idx);
    create temp table turns as
      select a.tag, a.rec, p.i prev, a.i cue, c.i next, a.t, p.sign prior, a.sign direction,
             p.sign*a.sign < 0 d, p.sign*c.sign < 0 y
      from calls a join calls p on p.rec=a.rec and p.idx=a.idx-1
      join calls c on c.rec=a.rec and c.idx=(
          select min(idx) from calls where rec=a.rec and idx>a.idx and b)
      where p.b and not a.b and p.good and a.good and c.good
        and p.ties=1 and a.ties=1 and c.ties=1 and p.sign<>0 and a.sign<>0
        and a.t-p.t<=8.000000001 and a.t-p.finish>=.099999999
        and not exists (select 1 from calls where rec=a.rec and idx>a.idx and t<=a.finish+1e-9)
        and c.t-a.finish between .099999999 and 8.000000001
        and covered(a.tag,a.t,c.finish);
    """)


def check(lines, tags, label):
    data = {}
    for s in lines:
        if s.startswith(label+" ") and s.split()[1] in tags:
            _, tag, b, a, c, d, y, p, q, shift, _ = s.split()
            key = tuple(map(int, (b, a, c)))
            assert key not in data
            data[key] = tag, int(d), int(y), float(p), float(q), float(shift)
    turns = [r for r in db.execute("select * from turns") if r["tag"] in tags]
    assert set(data) == {(r["prev"], r["cue"], r["next"]) for r in turns}
    cells = defaultdict(list)
    for r in turns:
        cells[r["rec"], roles[r["cue"]]].append(r)
    for r in turns:
        tag, d, y, p, q, shift = data[r["prev"], r["cue"], r["next"]]
        assert (tag, d, y) == (r["tag"], r["d"], r["y"])
        assert abs(p+(d-p)/10-q) < 1e-12
        alternatives = [v for v in cells[r["rec"], roles[r["cue"]]] if v["cue"] != r["cue"]]
        losses = [(.9*p+.1*(v["direction"] != r["prior"])-y)**2 for v in alternatives or [r]]
        assert abs(shift - sum(losses)/len(losses)) < 1e-12
        if label == "local-case":
            signs = [a[0] for a in db.execute("""
                select sign from calls where rec=? and b and good and sign<>0
                and finish<? order by idx desc limit 10""", (r["rec"], r["t"]))]
            expected = (1+sum(x*y < 0 for x,y in zip(signs, signs[1:])))/(len(signs)+1)
            assert p == expected
    counts = Counter(t[0] for t in data.values())
    w = np.array([1/counts[t[0]]/len(counts) for t in data.values()])
    d,y,p,q,shift = np.array([t[1:] for t in data.values()]).T
    loss = lambda v: w @ ((v-y)**2)
    gains = []
    for mask in [np.ones_like(d), 1-d, d]:
        f = lambda a: loss(p+mask*a*(d-p))
        sol = minimize_scalar(f, bounds=(0,1), method="bounded", options={"xatol": 1e-12})
        gains.append(loss(p)-min(f(0), sol.fun, f(1)))
    print(label, len(turns), sum(d), sum(y), "loss", loss(p), loss(q), w@shift,
          "gain", loss(p)-loss(q), "ceilings", gains[0], sum(gains[1:]))

    # Post-score diagnostics. Keep original date weights for the two contributions.
    dates = np.array([v[0] for v in data.values()])
    gain = (p-y)**2 - (q-y)**2
    print("agreement, disagreement", w @ ((1-d)*gain), w @ (d*gain))
    mixed = [k for k in counts if len(set(d[dates == k])) == 2]
    print("mixed dates", len(mixed), np.average(gain, weights=w*np.isin(dates, mixed)))
    people = [wearers[k] for k in dates]
    print("wearer mean", np.average(gain, weights=[1/people.count(k) for k in people]))
    # g(a) = 2*a*B - a*a*C. At any positive a, deletion requires a < 2*B/C.
    B = w @ ((d-p)*(y-p))
    C = w @ ((d-p)**2)
    roots = np.roots([C, -2*B, .005])
    print("full gain B,C and .005 roots", B, C, roots)
    limits = {}
    for k in sorted(counts):
        keep = dates != k
        slope = w[keep] @ ((d-p)*(y-p))[keep]
        curvature = w[keep] @ ((d-p)**2)[keep]
        limits[k] = 2*slope/curvature
        opt = np.clip(slope/curvature, 0, 1)
        bound = (2*opt*slope-opt*opt*curvature)/sum(w[keep])
        on = dates == k
        print(k, "reversed/total by D", [(int(y[on & (d==i)].sum()), int(sum(on & (d==i))))
              for i in (0, 1)], "best gain without date", bound)
    key = min(limits, key=limits.get)
    print("strict deletion upper bound", key, limits[key])
    if np.isrealobj(roots) and 0 < limits[key] < min(roots) < 1:
        a = (limits[key]+min(roots))/2
        delta = (p-y)**2 - ((1-a)*p+a*d-y)**2
        print("separating weight, full gain, deletion gain", a, w@delta,
              np.average(delta, weights=w*(dates != key)))
    print("worst/best lines and raw gain", [(list(data)[i], gain[i])
                                            for i in (gain.argmin(), gain.argmax())])


if __name__ == "__main__":
    text = Path(sys.argv[2]).read_text(encoding="utf-8-sig").splitlines()
    panels = [EARLY, LATE] if "--later" in sys.argv else [EARLY]
    rebuild(Path(sys.argv[1]), sum(panels, []))
    for panel in panels:
        for label in ("case", "local-case"):
            check(text, panel, label)
