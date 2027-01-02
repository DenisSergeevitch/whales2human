"""Travel-time sensitivity of #4606. All times are integer milliseconds."""
import gzip
import hashlib
import math
from bisect import bisect_left
from pathlib import Path
import runpy
from statistics import mean
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for pin in (HERE/"repo.sha256").read_text().splitlines():
    digest, name = pin.split()
    if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
parent = runpy.run_path(HERE.parent/"buzz-opportunity/audit.py")
W = 30000
LABELS = ["history", "emission", "arrival", "double", "old", "fast", "slow"]
COMPARE = [0, 1, 3, 4]


def load(path):
    minutes, events = parent["read"](path)
    frame = runpy.run_path(HERE.parent/"tagged-course/norway/table.py")["frame"]
    with gzip.open(path, "rb") as f:
        f.seek(177151528)
        x = frame(f.read(53734898), 0, ["Deploy", "datetime", "Lat", "Lon", "depth_first"])
    positions = {}
    for name in minutes:
        take = x["Deploy"] == "sw"+("05" if name.startswith("199") else
                                   "17" if name[:3] in ("182", "186") else "19")+"_"+name
        use = [x[k][take] for k in ("datetime", "Lat", "Lon", "depth_first")]
        positions[name] = []
        for (t, depth, _), (utc, lat, lon, z) in zip(minutes[name], zip(*use), strict=True):
            assert round(utc*1000) == t and (depth == z or math.isnan(depth) and math.isnan(z))
            positions[name].append((math.radians(lat), math.radians(lon), float(z)))
    return minutes, events, positions


def distance(p, q):
    a, b, z = p
    x, y, h = q
    v = math.sin((a-x)/2)**2 + math.cos(a)*math.cos(x)*math.sin((b-y)/2)**2
    return math.hypot(2*6371008.8*math.asin(math.sqrt(v)), z-h)


def flag(ends, t, delay):
    return bisect_left(ends, t-delay-W) != bisect_left(ends, t-delay)


def possibilities(ends, t, lo, hi):
    # For an end e, [t-W,t) contains e+delay for t-W-e <= delay < t-e.
    # Take the union before deciding whether a no-cue delay exists.
    free = lo
    possible = False
    for e in reversed(ends[bisect_left(ends,t-W-hi):bisect_left(ends,t-lo)]):
        possible = True
        if t-W-e > free:
            return (False, True)
        free = max(free, t-e)
        if free > hi:
            return (True,)
    return (False, True) if possible else (False,)


def probability(n, k, n1, k1, current):
    if 0 < n1 < n:
        q1, q0 = (k1+1)/(n1+2), (k-k1+1)/(n-n1+2)
        if q1 > q0:
            return q1 if current else q0
    return (k+2)/(n+4)


def limits(prior, current, outcome):
    lo = [0, 0]
    hi = [0, 0]
    for choices, y in prior:
        lo[y] += all(choices)
        hi[y] += any(choices)
    k = sum(y for choices, y in prior)
    candidates = [(probability(len(prior), k, yes+no, yes, cue) - outcome)**2
                  for no in range(lo[0], hi[0]+1) for yes in range(lo[1], hi[1]+1)
                  for cue in current]
    return min(candidates), max(candidates)


class Row(NamedTuple):
    a: str
    b: str
    issue: int
    start: bool
    n: int
    delay: int
    sent: bool
    received: bool
    same: bool
    optional: bool
    predictions: tuple
    low: float
    high: float

    def loss(self, j):
        return (self.predictions[j]-self.start)**2


def direction(source, i, j, shift=0, extra=0, bounds=False):
    minutes, events, positions = source
    a, b = [parent["Track"](minutes[tag], events[tag], shift if tag=="259b" else 0)
            for tag in (i, j)]
    issues = list(parent["eligible"](a,b))
    full = [r for r in issues if r.wait is not None]
    seen, answer, original, past = [], [], [], []
    for r in full:
        if bounds:
            _, _, pr = parent["forecast"](r, original)
            original.append(r)
        p, q = [positions[tag][(r.t-tr.first)//60000-1-extra]
                for tr,tag in ((a,i),(b,j))]
        if not all(map(math.isfinite,p+q)):
            continue
        d = distance(p,q)
        delay = round(d/1.5)
        times = (0, delay, round(2*d/1.5), delay+120000, round(d/1.6), round(d/1.4))
        cues = tuple(flag(a.ends,r.t,dt) for dt in times)
        assert cues[0] == r.cues[0]
        same = bisect_left(a.ends,r.t-W) < bisect_left(a.ends,r.t-delay)
        now = r._replace(cues=cues)
        n,k,pred = parent["forecast"](now,seen)
        if bounds and len(seen)==len(original)-1:
            assert pred[:2] == pr[:2]
        seen.append(now)
        choices = possibilities(a.ends,r.t,math.floor(max(0,d-4400)/1.6),math.ceil((d+4400)/1.4))
        assert cues[1] in choices
        if bounds:
            compatible = [(x,y) for earlier,x,y in past if W<=now.t-earlier.t<=900000 and
                          earlier.phase==now.phase and all(abs(v-u)<=m for v,u,m in
                          zip(now.state,earlier.state,(100,100,30000,60000)))]
            assert len(compatible)==n
            low,high = limits(compatible, choices, r.wait<W)
            assert low <= (pred[2]-(r.wait<W))**2 <= high
            past.append((r,choices,r.wait<W))
        else:
            low = high = 0.
        answer.append(Row(i,j,(r.t-b.first)//1000,r.wait<W,n,delay,cues[0],cues[1],
                          same,len(choices)==2,tuple(pred),low,high))
    return answer,(len(issues),len(full),len(full)-len(answer))


def panel(src, groups, shift=0, extra=0, bounds=False):
    out = {}
    for group in groups:
        names = group.split()
        records = []
        counts = []
        for i,j in zip(names, names[1:]+names[:1]):
            items, count = direction(src,i,j,shift,extra,bounds)
            records.extend(items)
            counts.append(count)
            if bounds and items:
                describe(i+">"+j,items)
        if bounds:
            print("screen",names[0][:3],*(sum(z) for z in zip(*counts)))
        if records:
            out[names[0][:3]] = records
    return out


def describe(label, rows):
    changes = [r for r in rows if r.predictions[2] != r.predictions[1]]
    print("counts",label,len(rows),sum(r.start for r in rows),sum(r.n==0 for r in rows),
          sum(r.sent for r in rows),sum(r.sent and not r.same for r in rows),
          sum(r.received for r in rows),sum(r.sent != r.received for r in rows),
          sum(r.optional for r in rows),len(changes),sum(r.loss(2)<r.loss(1) for r in changes))
    if label.isdigit():
        print("delay_ms",label,min(r.delay for r in rows),max(r.delay for r in rows))
        for better in (True,False):
            hits = [r for r in changes if (r.loss(2)<r.loss(1))==better]
            if hits:
                r = hits[0]
                print("case",r.a,r.b,r.issue,int(r.start),r.delay,int(r.sent),int(r.received),
                      *(f"{v:.6f}" for v in r.predictions[:3]))


def risks(data):
    return {k:[mean(r.loss(j) for r in v) for j in range(len(LABELS))] for k,v in data.items()}


def avg(matrix):
    return list(map(mean,zip(*matrix.values())))


def evaluate(data, verbose=False):
    losses = risks(data)
    scores = avg(losses)
    changes = [r for rows in data.values() for r in rows if r.predictions[2]!=r.predictions[1]]
    support = sum(len(v)>=100 for v in data.values())>=3 and len(changes)>=10
    rivals = []
    for drop in (None,*losses):
        values = avg({k:v for k,v in losses.items() if k!=drop})
        diffs = [values[j]-values[2] for j in COMPARE]
        rivals.append(diffs)
        if verbose:
            print("gain",drop or "all",*(f"{x:+.9f}" for x in diffs))
    win = all(x>0 for row in rivals for x in row)
    if verbose:
        print("Brier",*LABELS)
        for k,v in {**losses,"all":scores}.items():
            print(k,*(f"{x:.9f}" for x in v))
        print("support, beats four",support,win)
    return support, win, rivals[0], len(changes)


def main(src):
    groups = parent["GROUPS"]
    print("counts direction N starts empty sent too_early arrival flag_changes uncertain "
          "probability_changes helped_vs_emission")
    print("screen group risks complete no_position")
    base = panel(src, groups, bounds=True)
    for k,v in base.items():
        describe(k,v)
    total = sum(len(v) for v in base.values())
    assert total==721
    evaluate(base,True)
    extremes = {}
    for k, rows in base.items():
        extremes[k] = [mean(getattr(r,f) for r in rows) for f in ("low","high")]
    for k,vs in {**extremes,"equal":avg(extremes)}.items():
        print("outer",k,*(f"{v:.9f}" for v in vs))
    for j in (0,1):
        fraction = mean(sum(r.loss(j) for r in rows if r.predictions[2]!=r.predictions[j])/len(rows)
                        for rows in base.values())/avg(risks(base))[j]
        print("fraction",LABELS[j],f"{fraction:.7f}")
    print("one minute earlier")
    older = panel(src,groups,extra=1)
    print("rows",*(len(v) for v in older.values()))
    evaluate(older,True)
    print("clock seconds changes support win gains_vs_history_emission_double_old")
    other = {k:v for k,v in base.items() if k!="259"}
    trials = []
    for s in range(-134,70):
        run = {**other,**panel(src,[groups[-1]],shift=1000*s)}
        ok,win,gains,n = evaluate(run)
        trials.append((ok,win,gains))
        print("clock",s,n,int(ok),int(win),*(f"{x:+.9f}" for x in gains))
    print("clocks supported, passed",sum(x for x,y,z in trials),sum(x and y for x,y,z in trials))
    for j,values in zip(COMPARE,zip(*(z for x,y,z in trials))):
        print("range",LABELS[j],f"{min(values):+.9f}",f"{max(values):+.9f}",sum(x>0 for x in values))


if __name__=="__main__":
    main(load(Path(sys.argv[1])))
