"""Two listeners with one ear, on pairs of an a and an i coda; then depth; then the five letters. Rules: plan.md.

python3 score.py TABLES CLIPS    (numpy, pandas, soundfile; about a minute)
TABLES holds clickspec.csv, codamd.csv, retag.csv (S293P, S58B, S19A). CLIPS holds 1206.wav to 1422.wav (S07).
Prints score.txt and writes pairs.csv, letters.csv.
"""
import csv, gzip, hashlib, math, sys
from pathlib import Path
import numpy as np, pandas as pd, soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "click-letters"))
import letters as L

T, CLIPS = Path(sys.argv[1]), Path(sys.argv[2])
PINS = dict(clickspec="f9a0c558", codamd="e3fc6b40", retag="17b37605")
for n, h in PINS.items():
    assert hashlib.sha256((T / f"{n}.csv").read_bytes()).hexdigest().startswith(h), f"{n}.csv is another version"
Phi = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
dB = lambda x: 10 * np.log10(np.maximum(x, 1e-30))

# ---- data
S = pd.read_csv(T / "clickspec.csv"); F = S.columns[2:].astype(float).to_numpy(); P = S.iloc[:, 2:].to_numpy(); IX = S.groupby("codanum").indices
R = pd.read_csv(T / "retag.csv"); R["line"] = np.arange(len(R)) + 2
R = R.drop_duplicates("codaNUM2018").set_index("codaNUM2018")
C = pd.read_csv(HERE.parent / "galapagos-ocean/extensions/dominica/retag_context.csv").set_index("row")
M = pd.read_csv(T / "codamd.csv").set_index("codanum").join(R[["Tag", "TsTo", "line"]]).join(C[["motion", "dual_credit", "depth_m"]], on="line")
M["n"] = [len(IX[c]) for c in M.index]
M["depth"] = M.depth_m.where((M.motion == "ok") & (M.dual_credit == 0))
M = M[M.handv.isin(["a", "i"]) & (M.n >= 4) & M.Tag.notna()]

# ---- the ear and the two listeners
CEN = 2500 * np.exp(np.arange(14) / 12); B = CEN / (12 * 5 * np.pi / 16)
W = (1 + ((F[None] - CEN[:, None]) / B[:, None]) ** 2) ** -4; W /= W.sum(1, keepdims=True)
lo, hi = (CEN >= 3000) & (CEN < 5000), CEN >= 5000
BROAD = (lo / lo.sum() - hi / hi.sum())[None]
X = np.c_[np.ones(14), np.log(CEN / 4500), BROAD[0]]
DETAIL = np.eye(14) - X @ np.linalg.pinv(X)
EAR = dB(P @ W.T)
lo2, hi2 = (F >= 3000) & (F < 5000), (F >= 5000) & (F <= 8000)
BAL = pd.Series({c: np.median(dB(P[IX[c]][:, lo2].mean(1)) - dB(P[IX[c]][:, hi2].mean(1))) for c in M.index})


def share(a, b, reader, sigma, x=EAR):
    """Share correct of one listener for codas a and b (rows of x)."""
    a, b = x[a] @ reader.T, x[b] @ reader.T; g, v = [], []
    for h in (0, 1):
        t = a[h::2].mean(0) - b[h::2].mean(0); u = t / max(np.linalg.norm(t), 1e-12)
        g.append((a[1 - h::2] @ u).mean() - (b[1 - h::2] @ u).mean())
        v.append((np.var(a @ u, ddof=1) + np.var(b @ u, ddof=1)) / 2 + sigma ** 2 * ((u @ reader) ** 2).sum())
    return Phi(np.mean(g) / math.sqrt(np.mean(v)) / math.sqrt(2))


def pairs(within=1e9, deep=None, far=None):
    out = []
    for tag, g in M.groupby("Tag"):
        g = g.sort_values("TsTo"); r = list(g[["TsTo", "codatype", "n", "handv", "depth", "whale"]].itertuples())
        for i, p in enumerate(r):
            for q in r[i + 1:]:
                if q.TsTo - p.TsTo > within: break
                if (p.codatype, p.n) != (q.codatype, q.n): continue
                d = abs(p.depth - q.depth)
                if deep is not None and not d <= deep: continue
                if far is not None and not d > far: continue
                out.append((tag, p.whale, p.Index, q.Index, p.handv + q.handv, q.TsTo - p.TsTo, d, abs(BAL[p.Index] - BAL[q.Index])))
    return pd.DataFrame(out, columns="tag whale a b labels gap_s depth_diff_m balance_diff_db".split())


def disjoint(x):
    used, keep = set(), []
    for r in x.sort_values("gap_s", kind="stable").itertuples():
        if not {r.a, r.b} & used: used |= {r.a, r.b}; keep.append(r.Index)
    return x.loc[keep]


def score(x):
    x = x.copy()
    for s in (1, 2, 4):
        x[f"broad_{s}"] = [share(IX[a], IX[b], BROAD, s) for a, b in zip(x.a, x.b)]
        x[f"detail_{s}"] = [share(IX[a], IX[b], DETAIL, s) for a, b in zip(x.a, x.b)]
    return x


def report(x, name):
    print(f"\n{name}: {len(x)} pairs, {x.tag.nunique()} tags, {x.whale.nunique()} whales {x.whale.value_counts().to_dict()}")
    for s in (1, 2, 4):
        w = x.groupby("whale")[[f"broad_{s}", f"detail_{s}"]].mean(); d = w[f"detail_{s}"] - w[f"broad_{s}"]
        loo = [d.drop(i).mean() for i in d.index] if len(d) > 1 else [np.nan]
        print(f"  noise {s} dB  broad {w.iloc[:, 0].mean():.3f}  detail {w.iloc[:, 1].mean():.3f}  difference {d.mean():+.3f}, without one whale {min(loo):+.3f} to {max(loo):+.3f}, whales above 0: {(d > 0).sum()}/{len(d)}")


mixed = lambda x: x[x.labels.isin(["ai", "ia"])]
print(f"{len(M)} labelled codas, {M.Tag.nunique()} tags, {M.whale.nunique()} whales; with usable depth {M.depth.notna().sum()}")
print("median depth", M.groupby("handv").depth.median().round(1).to_dict())

print("\n== Part 1 · balance matched within 1 dB")
one = score(disjoint(mixed(pairs()).query("balance_diff_db <= 1"))); report(one, "any depth")
rows = []                                                       # one coda against itself with the balance tilted by 8 dB
tilt = 10 ** (.8 * np.log(np.clip(F, 2500, 8000) / 3800) / np.log(6600 / 3800))
for r in one.itertuples():
    k = IX[r.a]; y = np.r_[EAR[k], dB(P[k] * tilt @ W.T)]; n = len(k)
    rows.append((r.whale, share(np.arange(n), np.arange(n, 2 * n), BROAD, 2, y), share(np.arange(n), np.arange(n, 2 * n), DETAIL, 2, y)))
print("edited sound, one coda with 8 dB tilt, noise 2 dB: broad %.3f, detail %.3f" % tuple(pd.DataFrame(rows, columns="w b d".split()).groupby("w").mean().mean()))

print("\n== Part 2 · depth")
two = score(disjoint(mixed(pairs(deep=5)).query("balance_diff_db <= 1"))); report(two, "2.1 both codas within 5 m")
print(f"  time between the two codas, median {two.gap_s.median():.0f} s; depth of the pairs, median {M.depth[two.a].median():.1f} m")
for name, kw in (("within 5 m", dict(deep=5)), ("more than 20 m apart", dict(far=20))):
    x = pairs(within=600, **kw); x["sort"] = np.where(x.labels.isin(["ai", "ia"]), "a-i", "same"); g = x.groupby(["whale", "sort"]).balance_diff_db.agg(["size", "median"]).unstack()
    ok = g[(g["size"] >= 5).all(axis=1)]["median"]; d = ok["a-i"] - ok["same"] if len(ok) else pd.Series(dtype=float)
    print(f"2.2 {name}, within 600 s: pairs {x.sort.value_counts().to_dict()}; {len(d)} whales with 5 of each")
    if len(d): print("  " + ok.round(2).assign(excess=d.round(2)).to_string().replace("\n", "\n  "))
    if len(d) > 1: print(f"  a-i minus same label, mean over whales {d.mean():+.2f} dB, without one whale {min(d.drop(i).mean() for i in d.index):+.2f} to {max(d.drop(i).mean() for i in d.index):+.2f}")
one["set"], two["set"] = "any depth", "within 5 m"
pd.concat([one, two])[["set", "tag", "whale", "a", "b", "gap_s", "depth_diff_m"] + [f"{k}_{s}" for s in (1, 2, 4) for k in ("broad", "detail")]].to_csv(HERE / "pairs.csv", index=False, float_format="%.3f")

print("\n== Part 3 · five letters, Atwood, sw061b")
clip = pd.read_csv(HERE / "clips.csv").set_index("coda")["clip"]; ref = {}
for q in csv.DictReader(gzip.open(HERE.parent / "click-letters/clicks.csv.gz", "rt")):
    if q["source"] == "S07" and Path(q["recording"]).stem.isdigit() and q["channel"] == "0": ref.setdefault(int(Path(q["recording"]).stem), []).append((float(q["t"]), q["letter"]))
K, raw = [], []
for coda, c in clip.items():
    x, sr = sf.read(CLIPS / f"{c}.wav", always_2d=True, dtype="float64"); x = x[:, 0]; r = R.loc[coda]
    t = .5 + np.r_[0, np.cumsum([r[f"ICI{j}"] for j in range(1, int(r.nClicks))])]
    s, b = L.measure(x, sr, t); z = L.shape(s, b); l = L.nearest(z)
    for j, (u, k) in enumerate(zip(t, l)):
        i = int(round(u * sr)); w = x[i - 240:i + 180] * 32768; w = w * np.sign(w[np.argmax(abs(w))]); d = np.diff(np.r_[0, w >= .95 * w.max(), 0]); run = (np.flatnonzero(d == -1) - np.flatnonzero(d == 1)).max()
        old = [v for v in ref.get(c, []) if abs(v[0] - u) < .004]
        K.append((c, coda, j + 1, L.NAMES[k], old[0][1] if old else "", int(w.max() >= 28000 and run >= 4)))
    raw.append((coda, c, z, len(t)))
K = pd.DataFrame(K, columns="clip coda click letter published overloaded".split()); K["label"] = M.handv.reindex(K.coda).values
q = K[K.published != ""]; print(f"{len(clip)} clips, {len(K)} clicks. Same letter as the published table: {(q.letter == q.published).sum()} of {len(q)}")
print(pd.crosstab(K.label, K.letter).reindex(columns=L.NAMES, fill_value=0).to_string())
top = K.groupby("coda").letter.agg(lambda v: max(L.NAMES, key=lambda n: ((v == n).sum(), -L.NAMES.index(n))))
D = pd.DataFrame(dict(letter=top, label=M.handv.reindex(top.index), clip=clip.reindex(top.index), depth=M.depth.reindex(top.index), balance=BAL.reindex(top.index)))
print("codas by most common letter\n" + pd.crosstab(D.label, D.letter).reindex(columns=L.NAMES, fill_value=0).to_string())
odd, even = D[D["clip"] % 2 == 1], D[D["clip"] % 2 == 0]
isi = [n for n in L.NAMES if ((odd.letter == n) & (odd.label == "i")).sum() / (odd.label == "i").sum() > ((odd.letter == n) & (odd.label == "a")).sum() / (odd.label == "a").sum()]
acc = lambda d: (d.letter[d.label == "i"].isin(isi).mean() + (~d.letter[d.label == "a"].isin(isi)).mean()) / 2
print(f"3.1 letters that mean i, from odd clips: {isi}; balanced accuracy on even clips {acc(even):.3f} ({len(even)} codas)")
AP = pairs(); AP = AP[AP.a.isin(D.index) & AP.b.isin(D.index)].copy(); AP["differ"] = D.letter[AP.a].values != D.letter[AP.b].values; AP["mixed"] = AP.labels.isin(["ai", "ia"])
for name, x in (("3.1 within 5 m", AP[AP.depth_diff_m <= 5]), ("3.2 balance matched", AP[AP.balance_diff_db <= 1]), ("3.2 balance 6 dB or more apart", AP[AP.balance_diff_db >= 6])):
    for nm, y in (("a-i", x[x["mixed"]]), ("same label", x[~x["mixed"]])):
        e = disjoint(y); print(f"{name}, {nm}: letters differ in {e.differ.sum()} of {len(e)} disjoint pairs ({y.differ.sum()} of {len(y)} in all)")
i = K[K.label == "i"]; print("3.3 i codas, clicks by letter\n" + pd.crosstab(i.overloaded.map({0: "clean", 1: "overloaded"}), i.letter).reindex(columns=L.NAMES, fill_value=0).to_string()); print("overloaded clicks in a codas:", int(K.overloaded[K.label == "a"].sum()), "of", (K.label == "a").sum())
Z, Y, H = [], [], []
lp = np.log(np.maximum(P, 1e-30)); pitch = L.PITCH[:23]
at = lambda c: np.array([np.interp(pitch, F, v) for v in lp[IX[c]]])
for coda, c, z, n in raw:
    if len(IX[coda]) == n: Z.append(L.standard(at(coda))); Y.append(z); H += [c % 2] * n
Z, Y, H = np.concatenate(Z), np.concatenate(Y), np.array(H); off = (Y - Z)[H == 1].mean(0); s = L.nearest(L.standard(Z + off))[H == 0] == L.nearest(Y)[H == 0]
print(f"3.4 letters from the published spectra keep {s.sum()} of {len(s)} clicks on even clips = {s.mean():.3f}; needed .700; A, O, U found again: {(s & np.isin(L.nearest(Y)[H == 0], [0, 1, 2])).sum()} of {np.isin(L.nearest(Y)[H == 0], [0, 1, 2]).sum()}")
if s.mean() >= .7:
    A = pd.DataFrame([(c, M.whale[c], M.handv[c], M.depth[c], max(L.NAMES, key=lambda n: ((v == n).sum(), -L.NAMES.index(n)))) for c in M.index for v in [np.array(L.NAMES)[L.nearest(L.standard(L.standard(at(c)) + off))]]], columns="coda whale label depth letter".split()); O = A[A.whale != "ATWOOD"]
    print("other whales, codas by most common letter\n" + pd.crosstab([O.whale, O.label], O.letter).reindex(columns=L.NAMES, fill_value=0).to_string())

print("\n== After the score (not in the plan)")
def borrowed(x, reader):
    """Is a on the right side of i along the mean direction of the other whales? Noise free. Suggested by the recount."""
    d = {r.Index: reader @ (EAR[IX[r.a]].mean(0) - EAR[IX[r.b]].mean(0)) * (1 if r.labels == "ai" else -1) for r in x.itertuples()}
    m = {w: np.mean([d[k] for k in v.index], 0) for w, v in x.groupby("whale")}
    hit = pd.Series({k: v @ np.mean([m[w] for w in m if w != x.whale[k]], 0) > 0 for k, v in d.items()}); g = hit.groupby(x.whale).agg(["sum", "size"])
    return f"{hit.sum()} of {len(hit)}, mean over whales {(g['sum'] / g['size']).mean():.3f}, by whale {dict((w, f'{int(r[0])}/{int(r[1])}') for w, r in zip(g.index, g.values))}"


print("direction learned on the other whales only")
for name, x in (("any depth", one), ("within 5 m", two)): print(f"  {name}: detail {borrowed(x, DETAIL)}\n    balance {borrowed(x, BROAD)}")
for name, kw in (("any depth", {}), ("within 5 m", dict(deep=5))):
    y = pairs(**kw); y = y[(y.balance_diff_db <= 1) & y.whale.isin(one.whale)]
    for l in ("aa", "ii"): report(score(disjoint(y[y.labels == l])), f"same label {l}, equal balance, {name}")
if s.mean() >= .7:
    g = pd.DataFrame({w: dict(i_as_I=(v.letter[v.label == "i"] == "I").mean(), a_not_I=(v.letter[v.label == "a"] != "I").mean(), a=(v.label == "a").sum(), i=(v.label == "i").sum()) for w, v in O.groupby("whale") if min((v.label == "a").sum(), (v.label == "i").sum()) >= 5}).T
    g["balanced"] = (g.i_as_I + g.a_not_I) / 2; print("I means i, other whales with 5 codas of each label\n" + g.round(2).to_string() + f"\nmean over whales {g.balanced.mean():.3f}")
    A["zone"] = pd.cut(A.depth, [-np.inf, 20, 40, np.inf], right=False, labels=["under 20 m", "20 to 40 m", "40 m or more"])
    for l in "ai":
        v = A[(A.label == l) & A.depth.notna()]; w = v.assign(I=v.letter == "I").groupby(["zone", "whale"], observed=True).I.agg(["size", "sum"])
        print(f"{l} codas written I, of all with a depth\n  " + "\n  ".join(f"{z}: " + ", ".join(f"{k} {int(r['sum'])}/{int(r['size'])}" for k, r in w.loc[z].iterrows()) + f" | all {int(w.loc[z]['sum'].sum())}/{int(w.loc[z]['size'].sum())}" for z in v.zone.cat.categories if z in w.index.get_level_values(0)))
    v = A[A.depth.between(5, 20, inclusive="left")]; print("5 to 20 m only, where a surface echo comes later than the 4.3 ms window:", {l: f"{(v.letter[v.label == l] == 'I').sum()}/{(v.label == l).sum()}" for l in "ai"})
z = D.assign(zone=pd.cut(D.depth, [-np.inf, 20, 40, np.inf], right=False, labels=["under 20 m", "20 to 40 m", "40 m or more"]))
print("from the sound itself, Atwood, codas by most common letter\n" + pd.crosstab([z.label, z.zone], z.letter).reindex(columns=L.NAMES, fill_value=0).to_string())
K.drop(columns="label").to_csv(HERE / "letters.csv", index=False)
