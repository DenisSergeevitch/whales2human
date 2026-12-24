"""Do two voices change rhythm together? Readings are explained in choices.md."""
import json
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
TAGS = "sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b".split()
EPS = 1e-9
BASE = dict(prev_window=16.0, opening="prev", adjacency="all", dedup=True, prev_lookback=False,
            before="both", rec="REC", win_ref="own")

def load():
    d = pd.read_csv(HERE / "data/dominica_dialogues.csv")
    d["row"] = d.index + 2
    d["tag"] = d.REC.str[:6]
    d = d[d.tag.isin(TAGS)].copy()
    ici = [c for c in d if c.startswith("ICI")]
    d["g"] = list(d[ici].fillna(0).to_numpy())
    return d

def regular(c):
    g = c["g"][:4]
    return c["nClicks"] >= 5 and .36 - EPS <= g.sum() <= .6 + EPS and g.min() > 0 and g.max() <= 1.5 * g.min() + EPS

def split5(c):
    g = c["g"]
    return bool(c["nClicks"] == 5 and all(.2 - EPS <= x <= .32 + EPS for x in g[:2])
                and all(.1 - EPS <= x <= .2 + EPS for x in g[2:4]) and g[0] + g[1] >= 1.4 * (g[2] + g[3]) - EPS)

def opportunities(d, o):
    out = []
    for rec, r in d.groupby("REC", sort=False):
        calls = r.sort_values(["TsTo", "row"]).to_dict("records")
        seq = calls if o["adjacency"] == "all" else [c for c in calls if c["nClicks"] >= 2]
        for a, b in zip(seq, seq[1:]):
            lag = b["TsTo"] - a["TsTo"]
            if a["Whale"] == b["Whale"] or lag > 1.5 + EPS or min(a["nClicks"], b["nClicks"]) < 2:
                continue
            prevs = []
            for c in (a, b):
                k = next(i for i, x in enumerate(calls) if x["row"] == c["row"])
                p = [x for x in calls[:k] if x["Whale"] == c["Whale"]]
                if o["prev_lookback"]:
                    p = [x for x in p if regular(x)]
                if not p:
                    break
                p = p[-1]
                limit = a["TsTo"] if o["before"] == "both" else c["TsTo"]
                if not (p["TsTo"] + p["Duration"] < limit and c["TsTo"] - p["TsTo"] <= o["prev_window"] + EPS and regular(p)):
                    break
                prevs.append(p)
            if len(prevs) < 2:
                continue
            out.append(dict(date=a["tag"][:5], tag=a["tag"], recording=rec, row_earlier=a["row"], row_later=b["row"],
                            prev_row_earlier=prevs[0]["row"], prev_row_later=prevs[1]["row"], start=a["TsTo"],
                            lag_ms=lag * 1000, margin_ms=(lag - a["g"][0]) * 1000,
                            split_earlier=split5(a), split_later=split5(b), both=split5(a) and split5(b),
                            _k=(a["nClicks"], b["nClicks"]), _g=np.r_[a["g"], b["g"]]))
    out.sort(key=lambda x: x["row_earlier"])
    kept, dropped = [], []
    for x in out:
        m = next((y for y in kept if y["date"] == x["date"] and y["tag"] != x["tag"] and y["_k"] == x["_k"]
                  and abs(y["_g"] - x["_g"]).max() <= .010 and abs(y["lag_ms"] - x["lag_ms"]) <= 20), None) if o["dedup"] else None
        if m: dropped.append((x, m))
        else: kept.append(x)
    return kept, dropped

def figures(k):
    f = pd.DataFrame([{a: b for a, b in x.items() if a[0] != "_"} for x in k])
    def rot(cut):
        return float(sum(((r.lag_ms <= cut + 1e-6).sum() * r.both.sum()) / len(r) for _, r in f.groupby("recording")))
    n, n3 = f.lag_ms <= 250 + 1e-6, f.lag_ms <= 300 + 1e-6
    return f, dict(opportunities=len(f), recordings=int(f.recording.nunique()), near=int(n.sum()),
                   near_both_split=int((n & f.both).sum()), far=int((~n).sum()), far_both_split=int((~n & f.both).sum()),
                   near_300=int(n3.sum()), near_300_both_split=int((n3 & f.both).sum()), rotation_mean_near=round(rot(250), 4),
                   both_split_pairs=[dict(recording=r.recording, rows=[int(r.row_earlier), int(r.row_later)],
                                          lag_ms=round(r.lag_ms, 1), margin_ms=round(r.margin_ms, 1))
                                     for r in f[f.both].itertuples()])

VARIANTS = {
    "no_dedup": (dict(dedup=False), "Pairs recorded by two tags of one date are counted twice."),
    "adjacent_after_dropping_one_click_calls": (dict(adjacency="multi"), "One-click calls are removed before finding neighbours."),
    "previous_regular_call": (dict(prev_lookback=True), "Previous call means the last call of that role with a regular opening."),
    "previous_finished_before_own_start": (dict(before="own"), "Each previous call need only finish before its own role's new start."),
}

if __name__ == "__main__":
    d = load()
    kept, dropped = opportunities(d, BASE)
    f, prim = figures(kept)
    t = f.drop(columns=["date"]).rename(columns={"both": "both_split"})
    t[["lag_ms", "margin_ms"]] = t[["lag_ms", "margin_ms"]].round(1)
    t.to_csv(HERE / "opportunities.csv", index=False)
    prim["opportunity_table"] = t[["recording", "row_earlier", "row_later", "lag_ms", "margin_ms", "both_split"]].to_dict("records")
    other = {k: dict(reading=why, **figures(opportunities(d, {**BASE, **o})[0])[1]) for k, (o, why) in VARIANTS.items()}
    g = f.assign(near=f.lag_ms <= 250).groupby("tag")
    other["rotation_over_whole_tag"] = dict(reading="Outcomes slide within the whole tag deployment instead of one REC file.",
        rotation_mean_near=round(float(sum(r.near.sum() * r.both.sum() / len(r) for _, r in g)), 4))
    json.dump(dict(primary=prim, other=other), open(HERE / "answers.json", "w"), indent=1, default=lambda v: v.item())
    print(t.to_string())
    for x, y in dropped:
        print("repeat", x["recording"], x["row_earlier"], "=", y["recording"], y["row_earlier"], "offset", round(y["start"] - x["start"], 2), "both", x["both"], y["both"])
    print(json.dumps({k: v for k, v in prim.items() if k != "opportunity_table"}, indent=1))
    for k, v in other.items(): print(k, json.dumps(v))
