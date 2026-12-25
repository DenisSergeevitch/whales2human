"""T-1223. Check the elapsed clock on earlier train starts before testing alerts."""
from bisect import bisect_left
from hashlib import file_digest
from pathlib import Path
from statistics import median
from math import isfinite
import runpy
import sys


def detections(path, tags):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
            raise ValueError("Expected S429C f35af43")
    rows = {k: [] for k in tags}
    labels = {f'"sw17_{k}"'.encode(): k for k in tags}
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if tag in labels:
                rows[labels[tag]].append(round(float(t)*1_000_000_000))
    return {k:sorted(set(v)) for k,v in rows.items()}


def nearest(times, start):
    j = bisect_left(times, start)
    return min(times[max(0,j-1):j+1], key=lambda t:abs(t-start))-start


def check(api, records, clicks):
    passed = True
    for tag, track in records.items():
        a, b = api['SCHEDULE'][tag[:3]][:2]
        offset = api['ORIGINS'][tag]*1000
        starts = [(m.start-offset)*1_000_000 for m in track
                  if m.label=="RC" and isfinite(m.depth) and m.depth>=100 and a*1000<=m.start and
                  (m.start-a*1000)*3<(b-a)*1000]
        hits = []
        for shift in (-5,0,5):
            residuals = [nearest(clicks[tag],s+shift*10**9) for s in starts]
            hits.append(sum(abs(r)<=100_000_000 for r in residuals))
            if shift==0:
                print("diagnostic",tag,len(clicks[tag]),"median_abs_ms",
                      median(map(abs,residuals))/1e6 if starts else "NA")
        ok = len(starts)>=10 and hits[1]*2>=len(starts) and hits[1]>max(hits[0],hits[2])
        print("gate",tag,len(starts),*hits,int(ok))
        passed &= ok
    return passed


NS = 10**9
MS = 10**6
OPTIONS = [('fixed',p) for p in range(5,51)]+[('local',p) for p in range(10,101)]


def prepare(times, start, stop):
    import numpy as np

    t = np.array(times, dtype=np.int64)
    t = t[(t>=start)&(t<=stop)]
    if len(t)<8:
        return t[:0],t[:0],t[:0]
    past = np.lib.stride_tricks.sliding_window_view(np.diff(t),7)
    eligible = ((past>=NS//5)&(past<=3*NS//2)).all(axis=1)
    # Use future information only to suppress pending alerts, never for setting a wait.
    med = np.partition(past[eligible],3,axis=1)[:,3]
    return t[7:][eligible],med,np.r_[t[8:],stop+1][eligible]


def send(prepared, stop, family, param):
    x, period, next_time = prepared
    wait = (period*param+5)//10 if family=='local' else NS*param//10
    expiry = x+wait
    issued = (expiry<next_time)&(expiry<=stop)
    return x[issued],expiry[issued]


def count(prepared, stop, trains, buzz, partners, family, param):
    import numpy as np

    triggers, alerts = send(prepared,stop,family,param)

    def inside(marks):
        return sum(int(np.searchsorted(alerts,e)-np.searchsorted(alerts,s,'right'))
                   for s,e in marks)

    found = delay = earlier = 0
    for (s,e),b in zip(trains,partners):
        k = np.searchsorted(alerts,e)
        # No later trigger at or before e can survive the cancellation test.
        if (k<len(alerts) and alerts[k]<=e+10*NS and s<=triggers[k]<=e):
            found += 1
            delay += int(alerts[k])-e
            earlier += int(b is not None and alerts[k]<b)
        else:
            delay += 10*NS
    return len(alerts),inside(trains),inside(buzz),found,delay,earlier


def future(times,start,stop,prepared):
    import numpy as np

    cut = (start+stop)//2
    short = prepare(times,start,cut)
    for family,p in OPTIONS:
        x,y = send(prepared,stop,family,p)
        a,b = send(short,cut,family,p)
        assert np.array_equal(a,x[y<=cut]) and np.array_equal(b,y[y<=cut])


def compare(curves, shift):
    for day in ('182','186'):
        training = '186' if day=='182' else '182'
        for family in ('fixed','local'):
            rows = [p for f,p in OPTIONS if f==family]
            fit = curves[training,family]
            test = curves[day,family]
            p = next((p for p in rows if fit[p][0]<=10),None)
            if p is None:
                print("abstain",shift,day,family)
            else:
                print("transfer",shift,day,family,p,*test[p])
            for a,b in zip(rows,rows[1:]):
                fa,da = test[a][:2]
                fb,db = test[b][:2]
                if min(fa,fb)<=10<=max(fa,fb) and fa!=fb:
                    print("interp",shift,day,family,a,b,da+(db-da)*(10-fa)/(fb-fa))
                    break
            else:
                print("unbracketed",shift,day,family)


def main(score=None):
    train, click = map(Path,sys.argv[1:])
    api = runpy.run_path(str(Path(__file__).with_name("coda_1120.py")))
    records = api["read"](train)
    clicks = detections(click, records)
    if not check(api,records,clicks):
        raise ValueError("Clock check failed. Abstain.")
    for shift in (0,-100,100):
        curves = {}
        for day,(a,b,_,_) in api['SCHEDULE'].items():
            start,stop = a*NS+((b-a)*NS+2)//3,b*NS
            totals = {key:[0]*6 for key in OPTIONS}
            duration = n = active = 0
            for side in 'ab':
                tag = day+side
                other = day+('b' if side=='a' else 'a')
                times = [t+api['ORIGINS'][tag]*NS+shift*MS for t in clicks[tag]]
                def complete(key,label):
                    return [(m.start*MS,m.end*MS) for m in records[key]
                            if m.label==label and m.start*MS>=start and
                            m.end*MS+10*NS<=stop]
                trains,buzz = complete(tag,'RC'),complete(tag,'BUZZ')
                right = sum(m.label=='RC' and start<=m.start*MS<=stop and
                            m.end*MS+10*NS>stop for m in records[tag])
                partners = [next((m.end*MS for m in records[other] if m.label=='RC'
                                  and m.start*MS<e<m.end*MS<=stop),None)
                            for _,e in trains]
                prepared = prepare(times,start,stop) if score is None else None
                if score is None:
                    future(times,start,stop,prepared)
                active += sum(t is not None for t in partners)
                duration += sum(e-s for s,e in trains)
                n += len(trains)
                print("support",shift,tag,bisect_left(times,stop+1)-bisect_left(times,start),
                      len(trains),len(buzz),right,
                      sum(bisect_left(times,e+1)==bisect_left(times,s) for s,e in trains),
                      sum(abs(nearest(times,e))<=100*MS for s,e in trains),
                      sum(0<=e-nearest_mark<=100*MS for s,e in trains
                          for nearest_mark in [times[bisect_left(times,e+1)-1]]
                          if nearest_mark>=s))
                for key in OPTIONS:
                    if score is None:
                        result = count(prepared,stop,trains,buzz,partners,*key)
                    else:
                        result = score(times,start,stop,trains,buzz,partners,*key)
                    print("tag",shift,tag,*key,*result)
                    totals[key] = [x+y for x,y in zip(totals[key],result)]
            print("summary",shift,day,n,duration/NS,active)
            for (f,p),(alerts,fa,bb,hits,total,early) in totals.items():
                curves.setdefault((day,f),{})[p] = (
                    fa*3600*NS/duration,total/(NS*n),fa,bb,hits,n-hits,early,active,alerts)
        compare(curves,shift)


if __name__=="__main__":
    main()
