"""One table of every call we found, with a diving label and how it is known. Rules unchanged from dive-templates/PLAN3.md: said diving = chance 90% or more AND first five clicks in under .5 s.
how: tag = the whale's own depth meter; echo depth = depth from echoes on the wearer's sound, wearer from the worksheets (wearer2018.py; before 25 December evening the loudest caller was taken, wrong in 4 of 76); rule = pattern and fast start, Dominica only; type = quick even five (5 clicks, gaps 50 to 125 ms, spread a quarter or less; 180 of 182 down on tags), other seas, direction never checked there. A fast start alone is not used there: 100 of 817 groups had it, nearly all long even runs of clicks, not calls.
Calls of 4 to 12 clicks. Detector finds that overlap a marked call, and exact repeats, are left out."""
import sys, os, json, glob, csv; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../dive-templates")
from fp import *
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H+"/.."); d, C, S = tags(); fast = lambda t: 4 < len(t) <= 12 and t[4]-t[0] < .5; quick = lambda t: len(t) == 5 and np.diff(t).min() >= .05 and np.diff(t).max() <= .125 and np.diff(t).std()/np.diff(t).mean() <= .25; mark = {}; cut = 0; O = []; gaps = {}
for i, (r, c) in enumerate(zip(d.itertuples(), C)):
    O.append(dict(id=f"tag_{r.tag}_{r.TsTo:.2f}", place="Dominica", source="tag tables", file=r.tag, start_s=r.TsTo, clicks=len(c), label="diving" if r.vertical_ms > .2 else "not diving", how="tag", chance=np.nan, fast_start=fast(c), depth_m=r.depth_m, down_m_per_s=r.vertical_ms, whale=r.whale, gaps=np.diff(c))); gaps.setdefault(len(c), []).append(i)
def twin(t):   # the same call already in the tag tables, gaps equal within .5 ms
    k = gaps.get(len(t), []); e = [np.abs(np.diff(C[i])-np.diff(t)).max() for i in k]; return O[k[int(np.argmin(e))]] if k and min(e) < .0005 else None
echo = {(x.file, round(x.t, 2), x.n): x.label for x in pd.read_csv("dive-labels/wearer2018.csv", keep_default_na=False).itertuples()}; J = pd.read_csv("dive-templates/judge_calls.csv"); c = pd.read_csv("dominica-remine/clean_calls.csv"); T = {(r.file, round(float(r.clicks_s.split()[0]), 3), r.n): np.array([float(v) for v in r.clicks_s.split()]) for r in c.itertuples()}; same = 0
for r in J.itertuples():
    t = T.get((r.file, round(r.t, 3), r.n)); assert t is not None, (r.file, r.t); w = twin(t) if r.set in ("clips", "mono clips") else None
    if w is not None: mark.setdefault(r.file, []).append((t[0], t[-1])); w["also_in"] = f"{r.file}@{r.t:.2f}"; same += 1; continue
    mark.setdefault(r.file, []).append((t[0], t[-1])); e = echo.get((r.file, round(r.t, 2), len(t)), ""); known = e != ""; dv = e == "diving" if known else (r.expert >= .9 and fast(t))
    O.append(dict(id=f"{r.file[:-5]}_{r.t:.2f}", place="Dominica", source=r.set, file=r.file, start_s=r.t, clicks=len(t), label="diving" if dv else ("not diving" if known else ""), how="echo depth" if known else ("rule" if dv else ""), chance=r.expert, fast_start=fast(t), gaps=np.diff(t)))
D = {o["file"]: o["calls"] for p in glob.glob("dominica-remine/parts/*.json") for o in json.load(open(p))}
for r in pd.read_csv("dive-templates/judge_unmarked.csv").itertuples():
    t = np.array(min((q for q in D[r.file] if len(q) == r.n), key=lambda q: abs(q[0]-r.t))); assert abs(t[0]-r.t) < .001; dv = r.det >= .9 and fast(t)
    if any(t[0] <= b+.05 and t[-1] >= a-.05 for a, b in mark.get(r.file, [])): cut += 1; continue
    O.append(dict(id=f"{r.file[:-5]}_{r.t:.2f}_found", place="Dominica", source=r.set+", found by detector only", file=r.file, start_s=r.t, clicks=len(t), label="diving" if dv else "", how="rule" if dv else "", chance=r.det, fast_start=fast(t), gaps=np.diff(t)))
P = pd.read_parquet("dive-letters/v2/letters_v2_five.parquet"); P = P[P.conf & ~P.source.str.contains("dominica|DSWP")]
for u, g in P.groupby("unit_uid"):
    g = g.sort_values("click_idx"); t = g.t_apex_s.to_numpy(); r = g.iloc[0]
    if len(t) != r.n_clicks_in_unit or len(t) < 3: continue
    O.append(dict(id=str(u), place=r.source, source="mined", file=r.file, start_s=float(t[0]), clicks=len(t), label="diving type" if quick(t) else "", how="type" if quick(t) else "", chance=np.nan, fast_start=fast(t), gaps=np.diff(t)))
A = pd.DataFrame(O); A["first_five_s"] = [g[:4].sum() if len(g) >= 4 else np.nan for g in A.gaps]; A["even"] = [bool(len(g) == 4 and g.min() >= .05 and g.max() <= .125 and g.std()/g.mean() <= .25) for g in A.gaps]; A["gaps_ms"] = [" ".join(f"{1000*x:.0f}" for x in g) for g in A.pop("gaps")]; n0 = len(A); A = A[(A.how == "tag") | ~A.duplicated("gaps_ms") | (A.clicks < 5)]; print("overlap a marked call", cut, "| exact repeats left out", n0-len(A)); A.to_csv(H+"/all_calls.csv", index=False); X = A[A.label.str.startswith("diving")]; X.to_csv(H+"/diving_calls.csv", index=False)
print("calls", len(A), "already in tag tables and joined", same); print(A.groupby(["place", "source"]).agg(calls=("id", "size"), files=("file", "nunique"), diving=("label", lambda s: s.str.startswith("diving").sum()), quick_even=("even", "sum"))); print(X.groupby(["label", "how"]).size())
q = A[A.how.isin(["tag", "echo depth"])]; print("check, known direction: fast start", {k: f"{(g.label[g.fast_start] == 'diving').sum()} of {g.fast_start.sum()}; all diving {(g.label == 'diving').sum()}" for k, g in q.groupby("how")}); pd.set_option("display.width", 200); print(X.groupby(["place", "source", "how"]).agg(diving=("id", "size"), files=("file", "nunique"), clicks_median=("clicks", "median"), chance=("chance", "mean")).to_string()); print(X[X.how == "type"][["file", "start_s", "gaps_ms"]].to_string()); u = X[X.how == "rule"]; print("rule group: clicks", u.clicks.value_counts().to_dict())
