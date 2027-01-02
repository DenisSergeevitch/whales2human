"""Look for alternative detections inside the long intervals, retrospectively."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import math
from pathlib import Path
import runpy
from statistics import median, mean

source = runpy.run_path(Path(__file__).with_name("forecast.py"))
read, folder = source["read"], source["TABLES"]


def nearest(values, t):
    k = bisect_left(values, t)
    return min(values[max(0, k-1):k+1], key=lambda v: (abs(t-v), v))


def fit(marks, peaks):
    delays = []
    for m in marks:
        left, right = bisect_left(peaks, m-80000), bisect_right(peaks, m+80000)
        if left == right:
            return set()
        delays.append([p-m for p in peaks[left:right]])
    tuples = set()
    for start in delays[0]:
        shifts = [nearest(v, start) for v in delays]
        found = tuple(m+d for m, d in zip(marks, shifts))
        if max(shifts)-min(shifts) <= 800 and all(a < b for a, b in zip(found, found[1:])):
            tuples.add(found)
    return tuples


def differences(marks, found):
    return [v-m for m, v in zip(marks, found)]


def inside(peaks, t, radius):
    return peaks[bisect_left(peaks, t-radius):bisect_right(peaks, t+radius)]


def run():
    meta, data = source["tracks"]()
    partners = defaultdict(list)
    for r in read(folder/"partner_timestamps.csv.gz"):
        partners[r["date"], r["buoy"]].append(int(r["c"]))
    for v in partners.values():
        v.sort()
    positions = {(r["date"], r["buoy"], int(r["sec"])): tuple(float(r[k]) for k in "xyz")
                 for r in read(folder/"buoy_tracks.csv.gz")}
    cases = defaultdict(list)
    for day, group in sorted(data.items()):
        for r in source["opportunities"](day, group):
            source["outcomes"](r, group)
            if r["double"]:
                cases[day, r["b"], r["j"]].append(r)
    print("day B t partners: B fit count and [mid early late] at unique fits")
    scores, good, direct = [], [], defaultdict(list)
    for (day, b, j), rows in cases.items():
        group = data[day]
        bs = [p[0] for p in group[b][j-2:j+2]]
        t = bs[2]
        sec = min(239, (t+50000)//100000)
        ref = meta[day]["ref_buoy"]
        mid = (t+bs[3])/2
        contacts = []
        for r in rows:
            a = r['a']
            later = [p[0] for p in group[a][r["i"]+1:] if p[0] > t]
            bits = [int(bool(inside(later, mid+s, 1500))) for s in (0,-6000,6000)]
            direct[day].append(bits)
            if bits[0]:
                aa = [p[0] for p in group[a][r["i"]-2:r["i"]+1]] + [nearest(later, mid)]
                contacts.append((a, aa))
        counts, detail = [], []
        for buoy in meta[day]["other_buoys"]:
            peaks = partners[day, buoy]
            links = fit(bs, peaks)
            detail.append(f"{buoy}={len(links)}")
            if len(links) != 1:
                continue
            bb, = links
            center = (bb[2]+bb[3])/2
            others = [p for p in peaks if p not in bb]
            hits = [inside(others, center+s, 3000) for s in (0,-12000,12000)]
            counts.append([int(bool(h)) for h in hits])
            detail[-1] += "/" + "".join(map(str, counts[-1]))
            for a, aa in contacts:
                ax = fit(aa, peaks)
                if len(ax) != 1 or not hits[0]:
                    detail.append(f"A{a}_fits={len(ax)}")
                    continue
                ac, = ax
                db, da = differences(bs, bb), differences(aa, ac)
                apart = abs(median(db)-median(da))
                distinct = ac[-1] != nearest(hits[0], center)
                bound = math.dist(positions[day, buoy, sec], positions[day, ref, sec])/1474.5+.005
                valid = max(abs(v) for v in db+da)/100000 <= bound
                detail.append(f"A{a}_distinct={distinct}_separation_ms={apart/100:.3f}_travel={valid}")
                if distinct and apart >= 5000:
                    good.append((day,a,b,t,buoy,valid))
        if counts:
            scores.append([mean(col) for col in zip(*counts)])
        print(day, b, t, *detail)
    print("reference A near midpoint day N mid early late")
    for day, rows in direct.items():
        print(day, len(rows), *(sum(v) for v in zip(*rows)))
    print("gaps total usable missing", len(cases), len(scores), len(cases)-len(scores))
    print("other buoy means mid early late", *(f"{mean(v):.7f}" for v in zip(*scores)))
    print("distinct, delay separation >=50 ms, travel check", len(good), good)


if __name__ == "__main__":
    run()
