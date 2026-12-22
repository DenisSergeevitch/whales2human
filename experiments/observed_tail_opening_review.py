"""Post-score checks responding to review #1283. Reuse the frozen cohort."""
import argparse
import csv
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from observed_tail_opening import read, collect, fit, DAYS, SEC

def main():
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("--csv",type=Path)
    args=p.parse_args()
    views=read(args.source)
    all_calls={r[0]:r for seq in views.values() for r in seq}
    rows,_=collect(views,SEC//4)
    y=np.array([r[8] for r in rows])
    d=np.array([r[0] for r in rows])
    X=np.array([r[6] for r in rows]);cue=np.array([r[7] for r in rows])
    ended=[];latest=[]
    for row in rows:
        times=all_calls[row[4]][3]
        obs=[t for t in times if t<=times[0]+SEC]
        ended.append(times[-1]<=times[0]+SEC)
        latest.append(math.log((obs[-1]-obs[-2])/SEC))
    ended=np.array(ended);latest=np.array(latest)
    def cv(v):
        pred=np.zeros(len(rows))
        for date in set(d):
            tr=d!=date;te=~tr
            pred[te],_=fit(v,y,tr,te)
        return pred
    base=cv(X);aug=cv(np.column_stack((X,cue)))
    richer=cv(np.column_stack((X,latest)));plus=cv(np.column_stack((X,latest,cue)))
    preds=np.column_stack((X[:,0],base,aug,richer,plus))
    errors=np.abs(preds-y[:,None])
    print("columns: repeat, base, cue, base+latest_gap, base+latest_gap+cue")
    for name,mask in (("all",np.ones(len(rows),bool)),("A ended",ended),("A ongoing",~ended),
                      ("dates with >=5",np.array([sum(d==date)>=5 for date in d]))):
        dates=sorted(set(d[mask]))
        print(name,"n",int(mask.sum()),"dates",len(dates),"date-mean errors",
              np.mean([errors[mask&(d==date)].mean(0) for date in dates],axis=0))
    for date in sorted(set(d)):
        mask=d==date
        print(date,int(mask.sum()),"ended/ongoing",int(sum(mask&ended)),int(sum(mask&~ended)),
              "errors",errors[mask].mean(0))
    if args.csv:
        with args.csv.open("w",newline="") as f:
            w=csv.writer(f,lineterminator="\n");w.writerow(["date","REC","A_role","B_previous_line","A_line","B_next_line","A_ended_at_landmark",
                "observed_target_log_ratio","own_repeat","baseline","with_cue","baseline_latest_gap","latest_gap_with_cue",
                "baseline_abs_error","with_cue_abs_error","latest_gap_abs_error","latest_gap_with_cue_abs_error"])
            for i,r in enumerate(rows):
                w.writerow([*r[:6],int(ended[i]),*[f"{v:.10f}" for v in [y[i],*preds[i],*errors[i,1:]]]])
if __name__=="__main__":main()
