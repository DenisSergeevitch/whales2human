"""A second count that shares no code with dive_memory_again.py. python recount.py DIR
Uses Spearman-like products on average ranks (ties shared, not broken at random)."""
import calendar, random, statistics, sys, time, zipfile

z = zipfile.ZipFile(sys.argv[1] + "/accessory.csv.zip"); day, D, now, first = {}, {}, {}, {}
with z.open(max(z.namelist(), key=lambda n: z.getinfo(n).file_size)) as f:
    next(f)
    for line in f:
        c = line.split(b","); w = c[7]; q = c[2].decode(); d = q[:10]
        if d not in day: day[d] = calendar.timegm(time.strptime(d, "%Y-%m-%d"))
        t = day[d] + int(q[11:13]) * 3600 + int(q[14:16]) * 60 + int(q[17:19]); m = -float(c[3]); first.setdefault(w, t)
        if m >= 10: now.setdefault(w, []).append((t, m))
        elif now.get(w):
            s = now.pop(w); top = max(k for _, k in s)
            if top >= 200 and s[0][0] - first[w] > 60: D.setdefault(w, []).append((s[0][0], t, statistics.median([k for _, k in s if k >= .8 * top])))


def rank(x):
    r = [sum(b < a for b in x) + (sum(b == a for b in x) - 1) / 2 for a in x]; m = statistics.fmean(r); s = statistics.pstdev(r)
    return [(a - m) / s for a in r]


random.seed(3)
for name, g in (("pause", lambda p, a: a[0] - p[1]), ("depth", lambda p, a: a[2]), ("length", lambda p, a: a[1] - a[0])):
    W = []
    for v in D.values():
        x = [g(p, a) for p, a in zip(v, v[1:])]
        k = [rank(x[i:i + 10]) for i in range(0, len(x) - 9, 10)]
        if k: W.append(k)
    f = lambda W: statistics.fmean(statistics.fmean(sum(a * b for a, b in zip(r, r[1:])) / 9 for r in k) for k in W)
    real = f(W); null = [f([[random.sample(r, 10) for r in k] for k in W]) for _ in range(999)]
    print(f"{name:7s} {len(W)} whales, neighbours {real:+.3f}, random order {statistics.fmean(null):+.3f}, p {(1 + sum(n >= real for n in null)) / 1000:.3f}")
