"""Reconstruct the predeclared two-tag case using local clocks only."""
import csv
import hashlib
from pathlib import Path
from decimal import Decimal as D
from math import ceil, floor
import json
import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "inputs"


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def check():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest
    bad = {int(r["line"]) for r in read("repairs.csv")}
    assert not bad & {2150, 2438}
    pairs = [r for r in read("coda-pairs.csv") if r["table"] == "S19A" and
             {int(r["line"]), int(r["other_line"])} & {2150,2438}]
    p, = pairs
    assert (p["line"],p["other_line"],p["together"],p["part"],p["click_twice"]) == (
        "2150","2438","9","0","")
    return p


def code(x):
    return int(x >= 13.5) - int(x <= -13.5)


def classify(deltas):
    pre1,pre2,a,b = map(code,deltas)
    if a != b or a == 0:
        return "mixed/level"
    sign = "down" if a == 1 else "up"
    return {0:"new ",1:"intermittent ",2:"continued "}[
        (pre1,pre2).count(a)] + sign


def increments(z, t, n, length=60):
    return np.diff(z[t:t+n*length+1:length]).tolist()


def histories(z, t):
    hist = increments(z,t-120,2)
    return hist, hist[-1]


def later_marks(events, end):
    return [int(np.sum((events > end) & (events <= end+h))) for h in (120,1080)]


def score(z, origin, end):
    before = increments(z,origin-600,10)
    pre,baseline = histories(z,origin)
    assert before[-2:] == pre
    post = increments(z,end,2)
    start_sign = code(baseline)
    same = 0
    for v in reversed(before):
        if not start_sign or code(v) != start_sign:
            break
        same += 1
    trend = sum(post)/2 - baseline
    later = list(map(code,increments(z,end+360,12)))
    return dict(pre=origin, post=end, prior_minutes=pre, next_minutes=post,
                pattern=list(map(code,pre+post)), status=classify(pre+post),
                placebo=classify(before[-4:]), run=same, change=trend,
                abs_error=abs(trend), late=[later.count(k) for k in (1,-1,0)],
                net=sum(later)/12)


def record(tag, num, marks):
    r = marks[num]
    assert (tag, r["Focal"].strip()) in (("sw090a","0.0"), ("sw090b","1.0"))
    assert r["Tag"].strip() == tag and int(r["nClicks"]) == 9
    start = D(r["TsTo"])
    finish = start + D(r["Duration"])
    times = [start]
    for k in range(1,9):
        gap = D(r[f"ICI{k}"])
        assert gap >= D("0.015")
        times.append(times[-1]+gap)
    assert abs(times[-1]-finish) < D("0.000001")
    seg = sorted((D(u["TsTo"]), D(u["TsTo"])+D(u["Duration"]))
                 for i,u in marks.items() if u["Tag"].strip()==tag and i!=num)
    assert all(t>finish or e<start for t,e in seg)
    prior_gap = start - max(e for t,e in seg if t<start)
    assert prior_gap >= 1800
    name = "sw15_"+tag[2:]
    wear, = [v for v in read("deployments.csv") if v["tag"] == name]
    on,off = int(wear["on_whale_s"]),int(wear["off_whale_s"])
    mat = loadmat(DATA/(name+"prh10.mat"), variable_names=["p","fs"])
    assert mat["fs"].item()==10 and on==0
    z = mat["p"].ravel()[::10]
    assert len(z)>off and np.all(np.isfinite(z[3:off]))
    epochs = {}
    for shift in range(-20,21):
        u = D(shift)/10
        a,b = ceil(start+u)-1,floor(finish+u)+1
        assert a-600>=3 and b+1080<off
        item = score(z,a,b)
        assert histories(z[:a+1],a)==histories(z,a)
        epochs[str(shift)] = item
    nom = epochs["0"]
    a,b = nom["pre"],nom["post"]
    assert np.max(z[3:a+1])>=200 or tag!="sw090a"
    starts = np.array([float(t) for t,e in seg])
    out = dict(tag=tag, name=r["Name"].strip(), gap_s=float(prior_gap),
               pre_depth=float(z[a]), post_depth=float(z[b]),
               ten_s= increments(z,a-120,12,10) + increments(z,b,12,10),
               other_starts=later_marks(starts,b), shifts=epochs)
    return times,out,z,seg


def controls(blocks):
    # Same relative offset from each tag's last integer second before its coda.
    n = min(o["shifts"]["0"]["pre"] for _,o,z,s in blocks)
    k = np.arange(123-n,-600-3-120+1)
    available = np.ones(k.size,dtype=bool)
    match = []
    changes = []
    for _,out,z,events in blocks:
        pre = out["shifts"]["0"]["pre"]
        t = pre+k
        assert t.min()-120>=3 and t.max()+120<=pre-603
        for start,end in events:
            available &= (t+120<float(start)) | (t-120>float(end))
        ok = np.abs(z[t]-z[pre])<=20
        for l in (0,-60):
            def cat(x):
                return np.select([x>=13.5,x<=-13.5],[1,-1],0)
            ok &= cat(z[t+l]-z[t+l-60]) == code(z[pre+l]-z[pre+l-60])
        match.append(ok)
        changes.append((z[t+120]-z[t])/2-(z[t]-z[t-60]))
    res = dict(all_centres=len(k), list_clear=int(available.sum()))
    for label, good in (("R",match[0]), ("RS",match[0]&match[1])):
        idx = np.nonzero(good&available)[0]
        used = []
        for i in idx:
            if not used or i-used[-1]>240:
                used.append(int(i))
        res[label] = dict(count=int(len(idx)), disjoint=len(used), offsets=k[used].tolist())
        if label=="RS" and len(used)>=5:
            observed = blocks[0][1]["shifts"]["0"]["change"]
            x = changes[0][used]
            res["comparison"] = dict(mean=float(np.mean(x)), below=int((x<observed).sum()),
                                     ties=int((x==observed).sum()), above=int((x>observed).sum()))
    return res


def main():
    pair = check()
    assert [code(q) for q in (13.5,13.49,-13.5,-13.49)]==[1,0,-1,0]
    assert classify([0,-14,14,14])=="new down"
    assert classify([-14,-14,-14,-14])=="continued up"
    marks = dict(enumerate(read("S19A.csv"),2))
    blocks = [record("sw090a",2150,marks),record("sw090b",2438,marks)]
    delta = [y-x for x,y in zip(blocks[0][0],blocks[1][0],strict=True)]
    assert max(delta)-min(delta)<=D("0.005") and delta[0]==D(pair["other_tag_later_s"])
    results = dict(click_spread_ms=float(1000*(max(delta)-min(delta))),
                   controls=controls(blocks))
    for role,(_,obj,z,_) in zip(("R","S"),blocks,strict=True):
        results[role]=obj
        print(role,obj["name"],obj["pre_depth"],obj["gap_s"],obj["other_starts"])
        print(obj["shifts"]["0"])
        print("Range",sorted(set(i["status"] for i in obj["shifts"].values())))
    changes = [r["change"]-s["change"] for r in results["R"]["shifts"].values()
               for s in results["S"]["shifts"].values()]
    results["difference_range"] = [min(changes),max(changes)]
    print(results["difference_range"],results["click_spread_ms"],results["controls"])
    (ROOT/"case.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
