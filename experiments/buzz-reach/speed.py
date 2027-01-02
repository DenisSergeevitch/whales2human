"""Added after the main scores. Exhaust the flag changes in the speed interval."""
from fractions import Fraction
from pathlib import Path
import runpy
import sys
from statistics import mean

model = runpy.run_path(Path(__file__).with_name("score.py"))
original = model["parent"]


def changes(issues):
    limits = {Fraction(1400),Fraction(1600)}
    for rows in issues.values():
        for _, dur, ages in rows:
            # delay = round(dur/speed). At integer d the cut is d - 1/2.
            for age in ages:
                for k in (age,age-30000):
                    if k>0:
                        speed = 2*dur/(2*k-1)
                        if 1400 < speed < 1600:
                            limits.add(speed)
    edges = sorted(limits)
    return sorted(limits | {(x+y)/2 for x,y in zip(edges,edges[1:])})


def input_rows(source):
    m,e,positions = source
    data = {}
    for pair in ("182","186","259"):
        for i,j in (("a","b"),("b","a")):
            tags = [pair+i,pair+j]
            a,b = [original["Track"](m[tag],e[tag]) for tag in tags]
            values = []
            for r in original["eligible"](a,b):
                if r.wait is None:
                    continue
                points = [positions[tag][(r.t-tr.first)//60000-1] for tag,tr in zip(tags,(a,b))]
                distance = model["distance"](*points)
                ages = [r.t-end for end in a.ends if 0 < r.t-end <= 30000+distance/1.4+1]
                values.append((r,Fraction.from_float(distance)*1000,ages))
            data[tuple(tags)] = values
    return data


def apply(data,speed):
    outcomes = {}
    for (a,b),rows in data.items():
        past = []
        for r,dur,ages in rows:
            delay = round(dur/speed)
            arrived = any(delay < age <= delay+30000 for age in ages)
            now = r._replace(cues=(r.cues[0],arrived))
            n,k,ps = original["forecast"](now,past)
            past.append(now)
            outcomes[a,b,r.t] = tuple(Fraction(v).limit_denominator(10000) for v in ps)+(int(r.wait<30000),)
    return outcomes


def compare(rows):
    by_day, counts = {}, {}
    for (a,b,t),(p,q,f,y) in rows.items():
        day = a[:3]
        counts[day] = counts.get(day,0)+int(q!=f)
        by_day.setdefault(day,[]).append(((p-y)**2-(f-y)**2, (q-y)**2-(f-y)**2))
    gains = [list(map(mean,zip(*by_day[d]))) for d in sorted(by_day)]
    history, sent = zip(*gains)
    return counts, (mean(history),mean(sent),mean(sent[:2]))


def main(path):
    src = model["load"](path)
    data = input_rows(src)
    grid = changes(data)
    scores = set()
    print("speed_m_s (rounded for display) changed_182 186 259 gain_history emission emission_2017")
    for v in grid:
        rows = apply(data,v)
        count,gains = compare(rows)
        scores.add((*count.values(),*gains))
        print(f"{float(v):.9f}", *count.values(), *(f"{float(z):+.9f}" for z in gains))
    print("boundaries_including_endpoints", (len(grid)+1)//2, "distinct_scores",len(scores),
          "max_changed",max(sum(row[:3]) for row in scores))
    rows = apply(data,Fraction(1500))
    print("drop one changed decision from the score only, gain vs history and emission")
    for key, (p,q,f,y) in rows.items():
        if q!=f:
            a,b,t = key
            g = compare({k:v for k,v in rows.items() if k!=key})[1]
            print(a,b,(t-src[0][b][0][0])//1000,"from_B_origin_s",
                  *(f"{float(z):+.9f}" for z in g[:2]))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
