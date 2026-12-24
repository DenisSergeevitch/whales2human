"""Separate NumPy recount of experiments/joiner_tempo.py, plus two POST HOC checks.

    python3 -I experiments/joiner_tempo_check.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import csv, hashlib, sys
import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
raw = open(sys.argv[1], "rb").read()
assert hashlib.sha256(raw).hexdigest() == SHA
R = list(csv.DictReader(raw.decode().splitlines()))
E = []
for tag in DEV:
    idx = [i for i, r in enumerate(R) if r["Tag"] == tag]
    G = [np.array([float(R[i]["ICI%d" % k]) for k in range(1, 41)])[:int(R[i]["nClicks"]) - 1] for i in idx]
    d = np.array([g.sum() for g in G]); s = np.array([float(R[i]["TsTo"]) for i in idx]); e = s + d
    role = np.array([R[i]["Whale"] for i in idx]); typ = np.array([R[i]["guy_coda_type"].strip() for i in idx])
    L = np.log(d); row = np.array(idx) + 2
    for j in range(len(idx)):
        if typ[j] == "" or "NOISE" in typ[j].upper(): continue
        same = typ == typ[j]
        h = np.flatnonzero(same & (role != role[j]) & (e >= s[j] - 10) & (e <= s[j] - .5))
        if not len(h): continue
        a = h[np.lexsort((row[h], e[h]))[-1]]
        if len(G[a]) == len(G[j]) and np.all(np.abs(G[a] - G[j]) < .002): continue
        ref = same & (np.abs(s - s[j]) > 60)
        if ref.sum() < 5: continue
        m = L[ref].mean()
        past = same & (s < s[j] - 60)
        join = not np.any((role == role[j]) & (s < s[j]) & (e > s[j] - 20))
        f = np.flatnonzero(same & (role == role[a]) & (s >= s[j]) & (s <= e[j] + 10))
        f = f[np.lexsort((row[f], s[f]))] if len(f) else f
        f = f[f != j]
        E.append((tag, join, L[a] - m, L[j] - m, L[a], L[j], L[past].mean() if past.sum() >= 5 else np.nan,
                  L[f[0]] if len(f) else np.nan, s[j] - s[a], s[f[0]] - s[j] if len(f) else np.nan))
tag = np.array([v[0] for v in E]); J = np.array([v[1] for v in E]); A = np.array([v[2:] for v in E], float)
sl = lambda M: np.polyfit(A[M, 0], A[M, 1], 1)[0]
print("recount: joining %d continuing %d | slopes %.4f %.4f | D %.4f" % (J.sum(), (~J).sum(), sl(J), sl(~J), sl(J) - sl(~J)))

print("\nPOST HOC 1: joining forecast against this recording's own earlier tempo (same type, any role, >60 s before)")
ok = J & np.isfinite(A[:, 4]); base, cue, per = [], [], []
for t in sorted(set(tag[ok])):
    te, tr = ok & (tag == t), ok & (tag != t)
    X0 = lambda M: np.c_[np.ones(M.sum()), A[M, 4]]
    X1 = lambda M: np.c_[np.ones(M.sum()), A[M, 4], A[M, 2]]
    r = [np.mean((A[te, 3] - X(te) @ np.linalg.lstsq(X(tr), A[tr, 3], rcond=None)[0]) ** 2) for X in (X0, X1)]
    base.append(r[0]); cue.append(r[1]); per.append("%s n=%d %.5f->%.5f" % (t, te.sum(), *r))
print("n=%d  earlier tempo %.5f  + heard coda %.5f  gain %+.5f" % (ok.sum(), np.mean(base), np.mean(cue), np.mean(base) - np.mean(cue)))
print("  " + "\n  ".join(per))

print("\nPOST HOC 2: heard coda against the same role's coda after the joiner started")
rng = np.random.default_rng(20261222)
for name, G0 in (("joining", J), ("continuing", ~J)):
    M = G0 & np.isfinite(A[:, 5])
    h, l = np.abs(A[M, 3] - A[M, 2]), np.abs(A[M, 3] - A[M, 5]); t = tag[M]; ds = sorted(set(t))
    dif = l - h; B = []
    for _ in range(4000):
        p = np.concatenate([dif[t == x] for x in rng.choice(ds, len(ds))]); B.append(p.mean())
    print("%s n=%d heard %.4f later %.4f advantage %+.4f [%+.4f, %+.4f]; heard closer %d/%d; median start distance %.1f vs %.1f s"
          % (name, M.sum(), h.mean(), l.mean(), dif.mean(), *np.percentile(B, [2.5, 97.5]), (h < l).sum(), M.sum(),
             np.median(A[M, 6]), np.median(A[M, 7])))
