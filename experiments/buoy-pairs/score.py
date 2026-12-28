"""Rebuild the S09 short pairs and bound their number of emissions."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import io
from itertools import combinations
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bound import C, F, count, durations, interval

PINS = {
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "zero-clicks": "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b",
    "zero-buoys": "e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711",
}
BUOYS = "ABCD"
SETTINGS = {
    "primary": {},
    "e3": {"error": F(3,1000)},
    "r1": {"radius": 1},
    "r5": {"radius": 5},
    "v20": {"speed": 20},
    "joint": {"error": F(3,1000), "radius": 5, "speed": 20},
}


@dataclass
class Pair:
    group: tuple
    lines: tuple
    tracks: tuple
    gaps: dict
    positions: dict
    age: F
    arrivals_us: tuple

    def passes(self, buoy):
        return abs(self.gaps[buoy]) <= 2*self.positions[buoy][2]/C + F(2,1000)

    def reference(self):
        return self.passes(self.group[-1])


def rows(suffix):
    path = Path(__file__).resolve().parents[1] / f"s09-3of4-pace-{suffix}.tsv"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != PINS[suffix]:
        raise ValueError(path)
    return csv.DictReader(io.StringIO(raw.decode("utf8")), delimiter="\t")


def inputs():
    stations, marks = defaultdict(list), defaultdict(list)
    n = Counter()
    for prefix in ("", "zero-"):
        def key(row):
            return (prefix or "ordinary", row["wave"], row["date"], row["file"],
                    row["seg_start"], row["ref"])

        for row in rows(prefix+"buoys"):
            xyz = {i:(F(row[i+"_x"]), F(row[i+"_y"]), abs(F(row[i+"_z"]))) for i in BUOYS}
            stations[key(row)].append((F(row["t0_rel"]),xyz))
            n["geometries"] += 1
        for line,row in enumerate(rows(prefix+"clicks"), 2):
            n["rows"] += 1
            if row["is_3of4"] != "0" or not all(row[f"tau_{i}_ms"] for i in BUOYS):
                n["incomplete"] += 1
                continue
            t = Decimal(row["t_rel_s"])*10**6
            us = {i:round(t + Decimal(row[f"tau_{i}_ms"])*1000) for i in BUOYS}
            marks[key(row)].append((us[row["ref"]], line, row["tid"], us))
    pairs = []
    for group, rows_in_group in marks.items():
        ordered = sorted(rows_in_group)
        times = stations[group]
        for start,(ta, a, left, first) in enumerate(ordered):
            for j in range(start+1,len(ordered)):
                tb,b,right,last = ordered[j]
                if tb-ta > 40000:
                    break
                if tb == ta:
                    n["ties"] += 1
                elif not times:
                    n["missing"] += 1
                else:
                    t = F(ta,10**6)
                    when,loc = min(times, key=lambda x: abs(x[0]-t))
                    gaps = {i:F(last[i]-first[i],10**6) for i in BUOYS}
                    pairs.append(Pair(group, (a,b), (left,right), gaps, loc, abs(t-when),
                                      (first,last)))
    pairs.sort(key=lambda p: (p.group[0], p.lines))
    return pairs, stations, n


def signed(pair, sign):
    return all(-F(2,1000) <= sign*g <= 2*pair.positions[i][2]/C + F(2,1000)
               for i,g in pair.gaps.items())


def disjoint(pairs):
    seen = set()
    for j,p in enumerate(pairs):
        keys = {(p.group[0],line) for line in p.lines}
        if seen.isdisjoint(keys):
            yield j
            seen.update(keys)


def counts(numbers):
    freq = Counter(numbers)
    return " ".join(str(freq[n]) for n in range(1,6))


def report(pairs, detailed=False):
    print("subset", len(pairs), "bounds 1 2 3 4 5")
    results = [count(p.gaps, p.positions) for p in pairs]
    sizes = [x[0] for x in results]
    print("primary", counts(sizes))
    print("positive durations x emission bound",
          sorted(Counter((durations(x[1].values()),x[0]) for x in results).items()))
    if detailed:
        print("unordered tracks by segment", len({(p.group,frozenset(p.tracks)) for p in pairs}),
              "same ID", sum(a == b for a,b in (p.tracks for p in pairs)))
        for label,opt in SETTINGS.items():
            if label != "primary":
                print(label, counts(count(p.gaps,p.positions,**opt)[0] for p in pairs))
        print("nonoverlapping rows", counts(sizes[j] for j in disjoint(pairs)))
    reduced = []
    for p in pairs:
        reduced.append(min(count({i:g for i,g in p.gaps.items() if i != drop},
                                 p.positions)[0] for drop in BUOYS))
    print("any one buoy dropped", counts(reduced))
    total = sum(k >= 3 for k in sizes)
    print("at least three", total, "/", len(sizes))
    for day in sorted({p.group[2] for p in pairs}):
        cells = [k for p,k in zip(pairs,sizes) if p.group[2] == day]
        print(day, len(cells), counts(cells), "omit",
              total-sum(k>=3 for k in cells), "/",len(sizes)-len(cells))
    if "--details" not in sys.argv:
        return
    hard = sizes.index(max(sizes))
    for j,(size,limits,times,z) in enumerate(results):
        if j != hard and not (detailed and z):
            continue
        p = pairs[j]
        print(p.group[0], p.lines, p.group[2], p.tracks, "ref",p.group[-1],
              "age s",float(p.age), "bound",size)
        print("signed gaps ms", *(float(p.gaps[i]*1000) for i in BUOYS))
        if z:
            print("depth limits m", z[2], float(z[0]), z[3], float(z[1]))
        else:
            print("duration ms", [(float(a*1000),float(b*1000)) for a,b in limits.values()])
            print("times ms", *(float(t*1000) for t in times))


def plants(stations, extra=None):
    def gap(t):
        return F(round(t*10**6),10**6)

    n = Counter()
    for group, geometries in stations.items():
        ref = group[-1]
        for _,xyz in geometries:
            pos = {i:tuple(map(float,r)) for i,r in xyz.items()}
            x,y,_ = pos[ref]
            first, second = (x,y,500.), (x+.25,y,500.)
            def travel(source, station, mirrored=False):
                u,v,h = pos[station]
                return dist(source, (u,v,-h if mirrored else h))/float(C)

            returns = {i:travel(first,i,True)-travel(first,i) for i in BUOYS}
            if not .025 <= returns[ref] <= .040:
                continue
            n["selected"] += 1
            true = {i:gap(t) for i,t in returns.items()}
            if count(true,xyz)[0] != 1:
                raise ValueError("true image lost")
            spliced = {i:true[ref] if i == ref else F(0) for i in BUOYS}
            n["splice passes"] += count(spliced,xyz)[0] == 1
            observed = {}
            for i in BUOYS:
                rays = [travel(first,i), travel(first,i,True),
                        .025+travel(second,i), .025+travel(second,i,True)]
                for a,b in combinations(range(4),2):
                    dt = F(25,1000) if a//2 != b//2 else 0
                    lo,hi = interval(gap(rays[b]-rays[a]),xyz[i][2])
                    if not lo <= dt <= hi:
                        raise ValueError("real emission spacing lost")
                    n["local"] += 1
                observed[i] = gap(rays[3]-rays[0] if i in "AC" else rays[2]-rays[1])
            moving = count(observed,xyz)[0]
            if moving > 2:
                raise ValueError("moving control lost")
            if extra is not None:
                extra(observed,xyz)
            n[f"moving {moving}"] += 1
            far = max(BUOYS, key=lambda i:dist(pos[i][:2],(x,y)))
            other = (*pos[far][:2],500.)
            origin = .025 + travel(first,ref)-travel(other,ref)
            mixed = {i:gap(origin+travel(other,i)-travel(first,i)) for i in BUOYS}
            n[f"two sources {count(mixed,xyz)[0]}"] += 1
    print("controls", sorted(n.items()))
    if n["selected"] != 166:
        raise ValueError("control mismatch")


if __name__ == "__main__":
    pairs, stations, n = inputs()
    panel = [p for p in pairs if p.reference()]
    local = [p for p in panel if signed(p,1) or signed(p,-1)]
    print(n, "covered", len(pairs), "reference", len(panel), "signed local", len(local))
    if (n["rows"], n["incomplete"], n["missing"], n["geometries"],
        len(pairs), len(panel), len(local)) != (15301,1786,13,277,336,108,3):
        raise ValueError("changed parent counts")
    plants(stations)
    report(panel, True)
    report(pairs)
