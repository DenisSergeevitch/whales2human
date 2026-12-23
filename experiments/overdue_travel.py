"""T02. Can a near-beat mark reach the other tag before a double interval?"""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import file_digest
import math
from pathlib import Path

S = 10**9
PINS = {
    "S429C/clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "S299R/Supplement_data.csv": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
}
# Origin UTC seconds after midnight of the first day, as in T-119 and #385.
START = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
COVER = {"182": (62236, 108052), "186": (83338, 128792)}
ALT = {"182": 1001, "186": 21902}


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(name)
    return path


def clicks(root):
    keep = {f'"sw17_{k}"'.encode(): k for k in START}
    data = {k: {} for k in START}
    duplicates = Counter()
    with checked(root, "S429C/clall.txt").open("rb") as stream:
        next(stream)
        for line in stream:
            key, sec, tag, depth = line.split()
            if tag not in keep:
                continue
            k = keep[tag]
            u = round(float(sec)*S)
            if u in data[k]:
                duplicates[k] += 1
            else:
                data[k][u] = int(key.strip(b'"')), depth != b"NA" and math.isfinite(float(depth))
    print("duplicate times removed", dict(duplicates))
    return data


def positions(root):
    tables = defaultdict(lambda: defaultdict(list))
    with checked(root, "S299R/Supplement_data.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            k = r["ind"].removeprefix("sw17_")
            if k not in START or r["label"] not in ("BUZZ", "RC"):
                continue
            u = round(float(r["sfromtot"])*S)
            base = datetime(2017, 7, 1 if k.startswith("182") else 5)
            if (datetime.fromisoformat(r["GMTtime"])-base).total_seconds() != START[k]+u//S:
                raise ValueError("unexpected UTC origin")
            xyz = tuple(float(r[x]) if r[x] not in ("NA", "") else math.nan
                        for x in ("Lat_whale", "Lon_whale", "depth_first"))
            for positive in (False, True):
                if not positive or float(r["duration"]) > 0:
                    tables[k, positive][u].append((xyz, r["label"]))
    return {key: (sorted(table), table) for key, table in tables.items()}


def period(t, i):
    if i < 5:
        return 0
    g = sorted(t[j]-t[j-1] for j in range(i-4, i+1))
    p = g[2]
    if S//4 <= g[0] and g[4] <= 3*S//2 and 5*max(p-g[0], g[4]-p) <= p:
        return p
    return 0


def shared(a, b, t):
    # Only completed five-mark runs, even if one stream continues past t.
    for x in range(bisect_left(a, t-30*S), bisect_right(a, t)-4):
        lo = bisect_left(b, max(a[x]-5*S, t-30*S))
        hi = min(bisect_right(b, a[x]+5*S), bisect_right(b, t)-4)
        for y in range(lo, hi):
            if all(abs((a[x+j]-a[x+j-1])-(b[y+j]-b[y+j-1])) <= 2_000_000
                   for j in range(1, 5)):
                return True
    return False


def decisions(data, origin, caller, recipient):
    """Reconstruct #832 on sorted distinct times. No model is fit."""
    def stream(k):
        return [u+origin[k] for u in sorted(data[k])]

    a, b = stream(caller), stream(recipient)
    log = Counter()
    for i, t in enumerate(b):
        p = period(b, i)
        if not p:
            log["irregular"] += 1
        elif i+1 == len(b):
            log["terminal"] += 1
        elif 5*(b[i+1]-t) <= 8*p:
            log["not late"] += 1
        else:
            j = bisect_right(a, t)-1
            q = period(a, j)
            if not q or 2*(t-a[j]) > 3*q:
                log["no A history"] += 1
            elif not all(data[k][seq[n]-origin[k]][1]
                         for k, seq, end in [(caller, a, j), (recipient, b, i)]
                         for n in (end-5, end)):
                log["depth"] += 1
            elif 5*(a[-1]-t+S//10) < 8*p:
                log["coverage"] += 1
            elif shared(a, b, t):
                log["shared"] += 1
            else:
                log["kept"] += 1
                cue = bisect_left(a, t+(4*p+4)//5) < bisect_right(a, t+6*p//5)
                hit = 9*p <= 5*(b[i+1]-t) <= 11*p
                yield data[recipient][t-origin[recipient]][0], t, p/S, cue, hit
    print("B", recipient, "of", len(b), dict(log))


def anchor(tables, k, local, positive):
    times, table = tables[k, positive]
    i = bisect_right(times, local)-1
    if i < 0 or local-times[i] > 300*S:
        return None
    points = table[times[i]]
    pos = points[0][0]
    if not all(map(math.isfinite, pos)) or any(x != pos for x, _ in points):
        return None
    return pos, (local-times[i])/S, all(label == "RC" for _, label in points)


def chord(a, b):
    x, y, z = a
    u, v, w = b
    rad = math.radians
    h = (math.sin(rad(x-u)/2)**2 +
         math.cos(rad(x))*math.cos(rad(u))*math.sin(rad(y-v)/2)**2)
    return math.sqrt((z-w)**2+4*(6371000-z)*(6371000-w)*h)


def spare(d, ages, p, deadline=2.2, error=1000, slack=2, speed=1600):
    """Positive metres still to cover after allowing motion on both sides."""
    motion = 10*(ages+(1.2+deadline)*p+2*slack)
    return d-2*error-motion-speed*((deadline-.8)*p+slack)


def margins(tables, origin, k, other, t, p):
    def get(positive):
        return [anchor(tables, tag, t-origin[tag], positive) for tag in (k, other)]

    out = {}
    a, b = get(False)
    if a and b:
        d, ages = chord(a[0], b[0]), a[1]+b[1]
        out["primary"] = spare(d, ages, p)
        out["issue"] = spare(d, ages, p, deadline=1.6)
        out["1500"] = spare(d, ages, p, slack=0, error=0, speed=1500)
        out["5km"] = spare(d, ages, p, error=5000)
        out["10km"] = spare(d, ages, p, error=10000)
        out["10s"] = spare(d, ages, p, slack=10)
        if max(a[1], b[1]) <= 60:
            out["60s"] = out["primary"]
        if a[2] and b[2]:
            out["RC"] = out["primary"]
    a, b = get(True)
    lo, hi = COVER[k[:3]]
    if a and b and lo <= t/S and t/S+2.2*p <= hi:
        out["coverage"] = spare(chord(a[0], b[0]), a[1]+b[1], p)
    return out


def exact(tables, origin, data, a, b, key, t, p):
    """Post-score necessary conditions on flagged doubles, never forecast inputs."""
    def near(k):
        times, table = tables[k, False]
        center = t-origin[k]
        return sorted({((u-center)/S, pt) for u in times if abs(u-center) <= 300*S
                       for pt, _ in table[u] if all(map(math.isfinite, pt))})

    def consistent(points):
        return all(chord(x, y) <= 2000+10*(abs(u-v)+2)
                   for i, (u, x) in enumerate(points) for v, y in points[:i])

    tick = round(p*S)
    marks = [(s+origin[a]-t)/S for s in data[a]
             if 4*tick <= 5*(s+origin[a]-t) <= 6*tick]
    end = (min(s for s in data[b] if s > t-origin[b])+origin[b]-t)/S

    def margin(left, right):
        if not left or not right:
            return "missing"
        if not consistent(left) or not consistent(right):
            return "inconsistent"
        return round(min(max(chord(x, y)-2000-10*(abs(e-u)+abs(end-v)+4)
                             -1600*(end-e+2)
                             for u, x in left for v, y in right) for e in marks), 6)

    def previous(k):
        pos = anchor(tables, k, t-origin[k], False)
        return [] if pos is None else [(-pos[1], pos[0])]

    left, right = near(a), near(b)
    print("double", b, key, "marks", len(marks), "positions", len(left), len(right),
          "prior", margin(previous(a), previous(b)), "all", margin(left, right))


def report(label, rows):
    print(label, "n", len(rows), "hits", sum(h for _, h, _ in rows), end=" ")
    for name in ("primary", "issue", "1500", "5km", "10km", "10s", "60s", "RC", "coverage"):
        margins = [m[name] for _, _, m in rows if name in m]
        print(name, f"{sum(v > 0 for v in margins)}/{len(rows)-len(margins)}", end=" ")
    print()
    ranked = sorted((m["primary"], row) for row, _, m in rows if "primary" in m)
    if ranked:
        d, row = ranked[0]
        print("closest row", row, "spare m", round(d, 3))
        excluded = [(v, k) for v, k in ranked if v > 0]
        if excluded:
            d, row = excluded[0]
            print("least extra slack row", row, "seconds", round(d/1620, 6))


def main(root, details):
    data, tables = clicks(root), positions(root)
    print("Each pair of counts gives excluded / unknown out of n.")
    for alt in (False, True):
        origin = {k: (START[k[:3]+"a"]+ALT[k[:3]] if alt and k.endswith("b") else t)*S
                  for k, t in START.items()}
        for day, target in [("182", (143, 11)), ("186", (158, 9))]:
            print("alternate" if alt else "recording", day)
            yes, no, thin = [], [], []
            for left, right in ("ab", "ba"):
                a, b = day+left, day+right
                flags, last = [], -60*S
                for key, t, p, cue, hit in decisions(data, origin, a, b):
                    m = margins(tables, origin, a, b, t, p)
                    row = key, hit, m
                    if cue and hit and not alt:
                        exact(tables, origin, data, a, b, key, t, p)
                    if details:
                        print("case", int(alt), b, key, int(cue), int(hit), m)
                    if cue:
                        flags.append(row)
                        if t-last >= 60*S:
                            thin.append(row)
                            last = t
                    else:
                        no.append(row)
                report("flag B "+b, flags)
                yes.extend(flags)
            if not alt and (len(yes+no), sum(h for _, h, _ in yes+no)) != target:
                raise ValueError("check #832 reconstruction")
            report("flagged", yes)
            report("flagged doubles", [r for r in yes if r[1]])
            report("spaced", thin)
            report("unflagged", no)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.data, args.details)
