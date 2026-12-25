"""Independent, standard-library checks for W01 advance timing.

From the original files, reconstruct launch inclusion and recompute each date's
four outcome totals via an alternative formula. No imports from the scorer.
Also report two clearly post-hoc, stronger *count-only* controls: an optimal
single alarm count fitted on the other dates, and the per-date hindsight
optimal count (an upper bound for count-only rules not using other covariates).
"""
import argparse
from collections import Counter, defaultdict
from csv import DictReader, writer
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
import json
from math import comb, isclose
from pathlib import Path
from statistics import median

H = {"dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
     "galapagos": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
     "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"}
D = dict(zip("106 114 119 061 078 085 090".split(),
             "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
T = set("106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b".split())


def fast(seq):
    if len(seq)<8 or min(seq[:8])<.015-1e-8 or max(seq[:2])>.23+1e-7:
        return False
    if max(seq[:2]) < .1-1e-10:
        first_six=seq[:6]
    else:
        start=2 if seq[1]>seq[0] else 1
        first_six=seq[start:start+6]
    return .03<=median(first_six)<=.06


def raw(source,path,ledger=None,counts=None):
    if sha256(path.read_bytes()).hexdigest()!=H[source]:
        raise ValueError("not the pinned file")
    groups=defaultdict(list); seen=defaultdict(list)
    def disposition(i, why, day="", trigger=""):
        if counts is not None: counts[why]+=1
        if ledger is not None: ledger.writerow((i,why,day,trigger))
    with path.open(newline="",encoding="utf-8-sig") as file:
        for rownum,row in enumerate(DictReader(file),2):
            if source=="dominica":
                tag=row["REC"][2:6]
                if tag not in T:
                    disposition(rownum,"outside_development");continue
                day=D[tag[:3]]
                if int(row["nClicks"])<9:
                    disposition(rownum,"short",day);continue
                g=[float(row[f"ICI{i}"]) for i in range(1,int(row["nClicks"]))]
                t0=float(row["TsTo"])
                t=[t0+t for t in accumulate(g,initial=0)]
                g=[t[i+1]-t[i] for i in range(len(t)-1)]
                if any(tag!=ot and all(abs(x-y)<.002 for x,y in zip(prev,g))
                       for ot,prev in seen[day,len(g)]):
                    disposition(rownum,"later_duplicate_view",day);continue
                seen[day,len(g)].append((tag,g))
                if not fast(g) or max(g[:2])>.23+1e-10:
                    disposition(rownum,"opening_prefilter",day);continue
                g=[round(x,7) for x in g]
            else:
                day=row["date"]
                g=[float(row[c] or 0.) for c in sorted((c for c in row if c.startswith("ICI")),key=lambda c:int(c[3:]))]
                while g and g[-1]==0: g.pop()
                if len(g)>=8 and any(x<=0 for x in g): raise ValueError("internal empty interval")
            if len(g)<8:
                disposition(rownum,"short",day);continue
            if not fast(g):
                disposition(rownum,"opening",day);continue
            b=tuple(t>=.1 for t in g[7:]);groups[day].append(b)
            j=first(b)
            label=("advance","terminal","early","abstain")[category(None if j is None else len(b)-1-j)]
            disposition(rownum,label,day,"" if j is None else j+9)
    return dict(groups)


def category(left):
    return 3 if left is None else 0 if left in (1,2) else 1 if left==0 else 2


def first(bits):
    return bits.index(True) if any(bits) else None


def brute_placement(bits):
    j=first(bits); a=[0.]*4
    if j in (0,None):
        a[category(None if j is None else len(bits)-j-1)]=1
        return a
    # Conditional on the fixed click-nine gap. Given M later sites with S
    # long gaps, Pr(first long lies after i sites)=C(M-i,S)/C(M,S).
    m=len(bits)-1; s=sum(bits)
    def later(i): return (comb(m-i,s)/comb(m,s)) if m-i>=s else 0.
    for i in range(1,m+1):
        a[category(m-i)] += later(i-1)-later(i)
    return a


def enumeration_selfcheck():
    for m in range(1,9):
        for s in range(m+1):
            arrangements=list(combinations(range(m),s))
            out=[0.]*4
            for z in arrangements:
                z=(False,)+tuple(i in z for i in range(m)); j=first(z)
                out[category(None if j is None else len(z)-1-j)]+=1/len(arrangements)
            reference=brute_placement((False,)+tuple(i<s for i in range(m)))
            assert all(isclose(v,w,abs_tol=1e-12) for v,w in zip(out,reference))
    # Alarm at click nine always preserved. The no-alarm, terminal and too-early
    # boundaries, including a nine-click coda, are intentionally explicit.
    assert brute_placement((True,))==[0,1,0,0]
    assert brute_placement((True,False,False))==[1,0,0,0]
    assert brute_placement((False,False))==[0,0,0,1]


def verify(data,report):
    if set(report["by_date"])!=set(data): raise AssertionError("date list differs")
    extra={}
    aggregates={p:[0.]*4 for p in ("W01","count","place")}
    date_yields=defaultdict(list)
    for day, test in sorted(data.items()):
        training={k:v for k,v in data.items() if k!=day}
        train=[bits for group in training.values() for bits in group]
        max_i=max(map(len,train+test))
        # Histogram of first-alarm index or final (-censored) index. For a
        # count-only policy, 1 - cumulative survival gives first-passage mass.
        risk=[sum(i<len(b) and not any(b[:i]) for b in train) for i in range(max_i)]
        fires=[sum(len(b)>i and b[i] and not any(b[:i]) for b in train) for i in range(max_i)]
        survival=[1.]
        for a,b in zip(fires,risk):
            survival.append(survival[-1]*(1-a/b) if b else survival[-1])
        vecs=[[0.]*4 for _ in range(3)]
        for bits in test:
            j=first(bits)
            vecs[0][category(None if j is None else len(bits)-1-j)]+=1
            for i in range(len(bits)):
                vecs[1][category(len(bits)-i-1)]+=survival[i]-survival[i+1]
            vecs[1][3]+=survival[len(bits)]
            for i,p in enumerate(brute_placement(bits)): vecs[2][i]+=p
        target=report["by_date"][day]
        assert len(test)==target["n"]
        for p,v in zip(("W01","count","place"),vecs):
            date_yields[p].append(v[0]/len(test))
            for i, qty in enumerate(v): aggregates[p][i] += qty
            if not all(isclose(a,b,abs_tol=1e-9) for a,b in zip(target["outcome_mass"][p],v)):
                raise AssertionError((day,p,v,target["outcome_mass"][p]))
        # Any deterministic policy ignoring all information except position
        # and identical eligibility chooses one count (or never); any randomized
        # count-only policy is a mixture of such choices. Compare against BOTH
        # a feasible choice and an infeasible in-sample, per-date ceiling.
        def count(n,k): return sum((len(b)-k) in (1,2) for b in n)
        k_range=range(1,max_i+1)   # 1 is click 9
        k_train=max(k_range,key=lambda k:sum(Fraction(count(bs,k),len(bs)) for bs in training.values()))
        k_oracle=max(k_range,key=lambda k:count(test,k))
        extra[day]={"n":len(test),"W01":int(vecs[0][0]),
                    "other_days_count":k_train+8,"other_days_advance":count(test,k_train),
                    "hindsight_count":k_oracle+8,"hindsight_advance":count(test,k_oracle)}
    for pol, mass in aggregates.items():
        summary = report["policies"][pol]
        for i,k in enumerate(("advance","terminal","early","never")):
            if not isclose(mass[i],summary["outcome_mass"][k],abs_tol=1e-8):
                raise AssertionError((pol,k,"total mass"))
        q=sum(date_yields[pol])/len(data)
        if not isclose(q,summary["equal_date_advance"],abs_tol=1e-10):
            raise AssertionError((pol,"date-weighted rate"))
        if pol != "W01":
            diffs=[a-b for a,b in zip(date_yields["W01"],date_yields[pol])]
            if not isclose(sum(diffs)/len(diffs),report["comparisons"][pol]["mean_delta"],abs_tol=1e-9):
                raise AssertionError((pol,"contrast"))
    return extra


def check_transfer(train, test, result):
    """Retained-tail count transfer: independent direct first-event sum."""
    all_train=[b for bs in train.values() for b in bs]
    L=max(len(b) for records in test.values() for b in records)
    f=[]
    survival=1.
    for i in range(L):
        remaining=[b for b in all_train if len(b)>i and True not in b[:i]]
        hazard=sum(b[i] for b in remaining)/len(remaining) if remaining else 0.
        f.append(survival*hazard);survival*=1.-hazard
    rate=[]
    for d,cs in sorted(test.items()):
        quantity=sum(sum(f[max(0,len(b)-3):max(0,len(b)-1)]) for b in cs)
        alarms=sum(sum(f[:len(b)]) for b in cs)
        dest=result["by_date"][d]
        if dest["eligible"]!=len(cs) or not isclose(dest["advance"],quantity,abs_tol=1e-10) or not isclose(dest["alarms"],alarms,abs_tol=1e-10):
            raise AssertionError((d,"independent transfer"))
        rate.append(quantity/len(cs))
    if not isclose(sum(rate)/len(rate),result["equal_date_advance"],abs_tol=1e-10):
        raise AssertionError("independent transfer mean")


def check_published(path, source, result, controls):
    ids={"dominica":"S01","pacific":"S02","galapagos":"S03"}
    with path.open(newline="") as stream:
        subset = [r for r in DictReader(stream) if r["source"]==ids[source]]
    if len(subset)!=len(controls) or {r["date"] for r in subset}!=set(controls):
        raise AssertionError("published date count/set differs")
    for row in subset:
        day=row["date"]; x=result["by_date"][day]; y=controls[day]
        exact={"eligible":x["n"],"fixed_count_from_other_dates":y["other_days_count"],
               "fixed_advance":y["other_days_advance"],"hindsight_advance":y["hindsight_advance"],
               "informative_placement":x["informative"]["place"]}
        for k,v in zip(("advance","terminal","early","abstain"),x["outcome_mass"]["W01"]):
            exact[k]=v
        for k,v in exact.items():
            if int(row[k])!=v: raise AssertionError(("published table",day,k))
        for k,pol in (("count_expected_advance","count"),("placement_expected_advance","place")):
            if abs(float(row[k])-x["outcome_mass"][pol][0])>5.0001e-7:
                raise AssertionError(("published table",day,k))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",choices=sorted(H)); p.add_argument("data",type=Path); p.add_argument("report",type=Path)
    p.add_argument("--pacific-count-training",type=Path,help="independently verify the S02-to-S03 comparator")
    p.add_argument("--audit-rows",type=Path,help="write every source row's disposition locally (new CSV, never bundled)")
    a=p.parse_args()
    enumeration_selfcheck()
    counts=Counter()
    if a.audit_rows:
        with a.audit_rows.open("x",newline="") as stream:
            ledger=writer(stream,lineterminator="\n")
            ledger.writerow(("input_row_with_header_1","disposition","eligible_recording_date_or_screening_date","trigger_click"))
            data=raw(a.source,a.data,ledger,counts)
    else:
        data=raw(a.source,a.data,counts=counts)
    report=json.loads(a.report.read_text()); out=verify(data,report)

    check_published(Path(__file__).parent/"runs"/"2026-12-20-w01-advance-warning"/"by-date.csv",a.source,report,out)
    if a.pacific_count_training:
        if a.source!="galapagos" or "S02_count_transfer" not in report: raise ValueError("need a reported S02-to-S03 transfer")
        check_transfer(raw("pacific",a.pacific_count_training),data,report["S02_count_transfer"])
    print(json.dumps({"row_disposition":dict(counts),"verified_dates":len(out),"posthoc_count_benchmarks":out,
                      "means":{key:sum(d[key]/d["n"] for d in out.values())/len(out)
                               for key in ("W01","other_days_advance","hindsight_advance")}},sort_keys=True,indent=2))
