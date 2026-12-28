"""Local-only calculation helper; not an approved encounter roster or field test."""
import argparse, hashlib, json, math
from pathlib import Path

F=(1/16,1/8,1/4,1/2,3/4,1)
def monitor(plan,records):
    # Full immutable roster/config is held by steward, not created from outcomes.
    roster=plan["groups"];d=plan["cap"];margin=plan["margin"];alpha=plan["alpha"]
    if d not in (.1,1.) or margin not in (0.,.01) or not 0<alpha<=.05:
        raise ValueError("cap (.1 or 1), margin (0 or .01), alpha (0,.05] fixed first")
    if not roster or len(roster)>384 or any(not isinstance(g,str) or not g for g in roster) or len(set(roster))!=len(roster):
        raise ValueError("1–384 unique opaque group IDs required")
    bound=2*d-d*d
    if len(records)>len(roster): raise ValueError("more records than roster")
    wealth=[1.]*len(F);covered=0;first=None;result=[]
    for i,r in enumerate(records,1):
        if r["group"]!=roster[i-1] or type(r["covered"]) is not bool:
            raise ValueError("records must be a contiguous roster prefix, with explicit coverage")
        cases=r["cases"]
        if r["covered"]:
            if not cases:raise ValueError("covered group has no scored cases")
            losses=[]
            for case in cases:
                p0,p1,y=case
                if not (math.isfinite(p0) and math.isfinite(p1) and 0<=p0<=1 and 0<=p1<=1 and y in (0,1)):
                    raise ValueError("invalid probability/outcome")
                if abs(p1-p0)>d+1e-12:raise ValueError("forecast violates frozen cap")
                losses.append((p0-y)**2-(p1-y)**2)
            gain=math.fsum(losses)/len(losses);covered+=1
        else:
            if cases:raise ValueError("unavailable group must use explicit empty cases")
            gain=0.
        if abs(gain)>bound:raise ValueError("gain outside bound")
        wealth=[a*(1+f*(gain-margin)/(bound+margin)) for a,f in zip(wealth,F)]
        evidence=math.fsum(wealth)/len(wealth)
        admissible=i>=8 and 5*covered>=4*i
        cross=admissible and evidence>=1/alpha
        if cross and first is None:first=i
        # No group identifiers, source data, predictions or outcomes returned.
        result.append({"group_index":i,"n_cases":len(cases),"covered_total":covered,"mean_gain":gain,"evidence":evidence,"eligible_to_decide":admissible,"crossed":cross})
    return {"planned_count":len(roster),"processed_count":len(records),"first_crossing":first,"bound":bound,"margin":margin,"alpha":alpha,"steps":result}
def selftest():
    p={"groups":[str(i) for i in range(32)],"cap":.1,"margin":0.,"alpha":.05}
    r=[{"group":str(i),"covered":True,"cases":[[.5,.6,1]]} for i in range(32)]
    a=monitor(p,r)
    assert a["first_crossing"] is not None
    for i,step in enumerate(a["steps"],1):
        exp=math.fsum((1+f*.09/.19)**i for f in F)/6
        assert abs(step["evidence"]-exp)<1e-9
    r[0]={"group":"0","covered":False,"cases":[]}
    b=monitor(p,r);assert b["steps"][0]["mean_gain"]==0 and b["steps"][0]["evidence"]==1
    for bad in [{"group":"2","covered":True,"cases":[[.5,.6,1]]},
                {"group":"0","covered":True,"cases":[[.5,.7,1]]},
                {"group":"0","covered":False,"cases":[[.5,.6,1]]}]:
        try:monitor(p,[bad])
        except ValueError:pass
        else:raise AssertionError("invalid roster/order/cap accepted")
    return {"selftest":"PASS","positive_case_first_crossing":a["first_crossing"]}
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--selftest",action="store_true")
    ap.add_argument("--roster");ap.add_argument("--records");ap.add_argument("--output")
    args=ap.parse_args()
    if args.selftest:print(json.dumps(selftest(),sort_keys=True))
    else:
        if not args.roster or not args.records or not args.output:ap.error("three private file paths required")
        raw=Path(args.roster).read_bytes();plan=json.loads(raw)
        records=[json.loads(line) for line in Path(args.records).read_text().splitlines() if line.strip()]
        out=monitor(plan,records);out["roster_sha256"]=hashlib.sha256(raw).hexdigest()
        Path(args.output).write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
