"""From the scores of each date to cells.csv: ranges, exact p, Holm, words, groups side by side. python3 words.py scores.json[,more.json] cells.csv [census.csv]     (NumPy)"""
import collections, csv, json, math, sys
import numpy as np
import engine as E

MARGIN = {"rho": 0.1, "level": 0.05}; SLACK = 0.05; LEAST = 8


def reading(v, slack):
    v = np.array(v, float); v = v[~np.isnan(v)]
    if len(v) < LEAST: return None
    m, lo, hi = E.span(v); return {"n": len(v), "mean": m, "lo": lo, "hi": hi, "p": E.beyond(v, slack), "same": float((v * m > 0).mean()), "v": v}


def own(cid): return cid.startswith("S19A") and " | all | " not in cid                     # gaps of S19A: the calls of S01 again, no part in the family


def could(p, i, dates):
    """Would test i pass Holm's correction with the smallest p that so many dates allow, all other tests staying as they came out? p: the p of its family"""
    q = np.array(p, float); q[i] = 2.0 ** (1 - dates); return bool(E.holm(q)[i] <= 0.05)


def word(r, kind, adj):
    if r is None: return ""
    return "there" if adj <= 0.05 else "little" if -MARGIN[kind] < r["lo"] and r["hi"] < MARGIN[kind] else "open"


def differ(cells):
    """p that groups with 8 dates or more do not differ, readings 1 and 2, by dealing the labels anew. Cells with the same dates share the deals"""
    sets = collections.defaultdict(list); out = {}
    for cid, c in cells.items():
        g = {k: v for k, v in c["g"].items() if len(v) >= LEAST}
        if len(g) >= 2: sets[tuple((k, d) for k in sorted(g) for d in sorted(g[k]))].append(cid)
    rng = np.random.default_rng(20261229)
    for key, ids in sets.items():
        names = sorted({k for k, _ in key}); lab = np.array([names.index(k) for k, _ in key]); size = np.bincount(lab); n = len(lab)
        V = np.array([[cells[i]["g"][k][d][0] if not j else cells[i]["g"][k][d][1] - cells[i]["g"][k][d][2] for k, d in key] for i in ids for j in (0, 1)]); V -= V.mean(1, keepdims=True); V = np.nan_to_num(V)
        stat = lambda L: sum((V @ (L == g).T) ** 2 / size[g] for g in range(len(names))); see = stat(lab[None])[:, 0]; hit = np.zeros(len(V)); done = 0; most = 20000
        while done < most:
            L = lab[rng.random((2000, n)).argsort(1)]; hit += (stat(L) >= see[:, None] - 1e-12).sum(1); done += 2000
            if done == 20000 and ((hit + 1) / 20001 < 0.002).any(): most = 200000
        for i, h in enumerate(hit): out.setdefault(ids[i // 2], []).append((h + 1) / (done + 1))
    return out


MODEL = "common pace"
NAMES = "as_it_is", "beyond", "in_type", "beyond_tied", "in_type_tied", "distance_only", "in_type_distance_only"


def model(cid):
    """What reading 2 of this cell compares with"""
    t, filt, kind, a, b = [x.strip() for x in cid.split(" | ")]; gap = lambda x: x in ("first gap", "last gap", "mean gap") or x.startswith("gap ") and "/" not in x
    if kind == "level": return "random order"
    if a == "duration" and not gap(b) and "IPI" not in b and "peak" not in b and "vowel" not in b: return MODEL
    return "independent gaps" if a == "duration" and gap(b) else "chance"


def table(data):
    name = lambda k: k.split(" | ")[0]; cells = {k: v for k, v in data["cells"].items() if " with" not in name(k)}; late = {k: v for k, v in data["cells"].items() if "with the coarse days" in name(k)}; fine = {k: v for k, v in data["cells"].items() if "without the coarse rows" in name(k)}; R = {}
    def readings(cid, c):
        """[as it is, beyond the first model, in a type, beyond the third model, in a type, beyond the second, in a type]"""
        kind = cid.split(" | ")[2]; D = np.array([[np.nan if x is None else x for x in v] for v in c["d"].values()], float); a = D[:, 2]; dealt = bool(np.nanmax(np.abs(a)) > 0) if (~np.isnan(a)).any() else True; s = SLACK if dealt and kind == "rho" else 0
        two = model(cid) == MODEL; return dealt, [reading(D[:, 0], 0), reading(D[:, 1] - a, s) if dealt else None, reading(D[:, 6] - D[:, 7], s), *(reading(D[:, i] - D[:, j], s) if two else None for i, j in ((1, 4), (6, 9), (1, 3), (6, 8)))], D
    for cid, c in cells.items(): R[cid] = readings(cid, c)
    least = {}                                                                             # (cell, reading): could it pass at all?
    def family(js):
        fam = [(c, j) for c in R for j in js if R[c][1][j] and not own(c)]; p = [R[c][1][j]["p"] for c, j in fam]; h = E.holm(p)
        for i, (c, j) in enumerate(fam): least[c, j] = could(p, i, R[c][1][j]["n"])
        return dict(zip(fam, h)), max([x for x, a in zip(p, h) if a <= 0.05], default=0), len(fam)
    first, cut, N = family((0, 1, 2)); third, cut3, N3 = family((3, 4)); other, cut2, N2 = family((5, 6)); adj = first | third | other; lim = (cut, cut, cut, cut3, cut3, cut2, cut2); lone = {}
    for t in {name(c) for c in R}: q = [(c, j) for c in R for j in range(3) if R[c][1][j] and name(c) == t]; lone |= dict(zip(q, E.holm([R[c][1][j]["p"] for c, j in q])))
    dif = differ(cells); dk = [(c, j) for c in dif for j in (0, 1) if not own(c) and not (j and not R[c][0])]; da = dict(zip(dk, E.holm([dif[c][j] for c, j in dk]))); rows = []
    f = lambda x, k=3: "" if x is None or (isinstance(x, float) and math.isnan(x)) else (f"{x:+.{k}f}" if k == 3 else f"{x:.2g}")
    for cid, (dealt, r, D) in R.items():
        t, filt, kd, a, b = [x.strip() for x in cid.split(" | ")]; kind = kd; W = [word(r[j], kind, (0 if r[j] and r[j]["p"] <= lim[j] else 1) if own(cid) else adj.get((cid, j), 1)) for j in range(7)]; m = lambda k: float(np.nanmean(D[:, k])) if (~np.isnan(D[:, k])).any() else float("nan")
        two = r[1] or r[0]; w2 = W[1] or W[0]; ok = ~np.isnan(D[:, 2]); q = {"table": t, "codas": filt, "kind": {"rho": "relation", "level": "level"}[kind], "measure_a": a, "measure_b": b, "dates": r[0]["n"], "first_model": model(cid)}
        for j, k in enumerate(NAMES):
            x = r[j]; q |= {k: f(x["mean"]) if x else "", k + "_low": f(x["lo"]) if x else "", k + "_high": f(x["hi"]) if x else "", k + "_p": f(x["p"], 2) if x else "", k + "_word": W[j]}
        q |= {"same_codas": f(float(D[ok, 1].mean())) if ok.any() else "", "made_up": f(m(2)) if dealt else "0", "made_up_tied": f(m(4)), "made_up_distance_only": f(m(3)), "in_type_dates": r[2]["n"] if r[2] else "", "in_type_as_it_is": f(m(6)), "same_sign_dates": f"{two['same']:.2f}"}
        sign = lambda i, j: r[i] and r[j] and r[i]["mean"] * r[j]["mean"] > 0; q["passes"] = "yes" if w2 == W[2] == "there" and sign(1 if r[1] else 0, 2) else "no" if r[2] else "no types" if t == "S03" else "one type" if filt in ("1+1+3", "5R1") else ""
        q["passes_with_ties"] = "" if not r[3] or q["passes"] not in ("yes", "no") else "yes" if q["passes"] == "yes" and W[3] == W[4] == "there" and sign(1, 3) and sign(1, 4) else "no"
        q |= {"small": "yes" if any(w == "there" and -MARGIN[kind] < x["lo"] and x["hi"] < MARGIN[kind] for w, x in zip(W[:3], r) if x) else "", "cannot": " ".join(k for j, k in enumerate(NAMES) if r[j] and not (2.0 ** (1 - r[j]["n"]) <= lim[j] if own(cid) else least[cid, j])), "there_in_own_table": "/".join("yes" if lone.get((cid, j), 1) <= 0.05 else "no" if r[j] else "-" for j in range(3)), "family": "no" if own(cid) else "yes"}
        G = {k: v for k, v in cells[cid]["g"].items() if len(v) >= LEAST}; bw = lambda j: "; ".join(f"{k} {np.mean([x[1] - x[2] if j else x[0] for x in v.values()]):+.2f} ({len(v)})" for k, v in sorted(G.items(), key=lambda z: -len(z[1])))
        q |= {"groups_as_it_is": bw(0), "groups_beyond": bw(1) if dealt else "", "groups_differ_p": f(dif[cid][0], 2) if cid in dif else "", "groups_differ": ("yes" if da.get((cid, 0), 1) <= 0.05 else "not shown") if cid in dif else "",
              "groups_differ_beyond_p": f(dif[cid][1], 2) if cid in dif and dealt else "", "groups_differ_beyond": ("yes" if da.get((cid, 1), 1) <= 0.05 else "not shown") if cid in dif and dealt else ""}
        for z, k in ((late, "with_coarse_days"), (fine, "without_coarse_rows")):
            z = z.get(cid.replace("S02 |", f"S02 {'with the coarse days' if z is late else 'without the coarse rows'} |", 1)) if t == "S02" else None
            if z: y = readings(cid, z)[1]; q |= {k: "/".join(f(x["mean"]) if x else "-" for x in y[:3]), k + "_words": "/".join(word(x, kind, 0 if x["p"] <= cut else 1) if x else "-" for x in y[:3])}
        for j, k in ((None, "blocks_p"), (2, "blocks_in_type_p")):
            z = collections.defaultdict(list)
            for b, x in ([(data["blocks"][t][d], x) for d, x in cells[cid]["d"].items() if data["blocks"][t][d]] + [(b, x) for b, v in cells[cid].get("b", {}).items() for x in v.values()]):
                x = [np.nan if y is None else y for y in x]; z[b].append((x[1] - x[2] if dealt else x[0]) if j is None else x[6] - x[7])
            e = [np.nanmean(v) for v in z.values() if not np.isnan(np.array(v, float)).all()]; q[k] = f'{E.beyond(e, SLACK if dealt and kind == "rho" else 0):.3g}' if len(e) > 1 else ""; q["blocks" if j is None else "blocks_in_type"] = len(e)
        rows.append(q)
    return rows, (N, cut, N3, cut3, N2, cut2)


if __name__ == "__main__":
    data = {"cells": {}, "blocks": {}, "ties": {}}
    for p in sys.argv[1].split(","): d = json.load(open(p)); data["cells"] |= d["cells"]; data["blocks"] |= d["blocks"]; data["ties"] |= d["ties"]
    rows, (N, cut, N3, cut3, N2, cut2) = table(data)
    if len(sys.argv) > 3:
        by = collections.defaultdict(list)
        for r in csv.DictReader(open(sys.argv[3])):
            if r["cell"] and r["pr"] not in by[r["cell"]]: by[r["cell"]].append(r["pr"])
        for q in rows: q["pull_requests"] = " ".join("#" + x for x in by[" | ".join((q["table"], q["codas"], q["measure_a"], q["measure_b"])).strip(" |")])
    order = {t: i for i, t in enumerate(("S01", "S02", "S03", "S19A", "S782M"))}; rows.sort(key=lambda q: order[q["table"]]); keys = list(dict.fromkeys(k for q in rows for k in q)); w = csv.DictWriter(open(sys.argv[2], "w", newline=""), keys, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(len(rows), "cells;", N, "tests in the family, largest p that passes Holm:", f"{cut:.3g}", "| third model, pace and ties:", N3, "tests,", f"{cut3:.3g}", "| second model, distance only:", N2, "tests,", f"{cut2:.3g}")
    with open(sys.argv[2].replace("cells", "ties"), "w", newline="") as f:                       # how well do the second and the third model fit?
        w = csv.writer(f, lineterminator="\n"); w.writerow("table codas inside clicks distance correlation_seen correlation_second_model covariance_seen covariance_third_model pace neighbours".split())
        for k, q in sorted(data["ties"].items()):
            for inside, fits in q.items():
                for n, v in fits.items():
                    for h, (a, b, c) in enumerate(zip(v["P"], v["made"], v["u"]), 1): w.writerow([*k.split(" | "), inside, n, h, a, b, c, round(v["a"][0] + v["b"][0] * .5 ** h, 3), v["a"][0], v["b"][0]])
    for k in ("as_it_is_word", "beyond_word", "in_type_word", "beyond_tied_word", "in_type_tied_word", "distance_only_word", "in_type_distance_only_word", "passes", "passes_with_ties"):
        for kind in ("relation", "level"): print(f"  {k:22s} {kind:9s}", dict(collections.Counter(q[k] for q in rows if q["kind"] == kind and q["family"] == "yes")))
