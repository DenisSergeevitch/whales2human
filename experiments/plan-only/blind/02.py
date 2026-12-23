"""Packet 02: does an intervening other-voice coda predict a vowel switch? Usage: calc.py DATA_DIR"""
import csv, json, math, sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
import numpy as np

root = sys.argv[1]
MS = F(1, 1000)
NAMES = ["prev_i", "own_i", "prev_sw", "log_gap", "prev_113", "prev_ovl", "heard"]
REASONS = ["target unlabelled", "duplicate in target", "wearer already calling", "no previous own coda",
           "previous unlabelled", "other voice running", "feature unknown", "duplicate in history", "retained"]


def table(path):
    with open(f"{root}/{path}", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load():
    s01 = {r["codaNUM2018"]: datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date().isoformat()
           for r in table("S01/DominicaCodas.csv")}
    md = {r["codanum"]: r for r in table("S58B/codamd.csv")}
    sp = {r["codanum"]: r for r in table("S58B/codasp.csv")}
    rows = []
    for i, r in enumerate(table("S19A/dswp-2014-2016-retagged-maor-2025.csv")):
        n = int(float(r["nClicks"]))
        gaps = [F(r[f"ICI{k}"]) for k in range(1, min(40, n - 1) + 1)]
        t = F(r["TsTo"])
        known = n <= 40 and all(g > 0 for g in gaps)
        num = str(int(float(r["codaNUM2018"])))
        ok = num in md and md[num]["focal"] == "True" and abs(F(md[num]["Duration"]) - F(r["Duration"])) <= MS
        rows.append(dict(i=i, tag=r["Tag"], t=t, n=n, gaps=gaps, end=t + sum(gaps) if known else None,
                         focal={"1.0": 1, "0.0": 0}.get(r["Focal"]), type=r["guy_coda_type"], date=s01.get(num),
                         hand=md[num]["handv"] if ok and md[num]["handv"] in ("a", "i") else None,
                         auto=sp[num]["autovbycoda"] if ok and sp[num]["autovbycoda"] in ("a", "i") else None, dup=False))
    assert all(r["end"] - r["t"] < 60 for r in rows if r["end"] is not None)
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    for rs in tags.values():
        date = Counter(r["date"] for r in rs if r["date"]).most_common(1)[0][0]
        for r in rs:
            r["date"] = date
    groups = defaultdict(list)
    for r in rows:
        groups[r["date"], r["n"]].append(r)
    for g in groups.values():
        for a in g:
            for b in g:
                if a["focal"] == 1 and a["tag"] != b["tag"] and all(abs(x - y) <= 2 * MS for x, y in zip(a["gaps"], b["gaps"])):
                    a["dup"] = b["dup"] = True
    return rows, tags


def classify(x, rs, lab, use_dup=True):
    t0 = x["t"]
    hist = [r for r in rs if t0 - 120 <= r["t"] < t0]
    own = [r for r in hist if r["focal"] == 1]
    oth = [r for r in hist if r["focal"] == 0]
    if x[lab] is None: return REASONS[0], None
    if use_dup and x["dup"]: return REASONS[1], None
    if any(r["end"] is None or r["end"] >= t0 for r in own): return REASONS[2], None
    own.sort(key=lambda r: r["end"])
    if not own or own[-1]["end"] < t0 - 60: return REASONS[3], None
    prev = own[-1]
    if prev[lab] is None: return REASONS[4], None
    if any(r["end"] is not None and r["end"] > t0 for r in oth): return REASONS[5], None
    if any(r["end"] is None for r in oth): return REASONS[6], None
    if use_dup and any(r["dup"] for r in hist): return REASONS[7], None
    labelled = [r[lab] for r in own if r[lab]]
    e = prev["end"]
    feats = [prev[lab] == "i", labelled.count("i") / len(labelled), len(labelled) > 1 and labelled[-2] != prev[lab],
             math.log(t0 - e), prev["type"] == "1+1+3", any(r["t"] < e and r["end"] > prev["t"] for r in oth),
             any(e < r["end"] <= t0 for r in oth)]
    clean = x["end"] is not None and not any(
        r["focal"] == 0 and r["t"] < x["end"] and (r["t"] >= t0 if r["end"] is None else r["end"] > t0) for r in rs)
    return REASONS[8], dict(i=x["i"], tag=x["tag"], date=x["date"], x=[float(v) for v in feats],
                            y=float(x[lab] != prev[lab]), clean=clean)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    const = np.ptp(X, axis=0) == 0
    prep = lambda Z: np.c_[np.ones(len(Z)), np.where(const, 0, (Z - mu) / np.where(const, 1, sd))]
    A, b, P = prep(X), np.zeros(X.shape[1] + 1), np.eye(X.shape[1] + 1)
    P[0, 0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-A @ b))
        step = np.linalg.solve(A.T @ (A * (p * (1 - p))[:, None]) + P, A.T @ (y - p) - P @ b)
        b = b + step
        if abs(step).max() < 1e-10:
            return b, lambda Z: prep(Z) @ b
    raise RuntimeError("no convergence")


def loss(eta, y):
    return np.logaddexp(0, eta) - y * eta


def lodo(X, y, dates):
    l0, l1, coef = np.zeros(len(y)), np.zeros(len(y)), {}
    for d in sorted(set(dates)):
        te = dates == d
        l0[te] = loss(fit(X[~te, :6], y[~te])[1](X[te, :6]), y[te])
        b, f = fit(X[~te], y[~te])
        l1[te], coef[d] = loss(f(X[te]), y[te]), b[-1]
    return l0, l1, coef


def rotation_p(X, y, tags, n, rng):
    p0 = 1 / (1 + np.exp(-fit(X[:, :6], y)[1](X[:, :6])))
    h, r = X[:, 6], y - p0
    h = (h - h.mean()) / h.std()
    S, null = r @ h, np.zeros(n)
    for t in sorted(set(tags)):
        k = np.flatnonzero(tags == t)
        table = np.array([r[k] @ np.roll(h[k], s) for s in range(len(k))])
        null += table[rng.integers(0, len(k), n)]
    return (1 + (null >= S - 1e-12).sum()) / (1 + n), S, p0


def gates(X, y, tags, dates, n, rng):
    l0, l1, coef = lodo(X, y, dates)
    full = fit(X, y)[0]
    gain = (l0 - l1).mean()
    by = {d: (l0 - l1)[dates == d].mean() for d in sorted(set(dates))}
    big = [d for d in by if X[dates == d, 6].sum() >= 10]
    p, S, _ = rotation_p(X, y, tags, n, rng)
    dom = max(dict.fromkeys(tags), key=lambda t: X[tags == t, 6].sum())
    keep = dates != dates[tags == dom][0]
    k0, k1, _ = lodo(X[keep], y[keep], dates[keep])
    g4, c4 = (k0 - k1).mean(), fit(X[keep], y[keep])[0][-1]
    g = dict(G1=bool(full[-1] > 0 and min(coef.values()) > 0),
             G2=bool(gain > 0 and big and sum(by[d] > 0 for d in big) * 2 >= len(big)),
             G3=bool(p <= 0.05), G4=bool(g4 > 0 and c4 > 0))
    return dict(M0_logloss=l0.mean(), M1_logloss=l1.mean(), gain=gain, coef_heard_all=full[-1],
                coef_M1_all=dict(zip(["intercept"] + NAMES, full.tolist())), coef_heard_by_left_out_date=coef,
                gain_by_date=by, G2_dates=big, rotation_p=p, rotation_S=S, dominant_tag=str(dom), G4_gain=g4, G4_coef=c4, gates=g)


def arrays(cs):
    return (np.array([c["x"] for c in cs]), np.array([c["y"] for c in cs]),
            np.array([c["tag"] for c in cs]), np.array([c["date"] for c in cs]))


def select(tags, lab):
    cases, count, nodup = [], defaultdict(Counter), 0
    for tag, rs in tags.items():
        for x in rs:
            if x["focal"] != 1: continue
            why, c = classify(x, rs, lab)
            count[tag][why] += 1
            if c: cases.append(c)
            nodup += c is None and classify(x, rs, lab, False)[1] is not None
    cases.sort(key=lambda c: c["i"])
    return cases, count, nodup


def main():
    rows, tags = load()
    cases, count, nodup = select(tags, "hand")
    X, y, T, D = arrays(cases)
    total = sum(count.values(), Counter())
    assert sum(total.values()) == sum(r["focal"] == 1 for r in rows)
    rng = np.random.default_rng(20261222)
    res = gates(X, y, T, D, 10000, rng)
    h = X[:, 6] == 1
    counts = dict(candidates=sum(total.values()), **{k: total[k] for k in REASONS}, removed_by_duplicate_rule=nodup,
                  flagged_rows=sum(r["dup"] for r in rows), dates_scored=len(set(D)), tags_scored=len(set(T)),
                  heard=int(h.sum()), not_heard=int((~h).sum()), switches=int(y.sum()),
                  switches_heard=int(y[h].sum()), switches_not_heard=int(y[~h].sum()),
                  dominant_tag_share_of_heard=float((T[h] == res["dominant_tag"]).mean()),
                  retained_by_tag={t: count[t]["retained"] for t in count if count[t]},
                  by_date={d: dict(retained=int((D == d).sum()), heard=int(h[D == d].sum()),
                                   switches_heard=int(y[h & (D == d)].sum()), switches=int(y[D == d].sum())) for d in sorted(set(D))})
    p0 = rotation_p(X, y, T, 1, rng)[2]
    power = {}
    for name, sgn in (("forward", 1), ("reverse", -1)):
        q = 1 / (1 + np.exp(-(np.log(p0 / (1 - p0)) + sgn * math.log(2) * (X[:, 6] - X[:, 6].mean()))))
        ok = []
        for s in range(200):
            r = np.random.default_rng([s, sgn + 1])
            ok.append(all(gates(X, (r.random(len(y)) < q).astype(float), T, D, 500, r)["gates"].values()))
        power[name] = dict(first20=float(np.mean(ok[:20])), all200=float(np.mean(ok)))
    sens = {}
    for name, cs in (("clean_targets", [c for c in cases if c["clean"]]), ("automated_label", select(tags, "auto")[0])):
        a, b, _, d = arrays(cs)
        l0, l1, _ = lodo(a, b, d)
        sens[name] = dict(n=len(b), heard=int(a[:, 6].sum()), switches=int(b.sum()), M0=l0.mean(), M1=l1.mean(),
                          gain=(l0 - l1).mean(), coef_heard=fit(a, b)[0][-1])
    if all(res["gates"].values()): verdict = "supported or holds"
    elif power["forward"]["first20"] >= 0.8 and (res["coef_heard_all"] <= 0 or res["gain"] <= 0 or res["rotation_p"] > 0.05): verdict = "fails"
    else: verdict = "inconclusive"
    print(json.dumps(dict(counts=counts, scores=res, power=power, sensitivity=sens, verdict=verdict), indent=1, default=float))


main()
