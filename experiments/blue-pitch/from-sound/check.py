"""Most numbers of the page from the small tables beside this file. No download. Needs numpy and pandas.

    python3 check.py
"""
import os
from collections import Counter

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
T95 = {3: 3.182, 4: 2.776, 5: 2.571, 9: 2.262}  # two-sided 95% t values by degrees of freedom


def table(name):
    return pd.read_csv(os.path.join(HERE, name))


def slope(by_year):
    """Straight line through yearly values, with a 95% t interval."""
    x, y = by_year.index.to_numpy(float), by_year.to_numpy(float)
    b, a = np.polyfit(x, y, 1)
    se = np.sqrt(((y - a - b * x) ** 2).sum() / (len(x) - 2) / ((x - x.mean()) ** 2).sum())
    h = T95[len(x) - 2] * se
    return f"{b:+.3f} ({b - h:+.3f} to {b + h:+.3f})"


def drift(x, e):
    """Slope of single errors on x, with 1.96 standard errors."""
    b, a = np.polyfit(x, e, 1)
    return f"{b:+.4f} +-{1.96 * np.sqrt((e - a - b * x).var() / len(x) / x.var()):.4f}"


# ---------- hours ----------
H = table("hours.csv")
H["year"] = H.date.str[:4].astype(int)
H["doy"] = pd.to_datetime(H.date).dt.strftime("%j").astype(int)
U = H[H.used == 1]
print(f"hours read {len(H)}, used {len(U)}; calls: mine {U.mine9_calls.sum():,} (strict list {U.mine12_calls.sum():,}), "
      f"author's {U.author2_calls.sum():,}, on both lists {U.both_calls.sum():,}")
print(f"finds in the same sound played backwards: looser list (added later) {U.backwards9.sum():,} = {U.backwards9.sum() / U.mine9_calls.sum():.1%}, strict list (in no plan) {U.backwards12.sum()} = {U.backwards12.sum() / U.mine12_calls.sum():.1%}; looser list by year",
      ", ".join(f"{a} {b:.0%}" for a, b in (U.groupby("year").backwards9.sum() / U.groupby("year").mine9_calls.sum()).items()))
print("\nHz a year, mean of the hours with 3 or more calls")
for name, col in (("my start pitch", "mine9_start"), ("my middle pitch", "mine9_middle"), ("my start pitch, strict list", "mine12_start"),
                  ("my middle pitch, strict list", "mine12_middle"), ("author's pitch, same hours", "author2_pitch"), ("author's, 3.0 and more", "author3_pitch")):
    q = U[U[col.split("_")[0] + "_calls"] >= 3]
    y = q.groupby("year")[col].mean()
    days = np.c_[pd.get_dummies(q.year).to_numpy(float), (q.doy - 274) / 30, ((q.doy - 274) / 30) ** 2]
    held = pd.Series(np.linalg.lstsq(days, q[col], rcond=None)[0][: len(y)], index=y.index)
    print(f"  {name:30s} {slope(y)} | 2017 to 2023, one hydrophone {slope(y.loc[2017:2023])} | day of year held {slope(held)}")
    print("     ", ", ".join(f"{a} {b:.2f}" for a, b in y.items()), "| hours a year", ", ".join(str(n) for n in q.groupby("year").size()))
for name, col in (("my start pitch", "mine9_start"), ("my start pitch, strict list", "mine12_start"), ("author's pitch", "author2_pitch")):
    q = U[U[col.split("_")[0] + "_calls"] >= 3].groupby("year")[col].std()
    print(f"  scatter of the hours inside a year (standard deviation; plan v1 reckoned with 0.4 Hz), {name}: median year {q.median():.2f} Hz, from {q.min():.2f} in {q.idxmin()} to {q.max():.2f} in {q.idxmax()}")
print("\nhours that hold something else (added later): the same slopes without hours more than 3 Hz from the median hour of their year, and in the hours where the author's table has 3 or more calls too")
for col in ("mine9_start", "mine9_middle", "mine12_start", "mine12_middle"):
    q = U[U[col.split("_")[0] + "_calls"] >= 3]
    off = (q[col] - q.groupby("year")[col].transform("median")).abs()
    both, one = q[q.author2_calls >= 3], q[q.author2_calls >= 1]
    print(f"  {col:14s} without {(off > 3).sum()} of {len(q)} hours {slope(q[off <= 3].groupby('year')[col].mean())} | {len(both)} shared hours {slope(both.groupby('year')[col].mean())}")
    print(f"                 without the {(off > 1.5).sum()} hours more than 1.5 Hz away {slope(q[off <= 1.5].groupby('year')[col].mean())} | {len(one)} hours with 1 or more of the author's calls {slope(one.groupby('year')[col].mean())} | median hour of each year {slope(q.groupby('year')[col].median())}")
late26 = ["2026-09-17", "2026-09-22", "2026-10-25"]
for col in ("mine9_start", "mine9_middle"):
    q = U[U.mine9_calls >= 3]
    print(f"  {col:14s} without 17 and 22 September and 25 October 2026 only {slope(q[~q.date.isin(late26)].groupby('year')[col].mean())} | without 13 October 2022 only {slope(q[q.date != '2022-10-13'].groupby('year')[col].mean())}")
q = U[(U.mine9_calls >= 3) & (U.author2_calls == 0)]
print(f"  added later, hours with 3 or more calls of mine and none in the author's table: {len(q)}, by year", ", ".join(f"{a} {b}" for a, b in q.groupby("year").size().items()))
print("\nmine minus the author's, hours where both have 3 or more calls")
for mine in ("mine9_start", "mine9_middle", "mine12_start", "mine12_middle"):
    q = U[(U[mine.split("_")[0] + "_calls"] >= 3) & (U.author2_calls >= 3)]
    d = (q[mine] - q.author2_pitch).groupby(q.year).mean()
    print(f"  {mine:14s} slope of the difference {slope(d)}, constant {d.mean():+.2f} Hz, yearly rest rms {np.sqrt(((d - d.mean()) ** 2).mean()):.2f} Hz, largest {(d - d.mean()).abs().max():.2f} Hz in {(d - d.mean()).abs().idxmax()}, {len(q)} hours")
    q = q[q.author3_calls >= 3]
    d = (q[mine] - q.author3_pitch).groupby(q.year).mean()
    print(f"  {'':14s} against the author's calls of 3.0 and more: {slope(d)}, {len(q)} hours")

# ---------- plan v1, which pools all calls of a year ----------
M = table("matched.csv")
M["year"] = M.date.str[:4].astype(int)
print("\nplan v1: all calls of a year pooled, hours where both lists have a call")
for mine, least in (("mine9", 0), ("mine12", 12)):
    q = U[(U[mine + "_calls"] > 0) & (U.author2_calls > 0)]
    pooled = lambda col, n: (q[col] * q[n]).groupby(q.year).sum() / q[n].groupby(q.year).sum()
    for point in ("start", "middle"):
        d = pooled(f"{mine}_{point}", mine + "_calls") - pooled("author2_pitch", "author2_calls")
        shared = M[M.my_score >= least]
        one = (shared["my_" + point] - shared.author_pitch).median()
        far = [", ".join(f"{a} {b:+.2f}" for a, b in (d - c).items() if abs(b) > 0.25) or "none" for c in (one, d.mean())]
        own = pooled(f"{mine}_{point}", mine + "_calls")
        print(f"  {'looser' if least == 0 else 'strict'} list, {point:6s} {len(q)} hours, own slope {slope(own)}, slope of mine minus the author's {slope(d)}; years more than 0.25 Hz off after the constant of single calls ({one:+.2f}): {far[0]}; added later, after the mean difference ({d.mean():+.2f}): {far[1]}")

# ---------- no finder ----------
S = table("spectrum.csv")
f = S.hz.to_numpy()


def centre(v, lo, hi, base):
    """Centre of the upper half of the hump between lo and hi, above a straight line through the base bands."""
    k = np.any([(f >= a) & (f <= b) for a, b in base], axis=0)
    e = v - np.polyval(np.polyfit(f[k], v[k], 1), f)
    q = (f >= lo) & (f <= hi)
    w = np.clip(e[q], 0, None)
    c = w >= w.max() / 2
    return (f[q][c] * w[c]).sum() / w[c].sum()


y = pd.Series({int(c): centre(S[c].to_numpy(), 37, 50, ((30, 36), (52, 58))) for c in S.columns[1:]})
print("\nhump of the average spectrum, no finder:", slope(y), "|", ", ".join(f"{a} {b:.2f}" for a, b in y.items()))

# ---------- planted calls ----------
P = table("planted.csv")
P["year"] = P.hour.str[:4].astype(float)
for cut in (9, 12):
    q = P[(P.found == 1) & (P.score >= cut)]
    e1, e2 = q.read_start - q.true_start, q.read_middle - q.true_middle
    print(f"\nplanted calls {len(P)}, found at score {cut}: {len(q)}; error by year, Hz a year: start {drift(q.year, e1)}, middle {drift(q.year, e2)}; "
          f"spread start {e1.std():.2f}, middle {e2.std():.2f} Hz")
    each = pd.DataFrame({"start": e1, "middle": e2}).groupby([q.year, q.hour]).mean().reset_index()
    print(f"  added later, one value for each of {P.hour.nunique()} hours: start {drift(each.year, each.start)}, middle {drift(each.year, each.middle)}; share found {len(q) / len(P):.0%}")

print("\nplanted calls: does the error depend on the true pitch or on the level put in? (planned in v1; the slope with 1.96 standard errors)")
P["empty_hour"] = P.hour.isin(H[H.used == 0].date + "_" + H[H.used == 0].hour.map("{:02d}".format))
for name, q0 in (("all", P), ("added later, without the hour that this page drops", P[~P.empty_hour])):
    for cut in (9, 12):
        q = q0[(q0.found == 1) & (q0.score >= cut)]
        e1, e2 = q.read_start - q.true_start, q.read_middle - q.true_middle
        print(f"  {name}, score {cut}: found {len(q)} of {len(q0)}; Hz per Hz of true pitch: start {drift(q.true_start, e1)}, middle {drift(q.true_middle, e2)}; Hz per dB: start {drift(q.level_in, e1)}, middle {drift(q.level_in, e2)}; Hz a year: start {drift(q.year, e1)}, middle {drift(q.year, e2)}")
q = P[~P.empty_hour].copy()
for name, col, edges in (("true start pitch (1 s after the start), Hz (edges added later)", "true_start", list(range(36, 51, 2))), ("level put in, dB", "level_in", list(range(8, 27, 3)))):
    g = pd.cut(q[col], edges)
    assert g.notna().all(), "a call lies in no group"
    n = q.groupby(g, observed=False).size()
    print(f"  by {name}: {' + '.join(map(str, n))} = {n.sum()} of {len(q)} calls")
    for i in n.index:
        p = q[g == i]
        parts = []
        for cut, title in ((9, "looser"), (12, "strict")):
            f1 = p[(p.found == 1) & (p.score >= cut)]
            parts.append(f"{title} list found none" if not len(f1) else f"{title} list found {len(f1)} = {len(f1) / len(p):.0%}, error start {(f1.read_start - f1.true_start).mean():+.3f}, middle {(f1.read_middle - f1.true_middle).mean():+.3f}")
        print(f"    {i.left} to {i.right}: {len(p)} calls; " + "; ".join(parts))
print(f"  true start pitch from {q.true_start.min():.2f} to {q.true_start.max():.2f} Hz: the program draws the frequency at the very start from 38 to 50 Hz, and the pitch is judged 1 s later")

# ---------- blind readers ----------
R = table("readers.csv")
R["year"] = R.year.astype(int)
ans = R[["reader1", "reader2", "reader3"]]
R["verdict"] = [c[0][0] if (c := Counter(r).most_common())[0][1] >= 2 else "no majority" for r in ans.to_numpy().tolist()]
print("\nblind readers, majority of three")
print(pd.crosstab(R.source, R.verdict).to_string())
assert pd.crosstab(R.source, R.verdict).to_numpy().sum() == len(R) == 484
R["here"] = R.verdict == "here"
pairs = [(ans.iloc[:, a] == ans.iloc[:, b]).mean() for a, b in ((0, 1), (0, 2), (1, 2))]
print("two readers give the same answer:", ", ".join(f"{p:.0%}" for p in pairs))
for name, parts in (("mine, looser list", ("mine_9_12", "mine_12up")), ("author's, 2.0 and more", ("author_2_3", "author_3up"))):
    q = R[R.source.isin(parts)]
    w = q.groupby(["year", "source"]).here.mean().unstack()
    n = pd.DataFrame({"a": U.groupby("year").mine9_calls.sum() - U.groupby("year").mine12_calls.sum(), "b": U.groupby("year").mine12_calls.sum()}) if "mine_9_12" in parts else \
        pd.DataFrame({"a": U.groupby("year").author2_calls.sum() - U.groupby("year").author3_calls.sum(), "b": U.groupby("year").author3_calls.sum()})
    n.columns = parts
    share = (w[list(parts)] * n).sum(axis=1) / n.sum(axis=1)
    k, nn = q.groupby(["year", "source"]).here.sum().unstack()[list(parts)].to_numpy(), q.groupby(["year", "source"]).size().unstack()[list(parts)].to_numpy()
    draw = (np.random.default_rng(0).binomial(nn, k / nn, (4000, *k.shape)) / nn * n.to_numpy()).sum(axis=(1, 2)) / n.sum().sum()
    print(f"  {name}: added later, 95% range of the weighted share {np.percentile(draw, 2.5):.0%} to {np.percentile(draw, 97.5):.0%}")
    print(f"  {name}: a B call starts there in {(w[list(parts)] * n).sum().sum() / n.sum().sum():.0%} when weighted to the real mix; by year", ", ".join(f"{a} {b:.0%}" for a, b in share.items()))
    if "mine_9_12" in parts:
        open_ones = q[q.verdict.isin(["cannot_tell", "no majority"])]
        yes = (q.assign(here=q.here | q.index.isin(open_ones.index)).groupby(["year", "source"]).here.mean().unstack()[list(parts)] * n).sum().sum() / n.sum().sum()
        print(f"  {name}: {len(open_ones)} picture without a clear majority; counted as no {(w[list(parts)] * n).sum().sum() / n.sum().sum():.2%}, counted as yes {yes:.2%}")
        v = q.assign(k=q.verdict.isin(["here", "elsewhere"])).groupby(["year", "source"]).k.mean().unstack()[list(parts)]
        print(f"  {name}: not confirmed {(~q.here).sum()} of {len(q)}: " + ", ".join(f"{b} {a}" for a, b in q.verdict[~q.here].value_counts().items()) + f"; with a B call elsewhere in the picture counted as confirmed too: {(v * n).sum().sum() / n.sum().sum():.2%}, strict list {q.verdict[q.source == 'mine_12up'].isin(['here', 'elsewhere']).sum()} of {(q.source == 'mine_12up').sum()}")
        print(f"  mine, strict list alone: {q[q.source == 'mine_12up'].here.sum()} of {(q.source == 'mine_12up').sum()} = {q[q.source == 'mine_12up'].here.mean():.1%}, weighted by the calls of each year {(w['mine_12up'] * n['mine_12up']).sum() / n['mine_12up'].sum():.2%}")
q = R[R.here & R.source.isin(["mine_9_12", "mine_12up", "author_2_3", "author_3up"])]
near = q.sort_values(["date", "second_of_day"])
twice = (near.date == near.date.shift()) & (near.second_of_day - near.second_of_day.shift() < 1)
print(f"  {len(q)} confirmed pictures of both lists show {len(q) - twice.sum()} different calls; drawn from both lists:", ", ".join(near[twice].date))
y = q.groupby("year").read_hz.mean()
print("  added later, pitch read off the pictures, axis shifted by a hidden amount:", slope(y), "|", ", ".join(f"{a} {b:.2f}" for a, b in y.items()))

q = R[R.here & R.source.isin(["author_2_3", "author_3up"])]
print(f"  the {len(q)} author's calls that readers confirm: largest distance of the start read from the listed time {(q.read_start_s + 0.85).abs().max():.2f} s")
print(f"  the {len(q)} author's calls that readers confirm: pitch in the table", slope(q.groupby("year").table_hz.mean()), "| added later, read off the pictures", slope(q.groupby("year").read_hz.mean()))

# ---------- the 33 sample calls ----------
C = table("calls33.csv")
C["here"] = [Counter(r).most_common(1)[0] == ("here", 3) or Counter(r)["here"] >= 2 for r in C[["reader1", "reader2", "reader3"]].to_numpy().tolist()]
print(f"\n33 sample calls: readers see a B call starting there in {C.here.sum()}, my finder has one within 4 s in {C.my_score.notna().sum()}, both {(C.here & C.my_score.notna()).sum()}, neither {(~C.here & C.my_score.isna()).sum()}")
for name, shift in (("the listed time", 0.85), ("second 0 of the picture, the listed time + 0.85 s", 0)):
    late = (C[C.here].read_start_s + shift).abs()
    print(f"start read by the readers (median of three), distance from {name}: within 1 s in {(late <= 1).sum()}, within 2 s in {(late <= 2).sum()}, largest {late.max():.2f} s")
d = (C.author_pitch - C.my_middle).dropna()
print(f"author's pitch minus my middle pitch in the {len(d)} calls my finder has: within 0.5 Hz after one constant ({d.median():.2f} Hz) in {((d - d.median()).abs() <= 0.5).sum()}")
print("not here:", "; ".join(f"row {r.row} {r.source_file} {r.start_s:.0f} s, starts elsewhere" for r in C[~C.here].itertuples()))

# ---------- single calls on both lists ----------
M["hour"] = M.second_of_day // 3600
rng = np.random.default_rng(0)
more = M.groupby(["date", "hour"]).date.transform("size") > 1
once = M.groupby(["date", "hour"]).author_pitch.transform(lambda v: np.roll(v.to_numpy(), 1))  # the row before, not in order of time
intime = M.sort_values(["date", "second_of_day"]).groupby(["date", "hour"]).author_pitch.transform(lambda v: np.roll(v.to_numpy(), 1)).reindex(M.index)
print(f"\n{len(M):,} calls on both lists = {len(M) / U.author2_calls.sum():.0%} of the author's and {len(M) / U.mine9_calls.sum():.0%} of mine; of mine by year",
      ", ".join(f"{a} {b:.0%}" for a, b in (M.groupby("year").size() / U.groupby("year").mine9_calls.sum()).items()))
print("  of the author's by year", ", ".join(f"{a} {b:.0%}" for a, b in (M.groupby("year").size() / U.groupby("year").author2_calls.sum()).items()))
for col in ("my_start", "my_middle"):
    x = M[col] - M.author_pitch
    c = x.median()
    mixed = [((M[col] - M.groupby(["date", "hour"]).author_pitch.transform(lambda v: rng.permutation(v.to_numpy())) - c)[more].abs() <= 0.5).mean() for _ in range(20)]
    print(f"  {col}: {-c:.2f} Hz below the author's pitch; after that one constant {(x.sub(c).abs() <= 0.5).mean():.1%} within 0.5 Hz (author's calls of the same hour mixed up, a call may keep its own: {np.mean(mixed):.1%}; every call with another of its hour, the row before it in the table: {((M[col] - once - c)[more].abs() <= 0.5).mean():.1%}, the call before it in time: {((M[col] - intime - c)[more].abs() <= 0.5).mean():.1%}; {(~more).sum()} calls alone in their hour left out); by year",
          ", ".join(f"{a} {-b:.2f}" for a, b in x.groupby(M.year).mean().items()))
e = M.my_middle + rng.normal(0, 0.38, len(M))  # the middle pitch made as inexact as the start pitch (0.40 against 0.13 Hz for planted calls)
x = e - M.author_pitch
print(f"  added later, my_middle with the start's error added: {(x.sub(x.median()).abs() <= 0.5).mean():.1%} within 0.5 Hz")
y = (M.my_start - M.my_middle).groupby(M.year).mean()
print("  added later, my start minus my middle pitch, by year:", slope(y))

# ---------- louder and fainter calls ----------
L = table("levels.csv")
print("\nfour equal classes of level")
for (cut, col) in ((9, "start"), (9, "middle"), (12, "start"), (12, "middle")):
    w = L[L.cutoff == cut].pivot(index="year", columns="level_class", values=col)
    n = L[L.cutoff == cut].pivot(index="year", columns="level_class", values="calls")
    print(f"  {'looser' if cut == 9 else 'strict'} list, {col}: all calls pooled {slope((w * n).sum(axis=1) / n.sum(axis=1))} | equal weight to each class {slope(w.mean(axis=1))} | each class", ", ".join(slope(w[i]).split()[0] for i in w))

# ---------- calls the author's table does not have ----------
X = table("missed.csv")
print("\nmy calls that the author's table does not have, looser list, by four equal classes of level (faintest first)")
g = X.groupby("level_class")
print("  missed", ", ".join(f"{a:,} of {b:,} ({a / b:.0%})" for a, b in zip(g.missed.sum(), g.calls.sum())))
w = X.pivot(index="year", columns="level_class", values="missed") / X.pivot(index="year", columns="level_class", values="calls")
print("  share missed by year and class:", "; ".join(f"{y} " + " ".join(f"{v:.0%}" for v in r) for y, r in zip(w.index, w.to_numpy())))
d = X.assign(d=X.middle_missed - X.middle_shared).pivot(index="year", columns="level_class", values="d")
print("  middle pitch, missed minus shared, change a year inside each class:", ", ".join(slope(d[c]) for c in d))
