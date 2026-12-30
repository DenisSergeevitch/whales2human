"""How are the 2014 to 2016 rows of S28V, S01 and S82R sorted? Written after sunburst345's note in #4271.

Usage: python3 -I experiments/session-trend/by_whale.py S28V.xlsx S19A.csv DominicaCodas.csv S82R.xlsx
S28V has no times and no whale numbers. S19A has both for the same tags. A row is matched by tag,
number of clicks and the first four gaps to 0.1 ms, and only if that key is unique in both tables.
S01 and S82R are matched by codaNUM2018, which S19A keeps.
Whale numbers are compared inside one tag and one bout of S19A, because on sw061b the numbers of
the whales without the tag start again in every bout.
"""
import hashlib
import sys

import numpy as np
import pandas as pd

GAPS = ["ICI1", "ICI2", "ICI3", "ICI4"]


def key(tag, n, gaps):
    return [(t, int(k), *np.round(g, 4)) for t, k, g in zip(tag, n, gaps.fillna(0).to_numpy(float))]


def steps(d, order):
    """One line per step from a matched row to the next one of the same tag."""
    out = []
    for _, g in d.sort_values(order, kind="stable").groupby("tag", sort=False):
        b, w, t = g.Bout.to_numpy(), g.Whale.to_numpy(), g.TsTo.to_numpy()
        out.append(pd.DataFrame(dict(bout=b[1:] - b[:-1], whale=w[1:] - w[:-1], time=np.diff(t))))
    return pd.concat(out)


def say(name, d, order):
    s = steps(d, order)
    i = s[s.bout == 0]
    same, other = i[i.whale == 0], i[i.whale != 0]
    print(f"\n{name}\n  steps inside a tag: {len(s)}, back in time: {(s.time < 0).sum()}, to an earlier bout: {(s.bout < 0).sum()}\n"
          f"  steps inside a bout: {len(i)}, same whale: {len(same)} ({100 * len(same) / len(i):.1f}%), other whale: {len(other)}\n"
          f"  inside a bout, back in time: {(same.time < 0).sum()} within one whale, {(other.time < 0).sum()} between whales\n"
          f"  inside a bout, to a lower whale number: {(other.whale < 0).sum()}")


def main():
    for p in sys.argv[1:5]:
        print(hashlib.sha256(open(p, "rb").read()).hexdigest())
    v = pd.read_excel(sys.argv[1], sheet_name="FULL")
    v["row"] = np.arange(len(v))
    v = v[v.Year.between(2014, 2016)].copy()
    v["tag"] = v.REC.astype(str).str.extract(r"^(sw\d+[a-z])")[0]
    r = pd.read_csv(sys.argv[2])
    print(f"S28V rows of 2014 to 2016: {len(v)}, with a tag name in REC: {v.tag.notna().sum()}. S19A rows: {len(r)}")
    v = v[v.tag.notna()]
    v["key"], r["key"] = key(v.tag, v.NumClicks, v[GAPS]), key(r.Tag, r.nClicks, r[GAPS])
    v, u = (d[~d.key.duplicated(keep=False)] for d in (v, r))
    m = v[["key", "tag", "row"]].merge(u[["key", "TsTo", "Whale", "Bout", "codaNUM2018"]], on="key")
    print(f"matched: {len(m)} on {m.tag.nunique()} tags. Without time, whale or bout: {m[['TsTo', 'Whale', 'Bout']].isna().any(axis=1).sum()}. "
          f"Calls that share a start time on one tag: {m.duplicated(['tag', 'TsTo'], keep=False).sum()}")
    say("S28V, rows as listed", m, "row")
    say("The same calls by the clock of S19A", m, "TsTo")
    groups = [g for _, g in m.sort_values("row").groupby(["tag", "Bout"])]
    runs = m.sort_values("row").groupby("tag", sort=False).Bout.apply(lambda b: np.count_nonzero(np.diff(b)) + 1).sum()
    falls = [np.count_nonzero(np.diff(g.Whale) < 0) for g in groups]
    late = sum(np.count_nonzero(np.diff(h.TsTo) < 0) for g in groups for _, h in g.groupby("Whale"))
    print(f"\nWhole bouts, rows as listed: {len(groups)} bouts in {runs} runs of rows, {sum(g.Whale.nunique() > 1 for g in groups)} with two or more whales\n"
          f"  bouts where the whale number ever goes down: {np.count_nonzero(falls)}. Steps back in time among all calls of one whale in one bout: {late}")
    rng = np.random.default_rng(1)
    fake = []
    for _ in range(200):
        s = steps(m.assign(x=rng.permutation(len(m))).sort_values(["Bout", "x"]), "Bout")
        fake.append((s[s.bout == 0].whale == 0).mean())
    print(f"\nThe same calls shuffled inside each bout: same whale {100 * np.mean(fake):.1f}%")
    m["place"] = m.groupby("tag").TsTo.rank(method="first")
    d = np.concatenate([np.diff(g.place) for _, g in m.sort_values("row").groupby("tag")])
    print(f"Steps of the S28V list that lead to the next matched call by the clock: {np.count_nonzero(d == 1)} of {len(d)}")
    k = m[m.codaNUM2018.notna()].sort_values("row")
    print(f"Steps of the S28V list that go back in S01's key codaNUM2018: {sum((np.diff(g.codaNUM2018) < 0).sum() for _, g in k.groupby('tag'))} of {len(k) - k.tag.nunique()}")
    tables = {"S01 DominicaCodas.csv": pd.read_csv(sys.argv[3], low_memory=False), "S82R sheet allcodas": pd.read_excel(sys.argv[4], sheet_name="allcodas")}
    for name, d in tables.items():
        d = pd.DataFrame(dict(codaNUM2018=pd.to_numeric(d.codaNUM2018, errors="coerce"), row=np.arange(len(d)))).dropna()
        d = d.merge(r.assign(tag=r.Tag)[["codaNUM2018", "tag", "TsTo", "Whale", "Bout"]].dropna(), on="codaNUM2018", validate="one_to_one")
        say(f"{name}, {len(d)} matched calls, rows as listed", d, "row")
        say("The same calls by the clock of S19A", d, "TsTo")


main()
