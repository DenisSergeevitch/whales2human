"""Score each matched bank once and with each of three large encounters removed."""
import json
from pathlib import Path
from math import sqrt
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import read_trial, baseline, ARMS, DROP, FIELDS, N
from replay import dump, table
from score import screen, estimate, wilson, test


def mean_range(x):
    data = np.asarray(x, float)
    mean = float(data.mean())
    half = float(1.96*data.std(ddof=1)/sqrt(len(x)))
    return [mean, mean-half, mean+half]


def tally(rows, name):
    h = sum(int(r[name]) for r in rows)
    lo,hi = wilson(h,len(rows))
    return [h,lo,hi]


def describe(rows):
    by = {a: [r for r in rows if r["arm"]==a] for a in ARMS}
    no = by["uncut"]
    summary = dict(observed=no[0]["observed"], arms={}, comparisons={})
    for arm,part in by.items():
        assert len(part)==N and [r["k"] for r in part]==list(range(N))
        totals = {f:sum(r[f] for r in part) for f in FIELDS}
        counts = {name:tally(part,name) for name in
                  ["passed", "both", "no_support", "lower", "upper", "before", "ordinary", "burst"]}
        summary["arms"][arm] = dict(**counts, totals=totals, excess=mean_range([r["x"] for r in part]))
    for rate in ("20","10"):
        a,b = by["case"+rate],by["track"+rate]
        delta = [int(y["passed"])-int(x["passed"]) for x,y in zip(a,b)]
        point,lo,hi = mean_range(delta)
        summary["comparisons"][rate] = dict(
            gain=delta.count(1), lost=delta.count(-1), difference=[point,lo,hi],
            difference_x=mean_range([y["x"]-x["x"] for x,y in zip(a,b)]),
            material=abs(sum(delta))*10>=N and (lo>0 or hi<0))
    summary["none_assigned"] = mean_range([.8**r["groups"] for r in no])
    summary["cluster_lower"] = mean_range([(.8**r["groups"])*r["lower"] for r in no])
    null = summary["arms"]["uncut"]
    summary["stop_detection"] = null["passed"][0]>10
    summary["stop_observed"] = min(null["lower"][0],null["upper"][0])<10
    return summary


def evaluate(k, omit, arm, cube, metric, obs):
    report = screen(cube)
    main = report["main"]
    x = main["x"]
    assert (main["n"],main["y"],main["lost"])==tuple(metric[FIELDS.index(f)]
                                      for f in ("paired_after","all_pauses","all_losses"))
    vals={f: int(v) for f,v in zip(FIELDS,metric)}
    return dict(k=k, omit=omit, arm=arm, observed=obs, x=x, p=main["p"],
                half=main["half"], base=main["base"], cues=main["cues"],
                groups=main["groups"], no_support=int(main["enough"]<3),
                both=int(main["both"]), passed=int(report["passed"]),
                before=int(report["enough"] and report["before_flag"]),
                ordinary=int(report["enough"] and report["ordinary_flag"]),
                burst=int(report["enough"] and report["burst_flag"]),
                lower=int(x<=obs), upper=int(x>=obs), **vals)


def report(restored,folder,out):
    labels, base = baseline(restored)
    info=json.loads((folder/"shape.json").read_text())
    assert (info["groups"],info["metrics"],info["arms"])==(labels,FIELDS,ARMS)
    use={"none":np.arange(len(labels))}
    for label in DROP:
        use[label]=np.delete(use["none"],labels.index(label))
    obs={label:estimate(np.take(base[0],sel,axis=1))["x"] for label,sel in use.items()}
    assert abs(obs["none"]+.01083466189265032)<1e-15
    rows = []
    for k in range(N):
        q,counts = read_trial(folder,k)
        for omit,sel in use.items():
            metric=counts[:,sel,:].sum(1)
            data = np.take(q,sel,axis=3)
            for i,arm in enumerate(ARMS):
                rows.append(evaluate(k,omit,arm,data[i],metric[i],obs[omit]))
    out.mkdir()
    table(out/"per-trial.tsv",rows)
    summary={o:describe([r for r in rows if r["omit"]==o]) for o in use}
    dump(out/"results.json",summary)
    print("omit arm passes low_tail excess lower_bound_under_clustering")
    for o,x in summary.items():
        for a,t in x["arms"].items():
            print(o,a,t["passed"][0],t["lower"][0],round(t["excess"][0],6),
                  round(x["cluster_lower"][0],6) if a=="uncut" else "-")
        print("guard",o,"detection stop",x["stop_detection"],"observation stop",x["stop_observed"])


def fixtures():
    test()
    # Every fresh case passes, the last 20 schedules fail only under persistence.
    rows=[]
    for k in range(N):
        for arm in ARMS:
            yes=int(arm!="uncut" and not (arm=="track20" and k>=180))
            rows.append(dict(k=k,arm=arm,observed=0,groups=3,x=yes,passed=yes,both=yes,
                             before=0,ordinary=0,burst=0,no_support=0,lower=1-yes,upper=1,
                             **dict.fromkeys(FIELDS,0)))
    z=describe(rows)
    assert z["comparisons"]["20"]["material"] and z["comparisons"]["20"]["lost"]==20
    assert not z["comparisons"]["10"]["material"]
    assert abs(z["cluster_lower"][0]-.512)<1e-12
    assert not z["stop_detection"] and not z["stop_observed"]
    for k in range(11):rows[k*5]["passed"]=1
    assert describe(rows)["stop_detection"]
    print("Pairing and exact thresholds, stops, lower bound and score tests passed.")


if __name__=="__main__":
    assert __debug__ and np.__version__=="1.26.4"
    fixtures()
    if len(sys.argv)>1:report(*map(Path,sys.argv[1:]))
