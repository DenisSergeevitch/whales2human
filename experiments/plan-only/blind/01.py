import sys, json
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment

root = sys.argv[1]
MONTH = {"מרץ": "03", "מאי": "05"}
GAPS = [f"ICI{i}" for i in range(1, 41)]


def iso(text):
    day, month, year = text.split("-")
    return f"{year}-{MONTH.get(month, month)}-{day}"


first = pd.read_excel(f"{root}/S81A/Shane_Annotations.xlsx", sheet_name="AllCodas")
second = pd.read_csv(f"{root}/S19A/dswp-2014-2016-retagged-maor-2025.csv", low_memory=False)
counts = {"rows_S81A": len(first), "rows_S19A": len(second)}
first = first[~first.codaNUM2018.duplicated(keep=False)]
second = second[~second.codaNUM2018.duplicated(keep=False)]
m = first.merge(second, on="codaNUM2018", suffixes=("_1", "_2"))
counts["shared_unique_keys"] = len(m)
counts["S81A_only_keys"] = len(first) - len(m)
g1 = m[[g + "_1" for g in GAPS]].fillna(0).to_numpy(float)
g2 = m[[g + "_2" for g in GAPS]].fillna(0).to_numpy(float)
linked = ((m.Tag_1 == m.Tag_2) & (m.REC_1 == m.REC_2) & (m.nClicks_1 == m.nClicks_2)
          & ((m.TsTo_1 - m.TsTo_2).abs() <= 1e-4) & (np.abs(g1 - g2).max(axis=1) <= 1e-4)).to_numpy()
needed = np.arange(40)[None, :] < (m.nClicks_1.to_numpy()[:, None] - 1)
valid = ((g1 > 0) | ~needed).all(axis=1) & ((g2 > 0) | ~needed).all(axis=1) & (m.nClicks_1 <= 41).to_numpy()
integer = np.array([float(a).is_integer() and float(b).is_integer() for a, b in zip(m.Whale_1, m.Whale_2)])
counts["excluded_link_mismatch"] = int((~linked).sum())
counts["excluded_invalid_gaps"] = int((linked & ~valid).sum())
counts["excluded_noninteger_role"] = int((linked & valid & ~integer).sum())
counts["raw_disputes_before_gap_exclusion"] = int((m.Whale_1 != m.Whale_2).sum())
m = m[linked & valid & integer]
e = pd.DataFrame(dict(key=m.codaNUM2018, tag=m.Tag_1, rec=m.REC_1, t=m.TsTo_1, date=m.Date_2.map(iso),
                      r1=m.Whale_1.astype(int), r2=m.Whale_2.astype(int))).reset_index(drop=True)
counts.update(eligible_shared_rows=len(e), dates=e.date.nunique(), recs=e.rec.nunique())


def agreement(group, fix_one=False):
    table = pd.crosstab(group.r1, group.r2)
    if not fix_one:
        r, c = linear_sum_assignment(-table.to_numpy())
        return int(table.to_numpy()[r, c].sum())
    fixed = int(table.loc[1, 1]) if 1 in table.index and 1 in table.columns else 0
    rest = table.drop(index=1, errors="ignore").drop(columns=1, errors="ignore").to_numpy()
    if rest.size == 0:
        return fixed
    r, c = linear_sum_assignment(-rest)
    return fixed + int(rest[r, c].sum())


def residuals(d):
    out = {"raw": int((d.r1 != d.r2).sum())}
    for name, keys in (("tag", ["tag"]), ("excerpt", ["tag", "rec"])):
        for fix in (False, True):
            out[name + ("_role1_fixed" if fix else "")] = len(d) - sum(agreement(g, fix) for _, g in d.groupby(keys))
    return out


def absorbed(r, model):
    return None if r["raw"] == 0 else 1 - r[model] / r["raw"]


def next_mark(d, role):
    nxt = {}
    d = d.sort_values(["rec", "t", "key"])
    for _, g in d.groupby(["rec", role]):
        k, t = g.key.to_list(), g.t.to_list()
        nxt.update({k[i]: k[i + 1] for i in range(len(k) - 1) if t[i + 1] - t[i] <= 10 + 1e-9})
    return nxt


def returns(d, a, b):
    x, y = next_mark(d, a), next_mark(d, b)
    kept = sum(y.get(k) == v for k, v in x.items())
    return {"n": len(x), "kept": kept, "rate": kept / len(x) if x else None,
            "dates": int(d[d.key.isin(x)].date.nunique())}


full = residuals(e)
counts["raw_disputes"] = full["raw"]
counts["dates_with_disputes"] = int(e[e.r1 != e.r2].date.nunique())
counts["disputes_by_date"] = {k: int(v) for k, v in (e.r1 != e.r2).groupby(e.date).sum().items()}
counts["rows_by_date"] = {k: int(v) for k, v in e.date.value_counts().sort_index().items()}
counts["residual"] = full
splits = {"forward": 0, "reverse": 0}
for _, g in e.groupby("rec"):
    splits["forward"] += int((g.groupby("r1").r2.nunique() > 1).sum())
    splits["reverse"] += int((g.groupby("r2").r1.nunique() > 1).sum())
counts["roles_split_within_rec"] = splits["forward"]
counts["roles_merged_within_rec"] = splits["reverse"]
fwd, rev = returns(e, "r1", "r2"), returns(e, "r2", "r1")
counts["returns_forward"], counts["returns_reverse"] = fwd, rev

models = ["tag", "tag_role1_fixed", "excerpt", "excerpt_role1_fixed"]
scores = {"agreement_unmodified": 1 - full["raw"] / len(e)}
scores.update({f"absorbed_{k}": absorbed(full, k) for k in models})
scores["returns_forward_rate"], scores["returns_reverse_rate"] = fwd["rate"], rev["rate"]
loo = {}
for day in sorted(e.date.unique()):
    d = e[e.date != day]
    r = residuals(d)
    loo[day] = {"raw": r["raw"], "absorbed_excerpt": absorbed(r, "excerpt"), "returns_rate": returns(d, "r1", "r2")["rate"]}
scores["leave_one_date_out"] = loo
for name, d in (("through_march_2015", e[e.date <= "2015-03-31"]), ("after_march_2015", e[e.date > "2015-03-31"])):
    r = residuals(d)
    scores[name] = {"rows": len(d), "raw": r["raw"], "absorbed_excerpt": absorbed(r, "excerpt"),
                    "forward": returns(d, "r1", "r2"), "reverse": returns(d, "r2", "r1")}

supported = full["raw"] >= 30 and counts["dates_with_disputes"] >= 3 and fwd["n"] >= 50 and fwd["dates"] >= 3
if not supported:
    verdict = "inconclusive"
elif min([scores["absorbed_excerpt"]] + [v["absorbed_excerpt"] if v["raw"] else 1 for v in loo.values()]) >= .9 and fwd["rate"] >= .99:
    verdict = "supported or holds"
else:
    verdict = "fails"
reason = (f"The plan calls rates inconclusive under 30 raw disputes or 50 returns over at least three dates: "
          f"{full['raw']} raw disputes on {counts['dates_with_disputes']} dates, {fwd['n']} forward returns on {fwd['dates']} dates.")
result = dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=reason, blocked=None, saw_published_result=False)
print(json.dumps(result, indent=1))
if len(sys.argv) > 2:
    json.dump(result, open(sys.argv[2], "w"), indent=1)
