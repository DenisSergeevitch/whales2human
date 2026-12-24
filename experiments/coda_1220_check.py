"""T-1220. Independent generation, convolutions, thresholds and recount.
Use the main script only to verify the original files and extract inputs.
"""
from collections import Counter
from pathlib import Path
import runpy
import sys

import numpy as np


def generate(history, three, native, t, delay, drift, side):
    a,b,c = three
    def place(sig, offset):
        return np.pad(sig, (offset, 1920-offset-48))

    peaks = []
    for z, k in zip(history, (3,2,1)):
        trial = z + native + place(-9*a, 72+delay-k*drift)
        response = np.convolve(trial, a[::-1], mode="valid")
        peaks.append(60+np.argmin(response[132:793]))
    held = int(np.median(peaks))
    base = history[-1] + place(7*b, t + side*delay)
    echo = place(-9*a, t+delay)
    direct = place(6*a, t)
    other = place(9*c, t+delay)
    # Null, planted echo, replaced null, planted direct plus replacement.
    xx = (base, base+direct+echo, base+other, base+other+direct)
    raw = np.array([np.convolve(z, a[::-1], mode="valid") for z in xx])
    starts = np.arange(72,1008)
    m = raw[:, starts]
    def paired(k):
        return (2*m - 3*raw[:, starts+k])/np.sqrt(13)
    return np.stack((m, paired(held), paired(delay)), axis=1)


def date_samples(pool, random):
    records = []
    for key in sorted(pool):
        groups = pool[key][1]
        if groups is None:
            continue
        sources = [a for k,(a,_) in sorted(pool.items()) if k != key and a is not None]
        shifts = [60,240,480,720]*24
        drift = ([0]*4+[-12,-12,12,12])*12
        sides = ([0]*8+[1]*8)*6
        times = random.integers(72,1008,len(groups))
        for j,(z,t,delay,s,b) in enumerate(zip(groups, times, shifts, drift, sides)):
            three = (sources*34)[j:j+3]
            xx = generate(z, three, np.pad(6*three[0], (72,1800)), t, delay, s, b)
            records.append((t,delay,s,xx))
    return records


def check(data, other):
    for train in [other, data]:
        null = np.array([v[-1][0].max(axis=-1) for v in train])
        # Partition in decreasing order.
        k = len(null)//20
        cut = -np.partition(-null, k, axis=0)[k]
        done = Counter()
        drift = Counter()
        for t,lag,step,values in data:
            for state,m in enumerate(values):
                keep = m>cut[:,None]
                best = np.argmax(m, axis=-1)
                pred = [best[0], np.argmax(keep[0]), best[1], best[2]]
                valid = keep.any(axis=-1)[[0,0,1,2]]
                for col,(p,good) in enumerate(zip(pred,valid)):
                    if state%2==0:
                        done[state,col] += int(good)
                        continue
                    if good and abs(72+p-t)<=15:
                        done[state,col] += 1
                        if state==1:
                            drift[step!=0,col] += 1
        print("local" if train is data else "transfer", len(data))
        for i,name in enumerate(["alarms","hits","C alarms","C hits"]):
            print(name, [done[i,j] for j in range(4)])
        for d in (False,True):
            print("drift", int(d), [drift[d,j] for j in range(4)])


if __name__=="__main__":
    folder = Path(__file__).parent
    main = folder/"coda_1220.py"
    functions = runpy.run_path(str(main if main.exists() else folder/"main.py"))
    inputs = Path(sys.argv[2]) if len(sys.argv)>2 else folder
    groups = {"sw140":{}, "sw143":{}}
    for key,x,t in functions["source"](Path(sys.argv[1]), inputs):
        groups[key[:5]][key] = functions["donor"](x,t), functions["blocks"](x,t,Counter())
    rng = np.random.default_rng(121815)
    early, late = [date_samples(g,rng) for g in groups.values()]
    check(early,late)
    check(late,early)
