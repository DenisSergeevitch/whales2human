"""Reviewer's recount for T-2595, written from the text of plan.md (rules the plan only links are taken from the
text of T-1752's and T-1560's plans). Imports nothing from the author's programs or from joint_switch / agreement_scale.

  python3 -I experiments/one-name/review_check.py S01 S19A        needs NumPy, about a minute
"""
import csv, itertools, statistics as st, sys
from collections import Counter, defaultdict
import numpy as np

s01 = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
s19 = list(csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")))

# ---------- numbers and conversations in S19A ----------
M = []
for r in s19:
    n = int(float(r["nClicks"]))
    ipi = [x for x in (float(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40) + 1)) if 1 < x < 10]
    M.append((r["Tag"].lower(), r["REC"], int(float(r["Bout"])), int(float(r["Whale"])), float(r["TsTo"]), n,
              st.median(ipi) if len(ipi) >= 3 else None))
talks = defaultdict(lambda: defaultdict(list))
for tag, rec, b, w, t, n, x in M:
    talks[tag, rec, b][w].append(t)
print("A. Numbers inside a conversation")
for name, on in (("sw061b00", lambda k: k[1] == "sw061b00"), ("all other files", lambda k: k[1] != "sw061b00")):
    T = [v for k, v in talks.items() if on(k)]
    O = [sorted(w for w in v if w != 1) for v in T]
    O = [o for o in O if o]
    pr = [(min(v[a]), min(v[b])) for v in T for a, b in itertools.combinations(sorted(w for w in v if w != 1), 2)]
    print(f"  {name}: {len(T)} conversations, {len(O)} with other whales, no gap in {sum(o == list(range(2, 2 + len(o))) for o in O)}; "
          f"lower number first in {sum(a <= b for a, b in pr)} of {len(pr)}; sets {dict(Counter(tuple(o) for o in O).most_common(4))}")

# ---------- pulse intervals ----------
D = defaultdict(list)
span = {}
for tag, rec, b, w, t, n, x in M:
    a, z = span.get((tag, b), (t, t)); span[tag, b] = min(a, t), max(z, t)
    if x: D[tag, b, w].append((t, x))
med = {k: st.median(x for _, x in v) for k, v in D.items() if len(v) >= 3}
P = []
for (k, a), (l, b) in itertools.combinations(sorted(med.items()), 2):
    if k[0] == l[0] and k[1] != l[1]:
        P.append((k[0], l[1] if span[k[0], l[1]][0] > span[k[0], k[1]][0] else k[1], k[1], l[1], k[2], l[2], abs(a - b) <= .1,
                  max(span[k[0], k[1]][0], span[l[0], l[1]][0]) - min(span[k[0], k[1]][1], span[l[0], l[1]][1])))
group = lambda p: "wearer" if p[4] == p[5] == 1 else "same" if p[4] == p[5] else "different" if 1 not in (p[4], p[5]) else None
print("B. Pulse interval within 0.10 ms between two conversations of a tag")
for name, tagon in (("sw061b", lambda t: t == "sw061b"), ("other tags", lambda t: t != "sw061b")):
    for lab, on in (("pause under 30 s", lambda g: g < 30), ("pause over 30 s", lambda g: g >= 30)):
        c = defaultdict(list)
        for p in P:
            if group(p) and tagon(p[0]) and on(p[7]): c[group(p)].append(p[6])
        print(f"  {name}, {lab}: " + "; ".join(f"{k} {sum(c[k])}/{len(c[k])} ({np.mean(c[k]):.0%})" for k in ("wearer", "same", "different")))
print("   How much could the same number reach? One number INSIDE one conversation, its codas dealt into two halves")
print("   (every second coda; at least 3 in each half), medians within 0.10 ms:")
def halves(tagon, w1, m=3):
    out = []
    for (t, b, w), v in D.items():
        if tagon(t) and (w == 1) == w1 and len(v) >= 2 * m:
            x = [x for _, x in sorted(v)]
            out.append(abs(st.median(x[::2]) - st.median(x[1::2])) <= .1)
    return out
def inside(tagon, wmin=3):
    out = []
    for (t, b, w), a in med.items():
        for (t2, b2, w2), c in med.items():
            if t == t2 and b == b2 and 1 < w < w2 and tagon(t): out.append(abs(a - c) <= .1)
    return out
for name, tagon in (("sw061b", lambda t: t == "sw061b"), ("other tags", lambda t: t != "sw061b")):
    a, b, c = halves(tagon, True), halves(tagon, False), inside(tagon)
    print(f"     {name}: wearer {sum(a)}/{len(a)}; one other number {sum(b)}/{len(b)} ({np.mean(b):.0%}); two different other numbers of one conversation {sum(c)}/{len(c)} ({np.mean(c):.0%})")
for lab, on in (("under 30 s", lambda g: g < 30), ("over 30 s", lambda g: g >= 30)):
    q = [p for p in P if p[0] == "sw061b" and on(p[7]) and group(p) in ("same", "different")]
    B = sorted({p[2] for p in q} | {p[3] for p in q}); ix = {b: i for i, b in enumerate(B)}
    A = {g: np.array([(ix[p[2]], ix[p[3]], p[6]) for p in q if group(p) == g]) for g in ("same", "different")}
    rng, d = np.random.default_rng(5), []
    for _ in range(4000):
        w = np.bincount(rng.integers(0, len(B), len(B)), minlength=len(B)); r = []
        for g in A.values():
            u = w[g[:, 0]] * w[g[:, 1]]; r.append((u * g[:, 2]).sum() / max(u.sum(), 1))
        d.append(r[0] - r[1])
    print(f"   sw061b, {lab}: same minus different {A['same'][:, 2].mean() - A['different'][:, 2].mean():+.3f}, conversations drawn again {np.quantile(d, .025):+.3f} to {np.quantile(d, .975):+.3f}")

# ---------- calls of S01 ----------
where = defaultdict(list)
for m in M: where[m[0]].append(m)
C, lost = [], 0
for r in s01:
    n = int(r["nClicks"])
    if n < 3: continue
    g = np.array([float(r[f"ICI{k}"]) for k in range(1, n)])
    if g.min() <= 0: continue
    rec, t = r["REC"], float(r["TsTo"])
    if any(c["rec"][:5] == rec[:5] and len(c["g"]) == n - 1 and np.abs(c["g"] - g).max() < .002 and
           (c["rec"][:6] != rec[:6] or (c["rec"] == rec and abs(c["t"] - t) < .5)) for c in C): continue
    kind = "many" if n > 10 else f"{n}R" if g.max() < 1.5 * g.min() else str(n) + "".join("L" if x > np.sqrt(g.max() * g.min()) else "s" for x in g)
    hit = sorted((m[5] != n, m[2]) for m in where[rec[:6]] if abs(m[4] - t) < .002)
    if hit: talk = hit[0][1]
    else:
        lost += 1
        talk = min((max(a - t, t - b, 0), k) for (tg, k), (a, b) in span.items() if tg == rec[:6])[1]
    C.append(dict(rec=rec, who=int(r["Whale"]), t=t, g=g, kind=kind, talk=talk))
kinds = {k: i for i, k in enumerate(sorted({c["kind"] for c in C}))}
f = defaultdict(set); back = defaultdict(set)
for c in C: f[c["rec"]].add(c["talk"]); back[c["rec"][:6], c["talk"]].add(c["rec"])
print(f"C. {len(C)} calls, {lost} placed by time; files with several conversations { {k: len(v) for k, v in f.items() if len(v) > 1} }; "
      f"conversations spread over several files {sum(len(v) > 1 for v in back.values())}")


class Joint:
    def __init__(self, unit):
        v = defaultdict(list)
        for c, u in zip(C, unit): v[u, c["who"]].append(c)
        self.V = [(u, sorted(x, key=lambda c: c["t"])) for (u, w), x in v.items() if len(x) >= 4]
        off = np.r_[0, np.cumsum([len(x) - 1 for _, x in self.V])]
        self.K = [np.array([kinds[c["kind"]] for c in x]) for _, x in self.V]
        T = [np.array([c["t"] for c in x]) for _, x in self.V]
        self.first = {}
        for k, (u, _) in enumerate(self.V): self.first.setdefault(u, k)
        I, J, day, cross = [], [], [], []
        X = [np.array([c["talk"] for c in x]) for _, x in self.V]
        for a, b in itertools.combinations(range(len(T)), 2):
            if self.V[a][0] != self.V[b][0]: continue
            for i in range(len(T[a]) - 1):
                ov = np.minimum(T[a][i + 1], T[b][1:]) - np.maximum(T[a][i], T[b][:-1])
                for j in np.flatnonzero(ov > .5 * np.minimum(T[a][i + 1] - T[a][i], np.diff(T[b]))):
                    I.append(off[a] + i); J.append(off[b] + j); day.append(self.V[a][1][0]["rec"][:5] == "sw061")
                    cross.append(X[a][i] != X[a][i + 1] or X[b][j] != X[b][j + 1])
        self.I, self.J, self.day, self.cross = map(np.array, (I, J, day, cross))
        self.steps = off[-1]
        self.v = np.repeat(np.arange(len(T)), [len(t) - 1 for t in T])
        self.base = np.stack([np.ones(self.steps), np.concatenate([np.log(np.diff(t)) for t in T]), np.concatenate([np.arange(len(t) - 1) < 3 for t in T])], 1)

    def z(self, K):
        y = np.concatenate([np.diff(k) != 0 for k in K]).astype(float)
        r = (np.bincount(self.v, y) + .5) / (np.bincount(self.v) + 1)
        X = np.c_[self.base, np.log(r / (1 - r))[self.v]]; w = np.zeros(4)
        for _ in range(12):
            p = 1 / (1 + np.exp(-X @ w)); q = p * (1 - p)
            w = w + np.linalg.solve(X.T @ (X * q[:, None]) + 1e-6 * np.eye(4), X.T @ (y - p))
        p = 1 / (1 + np.exp(-X @ w)); q = p * (1 - p)
        return (y - p)[self.I] * (y - p)[self.J] / np.sqrt(q[self.I].mean() * q[self.J].mean())

    def test(self, runs, seed, masks):
        rng = np.random.default_rng(seed); x = self.z(self.K); null = []
        for _ in range(runs):
            K = [k if self.first[u] == i else np.roll(k, rng.integers(1, len(k))) for i, (k, (u, _)) in enumerate(zip(self.K, self.V))]
            z = self.z(K); null.append([z[m].mean() for m in masks])
        null = np.array(null); r = [x[m].mean() for m in masks]
        return [(int(m.sum()), a, null[:, k].mean(), (1 + (null[:, k] >= a - 1e-12).sum()) / (runs + 1)) for k, (m, a) in enumerate(zip(masks, r))]


def show(name, unit, runs=3000, seed=101):
    j = Joint(unit); q = j.test(runs, seed, [np.ones(len(j.day), bool), j.day, ~j.day])
    print(f"  {name}: {len(j.V)} voices, {j.steps} steps; " + "; ".join(f"{l} {n} pairs {x:+.3f} (chance {c:+.3f}, p {p:.4f})" for l, (n, x, c, p) in zip(("all", "2 March", "other"), q)))
    return j
print("D. The test of T-1752")
F = show("by file", [c["rec"] for c in C])
T = show("by conversation", [(c["rec"], c["talk"]) for c in C])
print(f"  by file, pairs with a step across conversations {F.cross.sum()} of {len(F.cross)}")
z = T.z(T.K)[T.day]; u = np.array([T.V[k][0][1] for k in T.v[T.I[T.day]]]); ids = np.unique(u)
S = np.array([z[u == k].sum() for k in ids]); N = np.array([(u == k).sum() for k in ids])
b = np.random.default_rng(8).integers(0, len(ids), (4000, len(ids))); b = S[b].sum(1) / N[b].sum(1)
print(f"  2 March by conversation: 95% range {np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f}; three largest conversations hold {np.sort(N)[-3:].sum()} of {N.sum()} pairs")

print("E. How many whales can number 2 be? Its median pulse interval in each conversation of the four pooled files, ms")
for name in sorted(k for k, v in f.items() if len(v) > 1):
    print(f"  {name}: {sorted(round(med[name[:6], k, 2], 2) for k in f[name] if (name[:6], k, 2) in med)}")

print("F. The calls placed by time: are they really missing from S19A? Look for the same tag, file and click count, all gaps within 0.5 ms")
G = defaultdict(list)
for r in s19:
    n = int(float(r["nClicks"]))
    if n <= 41: G[r["REC"], n].append((np.array([float(r[f"ICI{k}"] or 0) for k in range(1, n)]), float(r["TsTo"]), int(float(r["Bout"]))))
left = [c for c in C if not any(abs(m[4] - c["t"]) < .002 for m in where[c["rec"][:6]])]
hit = [(c, h) for c in left for h in [[x for x in G[c["rec"], len(c["g"]) + 1] if np.abs(x[0] - c["g"]).max() < .0005]] if h]
print(f"  {len(hit)} of {len(left)} are there; tags {dict(Counter(c['rec'][:6] for c, _ in hit))}; time in S01 minus time in S19A, s: {dict(Counter(round(c['t'] - h[0][1], 1) for c, h in hit))}; "
      f"placed in another conversation than their own {sum(c['talk'] not in [x[2] for x in h] for c, h in hit)}")
for c, h in hit: c["talk"] = h[0][2]
print(f"  files with several conversations after putting them right: { {k: len({c['talk'] for c in C if c['rec'] == k}) for k in f if len({c['talk'] for c in C if c['rec'] == k}) > 1} }")
show("by conversation, those calls put right", [(c["rec"], c["talk"]) for c in C])
