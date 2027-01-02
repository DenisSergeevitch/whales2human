"""Post-score duplicate boundary and rough travel-time checks; aggregate only."""
import copy, json, math, sys
import numpy as np
import score

def travel(a,b):
    # Approximate horizontal distance from modeled positions at mark starts.
    coords=[a["Lat_whale"], a["Lon_whale"], b["Lat_whale"], b["Lon_whale"]]
    if not np.isfinite(coords).all(): return None
    lat1,lon1,lat2,lon2=np.radians(coords)
    v=math.sin((lat2-lat1)/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2
    return 6371000*2*math.asin(math.sqrt(min(1,v)))/1500

def main():
    g=score.load(sys.argv[1]); flagged=copy.deepcopy(g); duplicates=[]
    for a,b in score.PAIRS:
        lo=max(score.bounds(g[t])[0] for t in (a,b)); hi=min(score.bounds(g[t])[1] for t in (a,b))
        n=0
        for i,r in enumerate(g[a]):
            if not score.valid(r,lo,hi): continue
            for j,q in enumerate(g[b]):
                if (r["label"]==q["label"] and score.valid(q,lo,hi)
                        and abs(r["start"]-q["start"])<=1 and abs(r["end"]-q["end"])<=1):
                    n+=1; flagged[a][i]["tie"]=True; flagged[b][j]["tie"]=True
        duplicates.append({"hours":(hi-lo)/3600,"near_boundary_pairs":n})
    out={"duplicates":duplicates}
    for h in range(1,5):
        cases,_=score.make(g,h); guard,_=score.make(flagged,h)
        # For one case in each direction, mutate all measurement values
        # on marks starting at or after the decision. Retain metadata and
        # observed coverage, and verify predictor selection and values.
        cutoff_checks=0
        for tag in dict.fromkeys(r["b"] for r in cases):
            r=next(r for r in cases if r["b"]==tag)
            t=g[tag][r["i"]]["end"]; changed=copy.deepcopy(g)
            for tag2 in (r["b"],r["a"]):
                for mark in changed[tag2]:
                    if mark["start"]>=t:
                        for k,v in (("depth_last",12345),("vspeed_mean",9),("pitch_mean",1),
                                    ("odba_rms",10),("ICI_med",.75),("ICI_first",.45)):
                            mark[k]=v
            replay,_=score.make(changed,h)
            other=next(z for z in replay if (z["b"],z["i"])==(r["b"],r["i"]))
            assert (other["a"],other["j"],other["cue"],other["x"])==(r["a"],r["j"],r["cue"],r["x"])
            cutoff_checks+=1
        dates=[]
        for date in (0,1):
            test=[r for r in cases if r["date"]==date]; train=[r for r in cases if r["date"]!=date]
            base,_=score.fit(train,h,False); full,_=score.fit(train,h,True)
            y=np.array([r["y"] for r in test])
            s0=score.losses(y,base(test),h); s1=score.losses(y,full(test),h)
            keep=[]; missing=0; too_late=0
            for r in test:
                a=g[r["a"]][r["j"]]; b=g[r["b"]][r["i"]]
                time=travel(a,b)
                if time is None: missing+=1
                elif b["end"]-a["end"]<time: too_late+=1
                else: keep.append(True); continue
                keep.append(False)
            dates.append({"n":len(test),"missing_position":missing,"too_late_approx":too_late,
                         "kept":sum(keep),"baseline":float(s0[keep].mean()),"full":float(s1[keep].mean())})
        out["H"+str(h)]={"duplicate_guard":score.score(guard,h,False),"travel_guard":dates,"future_measurement_checks":cutoff_checks}
    print(json.dumps(out,indent=2,allow_nan=False))
if __name__=="__main__": main()
