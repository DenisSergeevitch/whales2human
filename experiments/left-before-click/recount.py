"""Second program, no code shared with left_before_click.py: plain loops. recount.py clall.txt S06"""
import csv
import glob
import sys

import scipy.io

CLOCK = [("14_119", {"a": 0, "b": 1870.17}), ("15_061", {"b": 0, "c": 3833.84}), ("15_078", {"a": 0, "b": 1224.22, "c": 2466.84}),
         ("15_078", {"c": 2466.84, "d": 3053.39}), ("15_090", {"a": 0, "b": 1449.72}), ("15_091", {"a": 0, "b": 2011.47})]
clicks = {}
with open(sys.argv[1]) as f:
    for r in list(csv.reader(f, delimiter=" ", skipinitialspace=True))[1:]:
        if r[2][2:8] in dict(CLOCK):
            clicks.setdefault(r[2][2:], set()).add(float(r[1]))


def onsets(t):
    """First clicks after 300 silent seconds with at least 10 clicks in the 60 s that follow."""
    return [x for i, x in enumerate(t) if (i == 0 or x - t[i - 1] > 300) and i + 9 < len(t) and t[i + 9] < x + 60]


total = early = 0
for day, tags in CLOCK:
    names = sorted(tags)
    for one in range(len(names)):
        for two in range(one + 1, len(names)):
            lists = {}
            for n in (names[one], names[two]):
                t = sorted(clicks[day + n])
                if day + n == "15_078c":        # its clock skips at 16,346 s: with a and b before, with d after
                    t = [x for x in t if (x >= 16376 if "d" in tags else x <= 16316)]
                lists[n] = [x + tags[n] for x in t]
            begin = max(t[0] for t in lists.values())
            marks = sorted((x, n) for n, t in lists.items() for x in onsets(t))
            taken = None
            for (t0, x), (t1, y) in zip(marks, marks[1:]):
                if x == y or t1 - t0 > 600 or (t0, x) == taken or t0 - 300 < begin or any(t0 - 300 <= c < t0 - 3 for c in lists[y]):
                    continue
                taken = (t1, y)
                found = glob.glob(f"{sys.argv[2]}/sw{day}{y}prh*.mat")
                if not found:
                    continue
                m = scipy.io.loadmat(found[0])
                fs, p = float(m["fs"][0][0]), m["p"].flatten()
                i = int((t1 - tags[y]) * fs)
                while p[i] >= 10:
                    i -= 1
                total += 1
                early += i / fs + tags[y] < t0
print(f"{total} joint starts with pressure, second whale gone before the first click in {early}")


def leaves(day, n):
    """Times the whale was last above 10 m before it passed 200 m."""
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[2]}/sw{day}{n}prh*.mat")[0])
    fs, out, last, deep = float(m["fs"][0][0]), [], None, False
    for i, z in enumerate(m["p"].flatten().tolist()):
        if z < 10:
            last, deep = i, False
        elif z >= 200 and not deep and last is not None:
            out.append(last / fs)
            deep = True
    return out


for limit in (10, 60):
    count = 0
    for day, tags in CLOCK:
        if "d" in tags:
            continue
        gone = {n: [x + tags[n] for x in leaves(day, n) if day + n != "15_078c" or x <= 16316] for n in tags}
        names = sorted(tags)
        count += sum(abs(u - v) < limit for i, a in enumerate(names) for b in names[i + 1:] for u in gone[a] for v in gone[b])
    print(f"pairs of departures within {limit} s of each other: {count}")
