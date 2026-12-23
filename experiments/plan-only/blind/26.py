import sys, json
from collections import Counter, defaultdict
from decimal import Decimal as Dec
from fractions import Fraction as F
import numpy as np, pandas as pd

root = sys.argv[1]
MONTH = {"מרץ": "03", "מאי": "05"}
SELECTED = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
EPS = 1e-12
DRAWS = 99999


def iso(text):
    day, month, year = text.split("-")
    return f"{year}-{MONTH.get(month, month)}-{day}"


def load(path):
    t = pd.read_csv(path, dtype=str, keep_default_na=False)
    out = []
    for i, r in enumerate(t.to_dict("records")):
        n = int(r["nClicks"])
        gaps = [Dec(r[f"ICI{k}"]) for k in range(1, n) if f"ICI{k}" in r]
        start = Dec(r["TsTo"])
        out.append(dict(row=i, rec=r["REC"], tag=r["REC"][:6], n=n, gaps=gaps, role=int(r["Whale"]),
                        t=start, end=start + sum(gaps, Dec(0)), date=iso(r["Date"]) if "Date" in r else None))
    return out


s01 = load(f"{root}/S01/sperm-whale-dialogues.csv")
s19 = load(f"{root}/S19A/dswp-2014-2016-retagged-maor-2025.csv")
date_of = {r["tag"]: r["date"] for r in s19}
wearer = defaultdict(list)
for r in s01 + s19:
    if r["role"] == 1:
        wearer[date_of[r["tag"]], r["n"]].append(r)


def copied(r):
    return any(o["tag"] != r["tag"] and all(abs(a - b) < Dec("0.002") for a, b in zip(o["gaps"], r["gaps"]))
               for o in wearer[date_of[r["tag"]], r["n"]])


def interior(r):
    c = np.cumsum([float(g) for g in r["gaps"]])
    return c[:3] / c[3]


def select(tags):
    why, quads = Counter(), []
    recs = defaultdict(list)
    for r in s01:
        if r["tag"] in tags:
            recs[r["rec"]].append(r)
    for rec, rows in recs.items():
        rows.sort(key=lambda r: r["t"])
        starts = Counter(r["t"] for r in rows)
        for b in rows:
            if b["role"] != 1:
                continue
            why["role1_onsets"] += 1
            before = [r for r in rows if r["t"] < b["t"]]
            own = [r for r in before if r["role"] == 1]
            if copied(b):
                why["B_matches_other_tag"] += 1; continue
            if not own:
                why["no_P"] += 1; continue
            p, a = own[-1], before[-1]
            if a["role"] == 1:
                why["preceding_onset_is_role1"] += 1; continue
            if copied(p):
                why["P_matches_other_tag"] += 1; continue
            if min(p["t"], a["t"]) < b["t"] - 10:
                why["P_or_A_outside_10s"] += 1; continue
            if max(p["end"], a["end"]) >= b["t"]:
                why["P_or_A_unfinished_at_B"] += 1; continue
            prior = [r for r in rows if r["t"] < a["t"] and r["role"] == a["role"]]
            if not prior or prior[-1]["t"] < a["t"] - 30 or prior[-1]["end"] >= a["t"]:
                why["no_valid_D"] += 1; continue
            d = prior[-1]
            if any(starts[r["t"]] > 1 for r in (d, p, a, b)):
                why["tied_start"] += 1; continue
            if not d["t"] < p["t"] < a["t"]:
                why["order_not_DPAB"] += 1; continue
            why["ordered_quadruples"] += 1
            if any(r["n"] != 5 for r in (d, p, a, b)):
                why["not_all_five_click"] += 1; continue
            quads.append(dict(rec=rec, date=date_of[b["tag"]], role=a["role"], tb=b["t"], rows=[r["row"] for r in (d, p, a, b)],
                              D=interior(d), P=interior(p), A=interior(a), B=interior(b),
                              nonoverlap=d["end"] < p["t"] and p["end"] < a["t"],
                              margin=max(p["end"], a["end"]) + Dec("0.1") <= b["t"]))
    return quads, why


def dist(a, b):
    return np.abs(a - b).mean(axis=-1)


def cosine(x, y):
    size = np.linalg.norm(x, axis=-1) * np.linalg.norm(y, axis=-1)
    return np.where(size > 0, (x * y).sum(-1) / np.where(size > 0, size, 1), 0.0)


def sign(z):
    return np.where(np.abs(z) <= EPS, 0, np.sign(z)).astype(int)


def make_blocks(quads):
    g = defaultdict(list)
    for q in quads:
        g[q["rec"], q["role"]].append(q)
    out = []
    for key in sorted(g):
        qs = sorted(g[key], key=lambda q: q["tb"])
        n = len(qs)
        if n < 2:
            continue
        D, P, A, B = (np.array([q[k] for q in qs]) for k in "DPAB")
        at = (np.arange(n)[None, :] + np.arange(n)[:, None]) % n
        u = dist(D[at], P[None]) - dist(A[at], P[None])
        v = dist(P[None], A[at]) - dist(B[None], A[at])
        x, y = (A - D)[at], np.broadcast_to((B - P)[None], (n, n, 3))
        su, sv = sign(u), sign(v)
        out.append(dict(key=key, date=qs[0]["date"], n=n, qs=qs, u=u, v=v, su=su, sv=sv,
                        twice=np.where(su * sv > 0, 2, np.where(su * sv < 0, 0, 1)),
                        copy=cosine(x, y), mirror=cosine(-x[..., ::-1], y),
                        pp=(su > 0) & (sv > 0), mm=(su < 0) & (sv < 0)))
    return out


def contrast(blocks, field, scale=1.0):
    n, obs, ref, nz = Counter(), Counter(), Counter(), Counter()
    for b in blocks:
        s = b[field].sum(axis=1) * scale
        n[b["date"]] += b["n"]; obs[b["date"]] += s[0]; ref[b["date"]] += s.mean(); nz[b["date"]] += s[1:].mean()
    days, total = sorted(n), sum(n.values())
    out = {k: float(np.mean([c[d] / n[d] for d in days])) for k, c in (("observed", obs), ("reference", ref), ("nonzero_reference", nz))}
    out["excess"] = out["observed"] - out["reference"]
    out["pooled"] = {"observed": float(sum(obs.values()) / total), "reference": float(sum(ref.values()) / total)}
    out["pooled"]["excess"] = out["pooled"]["observed"] - out["pooled"]["reference"]
    out["by_date"] = {d: {"n": n[d], "observed": float(obs[d] / n[d]), "reference": float(ref[d] / n[d])} for d in days}
    return out


def exact_tail(blocks):
    n = Counter()
    for b in blocks:
        n[b["date"]] += b["n"]
    pmf = {F(0): F(1)}
    for day in sorted(n):
        hits = {0: F(1)}
        for b in blocks:
            if b["date"] != day:
                continue
            options, new = Counter(int(x) for x in b["twice"].sum(axis=1)), defaultdict(F)
            for h, p in hits.items():
                for o, c in options.items():
                    new[h + o] += p * F(c, b["n"])
            hits = new
        new = defaultdict(F)
        for a, p in pmf.items():
            for h, q in hits.items():
                new[a + F(h, 2 * n[day] * len(n))] += p * q
        pmf = new
    observed = sum(F(int(b["twice"][0].sum()), 2 * n[b["date"]] * len(n)) for b in blocks)
    return float(sum(p for v, p in pmf.items() if v >= observed))


def drawn_tails(blocks):
    n = Counter()
    for b in blocks:
        n[b["date"]] += b["n"]
    rng = np.random.default_rng(20261220)
    totals = {k: np.zeros(DRAWS) for k in ("copy", "mirror")}
    seen = {k: 0.0 for k in totals}
    for b in blocks:
        k = rng.integers(0, b["n"], size=DRAWS)
        for f in totals:
            s = b[f].sum(axis=1) / (n[b["date"]] * len(n))
            totals[f] += s[k]; seen[f] += s[0]
    return {f: float((1 + (totals[f] >= seen[f] - EPS).sum()) / (DRAWS + 1)) for f in totals}


def summary(quads):
    blocks = make_blocks(quads)
    if not blocks:
        return {"n": 0}
    out = {"n": sum(b["n"] for b in blocks), "dates": len({b["date"] for b in blocks}), "blocks": len(blocks)}
    for name, field, scale in (("concordance", "twice", .5), ("copy", "copy", 1), ("mirror", "mirror", 1)):
        c = contrast(blocks, field, scale)
        out[name] = {k: c[k] for k in ("observed", "reference", "excess")} | {"pooled_excess": c["pooled"]["excess"]}
    return out


quads, why = select(SELECTED)
spare, _ = select(["sw103a"])
blocks = make_blocks(quads)
rot = [q for b in blocks for q in b["qs"]]
per_day = Counter(q["date"] for q in rot)
su = np.concatenate([b["su"][0] for b in blocks]); sv = np.concatenate([b["sv"][0] for b in blocks])


def cells(a, b):
    return {"approach_approach": int(((a > 0) & (b > 0)).sum()), "approach_recede": int(((a > 0) & (b < 0)).sum()),
            "recede_approach": int(((a < 0) & (b > 0)).sum()), "recede_recede": int(((a < 0) & (b < 0)).sum()),
            "ties": int(((a == 0) | (b == 0)).sum())}


au = np.array([dist(q["D"], q["P"]) - dist(q["A"], q["P"]) for q in quads])
av = np.array([dist(q["P"], q["A"]) - dist(q["B"], q["A"]) for q in quads])
rec_sizes = Counter(q["rec"] for q in rot)
largest = min(rec_sizes, key=lambda r: (-rec_sizes[r], r))
counts = dict(selection=dict(why), five_click_quadruples=len(quads), nonoverlap=sum(q["nonoverlap"] for q in quads),
              sw103a_quadruples=len(spare), all_by_date=dict(Counter(q["date"] for q in quads)), all_cells=cells(sign(au), sign(av)),
              rotatable=len(rot), blocks=len(blocks), block_sizes=[b["n"] for b in blocks], excluded_single_blocks=len(quads) - len(rot),
              rotatable_by_date=dict(per_day), cells=cells(su, sv), initial_approach=int((su > 0).sum()),
              initial_recede=int((su < 0).sum()), largest_rec=largest, largest_rec_turns=rec_sizes[largest])

scores = {"concordance": contrast(blocks, "twice", .5), "copy": contrast(blocks, "copy"), "mirror": contrast(blocks, "mirror"),
          "approach_approach": contrast(blocks, "pp"), "recede_recede": contrast(blocks, "mm")}
tails = {"concordance": exact_tail(blocks), **drawn_tails(blocks)}
scores["tails"] = tails
scores["adjusted_tails"] = adj = {k: min(1.0, 3 * v) for k, v in tails.items()}
scores["conditional_rates"] = {"approach_after_approach": float((sv[su > 0] > 0).mean()), "recede_after_recede": float((sv[su < 0] < 0).mean())}
scores["mean_raw_change"] = {"u": float(np.concatenate([b["u"][0] for b in blocks]).mean()), "v": float(np.concatenate([b["v"][0] for b in blocks]).mean())}
scores["all_quadruples_concordance"] = float(np.where(sign(au) * sign(av) > 0, 1, np.where(sign(au) * sign(av) < 0, 0, .5)).mean())

guards = {"nonoverlap": [q for q in quads if q["nonoverlap"]],
          "without_sw085a001_2121": [q for q in quads if q["rec"] != "sw085a001_2121"],
          "without_largest_rec": [q for q in quads if q["rec"] != largest],
          "margin_100ms": [q for q in quads if q["margin"]]}
guards.update({f"without_{d}": [q for q in quads if q["date"] != d] for d in sorted(per_day)})
scores["safeguards"] = safe = {k: summary(v) for k, v in guards.items()}

big_actual, big_rot = [0, 0], [0.0, 0.0]
for b in blocks:
    ok = (np.abs(b["u"]) > .005) & (np.abs(b["v"]) > .005)
    big_actual[0] += int(ok[0].sum()); big_actual[1] += int((ok & (b["twice"] == 2))[0].sum())
    big_rot[0] += ok.sum() / b["n"]; big_rot[1] += (ok & (b["twice"] == 2)).sum() / b["n"]
scores["large_moves"] = {"actual_turns": big_actual[0], "actual_rate": big_actual[1] / max(big_actual[0], 1),
                         "rotated_mean_turns": float(big_rot[0]), "rotated_rate": float(big_rot[1] / big_rot[0])}
example = [i for i, q in enumerate(quads) if q["rows"] in ([1716, 1717, 1718, 1719], [1715, 1716, 1717, 1718])]
scores["earlier_example"] = [{"rows_zero_based": quads[i]["rows"], "u": float(au[i]), "v": float(av[i])} for i in example]

support = len(rot) >= 80 and sum(c >= 5 for c in per_day.values()) >= 4 and min(counts["initial_approach"], counts["initial_recede"]) >= 15
counts["dates_with_five"] = sum(c >= 5 for c in per_day.values())


def robust(name):
    return all(s["n"] > 0 and s[name]["excess"] > 0 for s in safe.values())


c = scores["concordance"]
if not support:
    verdict = "inconclusive"
elif c["excess"] <= 0:
    verdict = "fails"
elif c["excess"] >= .05 and adj["concordance"] <= .05 and robust("concordance") and scores["approach_approach"]["excess"] > 0 and scores["recede_recede"]["excess"] > 0:
    verdict = "supported or holds"
else:
    verdict = "inconclusive"
for name in ("copy", "mirror"):
    s = scores[name]
    s["verdict"] = ("inconclusive" if not support else "fails" if min(s["observed"], s["excess"]) <= 0
                    else "supported or holds" if adj[name] <= .05 and robust(name) else "inconclusive")
reason = (f"Support {'met' if support else 'not met'} ({len(rot)} rotatable, {counts['dates_with_five']} dates with five or more, "
          f"{counts['initial_approach']}/{counts['initial_recede']} initial moves); concordance excess {c['excess']:+.4f}, adjusted tail {adj['concordance']:.4f}. "
          "Plan: with support, nonpositive excess fails; a candidate needs >=0.05 excess, adjusted tail <=0.05 and all safeguards; otherwise inconclusive.")
result = dict(counts=counts, scores=scores, verdict=verdict, verdict_reason=reason, blocked=None, saw_published_result=False)
print(json.dumps(result, indent=1))
if len(sys.argv) > 2:
    json.dump(result, open(sys.argv[2], "w"), indent=1)
