"""Rebuild by intersecting a B search interval with candidate A starts."""
import csv
import gzip
from collections import defaultdict
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean


def intervals():
    marks = defaultdict(lambda: defaultdict(int))
    file = Path(__file__).resolve().parents[1]/"dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
    with gzip.open(file, "rt") as f:
        for r in csv.DictReader(f):
            try:
                x = round(1000 * float(r["GMTtime"]))
                y = round(1000 * float(r["duration"])) + x
            except (ValueError, OverflowError):
                continue
            if y>x:
                key = r["ind"], r["label"]
                marks[key][x] += 1
                marks[key][y] -= 1
    result = defaultdict(list)
    for key, changes in marks.items():
        level = 0
        for t, delta in sorted(changes.items()):
            if not level:
                start = t
            level += delta
            if not level:
                result[key].append((start, t))
        assert level==0
    return result


def search_time(series, end):
    return sum(max(0, min(end, stop) - max(end-300000, start))
               for start, stop in series)/60000


def rebuild():
    source = intervals()
    for group, names in enumerate(["05 199a 199b 199c", "17 182a 182b", "17 186a 186b",
                                    "19 241a 241b", "19 244a 245a", "19 255b 255c", "19 259a 259b"]):
        yr, *codes = names.split()
        for j, b in enumerate(codes):
            a = codes[j-1]
            az, ar, bz, br = (source[f"sw{yr}_{k}", field] for k in (a, b) for field in ("BUZZ", "RC"))
            earliest = max(min(az[0][0], ar[0][0]), min(bz[0][0], br[0][0]))+300000
            end = max(bz[-1][1], br[-1][1])-30000
            for start, stop in br:
                for i, (s, e) in enumerate(az):
                    t = s+3000
                    if not (max(start+5000, earliest)<=t<=min(e, stop, end)) or i<3:
                        continue
                    four = [on for on, _ in az[i-3:i+1]]
                    g = [(x-y)/1000 for x, y in zip(four[1:], four)]
                    if any(not 5<=v<=180 for v in g) or g[1]==g[2]:
                        continue
                    previous = [(p, q) for p, q in bz if p<t]
                    if len(previous)<3 or previous[-1][0]<t-300000 or previous[-1][1]>t-10000:
                        continue
                    if any(abs(u-p)<=1000 for p, q in previous for u in four):
                        continue
                    times = [p for p, q in previous]
                    x = list(map(log2, [(t-start)/1000, (t-times[-1])/1000,
                                        (times[-2]-times[-3])/1000, (times[-1]-times[-2])/1000]))
                    x += [sum(p>=t-300000 for p in times), search_time(br, t)]
                    x += [log2(v) for v in [g[0], *sorted(g[1:])]] + [search_time(ar, t)]
                    outcome = min([30000]+[p-t for p, q in bz if p>=t])
                    flag, old = int(g[1]>g[2]), int(g[0]>g[1])
                    yield (group, b, t), x, flag, old, outcome/1000, f"{a}/{b}/{t}/{flag}/{old}/{outcome}"


def main():
    allrows = list(rebuild())
    print("Decision digest", sha256("\n".join(sorted(r[-1] for r in allrows)).encode()).hexdigest())
    scores = defaultdict(list)
    for key, x, flag, old, y, stamp in allrows:
        train = [r for r in allrows if r[0][0]!=key[0]]

        def pick(degree):
            def rank(row):
                return sum(abs(a-b) for a, b in zip(x[:degree], row[1])), row[0]
            return sorted(train, key=rank)[:25]

        own, joint = pick(6), pick(10)
        m = mean(r[4] for r in joint)
        u = 2*(mean(r[2] for r in joint)-flag)
        v = 2*(mean(r[3] for r in joint)-old)
        estimates = [mean(r[4] for r in own), m, m+u, m-u, m+v]
        scores[key[0]].append([(min(30, max(0, p))-y)**2 for p in estimates])
    print("Group n own joint ordered mirror older")
    groupmeans = []
    for group, values in scores.items():
        groupmeans.append(list(map(mean, zip(*values))))
        print(group, len(values), *[f"{v:.6f}" for v in groupmeans[-1]])
    print("Mean", *[f"{mean(v):.6f}" for v in zip(*groupmeans)])


if __name__ == "__main__":
    main()
