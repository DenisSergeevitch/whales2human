"""Checks chosen AFTER the score, plus a second count written from plan.md without flight.py.
  after.py DIR"""
import csv, itertools, sys
import numpy as np
D = sys.argv[1]
rng = np.random.default_rng(5)
rows = list(csv.DictReader(open(D + "/41598_2026_35574_MOESM6_ESM.csv", encoding="utf-8-sig")))
K = 1000 / 300
rec = {}
for k, g in itertools.groupby(rows, key=lambda r: r["ID"]):
    g = list(g)
    z = np.array([complex(float(r["x"]), float(r["y"])) if r["x"] not in ("", "NA") else np.nan for r in g])
    lab = [r["PB"] for r in g]
    first = {c: lab.index(c) for c in ("PW", "Noise", "NA") if c in lab}
    st = np.diff(z)
    ok = ~np.isnan(st)
    for s in first.values():
        ok[s:s + 6] = False
    rec[k] = dict(z=z, st=st, ok=ok, first=first)


def feats(r, t, how):
    s = r["st"][t - 3:t]
    net, path = abs(s.sum()) / 3 * K, abs(s).mean() * K
    if how == "plan":
        return [net, path]
    if how == "steps":                       # also the speed of each of the last three steps
        return [net, *(abs(s) * K)]
    if how == "last":
        return [abs(s[2]) * K, net]
    return []                                # own mean only


def run(kind="PW", how="plan", off=0, near=None, stat=np.mean, length=3, lag=0, draws=100000, leave=()):
    X, Y, own = [], [], []
    for k, r in rec.items():
        ts = [t for t in range(3, len(r["st"]) - lag - length + 1)
              if r["ok"][t - 3:t].all() and r["ok"][t + lag:t + lag + length].all() and r["ok"][t:t + lag].all()]
        if near:
            m = [r["first"][c] for c in r["first"]]
            ts = [t for t in ts if min(abs(t - q) for q in m) <= near]
        for t in ts:
            X.append(feats(r, t, how)); Y.append(abs(r["st"][t + lag:t + lag + length].sum()) / length * K); own.append(k)
    X, Y, own = np.array(X, float).reshape(len(Y), -1), np.array(Y), np.array(own)
    mx = {k: X[own == k].mean(0) for k in rec}; my = {k: Y[own == k].mean() for k in rec}
    Xc = X - np.array([mx[k] for k in own]); Yc = Y - np.array([my[k] for k in own])
    b = np.linalg.lstsq(Xc, Yc, rcond=None)[0] if X.shape[1] else np.zeros(0)
    e = Yc - Xc @ b
    ex, null = {}, []
    for k, r in rec.items():
        if kind not in r["first"] or k in leave:
            continue
        t = r["first"][kind] + off
        v = abs(r["st"][t + lag:t + lag + length].sum()) / length * K
        ex[k] = v - my[k] - (np.array(feats(r, t, how)) - mx[k]) @ b
        pool = e[own == k] if (own == k).sum() >= 30 else e
        null.append(rng.choice(pool, draws))
    m = stat(list(ex.values())); n0 = stat(np.array(null), axis=0)
    p = (1 + (abs(n0) >= abs(m) - 1e-12).sum()) / (draws + 1)
    return m, p, ex


def say(name, **kw):
    m, p, ex = run(**kw)
    print(f"{name:58s} {m:+.2f} m/s  p {p:.4f} ", " ".join(f"{v:+.2f}" for v in ex.values()))


say("second count of the planned number")
say("noise trials, same method", kind="Noise")
say("noise trials, one row later", kind="Noise", off=1)
m, p, ex = run(leave=("oo21_199a", "oo21_202b", "oo23_181b"))
print("pilot sound, only the five whales that heard both: %+.2f p %.4f" % (m, p))
say("median whale instead of the mean", stat=np.median)
say("each of the last three steps used for the forecast", how="steps")
say("last step and made good", how="last")
say("own mean only", how="mean")
for h in (24, 48):
    say(f"ordinary windows within {h // 12} h of a sound only", near=h)
say("one row earlier", off=-1)
say("one row earlier, each step used", off=-1, how="steps")
say("one row later", off=1)
print("single 5-minute steps, forecast from the 15 minutes before the sound, or before that step for steps ahead of it")
for j in (-3, -2, -1):
    say(f"  step {j * 5} to {j * 5 + 5} min, forecast from its own 15 min before", off=j, length=1)
print("raw path speed: under pilot sound %.2f, noise %.2f, all other steps %.2f m/s" % (
    np.mean([abs(r["st"][r["first"]["PW"] + i]) * K for r in rec.values() for i in range(3)]),
    np.mean([abs(r["st"][r["first"]["Noise"] + i]) * K for r in rec.values() if "Noise" in r["first"] for i in range(3)]),
    np.mean(np.concatenate([abs(r["st"][r["ok"]]) for r in rec.values()])) * K))
# published direction score
q = [r for r in csv.DictReader(open(D + "/41598_2026_35574_MOESM3_ESM.csv", encoding="utf-8-sig")) if r["Stimuli"] != "Upsweep"]


def fit(q):
    X = np.array([[1, r["Stimuli"] == "PW", r["Order"] == "#2"] for r in q], float)
    y = np.array([float(r["MovRS"]) for r in q]); i = np.array([r["ID"] for r in q])
    A = np.linalg.inv(X.T @ X); b = A @ X.T @ y; e = y - X @ b
    V = A @ sum(np.outer(X[i == k].T @ e[i == k], X[i == k].T @ e[i == k]) for k in set(i)) @ A
    return b[1], V[1, 1] ** .5


print("direction score, pilot against noise with order in the model: %.1f (se %.1f)" % fit(q))
for k in sorted({r["ID"] for r in q}):
    print("  without", k, "%.1f (se %.1f)" % fit([r for r in q if r["ID"] != k]))
print("change of the direction score from the first to the second sound")
for k in rec:
    a = {r["Order"]: r for r in q if r["ID"] == k}
    if len(a) == 2:
        print("  ", k, a["#1"]["Stimuli"], "then", a["#2"]["Stimuli"], "%+.0f" % (float(a["#2"]["MovRS"]) - float(a["#1"]["MovRS"])))
# does the gain grow under the sound? third 5-minute step minus first, against the same difference at ordinary windows
dif, null = [], []
for k, r in rec.items():
    g = lambda t: (abs(r["st"][t + 2]) - abs(r["st"][t])) * K
    ts = [t for t in range(3, len(r["st"]) - 2) if r["ok"][t - 3:t + 3].all()]
    dif.append(g(r["first"]["PW"])); null.append((np.array([g(t) for t in ts]), len(ts)))
pool = np.concatenate([a for a, _ in null])
n0 = np.mean([rng.choice(a if n >= 30 else pool, 100000) for a, n in null], 0)
print("third step minus first under pilot sound %+.2f m/s, p %.4f" % (np.mean(dif), (1 + (abs(n0) >= abs(np.mean(dif))).sum()) / 100001), np.round(dif, 2))
# how often would block 1 reach p <= 0.05 if the whole planned gain were there at once?
ex1 = []
for k, r in rec.items():
    ts = [t for t in range(3, len(r["st"]) - 2) if r["ok"][t - 3:t + 3].all()]
    a = np.array([[*feats(r, t, "plan"), abs(r["st"][t]) * K] for t in ts]); a = a - a.mean(0)
    ex1.append(a)
z = np.concatenate(ex1); b = np.linalg.lstsq(z[:, :2], z[:, 2], rcond=None)[0]
e = [a[:, 2] - a[:, :2] @ b for a in ex1]; al = np.concatenate(e)
n0 = np.mean([rng.choice(v if len(v) >= 30 else al, 100000) for v in e], 0)
c = np.quantile(abs(n0), .95)
print("first 5 minutes: limit %.2f m/s; a steady gain of 0.45 (0.75) from the first second would pass it in %.0f%% (%.0f%%)" % (c, 100 * (n0 + .45 > c).mean(), 100 * (n0 + .75 > c).mean()))
