"""Independent T-3105 selection, conditional labels and loss replay (augmented SVD)."""
import argparse
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import product
import json
import math
from pathlib import Path
import re
import runpy

import numpy as np


def forecast_table(reader, source, kind):
    rec, bouts, tracks = {}, defaultdict(list), defaultdict(list)
    epoch = datetime(1970, 1, 1)
    for season in (2022, 2023, 2024):
        for row in reader(source, f"{season}-recordings.csv"):
            file = row["recording"]
            assert file not in rec
            stamp = datetime.strptime(re.search(r"\d{8}T\d{6}", file)[0], "%Y%m%dT%H%M%S")
            rec[file] = (season, int(row["seconds"]), stamp, (stamp-epoch).days//7)
        for j, row in enumerate(reader(source, f"{season}-bouts.csv")):
            assert rec[row["recording"]][0] == season
            bouts[row["recording"]].append((Decimal(row["end"]), Decimal(row["begin"]), j, row))
        for j, row in enumerate(reader(source, f"{season}-listeners.csv")):
            assert rec[row["recording"]][0] == season
            if row["who"] == "listener":
                tracks[row["recording"]].append((
                    j, float(row["bearing"]),
                    np.fromiter((int(c,36) for c in row["clicks_in_5s"]),int),
                    np.fromstring(row["pace_in_10s_ms"], sep=" ", dtype=int),
                ))
    week_groups = defaultdict(set)
    for season, _, _, w in rec.values():
        week_groups[w].add(season)
    for file in sorted(rec, key=lambda f: (rec[f][0],f)):
        season, seconds, stamp, w = rec[file]
        if len(week_groups[w]) > 1:
            continue
        for end, begin, j, b in sorted(bouts[file]):
            i = int((end+20)//5)+1
            if i < 12 or i*5+30 > seconds:
                continue
            if any(a < i*5 and z >= begin for z,a,q,_ in bouts[file] if q != j):
                continue
            eligible = []
            for ident, bearing, click, pace in tracks[file]:
                sep = min(abs(bearing-float(b["bearing"])) % 360, (float(b["bearing"])-bearing) % 360)
                if sep > 180:
                    sep = 360-sep
                if (sep > 15 and len(click) >= seconds//5 and len(pace) >= seconds//10
                        and click[:i].sum() >= 30 and np.count_nonzero(pace[:i//2] > 0) >= 2):
                    eligible.append((ident,sep,click,pace))
            if not eligible:
                continue
            if kind == "lead":
                i = int(begin//5)-6
                if i < 12 or any(a < (i+6)*5 and z > i*5 for z,a,_,_ in bouts[file]):
                    break
                eligible = [r for r in eligible if r[2][:i].sum() >= 30 and np.count_nonzero(r[3][:i//2]>0) >= 2]
            duration = float(end)-float(begin)
            r_doy = 2*np.pi*(stamp-datetime(stamp.year,1,1)).days/365.25
            r_tod = 2*np.pi*(stamp-datetime(stamp.year,stamp.month,stamp.day)).seconds/86400
            for ident,sep,click,pace in eligible:
                x = click[:i] >= 2
                count = [click[i-6:i].sum(),click[i-12:i-6].sum()]
                last = x[-12:].astype(int)
                other = [np.mean(q[2][i-6:i]>=2) for q in eligible if q[0] != ident]
                run = next((p for p,a in enumerate(last[::-1]) if a != last[-1]), 12)
                q = pace[max(0,i//2-6):i//2]
                q = q[q>0]
                features = [
                    np.mean(last[6:]),np.mean(last[:6]),*np.log1p(count),last[-1],x.mean(),
                    len(other),np.mean(other) if other else 0,sep,np.log1p(duration),
                    float(b["snr"]),float(b["low"]),seconds,5*i/seconds,
                    np.sin(r_tod),np.cos(r_tod),np.sin(r_doy),np.cos(r_doy),
                    *last,np.count_nonzero(np.diff(last[:6])),np.count_nonzero(np.diff(last[6:])),
                    run,np.log1p(q.mean()) if len(q) else 0,len(q),
                ]
                target = tuple((click[i:i+6]>=2).astype(int))
                k, y = classify(target)
                yield (season,j,ident), season,w,file,stamp.strftime("%Y-%m"),duration,i,features,[
                    float(b["gap"]),float(b["scatter"]),math.log1p(float(b["clicks"]))
                ], target,k,y
            break


def classify(bits):
    k = sum(bits)
    equal_pairs = sum(bits[i] == bits[i-1] for i in range(1,len(bits)))
    return k, int(equal_pairs > 5 - (k*(6-k))/3)


def svd_forecast(x, k, y, tr, te, w):
    variance_weights = np.array([len(tr)/len(set(w[tr]))/sum(w[tr] == w[i]) for i in tr])
    counts = np.eye(5)
    train = np.column_stack((x[tr], counts[k[tr]-1]))
    test = np.column_stack((x[te], counts[k[te]-1]))
    mean = sum(variance_weights[:,None]*train)/sum(variance_weights)
    scale = np.sqrt(sum(variance_weights[:,None]*(train-mean)**2)/sum(variance_weights))
    good = scale > 1e-12
    u = (train[:,good]-mean[good])/scale[good]
    v = (test[:,good]-mean[good])/scale[good]
    penalty = np.eye(u.shape[1]+1)[1:]
    a = np.vstack((np.sqrt(variance_weights)[:,None]*np.column_stack((np.ones(len(u)),u)),penalty))
    b = np.r_[np.sqrt(variance_weights)*y[tr],np.zeros(len(penalty))]
    beta = np.linalg.lstsq(a,b,rcond=None)[0]
    return np.clip(beta[0] + v@beta[1:],0,1)


def recount(rows, main=False):
    season,w,files,months = (np.array([r[c] for r in rows]) for c in (1,2,3,4))
    x,c = (np.array([r[j] for r in rows]) for j in (7,8))
    k,y = (np.array([r[j] for r in rows]) for j in (10,11))
    tr = np.flatnonzero((season == 2023) & (k > 0) & (k < 6))
    te = np.flatnonzero((season != 2023) & (k > 0) & (k < 6))
    p0 = svd_forecast(x,k,y,tr,te,w)
    p1 = svd_forecast(np.column_stack((x,c)),k,y,tr,te,w)
    error0,error1 = (p0-y[te])**2,(p1-y[te])**2
    observed_weeks = sorted(set(w[te]))

    def average(error, idx):
        return [float(np.mean(error[w[te] == week])) for week in idx]

    v0,v1 = average(error0,observed_weeks),average(error1,observed_weeks)
    result = dict(errors=[np.mean(v0),np.mean(v1)], gain=np.mean(np.array(v0)-v1),
                  season_errors={},weeks=dict(zip(observed_weeks,np.array(v0)-v1)))
    for s in (2022,2024):
        time = sorted(set(w[te][season[te] == s]))
        result["season_errors"][str(s)] = [np.mean(average(e,time)) for e in (error0,error1)]
    if not main:
        return result
    weeks = np.asarray([result["weeks"][j] for j in observed_weeks])
    rng = np.random.default_rng(79001)
    draws = [float(np.mean(weeks[ix])) for ix in rng.integers(len(weeks),size=(2000,len(weeks)))]
    result["ci"] = np.sort(draws)[[50,1949]]
    strata = defaultdict(dict)
    for j, (s,m,f,r) in enumerate(zip(season,months,files,rows)):
        strata[s,m,np.searchsorted([30,60,120],r[5],side="right")].setdefault(f,j)
    rng = np.random.default_rng(79002)
    scores = []
    for _ in range(99):
        swap = {}
        for key in sorted(strata):
            group = strata[key]
            donor = rng.permutation([group[f] for f in sorted(group)])
            swap.update(zip(sorted(group),donor))
        fake = np.column_stack((x,c[[swap[f] for f in files]]))
        alt = svd_forecast(fake,k,y,tr,te,w)
        loss = error0-(alt-y[te])**2
        scores.append(np.mean(average(loss,observed_weeks)))
    result["placebo_gains"] = scores
    result["placebo_cutoff"] = np.sort(scores)[94]
    result["placebos_at_least_observed"] = sum(value >= result["gain"] for value in scores)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("aggregate", nargs="?", type=Path, default=Path(__file__).with_name("result.json"))
    args = parser.parse_args()
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    source_rows = scorer["checked_rows"]
    post = list(forecast_table(source_rows,args.input,"post"))
    lead = list(forecast_table(source_rows,args.input,"lead"))
    chosen, original_lead, _, _ = scorer["cases"](args.input)
    deviations = []
    for expected, seen in ((post,chosen),(lead,original_lead)):
        assert len(expected) == len(seen)
        for r,s in zip(expected,seen):
            assert (r[0],r[6],r[9:]) == (s["id"],s["i"],s["target"])
            np.testing.assert_allclose(r[7],s["x"],rtol=0,atol=1e-12)
    for bits in product((0,1),repeat=6):
        assert classify(bits) == scorer["endpoint"]([2*v for v in bits],0)[1:]
    reference = json.loads(args.aggregate.read_text(encoding="utf-8-sig"))
    ids = {r[0] for r in lead}
    primary = recount(post,main=True)
    cases = [(primary,reference),(recount(lead),reference["lead"]),
             (recount([r for r in post if r[0] in ids]),reference["matched"])]
    for item, recorded in cases:
        for key in ("errors","gain","ci","placebo_gains","placebo_cutoff","placebos_at_least_observed"):
            if key in item:
                delta = np.max(np.abs(np.asarray(item[key])-recorded[key]))
                deviations.append(delta)
                assert delta <= 1e-12, (key,delta)
        for s, err in item["season_errors"].items():
            delta = np.max(np.abs(np.asarray(err)-recorded["season_errors"][s]))
            deviations.append(delta)
            assert delta <= 1e-12
    gate_errors = []
    if primary["gain"] < .01:
        gate_errors.append("gain below .01")
    if primary["ci"][0] <= 0:
        gate_errors.append("interval crosses or below zero")
    if any(err[0] <= err[1] for err in primary["season_errors"].values()):
        gate_errors.append("nonpositive season gain")
    if primary["gain"] <= primary["placebo_cutoff"]:
        gate_errors.append("no excess over placebo")
    assert not gate_errors or reference["positive"] is False
    print(f"Checked {len(post)} post and {len(lead)} lead opportunities and all 64 patterns.")
    print(f"Independent weighted SVD, 99 shuffles, week bootstrap and season losses agree to {max(deviations):.3g}.")
    print("Independent forecast gate failures:", ", ".join(gate_errors) or "none of the recalculated gates")


if __name__ == "__main__":
    main()
