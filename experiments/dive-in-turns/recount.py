"""A second count that shares no code with dive_in_turns.py. python recount.py DIR
Reads the table line by line, works on exact seconds and intervals instead of a painted grid."""
import sys, io, csv, zipfile, random, calendar, time, glob

IDS = ("4405963", "4405841", "4405843", "4400837")
A, Z = calendar.timegm((2007, 3, 27, 19, 0, 0)), calendar.timegm((2007, 3, 30, 0, 0, 0))


def read(path):
    z = zipfile.ZipFile(path); name = max(z.namelist(), key=lambda n: z.getinfo(n).file_size)
    got = {i: [] for i in IDS}
    days = {}
    with z.open(name) as f:
        for line in f:
            if b"2007-03-" not in line:
                continue
            c = line.decode().split(",")
            w = c[7].strip('"')
            if w in got:
                day, clock = c[2].split(" ")
                if day not in days:
                    days[day] = calendar.timegm(time.strptime(day, "%Y-%m-%d"))
                got[w].append((days[day] + int(clock[:2]) * 3600 + int(clock[3:5]) * 60 + int(clock[6:8]), -float(c[3])))
    return got


def deep(rows):
    out, start, top = [], None, 0
    for k, (t, z) in enumerate(rows):
        if z > 10:
            if start is None:
                start, top, first = t, z, k
            top = max(top, z)
        elif start is not None:
            if top > 100 and first > 0 and start >= A and t <= Z:
                out.append((start, t))
            start = None
    return out


def runs(ds):
    r = [[ds[0]]]
    for x in ds[1:]:
        r[-1].append(x) if x[0] - r[-1][-1][1] <= 1200 else r.append([x])
    return [x for x in r if len(x) > 2]


def meet(p, q):
    """seconds shared by two sorted lists of intervals"""
    i = j = s = 0
    while i < len(p) and j < len(q):
        s += max(0, min(p[i][1], q[j][1]) - max(p[i][0], q[j][0]))
        if p[i][1] < q[j][1]: i += 1
        else: j += 1
    return s


def clip(p, q):
    return [(max(a, c), min(b, d)) for a, b in p for c, d in q if min(b, d) > max(a, c)]


def stat(whales, shifts):
    H, U = [], []
    for bs, ss in zip(whales, shifts):
        h = [(max(A, b[0][0] + s), min(Z, b[-1][1] + s)) for b, s in zip(bs, ss)]
        u = [(x[1] + s, y[0] + s) for b, s in zip(bs, ss) for x, y in zip(b, b[1:])]
        o = sorted(range(len(h)), key=lambda k: h[k]); H.append([h[k] for k in o]); U.append(sorted(u))
    # moved bouts of one whale may touch: join them
    for k, h in enumerate(H):
        j = []
        for a, b in h:
            if j and a <= j[-1][1]: j[-1] = (j[-1][0], max(b, j[-1][1]))
            else: j.append((a, b))
        H[k] = j
    num = tot = 0
    for i in range(len(H)):
        for j in range(i + 1, len(H)):
            both = clip(H[i], H[j]); n = sum(b - a for a, b in both)
            if n:
                a, b = sorted(clip(U[i], both)), sorted(clip(U[j], both))
                num += meet(a, b) - sum(y - x for x, y in a) * sum(y - x for x, y in b) / n; tot += n
    return 60 * num / tot


g = read(sys.argv[1] + "/accessory.csv.zip")
W = [runs(deep(g[i])) for i in IDS]
print("bouts", [len(w) for w in W], "dives", [sum(map(len, w)) for w in W])
real = stat(W, [[0] * len(w) for w in W]); random.seed(11)
null = [stat(W, [[random.uniform(-2400, 2400) for _ in w] for w in W]) for _ in range(1999)]
lo, hi = (1 + sum(x <= real for x in null)) / 2000, (1 + sum(x >= real for x in null)) / 2000
print(f"score {real:+.2f}, chance {sum(null) / len(null):+.2f}, p two-sided {min(1, 2 * min(lo, hi)):.4f}")
