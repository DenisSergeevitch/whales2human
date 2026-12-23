"""A second count that shares no code with together_again.py. python recount.py DIR"""
import bisect, calendar, random, sys, time, zipfile

IDS = ("4400837", "4405841", "4405843", "4405963")
LO, HI = calendar.timegm((2007, 3, 27, 21, 50, 0)), calendar.timegm((2007, 3, 30, 0, 0, 0))
z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip"); day, go, now = {}, {i: [] for i in IDS}, {}
with z.open(max(z.namelist(), key=lambda n: z.getinfo(n).file_size)) as f:
    for line in f:
        if b"2007-03-" not in line and b"2007-04-0" not in line: continue
        c = line.split(b","); w = c[7].strip(b'"').decode()
        if w not in go: continue
        q = c[2].decode(); d = q[:10]
        if d not in day: day[d] = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        t = day[d] + int(q[11:13]) * 3600 + int(q[14:16]) * 60 + int(q[17:19]); m = -float(c[3])
        s = now.setdefault(w, [None, 0, t])                       # start of the dive, greatest depth, first second
        if m >= 10:
            if s[0] is None: s[0], s[1] = t, 0
            s[1] = max(s[1], m)
        elif s[0] is not None:
            if s[1] >= 200 and s[0] - s[2] > 60: go[w].append(s[0])
            s[0] = None


def count(mv):
    n = 0
    for i, x in enumerate(IDS):
        for y in IDS[i + 1:]:
            for a in go[x]:
                if LO <= a < HI:
                    u = a + mv[x] - mv[y]; k = bisect.bisect_left(go[y], u - 60)
                    n += k < len(go[y]) and go[y][k] <= u + 60
    return n


random.seed(4); real = count(dict.fromkeys(IDS, 0)); null = [count({i: random.uniform(-2400, 2400) for i in IDS}) for _ in range(4999)]
print("departures", {i: sum(LO <= a < HI for a in g) for i, g in go.items()})
print(f"{real} joint departures, by chance {sum(null) / 4999:.1f}, p {(1 + sum(n >= real for n in null)) / 5000:.4f}")
