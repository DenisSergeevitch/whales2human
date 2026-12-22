"""T-1252. Accounting for retractions, with separate issue and commitment times."""
from bisect import bisect_left, bisect_right
from itertools import product
from pathlib import Path
import runpy
import sys

NS = 10**9
MS = 10**6
HALF = NS//2
POLICIES = ('none','tempo','first','random','wait')


def windows(api,tag):
    lo,hi = api['SCHEDULE'][tag[:3]][:2]
    return lo*NS+((hi-lo)*NS+2)//3,hi*NS


def stream(api,alarm,tag,clicks,shift,p):
    start,end = windows(api,tag)
    timestamps = [k+api['ORIGINS'][tag]*NS+shift*MS for k in clicks[tag]]
    ready = alarm['prepare'](timestamps,start,end)
    x,period,nxt = ready
    notices = []
    for t,m,b in zip(x.tolist(),period.tolist(),nxt.tolist()):
        expiry = t+p*NS//10
        if expiry<b and expiry+HALF<=end:
            notices.append((t,expiry,int(m>=700*MS),b<=expiry+HALF))
    return notices


def fit(training):
    rates = []
    for i in (0,1):
        vals = [resume for _,_,c,resume in training if i==c]
        if not vals:
            raise ValueError("No training support")
        rates.append(sum(vals)/len(vals))
    return int(rates[1]>rates[0]),rates


def revoke(alerts,group):
    spent = 0
    removed = set()
    for rank,(x,y,k,resumed) in enumerate(alerts,1):
        if resumed and (group is None or k==group) and spent<rank//10:
            spent += 1
            removed.add(x)
        assert spent<=rank//10
    return removed


def evaluate(api,records,tag,alerts,policy,choice):
    start,stop = windows(api,tag)
    trains = [(m.start*MS,m.end*MS) for m in records[tag]
              if m.label=='RC' and m.start*MS>=start and m.end*MS+10*NS<=stop]
    other = tag[:3]+('a' if tag.endswith('b') else 'b')
    limits = [next((m.end*MS for m in records[other] if m.label=='RC' and
                    m.start*MS<e<m.end*MS<=stop),None) for _,e in trains]
    attempts = {x for x,y,k,resume in alerts if resume}
    chosen = revoke(alerts,choice)
    omit = {'none':set(),'tempo':chosen,'first':revoke(alerts,None),
            'random':set(),'wait':attempts}[policy]
    rate = len(chosen)/len(attempts) if attempts and policy=='random' else 0
    # Delay all surviving notices only for the irrevocable-wait policy.
    notice = [(x,y+HALF*(policy=='wait'),1-rate*(x in attempts))
              for x,y,k,r in alerts if x not in omit]
    times = [y for x,y,h in notice]
    false = hits = early = confirmed = 0
    for (s,e),b in zip(trains,limits):
        false += sum(h for x,y,h in notice[bisect_right(times,s):bisect_left(times,e)])
        # Any subsequent mark inside a train would cancel an alert at or after e.
        # Therefore the random policy has at most one potential hit per train.
        good = [(y,h) for x,y,h in notice[bisect_left(times,e):bisect_right(times,e+10*NS)]
                if s<=x<=e]
        assert len(good)<=1
        if good:
            y,h = good[0]
            hits += h
            if b is not None:
                early += h*(y<b)
                confirmed += h*(y+HALF*(policy not in ('none','wait'))<b)
    if policy=='none':
        print("exposure",tag,len(trains),sum(e-s for s,e in trains)/NS,
              sum(b is not None for b in limits),len(attempts))
    return len(alerts),len(omit)+rate*len(attempts),false,hits,early,confirmed


def main(path,marks):
    folder = Path(__file__).parent
    api = runpy.run_path(str(folder/'coda_1120.py'))
    alarm = runpy.run_path(str(folder/'coda_1223.py'))
    records = api['read'](path)
    clicks = alarm['detections'](marks,records)
    assert alarm['check'](api,records,clicks)
    for shift,(day,train,p) in product((0,-100,100),[('182','186',15),('186','182',14)]):
        all_events = {k:stream(api,alarm,k,clicks,shift,p) for k in records}
        selected,rates = fit(all_events[train+'a']+all_events[train+'b'])
        print("fit",shift,day,selected,*rates)
        for policy in POLICIES:
            results = []
            for tag in [day+'a',day+'b']:
                alerts = all_events[tag]
                row = evaluate(api,records,tag,alerts,policy,selected)
                results.append(row)
                print("score",shift,tag,policy,*(f'{v:.6f}' for v in row))
            print("date",shift,day,policy,*(f'{sum(v):.6f}' for v in zip(*results)))
    # At the tenth notice a detection exactly 500 ms later consumes a credit.
    # If it comes 1 ns later the commitment cannot be recalled.
    def example(delta):
        seq = [(k*3*NS,k*3*NS+NS,0,False) for k in range(9)]
        seq.append((27*NS,28*NS,0,delta<=HALF))
        return len(revoke(seq,0))
    assert [example(t) for t in [HALF,HALF+1]]==[1,0]


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
