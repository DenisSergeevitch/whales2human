"""Overlap carry-over between changes of voice (plan.md in this folder).

Fit on the seven S01 development dates, score once on S04 May 2018
(primary) and on the six spent S01 later dates (secondary, exploratory).

usage: python3 -I score.py --data DIR --out FILE
DIR holds S01/sperm-whale-dialogues.csv and S04/*.xls as in
experiments/inputs.sha256.
"""
import argparse
import csv
import hashlib
import json
import os
import sys

import numpy as np
import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
SHA = os.path.join(HERE, "..", "inputs.sha256")

DEV_DAYS = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
            "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
            "090": "2015-03-31"}
LATER_DAYS = {"091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10",
              "115": "2016-04-24", "133": "2016-05-12", "134": "2016-05-13"}
S04_CLIPS = (["sw140a_Coda_%d" % i for i in (2, 3, 15, 16)]
             + ["sw140b_Coda_%d" % i for i in (11, 12, 13, 14, 25)]
             + ["sw143a_Coda_%d" % i for i in (1, 2, 3, 4, 5, 6, 7, 9)])
S04_DATE = {"sw140": "2018-05-20", "sw143": "2018-05-23"}

EXCHANGE_GAP = 10.0
SHARED = 0.001
LAMBDA = 1.0
NBOOT = 2000
NSHUF = 2000
SEED = 20261226
FEATS = ["m", "m_neg", "logDA", "logDB", "logn30", "runrate", "logrunn"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(data, names):
    want = {}
    with open(SHA) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                want[parts[1]] = parts[0]
    for n in names:
        got = sha256(os.path.join(data, n))
        if want.get(n) != got:
            sys.exit("checksum mismatch: %s" % n)


def load_s01(path):
    """Return {rec: list of codas}, each coda dict(s, e, voice, clicks)."""
    units = {}
    dropped = 0
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            n = int(float(row["nClicks"]))
            voice = row["Whale"].strip()
            if n < 2 or voice == "":
                dropped += 1
                continue
            s = float(row["TsTo"])
            icis = [float(row["ICI%d" % i]) for i in range(1, n)]
            clicks = s + np.concatenate([[0.0], np.cumsum(icis)])
            units.setdefault(row["REC"], []).append(
                dict(s=s, e=float(clicks[-1]), voice=voice, clicks=clicks))
    return units, dropped


def load_s04(data):
    units = {}
    dropped = 0
    for clip in S04_CLIPS:
        b = xlrd.open_workbook(os.path.join(data, "S04", clip + ".xls"))
        sh = b.sheet_by_name("Sheet1")
        head = [str(c).strip() for c in sh.row_values(0)[:5]]
        assert head == ["Coda size", "Focal", "Intensity [V]", "IPI [ms]",
                        "ToA [sec]"], head
        codas = []
        for i in range(1, sh.nrows):
            r = sh.row_values(i)
            toa = [float(x) for x in r[4:] if x not in ("", None)]
            if len(toa) < 2 or r[1] in ("", None):
                dropped += 1
                continue
            clicks = np.array(sorted(toa))
            codas.append(dict(s=float(clicks[0]), e=float(clicks[-1]),
                              voice=str(int(float(r[1]))), clicks=clicks))
        units[clip] = codas
    return units, dropped


def events_for_unit(codas, window, screen):
    """Build scored events of one recording unit. Returns (events, counts)."""
    codas = sorted(codas, key=lambda c: (c["s"], c["e"]))
    n = len(codas)
    ex = []
    E = -np.inf
    cur = -1
    for c in codas:
        if c["s"] > E + EXCHANGE_GAP:
            cur += 1
        ex.append(cur)
        E = max(E, c["e"])
    starts = np.array([c["s"] for c in codas])
    cnt = dict(changes=0, screened=0, kept=0, no_cue=0, no_clock=0, scored=0)
    kept = []  # (k, y)
    for k in range(1, n):
        A, B = codas[k - 1], codas[k]
        if ex[k] != ex[k - 1] or A["voice"] == B["voice"]:
            continue
        if not (A["s"] < B["s"] and B["s"] - A["e"] <= window):
            continue
        cnt["changes"] += 1
        if screen:
            d = np.abs(A["clicks"][:, None] - B["clicks"][None, :])
            if d.min() < SHARED:
                cnt["screened"] += 1
                continue
        kept.append((k, int(B["s"] < A["e"])))
    cnt["kept"] = len(kept)
    out = []
    for idx, (k, y) in enumerate(kept):
        prev = [j for j in range(idx) if kept[j][0] <= k - 1
                and ex[kept[j][0]] == ex[k]]
        if not prev:
            cnt["no_cue"] += 1
            continue
        jc = prev[-1]
        kc = kept[jc][0]
        a0 = codas[k - 1]["s"]
        va, vb = codas[k - 1]["voice"], codas[k]["voice"]
        earlier = [i for i in range(k - 1) if ex[i] == ex[k]
                   and codas[i]["s"] < a0]
        bi = [i for i in earlier if codas[i]["voice"] == vb]
        ai = [i for i in earlier if codas[i]["voice"] == va]
        if len(bi) < 2 or len(ai) < 1:
            cnt["no_clock"] += 1
            continue
        bL = codas[bi[-1]]["s"]
        IB = bL - codas[bi[-2]]["s"]
        DA = codas[ai[-1]]["e"] - codas[ai[-1]]["s"]
        DB = codas[bi[-1]]["e"] - codas[bi[-1]]["s"]
        m = float(np.clip((bL + IB) - (a0 + DA), -5.0, 5.0))
        n30 = int(np.sum((starts >= a0 - 30.0) & (starts < a0)))
        sc = codas[kc]["s"]
        run = [kept[j][1] for j in range(len(kept))
               if codas[kept[j][0]]["s"] < sc]
        rr = (sum(run) + 0.5) / (len(run) + 1.0)
        out.append(dict(y=y, x=kept[jc][1], m=m, m_neg=float(m < 0),
                        logDA=float(np.log(max(DA, 0.01))),
                        logDB=float(np.log(max(DB, 0.01))),
                        logn30=float(np.log1p(n30)), runrate=rr,
                        logrunn=float(np.log1p(len(run))),
                        b_voice=vb))
        cnt["scored"] += 1
    return out, cnt


def build(units, group_of, window, screen):
    rows, tot = [], {}
    for u in sorted(units):
        ev, cnt = events_for_unit(units[u], window, screen)
        for e in ev:
            e["unit"] = u
            e["group"] = group_of(u)
        rows += ev
        for kk, v in cnt.items():
            tot[kk] = tot.get(kk, 0) + v
    return rows, tot


def design(rows, with_x, mu=None, sd=None):
    X = np.array([[r[f] for f in FEATS] for r in rows], float)
    if mu is None:
        mu, sd = X.mean(0), X.std(0)
        sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    if with_x:
        Z = np.column_stack([Z, [r["x"] for r in rows]])
    return np.column_stack([np.ones(len(rows)), Z]), mu, sd


def fit(M, y):
    w = np.zeros(M.shape[1])
    P = LAMBDA * np.eye(M.shape[1])
    P[0, 0] = 0.0
    for _ in range(100):
        p = 1.0 / (1.0 + np.exp(-M @ w))
        g = M.T @ (p - y) + P @ w
        H = (M * (p * (1 - p))[:, None]).T @ M + P
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return w


def ll(M, w, y):
    p = np.clip(1.0 / (1.0 + np.exp(-M @ w)), 1e-12, 1 - 1e-12)
    return y * np.log(p) + (1 - y) * np.log(1 - p)


class Model:
    def __init__(self, dev):
        y = np.array([r["y"] for r in dev], float)
        MR, self.mu, self.sd = design(dev, False)
        MF, _, _ = design(dev, True, self.mu, self.sd)
        self.wR, self.wF = fit(MR, y), fit(MF, y)

    def per_event(self, rows, xs=None):
        y = np.array([r["y"] for r in rows], float)
        MR, _, _ = design(rows, False, self.mu, self.sd)
        MF, _, _ = design(rows, True, self.mu, self.sd)
        if xs is not None:
            MF[:, -1] = xs
        return ll(MF, self.wF, y) - ll(MR, self.wR, y)


def score(model, rows, cluster_key, rng, shuffle=True):
    if not rows:
        return dict(n=0)
    d = model.per_event(rows)
    y = np.array([r["y"] for r in rows])
    x = np.array([r["x"] for r in rows])
    cl = np.array([r[cluster_key] for r in rows])
    ucl = sorted(set(cl))
    sums = np.array([d[cl == c].sum() for c in ucl])
    ns = np.array([np.sum(cl == c) for c in ucl])
    boots = []
    for _ in range(NBOOT):
        pick = rng.integers(0, len(ucl), len(ucl))
        boots.append(sums[pick].sum() / ns[pick].sum())
    res = dict(n=len(rows), overlaps=int(y.sum()), cue_overlap=int(x.sum()),
               y_given_x1=float(y[x == 1].mean()) if x.sum() else None,
               y_given_x0=float(y[x == 0].mean()) if (x == 0).sum() else None,
               gain=float(d.mean()), clusters=len(ucl),
               ci=[float(np.percentile(boots, 2.5)),
                   float(np.percentile(boots, 97.5))])
    groups = sorted(set(r["group"] for r in rows))
    res["by_group"] = {}
    for g in groups:
        sel = np.array([r["group"] == g for r in rows])
        res["by_group"][g] = dict(n=int(sel.sum()), overlaps=int(y[sel].sum()),
                                  gain=float(d[sel].mean()))
    if shuffle:
        units = np.array([r["unit"] for r in rows])
        ge = 0
        for _ in range(NSHUF):
            xs = x.copy().astype(float)
            # post hoc fix (2026-12-26, after the first score): sorted order, so
            # the random stream does not depend on Python's string hashing.
            for u in sorted(set(units)):
                idx = np.where(units == u)[0]
                xs[idx] = rng.permutation(xs[idx])
            if model.per_event(rows, xs).mean() >= d.mean():
                ge += 1
        res["shuffle_p"] = (1 + ge) / (1 + NSHUF)
    return res


def dup_views(units, days):
    """Codas on two tags of one date: equal click count, every gap < 2 ms."""
    by_date = {}
    for u, cs in units.items():
        dte = days.get(u[2:5])
        if dte:
            by_date.setdefault(dte, []).append((u[:6], cs))
    out = {}
    for dte, lst in sorted(by_date.items()):
        tags = sorted(set(t for t, _ in lst))
        if len(tags) < 2:
            continue
        sig = {}
        for t, cs in lst:
            for c in cs:
                g = np.diff(c["clicks"])
                sig.setdefault((t, len(g)), []).append(g)
        n = 0
        for (t, L), gs in sig.items():
            for t2 in tags:
                if t2 <= t or (t2, L) not in sig:
                    continue
                G2 = np.array(sig[(t2, L)])
                for g in gs:
                    if np.any(np.all(np.abs(G2 - g) < 0.002, axis=1)):
                        n += 1
        out[dte] = dict(tags=tags, rows_with_twin=n)
    return out


def run(data, window, screen, rng, shuffle=True):
    s01, _ = load_s01(os.path.join(data, "S01", "sperm-whale-dialogues.csv"))
    s04, _ = load_s04(data)
    dev_units = {u: c for u, c in s01.items() if u[2:5] in DEV_DAYS}
    lat_units = {u: c for u, c in s01.items() if u[2:5] in LATER_DAYS}
    dev, dev_cnt = build(dev_units, lambda u: DEV_DAYS[u[2:5]], window, screen)
    lat, lat_cnt = build(lat_units, lambda u: LATER_DAYS[u[2:5]], window, screen)
    may, may_cnt = build(s04, lambda u: S04_DATE[u[:5]], window, screen)
    model = Model(dev)
    out = dict(window=window, screen=screen,
               counts=dict(dev=dev_cnt, later=lat_cnt, may=may_cnt),
               coef_R=dict(zip(["intercept"] + FEATS, map(float, model.wR))),
               coef_F=dict(zip(["intercept"] + FEATS + ["X"],
                               map(float, model.wF))),
               dev=score(model, dev, "group", rng, shuffle=False),
               may=score(model, may, "unit", rng, shuffle),
               later=score(model, lat, "group", rng, shuffle))
    out["may_focalB"] = score(model, [r for r in may if r["b_voice"] == "1"],
                              "unit", rng, shuffle=False)
    out["may_nonfocalB"] = score(model, [r for r in may if r["b_voice"] == "0"],
                                 "unit", rng, shuffle=False)
    return out, s01


def verdict(m):
    if m.get("n", 0) < 40 or m["overlaps"] < 10 or m["n"] - m["overlaps"] < 10:
        return "INSUFFICIENT"
    both = all(v["gain"] > 0 for v in m["by_group"].values())
    if m["gain"] > 0 and m["ci"][0] > 0 and both and m["shuffle_p"] <= 0.05:
        return "HELD"
    if m["gain"] <= 0 or m["ci"][1] < 0:
        return "FAILED"
    return "UNDECIDED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    verify(a.data, ["S01/sperm-whale-dialogues.csv"]
           + ["S04/%s.xls" % c for c in S04_CLIPS])
    rng = np.random.default_rng(SEED)
    main_res, s01 = run(a.data, 3.0, True, rng)
    main_res["verdict"] = verdict(main_res["may"])
    res = dict(primary=main_res,
               dup_views_dev=dup_views(s01, DEV_DAYS),
               dup_views_later=dup_views(s01, LATER_DAYS))
    res["sens_no_screen"], _ = run(a.data, 3.0, False, rng, shuffle=False)
    res["sens_window_1_5"], _ = run(a.data, 1.5, True, rng, shuffle=False)
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print("verdict", main_res["verdict"], "may gain", main_res["may"]["gain"])


if __name__ == "__main__":
    main()
