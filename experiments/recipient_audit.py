"""Independent raw-file recount and Newton refit. Run after both --details commands in experiments/README.md."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from math import ceil, log, log1p
from pathlib import Path
import sys

import numpy as np
import xlrd

if not __debug__:
    raise SystemExit("Run without -O so the comparison assertions are enabled.")
if len(sys.argv) != 4:
    raise SystemExit("Usage: recipient_audit.py DATA_DIRECTORY CLOCKS_TXT FORECAST_TXT")
root, clocks, forecast = map(Path, sys.argv[1:])
billion = 10**9
quarter = billion//4
day_of_tag = dict(zip("106a 114b 119a 061b 078a 085a 090a 103a".split(),
                      (20140416, 20140424, 20140429, 20150302, 20150319, 20150326, 20150331, 20160412)))
transfer = [20160412, 20180520, 20180523]
development = sorted(set(day_of_tag.values())-set(transfer))
groups = defaultdict(list)
miss = Counter()


def time(x):
    return int(round(Decimal(str(x))*billion))


for name in ["S01/sperm-whale-dialogues.csv", "retagged/codas.csv"]:
    with (root/name).open(encoding="utf-8-sig") as f:
        rows = csv.reader(f)
        idx = next(rows).index
        for line, vs in enumerate(rows, 2):
            rec = vs[idx("REC")]
            tag = vs[0][2:] if name.startswith("retagged") else rec[2:6]
            if tag not in day_of_tag or (tag == "103a") != name.startswith("retagged"):
                continue
            day = day_of_tag[tag]
            start = time(vs[idx("TsTo")])
            n = int(vs[idx("nClicks")])
            gaps = vs[idx("ICI1"):idx("ICI1")+n-1]
            dt = sum(time(g) for g in gaps if Decimal(g) > 0)
            if not dt:
                miss[day, "empty"] += 1
                continue
            groups[day, rec].append((start, start+dt, int(vs[idx("Whale")]), line))
sheets = [line.split()[1] for line in Path("experiments/inputs.sha256").read_text().splitlines()
          if " S04/" in line]
assert len(sheets) == 27
for path in sheets:
    rec = Path(path).stem
    day = 20180523 if "143a" in rec else 20180520
    sheet = xlrd.open_workbook(file_contents=(root/path).read_bytes()).sheets()[0]
    rows = {}
    for i in range(1, sheet.nrows):
        t = [time(sheet.cell_value(i, k)) for k in range(4, sheet.ncols) if sheet.cell_type(i, k) == 2]
        rows[i+1] = (min(t), max(t), sheet.cell_value(i, 1), i+1)
    if {r[2] for r in rows.values()} == {0, 1}:
        groups[day, rec] = [(s, e, int(b), r) for s,e,b,r in rows.values() if s < e]
    else:
        miss[day, "excluded role sheets"] += 1
        miss[day, "excluded role calls"] += len(rows)
keep = {}
for key, marks in groups.items():
    if len(set(r[2] for r in marks)) < 2 or max(r[1] for r in marks)-min(r[0] for r in marks) < 28*billion:
        miss[key[0], "edge/role recordings"] += 1
        miss[key[0], "edge/role marks"] += len(marks)
    else:
        keep[key] = sorted(marks)
assert len(keep) == 68
print("Exclusions", dict(miss))

# Recalculate observed counts and all shifts by direct differences. Use no search indexes.
anchor = {}
for line in clocks.read_text().splitlines():
    if not line.startswith("anchor "):
        continue
    _, date, rec, row, role, phase, reason, n, *v = line.split()
    anchor[int(date), rec, int(row), int(role)] = phase, reason, int(n), np.array(v, float)
assert len(anchor) == 6902
total = Counter()
targets = Counter()
donors = []
check_cases = []
for (day, rec), marks in sorted(keep.items()):
    left = min(r[0] for r in marks)-billion
    end = max(r[1] for r in marks)
    span = end+billion-left
    for b in sorted({x[2] for x in marks}):
        starts = [(s, r) for s, _, w, r in marks if w == b]
        times = [s for s, r in starts]
        assert len(set(times)) == len(times)
        others = [(a, e, r) for a,e,w,r in marks if w != b]
        offsets = np.arange(200)[:,None]*(span-10*billion) + 1000*billion
        shifted = ((np.array(times)-left)*200+offsets)%(span*200)+left*200

        def observed(ref):
            lags = [x-ref for x in times if x > ref]
            first = lags[0] if lags else 10*billion
            out = []
            for a, z in [(10,14), (1,8)]:
                out += [sum(a*quarter < x <= z*quarter for x in lags),
                        int(a*quarter < first <= z*quarter)]
            return out

        for a, e, r in others:
            key = day, rec, r, b
            phase, reason, n, details = anchor.pop(key)
            y = observed(e)
            lags = shifted-e*200
            firsts = np.where(lags > 0, lags, 1000*billion).min(axis=1)
            rot = []
            for l, h in [(10,14),(1,8)]:
                lo, hi = l*quarter*200,h*quarter*200
                rot += [np.count_nonzero((lags>lo) & (lags<=hi))/200,
                        np.count_nonzero((firsts>lo) & (firsts<=hi))/200]
            if day in transfer:
                for t, tr in starts:
                    if 10*quarter < t-e <= 14*quarter:
                        targets[day, rec, tr] += 1
                total["n"] += 1
                total["obs"] += y[0]
                total["rot"] += rot[0]
            prev = max((x for x in times if x <= e), default=None)
            status = "no-prior" if prev is None else ("last" if prev == times[-1] else
                     "edge" if end-e < 14*quarter else "ok")
            assert phase == ("none" if prev is None else "during" if prev >= a else "before")
            controls = {}
            if status == "ok":
                for start, after in zip(times, times[1:]):
                    t = e+start-prev
                    if t == e or after <= t or end-t < 14*quarter:
                        continue
                    controls[t] = observed(t)
                if not controls:
                    status = "no-match"
            assert status == reason and n == len(controls), key
            results = y+rot
            if controls:
                avg = np.mean(list(controls.values()), axis=0)
                nearest = min(controls, key=lambda t:(abs(t-e),t))
                safe = [v for t,v in controls.items() if min(abs(f-t) for _,f,_ in others) > 2*quarter]
                results.extend(avg)
                results.extend(controls[nearest])
                results.extend(np.mean(safe, axis=0) if safe else [np.nan]*4)
                if day in transfer:
                    total["support"] += 1
                    total["observed"] += y[0]
                    total["shift"] += rot[0]
                    total["estimated"] += avg[0]
                    donors.append(n)
                    check_cases.append((key, y[0], n, avg[0], (e-prev)/billion))
            else:
                results.extend([np.nan]*12)
            assert np.allclose(results, details, atol=5.1e-9, rtol=0, equal_nan=True), key
assert not anchor
print("All 6902 opportunities agree including 200 shifts, both windows and 3 controls")
print("Transfer", dict(total), "unique target rows",len(targets))
print("Number of donor cycles per transfer anchor", min(donors), np.median(donors), max(donors),
      "with just one", donors.count(1))
for hit in [0,1]:
    valid = [row for row in check_cases if row[1] == hit and row[2]>=5]
    print("Individual check", sorted(valid, key=lambda row:row[3], reverse=True)[0])

# Make a new table at each issue time from explicit masks. No calls to the other scripts.
expected = {}
for line in forecast.read_text().splitlines():
    if line.startswith("bin "):
        _, date, rec, aa, bb, who, k, y, fixed, actual, *prob = line.split()
        key = (int(date), rec, int(aa), int(bb), int(who), int(k))
        assert key not in expected
        expected[key] = (int(y), int(fixed), int(actual), *map(float,prob))
records, features, answers, probs = [], [], [], []
for (day, rec), marks in sorted(keep.items()):
    s, e, role, row = np.array(marks).T
    for j in range(len(s)):
        same = role == role[j]
        upcoming = np.flatnonzero(same & (s>s[j]))
        if not upcoming.size:
            continue
        nxt = upcoming[0]
        delta = int(s[nxt]-s[j])
        earlier = s[same & (s<s[j])]
        gap = int(s[j]-earlier.max())/billion if earlier.size else None
        for k in range(min(40, ceil(delta/quarter))):
            t = s[j]+k*quarter
            key = day, rec, row[j], row[nxt], role[j], k
            target = int(s[nxt]-t <= quarter)
            available = (s<=t)
            prev = [log(max(.25,min(30,gap))) if gap else 0, int(gap is None)]
            history = [log1p(np.count_nonzero(group & available & (s>t-h*billion)))
                       for group in [same, ~same] for h in [5,30]]
            neighbour = int(any(available & ~same & (abs(s-s[j]) <= billion)))
            fixed, actual = [int(any((lag > 10*quarter) & (lag <= 14*quarter)))
                             for lag in [t+quarter//2-(s[~same & available]+billion),
                                         t+quarter//2-e[~same & (e<=t-2*billion)]]]
            ref = expected.pop(key)
            assert (target,fixed,actual) == ref[:3], key
            records.append(key)
            features.append([1]+[int(i==k) for i in range(40)]+prev+history+[neighbour,fixed,actual])
            answers.append(target)
            probs.append(ref[3:])
assert not expected and len(records)==54425
x,y,probs = np.array(features), np.array(answers), np.array(probs)
date = np.array([r[0] for r in records])
start_bin = np.array([r[-1]==0 for r in records])
verify = np.zeros_like(probs)


def newton(training, labels):
    penalty = np.eye(training.shape[1])
    penalty[0,0] = 0
    b = np.zeros(training.shape[1])
    for _ in range(40):
        p = 1/(1+np.exp(-training @ b))
        gradient = training.T @ (p-labels)+penalty @ b
        hessian = training.T @ (training*(p*(1-p))[:,None])+penalty
        step = np.linalg.solve(hessian, gradient)
        b -= step
        if abs(step).max()<1e-10:
            return b
    raise ArithmeticError("Newton refit failed")


for d in [*development,None]:
    train = (date<20160000) & (date!=d)
    test = (date>=20160000) if d is None else (date==d)
    for col in range(3):
        mat = x[:,:x.shape[1]-2+col]
        b = newton(mat[train], y[train])
        verify[test,col] = 1/(1+np.exp(-mat[test] @ b))
err = np.abs(verify-probs)
print("Confirmed", len(records), "issue times, hits and cues. Max probability discrepancies",err.max(axis=0))
assert err.max() < 1e-5
losses = []
for d in development+transfer:
    mask = date==d
    n = sum(mask & start_bin)
    loss = -np.log(np.where(y[mask,None],verify[mask],1-verify[mask])).sum(axis=0)/n
    check = -np.log(np.where(y[mask,None],probs[mask],1-probs[mask])).sum(axis=0)/n
    assert abs(loss-check).max()<1e-6
    print("Newton fit", d, n, loss.round(8))
    losses.append(loss)
print("Date means",np.mean(losses[:7],axis=0), np.mean(losses[7:],axis=0))
for f in (0,1):
    m = (date>=20160000) & (x[:,-1]==1-f) & (x[:,-2]==f)
    print("Flagged only by", "onset" if f else "actual", sum(m), y[m].sum(),verify[m].sum(axis=0))
print("At actual exposures, total predictions", verify[(date>=20160000)&(x[:,-1]==1)].sum(axis=0))
# Strongest higher forecast from the last click among later actual-only bins, by outcome.
for outcome in (0,1):
    m = (date>=20160000) & (x[:,-1]==1) & (x[:,-2]==0) & (y==outcome)
    j = np.argmax(np.where(m,verify[:,2]-verify[:,1],-np.inf))
    d, rec, a, b, role, k = records[j]
    marks = keep[d,rec]
    t = next(s for s,e,w,r in marks if r==a)+k*quarter
    cue_rows = [r for s,e,w,r in marks if w!=role and 10*quarter < t+quarter//2-e <= 14*quarter]
    print("Example", outcome, d, rec, int(a), int(b), int(role), k, "cue row(s)",cue_rows,verify[j])
print("Independent audit passed.")

# Cross-check random-phase integration using a step function on the same date records.
same = np.zeros(4)
past = np.zeros(3)
both = np.zeros(3)
for (d, rec), events in keep.items():
    if d not in transfer:
        continue
    cutoff = max(e for _,e,_,_ in events)-14*quarter
    for who in {w for _,_,w,_ in events}:
        train = [s for s,_,w,_ in events if w==who]
        breaks = {s-k*quarter for s in train for k in (10,14)}

        def count(t):
            return sum(10*quarter < t0-t <= 14*quarter for t0 in train)

        intervals = []
        for a,z in zip(train,train[1:]):
            b = min(z,cutoff)
            if b<a:
                continue
            jumps = [a]+sorted(x for x in breaks if a<x<b)+[b]
            area = sum(count((l+h)/2)*(h-l) for l,h in zip(jumps,jumps[1:]))
            intervals.append((a,z,b-a,area/(b-a) if b>a else count(a)))
        for _,end,w,_ in events:
            if w==who or end<train[0] or end>cutoff:
                continue
            last = max(t for t in train if t<=end)
            age = end-last
            valid = [(a,z,wide,f) for a,z,wide,f in intervals if a!=last and age<z-a and age<=wide]
            historical = [count(a+age) for a,z,_,_ in valid if z<=end and a+age+14*quarter<=end]
            if historical:
                past += [1,count(end),np.mean(historical)]
            if end >= train[-1] or not valid:
                continue
            if historical:
                both += [1,count(end),np.mean(historical)]
            widths = [w for _,_,w,_ in valid]
            means = [m for _,_,_,m in valid]
            same += [1,count(end),np.mean(means),np.average(means, weights=widths if sum(widths) else None)]
print("Random-phase integral",same,"earlier cycles",past,"intersection",both)
assert np.allclose(same,[396,97,76.05858,59.85377],rtol=0,atol=.000005)
assert np.allclose(past,[372,91,83.70660],rtol=0,atol=.000005)
assert np.allclose(both,[345,91,78.03067],rtol=0,atol=.000005)
print("Phase and earlier-cycle checks passed.")
