"""A second count that shares no code with same_depth_again.py. python recount.py DIR"""
import calendar, math, random, statistics, sys, time, zipfile

IDS = ("4400837", "4405841", "4405843", "4405963")
LO, HI = calendar.timegm((2007, 3, 27, 21, 50, 0)), calendar.timegm((2007, 3, 30, 0, 0, 0))
z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip"); day, D, now, first = {}, {i: [] for i in IDS}, {}, {}
with z.open(max(z.namelist(), key=lambda n: z.getinfo(n).file_size)) as f:
    for line in f:
        if b"2007-03-" not in line: continue
        c = line.split(b","); w = c[7].strip(b'"').decode()
        if w not in D: continue
        q = c[2].decode(); d = q[:10]
        if d not in day: day[d] = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        t = day[d] + int(q[11:13]) * 3600 + int(q[14:16]) * 60 + int(q[17:19]); m = -float(c[3]); first.setdefault(w, t)
        if m >= 10: now.setdefault(w, []).append((t, m))
        elif now.get(w):
            s = now.pop(w); top = max(k for _, k in s)
            if top >= 200 and s[0][0] - first[w] > 60 and s[0][0] >= LO and t <= HI:
                D[w].append((s[0][0], t, math.log(statistics.median([k for _, k in s if k >= .8 * top]))))


def match(u, v):
    def o(a, b): return (min(a[1], b[1]) - max(a[0], b[0])) / min(a[1] - a[0], b[1] - b[0])
    for i, a in enumerate(u):
        j = max(range(len(v)), key=lambda k: o(a, v[k]))
        if o(a, v[j]) >= .5 and max(range(len(u)), key=lambda k: o(u[k], v[j])) == i: yield i, j


C = [(x, y, i, j) for n, x in enumerate(IDS) for y in IDS[n + 1:] for i, j in match(D[x], D[y])]


def stat(Z):
    s = 0
    for x, y, i, j in C:
        far = [abs(Z[x][i] - Z[y][k]) for k in (j - 1, j + 1) if 0 <= k < len(Z[y])] + [abs(Z[x][k] - Z[y][j]) for k in (i - 1, i + 1) if 0 <= k < len(Z[x])]
        s += abs(Z[x][i] - Z[y][j]) - sum(far) / len(far)
    return s / len(C)


Z = {w: [k[2] for k in v] for w, v in D.items()}; random.seed(2); real, null = stat(Z), []
for _ in range(2999):
    N = {}
    for w, v in Z.items():
        k = random.randrange(len(v)); N[w] = v[k:] + v[:k]
    null.append(stat(N))
print("dives", {w: len(v) for w, v in D.items()}, "cases", len(C)); print(f"score {real:+.3f}, chance {sum(null) / 2999:+.3f}, p {(1 + sum(n <= real for n in null)) / 3000:.4f}")
