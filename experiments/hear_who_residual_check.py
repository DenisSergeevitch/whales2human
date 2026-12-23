"""Independent recount of hear_who_residual.py (standard library only, separate code).

Re-reads S19A, re-matches codas across tags, rebuilds the leave-one-excerpt-out
clock, re-chooses tau on 090a/b and recomputes the held-out H1 verdict, including
its own excerpt bootstrap (random module, so bounds differ slightly from numpy's).
Usage: python3 -I experiments/hear_who_residual_check.py RETAG_CSV
"""
import csv
import hashlib
import random
import statistics
import sys

MONTH = {"מרץ": "03", "מאי": "05"}


def day(s):
    a, m, y = s.split("-")
    return a + "-" + MONTH.get(m, m) + "-" + y


path = sys.argv[1]
assert hashlib.sha256(open(path, "rb").read()).hexdigest().startswith("17b37605e56a21fb")
recs = []
with open(path, newline="", encoding="utf-8") as fh:
    rd = csv.reader(fh)
    head = next(rd)
    col = {h: i for i, h in enumerate(head)}
    for ln, row in enumerate(rd, start=2):
        n = int(float(row[col["nClicks"]]))
        gaps = tuple(float(row[col["ICI" + str(i)]]) for i in range(1, min(n, 41)))
        fo = row[col["Focal"]].strip()
        recs.append((ln, row[col["Tag"]], day(row[col["Date"]]), float(row[col["TsTo"]]), n, gaps,
                     row[col["REC"]], None if fo == "" else int(float(fo))))

links = {}
tags_by_day = {}
for r in recs:
    tags_by_day.setdefault(r[2], set()).add(r[1])
for d, ts in tags_by_day.items():
    ts = sorted(ts)
    for x in range(len(ts)):
        for y in range(x + 1, len(ts)):
            A = [r for r in recs if r[2] == d and r[1] == ts[x] and r[4] >= 3]
            B = [r for r in recs if r[2] == d and r[1] == ts[y]]
            c = []
            for a in A:
                for b in B:
                    if a[4] == b[4]:
                        worst = max([abs(u - v) for u, v in zip(a[5], b[5])] or [0.0])
                        if worst <= 0.002:
                            c.append((worst, a[3] - b[3], a, b))
            if not c:
                continue
            count = {}
            for z in c:
                k = int(z[1] // 1)
                count[k] = count.get(k, 0) + 1
            best = max(count.values())
            kbin = min(k for k in count if count[k] == best)
            mid = statistics.median([z[1] for z in c if int(z[1] // 1) == kbin])
            c = sorted([z for z in c if abs(z[1] - mid) <= 5.0],
                       key=lambda z: (z[0], abs(z[1] - mid), z[2][0], z[3][0]))
            usedA, usedB, L = set(), set(), []
            for worst, off, a, b in c:
                if a[0] in usedA or b[0] in usedB:
                    continue
                usedA.add(a[0]); usedB.add(b[0])
                fa, fb = a[7], b[7]
                if fa is None or fb is None:
                    lab = "unknown"
                elif fa and not fb:
                    lab = "X"
                elif fb and not fa:
                    lab = "Y"
                elif fa and fb:
                    lab = "double"
                else:
                    lab = "neither"
                L.append({"t": a[3], "o": off, "ex": (a[6], b[6]), "lab": lab, "day": d})
            links[(ts[x], ts[y])] = L


def resid(L):
    for m in L:
        rest = [q for q in L if q["ex"] != m["ex"]]
        if len({q["ex"] for q in rest}) < 2 or len(rest) < 5:
            m["res"] = None
            continue
        n = len(rest)
        st = sum(q["t"] for q in rest); so = sum(q["o"] for q in rest)
        stt = sum(q["t"] * q["t"] for q in rest); sto = sum(q["t"] * q["o"] for q in rest)
        slope = (n * sto - st * so) / (n * stt - st * st)
        icpt = (so - slope * st) / n
        m["res"] = 1000.0 * (m["o"] - icpt - slope * m["t"])


for L in links.values():
    resid(L)


def decide(res, tau):
    if res is None or abs(res) < tau:
        return None
    return "X" if res < 0 else "Y"


def tally(L, tau):
    got = [(m, decide(m["res"], tau)) for m in L if m["lab"] in ("X", "Y")]
    got = [(m, c) for m, c in got if c]
    return got, sum(1 for m, c in got if c == m["lab"])


dev = links[("sw090a", "sw090b")]
table = []
for tau in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
    g, k = tally(dev, tau)
    table.append((tau, len(g), k))
    print("dev tau", tau, "decided", len(g), "agree", k)
good = [t for t in table if t[1] >= 20 and t[2] >= 0.9 * t[1]]
if good:
    tau = good[0][0]
else:
    elig = [t for t in table if t[1] >= 20]
    tau = sorted(elig, key=lambda t: (-t[2] / t[1], t[0]))[0][0] if elig else 2.0
print("tau chosen", tau)

held_keys = [k for k in links if k != ("sw090a", "sw090b") and len({m["ex"] for m in links[k]}) >= 3]
pool = []
for k in sorted(held_keys):
    for m in links[k]:
        m["pair"] = k
        pool.append(m)
g, k = tally(pool, tau)
n = len(g)
ex = {}
for m, c in g:
    key = (m["pair"], m["ex"])
    e = ex.setdefault(key, [0, 0])
    e[0] += c == m["lab"]; e[1] += 1
agree_ex = sum(1 for v in ex.values() if 2 * v[0] > v[1])
dis_ex = sum(1 for v in ex.values() if 2 * v[0] < v[1])
perday = {}
for m, c in g:
    perday[m["day"]] = perday.get(m["day"], 0) + 1
random.seed(11)
keys = sorted(ex)
bs = []
for _ in range(4000):
    s = [ex[random.choice(keys)] for _ in keys]
    bs.append(sum(v[0] for v in s) / sum(v[1] for v in s))
bs.sort()
lo = bs[int(0.025 * len(bs))]
print("held pairs", sorted(held_keys))
print("held decided", n, "agree", k, "rate %.4f" % (k / n), "excerpts", len(ex), "maj agree", agree_ex,
      "maj disagree", dis_ex, "per day", perday, "bootstrap lower %.3f" % lo)
share = agree_ex / (agree_ex + dis_ex)
if n >= 30 and len(ex) >= 6 and sum(v >= 5 for v in perday.values()) >= 2 and k / n >= 0.85 and lo >= 0.60 and share >= 0.75:
    v = "HOLDS"
elif n >= 30 and k / n <= 0.60:
    v = "FAILS"
else:
    v = "INCONCLUSIVE"
print("verdict", v)
dbl = {}
for m in links[("sw119a", "sw119b")]:
    if m["lab"] == "double":
        c = decide(m["res"], tau) or "abstain"
        dbl[c] = dbl.get(c, 0) + 1
print("119a/b double credits by rule:", dbl)

# Added post hoc after independent review: match counts, held-out denominators,
# recording-file pairs and the exact sign-flip null over them.
for key in sorted(links):
    labs = {}
    for m in links[key]:
        labs[m["lab"]] = labs.get(m["lab"], 0) + 1
    print("matches", key, len(links[key]), labs)
print("held-out matched", len(pool), "single credits", sum(1 for m in pool if m["lab"] in ("X", "Y")))
files = {}
for m, c in g:
    fk = (m["pair"], m["ex"][0].rsplit("_", 1)[0], m["ex"][1].rsplit("_", 1)[0])
    f = files.setdefault(fk, [0, 0])
    f[0] += c == m["lab"]; f[1] += 1
obs = k / n
fl = list(files.values())
hits = 0
for mask in range(2 ** len(fl)):
    s = 0
    for i, (ag, tot) in enumerate(fl):
        s += (tot - ag) if (mask >> i) & 1 else ag
    hits += s / n >= obs - 1e-12
print("file pairs", len(fl), sorted(files.items()), "exact flip p %d/%d" % (hits, 2 ** len(fl)))
ex_all = {}
for m, c in g:
    ex_all.setdefault((m["pair"], m["ex"]), [0, 0])
ex_l = list(ex.values())
hits = 0
rnd = random.Random(5)
for _ in range(4000):
    s = sum((tot - ag) if rnd.random() < 0.5 else ag for ag, tot in ex_l)
    hits += s / n >= obs - 1e-12
print("excerpt-level sign-flip p approx %.4f (4000 draws, own RNG)" % ((hits + 1) / 4001))
