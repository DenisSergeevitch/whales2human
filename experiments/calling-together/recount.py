"""Second program, no shared code. recount.py S06 retag.csv. Reads depth once a second and finds rests by walking through it."""
import csv, itertools, sys
import scipy.io

LAG = {"sw14_119": "a0 b1870.17", "sw15_061": "b0 c3833.84", "sw15_078": "a0 b1224.22 c2466.84", "sw15_090": "a0 b1449.72", "sw15_091": "a0 b2011.47",
       "sw14_106": "a0 b12898", "sw14_114": "a0 b4286", "sw15_100": "a0 b2751", "sw16_133": "a0 b109.28"}
NEW = ("sw14_106", "sw14_114", "sw15_100", "sw16_133")
calls = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    calls.setdefault(r["Tag"][2:], []).append(float(r["TsTo"]))


def clock(tag, lag, t):
    jump = {"sw15_091a": (6432, 11.23), "sw15_078c": (16346, 12)}.get(tag)
    return t + lag + (jump[1] if jump and t > jump[0] else 0)


def walk(tag, lag):
    s = scipy.io.loadmat(f"{sys.argv[1]}/{tag}prh1{3 if tag == 'sw16_133b' else 0}.mat", variable_names=["p", "fs"])
    fs, p, out = float(s["fs"].item()), s["p"].ravel(), []
    was_under = last_up = last_under = None
    deep = False
    for t in range(int((len(p) - 1) / fs)):
        z = p[round(t * fs)]
        if z > 50:
            last_under = t
        if z < 10:
            if deep or last_up is None or last_under is not None and last_under > last_up:
                was_under = last_under
            last_up, deep = t, False
        elif z >= 200 and not deep:
            deep = True
            if was_under is not None and last_up is not None:
                out.append((clock(tag, lag, was_under), clock(tag, lag, last_up)))
    return out


S = []
for date, spec in LAG.items():
    tags = [(date + x[0], float(x[1:])) for x in spec.split()]
    R = {t: walk(t, g) for t, g in tags}
    C = {t: [clock(t, g, c) for c in calls.get(t[5:], [])] for t, g in tags}
    for (x, _), (w, _) in itertools.combinations(tags, 2):
        for a in R[x]:
            for b in R[w]:
                lo, hi = max(a[0], b[0]), min(a[1], b[1])
                if hi - lo >= 60:
                    S.append((date, lo, hi, abs(a[1] - b[1]) < 60, sorted(c for c in C[x] + C[w] if lo <= c <= hi), C[x] + C[w]))
for name, use in (("known", [s for s in S if s[0] not in NEW]), ("new", [s for s in S if s[0] in NEW])):
    for j in (True, False):
        g = [s for s in use if s[3] is j]
        print(f"{name} dates, {'together' if j else 'apart'}: {sum(bool(s[4]) for s in g)} of {len(g)} with a coda")
old, part = [s for s in S if s[0] not in NEW], []
for s in old:
    if s[3]:
        d = []
        for o in old:
            if o[0] == s[0] and not o[3]:
                n = min(s[2] - s[1], o[2] - o[1])
                d.append(any(c <= s[1] + n for c in s[4]) - any(c <= o[1] + n for c in o[4]))
        if d:
            part.append(sum(d) / len(d))
print(f"equal time, first minutes: {sum(part) / len(part):+.3f} over {len(part)} joint stays with an apart stay on their date")

# second test: a coda from 600 s before both are up to 60 s after
for name, use in (("known", [s for s in S if s[0] not in NEW]), ("new", [s for s in S if s[0] in NEW])):
    for j in (True, False):
        g = [s for s in use if s[3] is j]
        n = sum(any(s[1] - 600 <= c <= s[1] + 60 for c in s[5]) for s in g)
        print(f"window, {name} dates, {'together' if j else 'apart'}: {n} of {len(g)} with a coda")
