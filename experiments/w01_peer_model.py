"""How much of W01's matched-peer excess does the T-1177 stopping model R2 predict?

Plan: experiments/w01-peer-model-plan.md (committed before scoring).
Selection, trigger and peers are those of closing.py; features and fitting are
imported unchanged from w01_count_hazard.py. Requires numpy. No downloads.

python3 -I experiments/w01_peer_model.py --dominica S01.csv --pacific S02.csv --out FILE
"""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
HZ = run_path(str(HERE / "w01_count_hazard.py"))
SEED = 20261226
DRAWS = 9999
MODELS = ("R1", "R2", "W")


def matched(codas):
    """closing.py score_calls matching: list of (forecast, k, hit, [(peer, left)])."""
    by_day = defaultdict(list)
    for c in codas:
        by_day[c["day"]].append(c)
    out = []
    for day, group in sorted(by_day.items()):
        for c in group:
            g, pace = c["gaps"], c["pace"]
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            elapsed = sum(g[:k])
            peers = []
            for h in group:
                hg = h["gaps"]
                if len(hg) < k or max(hg[7:k]) >= .100:
                    continue
                dt = abs(sum(hg[:k]) - elapsed)
                dp = abs(h["pace"] - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, h))
            if peers:
                near = [h for _, h in sorted(peers, key=lambda x: x[0])[:3]]
                out.append(dict(c=c, k=k, hit=len(g) - k <= 2,
                                peers=near, peer_hits=[len(h["gaps"]) - k <= 2 for h in near]))
    return out


def features_at(coda, j):
    for jj, f, y in HZ["opportunities"](coda):
        if jj == j:
            return f, y
    raise AssertionError("click j is not an opportunity of this coda")


def probs(params, model, codas_j):
    X = np.array([HZ["design"](features_at(c, j)[0], model) for c, j in codas_j], float)
    return HZ["predict"](params, X)


def add_model_excess(cases, train, model, key):
    X, y, _ = HZ["matrix"](train, model)
    params = HZ["fit"](X, y)
    for m in cases:
        j = m["k"] + 1
        p = probs(params, model, [(m["c"], j)] + [(h, j) for h in m["peers"]])
        m.setdefault("p", {})[key] = float(p[0])
        m.setdefault("pp", {})[key] = float(np.mean(p[1:]))


def score(cases, models, group_key, log, label):
    o = np.array([m["hit"] - mean(m["peer_hits"]) for m in cases], float)
    e = {M: np.array([m["p"][M] - m["pp"][M] for m in cases]) for M in models}
    groups = sorted({m["c"][group_key] for m in cases})
    gidx = {g: np.array([i for i, m in enumerate(cases) if m["c"][group_key] == g]) for g in groups}
    O = o.sum()
    obs = sum(m["hit"] for m in cases)
    exp = sum(mean(m["peer_hits"]) for m in cases)
    log(f"\n== {label}: {len(cases)} matched forecasts in {len(groups)} {group_key} groups; "
        f"{obs}/{len(cases)} within two vs {exp:.2f} expected from peers; O = {O:+.2f}")
    log(f"   misses among matched forecasts: {len(cases) - obs}")
    for M in models:
        E = e[M].sum()
        log(f"   {M}: model excess E = {E:+.2f} (forecast mean p {np.mean([m['p'][M] for m in cases]):.3f}, "
            f"peer mean p {np.mean([m['pp'][M] for m in cases]):.3f}); share E/O = {E / O:.3f}; residual O-E = {O - E:+.2f}")
    rng = np.random.default_rng(SEED)
    S, U = [], []
    for _ in range(DRAWS):
        pick = np.concatenate([gidx[groups[i]] for i in rng.integers(0, len(groups), len(groups))])
        Ob, Eb = o[pick].sum(), e["R2"][pick].sum()
        U.append(Ob - Eb)
        S.append(Eb / Ob if Ob > 0 else np.nan)
    S, U = np.array(S), np.array(U)
    slo, shi = np.nanpercentile(S, [2.5, 97.5])
    ulo, uhi = np.percentile(U, [2.5, 97.5])
    log(f"   R2 bootstrap by {group_key} ({DRAWS} draws, seed {SEED}): share 95% {slo:.3f} to {shi:.3f} "
        f"({int(np.isnan(S).sum())} draws with O <= 0 left out); residual 95% {ulo:+.2f} to {uhi:+.2f}")
    loo = []
    for g in groups:
        keep = np.setdiff1d(np.arange(len(cases)), gidx[g])
        if o[keep].sum() > 0:
            loo.append(e["R2"][keep].sum() / o[keep].sum())
    log(f"   R2 share with one {group_key} left out: {min(loo):.3f} to {max(loo):.3f}")
    return dict(O=O, E=e["R2"].sum(), S=e["R2"].sum() / O, ulo=ulo, uhi=uhi, slo=slo, shi=shi, o=o, e=e)


def blocks(cases, r, log):
    def block(m):
        c = m["c"]
        if c["loc"] == "GAL" and c["year"] == "2013":
            return "Galapagos 2013"
        if c["loc"] == "JPN_Og" and c["year"] in ("2007", "2008"):
            return "Ogasawara 2007-2008"
        return "rest"
    for b in ("Galapagos 2013", "Ogasawara 2007-2008", "rest"):
        idx = [i for i, m in enumerate(cases) if block(m) == b]
        O = r["o"][idx].sum()
        E = r["e"]["R2"][idx].sum()
        log(f"   block {b}: {len(idx)} forecasts, O = {O:+.2f}, E_R2 = {E:+.2f}, O-E = {O - E:+.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    lines = []

    def log(s):
        print(s)
        lines.append(s)

    dom = HZ["load"]("dominica", a.dominica)
    pac = HZ["load"]("pacific", a.pacific)
    mp, md = matched(pac), matched(dom)
    # Reproduce the published W01 matched rows before anything else.
    for cs, want in ((mp, (123, 129, 105.17)), (md, (52, 54, 32.67))):
        got = (sum(m["hit"] for m in cs), len(cs), round(sum(mean(m["peer_hits"]) for m in cs), 2))
        assert got == want, (got, want)
    log(f"Eligible codas: Pacific {len(pac)}, Dominica {len(dom)}. Reproduced 123/129 vs 105.17 and 52/54 vs 32.67.")

    # Split B (primary): S02 leave one year out.
    for yr in sorted({c["year"] for c in pac}):
        held = [m for m in mp if m["c"]["year"] == yr]
        if held:
            train = [c for c in pac if c["year"] != yr]
            for M in MODELS:
                add_model_excess(held, train, M, M)
    rb = score(mp, MODELS, "year", log, "B (primary). S02 leave one year out")
    blocks(mp, rb, log)

    # Split A: fit on S01 development dates, predict S02 (stored under separate keys).
    for M in MODELS:
        add_model_excess(mp, dom, M, M + "a")
    for m in mp:
        for M in MODELS:
            m["p"][M], m["pp"][M] = m["p"][M + "a"], m["pp"][M + "a"]
    ra = score(mp, MODELS, "year", log, "A (secondary). Fit S01 -> S02")
    blocks(mp, ra, log)

    # Split D: fit on all S02, predict S01; D' without the two known second views.
    for M in MODELS:
        add_model_excess(md, pac, M, M)
    score(md, MODELS, "day", log, "D (secondary). Fit S02 -> S01 development dates")
    # closing.py numbers only the rows source_rows yields; map back to CSV lines.
    with a.dominica.open(encoding="utf-8-sig", newline="") as fh:
        kept = [line for line, row in enumerate(csv.DictReader(fh), 2)
                if row["REC"][:6] in HZ["W01"]["DATES"] and int(row["nClicks"]) >= 9]
    for c in dom:
        c["csv_line"] = kept[c["row"] - 2]
    dom2 = [c for c in dom if c["csv_line"] not in (2494, 2496)]
    assert len(dom2) == len(dom) - 2, "rows 2494 and 2496 not found among eligible S01 codas"
    md2 = matched(dom2)
    for M in MODELS:
        add_model_excess(md2, pac, M, M)
    score(md2, MODELS, "day", log, "D' (secondary). As D without S01 rows 2494 and 2496")

    if rb["S"] >= 0.75 and rb["ulo"] <= 0 <= rb["uhi"]:
        verdict = "the continuous gap accounts for the peer advantage"
    elif rb["ulo"] > 0 and rb["S"] <= 0.50:
        verdict = "the peer advantage exceeds the continuous gap"
    else:
        verdict = "partial, undecided"
    log(f"\nVERDICT (split B, planned rules): {verdict}")
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
