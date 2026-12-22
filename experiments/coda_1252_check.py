"""T-1252. Direct event scan using the T-1223 readers only."""
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
import runpy
import sys

NS = 1_000_000_000
HALF = NS//2
MS = NS//1000


def issue(times, start, stop, wait):
    data = times[bisect_left(times,start):bisect_right(times,stop)]
    gaps = [b-a for a,b in pairwise(data)]
    for i,t in enumerate(data):
        end = t+wait
        if i<7 or end+HALF>stop:
            continue
        past = sorted(gaps[i-7:i])
        if past[0]<200*MS or past[-1]>1500*MS:
            continue
        after = data[i+1] if i+1<len(data) else stop+1
        if after>end:
            yield t,end,int(past[3]>=700*MS),after<=end+HALF


def preference(training):
    counts = [0,0]
    resumed = [0,0]
    for alerts in training:
        for _,_,band,restart in alerts:
            counts[band] += 1
            resumed[band] += restart
    assert min(counts)>0
    return int(resumed[1]*counts[0]>resumed[0]*counts[1])


def spend(events, band=None):
    removed = set()
    for j,(_,_,speed,restart) in enumerate(events,1):
        if restart and (band is None or speed==band) and (j//10)>len(removed):
            removed.add(j)
        assert 10*len(removed)<=j
    return removed


def evaluate(events, targets, band):
    resumed = {j for j,(*_,yes) in enumerate(events,1) if yes}
    tempo = spend(events,band)
    first = spend(events)
    probability = Fraction(len(tempo),len(resumed)) if resumed else Fraction(0)
    for label,remove in [("none",set()),("tempo",tempo),("first",first),
                         ("random",resumed),("wait",resumed)]:
        initial = len(events)
        cost = false = hit = early = final = 0
        notified = set()
        for j,(trigger,alert,_,_) in enumerate(events,1):
            cancellation = (probability if label=="random" else 1) if j in remove else 0
            cost += cancellation
            weight = 1-cancellation
            if not weight:
                continue
            issued = alert+HALF if label=="wait" else alert
            confirmed = alert if label=="none" else alert+HALF
            for n,(a,b,partner) in enumerate(targets):
                if a<issued<b:
                    false += weight
                if a<=trigger<=b<=issued<=b+10*NS:
                    # Two surviving issued notices for the same end are impossible.
                    assert n not in notified
                    notified.add(n)
                    hit += weight
                    if partner is not None:
                        early += weight*(issued<partner)
                        final += weight*(confirmed<partner)
        yield label,(initial,cost,false,hit,early,final)


def main(train, clicks):
    folder = Path(__file__).resolve().parent
    base = runpy.run_path(str(folder/"coda_1223.py"))
    api = runpy.run_path(str(folder/"coda_1120.py"))
    tracks = api["read"](train)
    times = base["detections"](clicks,tracks)
    if not base["check"](api,tracks,times):
        raise ValueError("Cannot align early starts")
    for shift in (0,-100,100):
        for day,tenths in (("182",15),("186",14)):
            streams = {}
            targets = {}
            for tag,marks in tracks.items():
                a,b = api["SCHEDULE"][tag[:3]][:2]
                start = (NS*(2*a+b)+2)//3
                stop = b*NS
                offset = api["ORIGINS"][tag]*NS + shift*MS
                streams[tag] = list(issue([x+offset for x in times[tag]],start,stop,tenths*100*MS))
                other = tag[:3]+("a" if tag.endswith("b") else "b")
                partners = [(m.start*MS,m.end*MS) for m in tracks[other]
                            if m.label=="RC" and m.end*MS<=stop]
                targets[tag] = []
                for m in marks:
                    lo,hi = m.start*MS,m.end*MS
                    if m.label=="RC" and start<=lo and hi+10*NS<=stop:
                        partner = next((t for s,t in partners if s<hi<t),None)
                        targets[tag].append((lo,hi,partner))
            band = preference(v for k,v in streams.items() if not k.startswith(day))
            tags = [day+"a",day+"b"]
            pairs = [evaluate(streams[k],targets[k],band) for k in tags]
            for policy in zip(*pairs):
                for tag,(label,values) in zip(tags,policy):
                    print("score",shift,tag,label,*(f"{float(v):.6f}" for v in values))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
