"""Count comparable timed intervals without inspecting endpoint agreement."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
import sys


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def sessions(path, stamps, counts):
    rows = dict(enumerate(read(path), 1))
    by_day, clocks = defaultdict(set), defaultdict(list)
    for i, row in rows.items():
        by_day[row["date"]].add(i)
    for r in read(stamps):
        clocks[r["time"][:10]].append(r)
    for day, marks in sorted(clocks.items()):
        counts["clock_days"] += 1
        if day >= "2013" or any(r["gaps"] == "doubled" or r["step_s"] != "1"
                                or r["note"] == "year differs" for r in marks):
            continue
        counts["screened_days"] += 1
        if (len(marks) != len(by_day[day]) or
                {int(r["row"]) for r in marks} != by_day[day] or
                any(rows[int(r["row"])]["coda_number"] != r["coda_number"] for r in marks)):
            continue
        counts["complete_days"] += 1
        kept = []
        for r in sorted(marks, key=lambda x: x["time"]):
            s = rows[int(r["row"])]
            dt = datetime.fromisoformat(r["time"])
            t = dt.hour*3600 + dt.minute*60 + dt.second
            n = int(s["nclicks"])
            gaps = tuple(float(s[f"ICI{k}"]) for k in range(1, 31))
            if n >= 4 and any(t-u <= 2 and n == m and all(abs(a-b) <= .001 for a,b in zip(gaps,g))
                              for u, _, m, g in kept[-30:]):
                continue
            kept.append((t, s["coda_type"], n, gaps))
        seq = []
        for t, typ, _, _ in kept:
            if seq and t-seq[-1][0] > 300:
                yield day, seq
                seq = []
            seq.append((t, typ))
        if seq:
            yield day, seq


def match(seq, counts):
    bins = defaultdict(lambda: ([], []))
    freq = Counter(t for t, _ in seq)
    for i, (t, typ) in enumerate(seq):
        if typ == "#N/A":
            continue
        prior = [k for u,k in seq[:i] if t-30 <= u < t]
        share = prior.count(typ)/max(1, len(prior)-prior.count("#N/A"))
        for mid in (0, 1):
            j = i+1+mid
            if j >= len(seq):
                continue
            wait = seq[j][0]-t
            if 3 <= wait <= 10 and seq[j][1] != "#N/A" and all(
                    freq[u] == 1 for u,_ in seq[i:j+1]):
                counts[f"eligible_{mid}"] += 1
                bins[typ,wait][mid].append((t,len(prior),share,i,j))
    for (typ, wait), (near, far) in bins.items():
        choices = []
        counts["exact_capacity"] += min(len(near),len(far))
        for a in near:
            for b in far:
                dc, ds = abs(a[1]-b[1]), abs(a[2]-b[2])
                if dc <= 2 and ds <= .20:
                    choices.append((dc,ds,a,b))
        used = set()
        for _, _, a, b in sorted(choices, key=lambda z:(z[0],z[1],z[2][0],z[3][0])):
            if a not in used and b not in used:
                used.update((a,b))
                yield typ,wait,a,b


if __name__ == "__main__":
    counts, dates = Counter(), Counter()
    for day, seq in sessions(*sys.argv[1:], counts):
        for pair in match(seq, counts):
            dates[day] += 1
    print(dict(counts))
    print("matches days years", sum(dates.values()),len(dates),len({d[:4] for d in dates}))
    for d in sorted(dates):
        print(d, dates[d])
