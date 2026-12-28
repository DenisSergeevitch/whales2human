"""Own tempo momentum: scorer for experiments/tempo-momentum/plan.md.

Usage: python3 -I experiments/tempo-momentum/score.py D --out FILE
D holds S19A/dswp-2014-2016-retagged-maor-2025.csv and S04/*.xls.
"""
import argparse
import glob
import hashlib
import math
import os
import sys

import numpy as np
import pandas as pd
import xlrd

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31"}
LATER = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12",
         "2016-04-24", "2016-05-12", "2016-05-13"}
S04_DROP = {"sw140b_Coda_27", "sw143a_Coda_8"}
GAP = 60.0
TOL = 0.002
SEED = 20261226
NBOOT = 2000
NPERM = 999
HEB = {"מרץ": "03", "מאי": "05"}

OUT = []


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pinned(repo):
    m = {}
    with open(os.path.join(repo, "experiments", "inputs.sha256")) as f:
        for line in f:
            p = line.split()
            if len(p) == 2:
                m[p[1]] = p[0]
    return m


def parse_date(s):
    d, mo, y = s.split("-")
    mo = HEB.get(mo, mo)
    return f"{y}-{int(mo):02d}-{int(d):02d}"


def load_s19a(path):
    df = pd.read_csv(path, low_memory=False)
    df = df[df["Tag"] != "sw133b"]
    df = df[df["Focal"] == 1].copy()
    df["date"] = df["Date"].map(parse_date)
    rows = []
    for _, r in df.iterrows():
        n = int(r["nClicks"])
        # plan note 2026-12-26: rows with more than 41 clicks have only 40 ICI columns -> not usable
        icis = [float(r[f"ICI{i}"]) for i in range(1, n)] if 2 <= n <= 41 else []
        rows.append(dict(coll="S19A", tag=r["Tag"], rec=r["REC"], date=r["date"],
                         start=float(r["TsTo"]), n=n, icis=icis))
    return rows


def load_s04(folder, pins):
    rows = []
    files = sorted(glob.glob(os.path.join(folder, "*.xls")))
    used = 0
    for f in files:
        stem = os.path.splitext(os.path.basename(f))[0]
        key = "S04/" + os.path.basename(f)
        if key not in pins:
            continue
        if sha(f) != pins[key]:
            sys.exit(f"checksum mismatch {key}")
        if stem in S04_DROP:
            continue
        used += 1
        sh = xlrd.open_workbook(f).sheet_by_index(0)
        head = [str(c).strip() for c in sh.row_values(0)[:5]]
        assert head == ["Coda size", "Focal", "Intensity [V]", "IPI [ms]", "ToA [sec]"], head
        tag = stem.split("_")[0]
        date = "2018-05-20" if tag.startswith("sw140") else "2018-05-23"
        for i in range(1, sh.nrows):
            v = sh.row_values(i)
            if v[1] != 1.0:
                continue
            toa = [float(x) for x in v[4:] if x != ""]
            n = int(v[0])
            if len(toa) != n:
                say(f"  note: {stem} row {i} Coda size {n} but {len(toa)} ToA; ToA used")
            icis = list(np.diff(toa))
            rows.append(dict(coll="S04", tag=tag, rec=stem, date=date,
                             start=toa[0], n=len(toa), icis=icis))
    return rows, used


def mark_disputed(rows):
    by_date = {}
    for i, r in enumerate(rows):
        by_date.setdefault(r["date"], []).append(i)
    for idx in by_date.values():
        for i in idx:
            rows[i]["disp"] = False
        for i in idx:
            a = rows[i]
            for j in idx:
                b = rows[j]
                if b["tag"] == a["tag"] or b["n"] != a["n"] or a["n"] < 2:
                    continue
                if max(abs(x - y) for x, y in zip(a["icis"], b["icis"])) < TOL:
                    a["disp"] = True
                    break


def targets(rows, dev_count_mean=None, dev_all_mean=None):
    """Return list of target dicts with features. M_whale fallback needs dev means."""
    for r in rows:
        d = sum(r["icis"])
        r["ok"] = r["n"] >= 3 and d > 0
        r["y"] = math.log(d) if r["ok"] else float("nan")
    usable = [r for r in rows if r["ok"]]
    # tag-level per-record same-count lists for M_whale
    seqs = {}
    for r in usable:
        seqs.setdefault((r["tag"], r["rec"]), []).append(r)
    for s in seqs.values():
        s.sort(key=lambda r: r["start"])
    out = []
    stats = dict(usable=len(usable), triples=0, disputed=0)
    for (tag, rec), s in seqs.items():
        for k in range(2, len(s)):
            n, p1, p2 = s[k], s[k - 1], s[k - 2]
            if not (n["n"] == p1["n"] == p2["n"]):
                continue
            if n["start"] - p1["start"] > GAP or p1["start"] - p2["start"] > GAP:
                continue
            stats["triples"] += 1
            if n["disp"] or p1["disp"] or p2["disp"]:
                stats["disputed"] += 1
                continue
            other = [r["y"] for (t2, r2), s2 in seqs.items() if t2 == tag and r2 != rec
                     for r in s2 if r["n"] == n["n"]]
            if other:
                mw = float(np.mean(other))
            elif dev_count_mean is not None and n["n"] in dev_count_mean:
                mw = dev_count_mean[n["n"]]
            else:
                mw = dev_all_mean if dev_all_mean is not None else float("nan")
            early = [r["y"] for r in s[:k - 2] if r["n"] == n["n"]]
            if early:
                me, inone = float(np.mean(early)), 0.0
            else:
                me, inone = mw, 1.0
            g = math.log(max(n["start"] - p1["start"], 0.1))
            out.append(dict(coll=n["coll"], tag=tag, rec=rec, date=n["date"], n=n["n"],
                            y=n["y"], L=p1["y"], Mw=mw, Me=me, In=inone, g=g,
                            gd=g * (p1["y"] - mw), r=math.log(1 + k), D=p1["y"] - p2["y"],
                            has_other=bool(other)))
    return out, stats


RIV = ["L", "Mw", "Me", "In", "g", "gd", "r"]


def design(t, cols, Dcol="D"):
    X = [[1.0] + [x[c] for c in cols] for x in t]
    return np.array(X)


def fit(t, cols):
    X = design(t, cols)
    y = np.array([x["y"] for x in t])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    sig = math.sqrt(float(res @ res) / (len(y) - X.shape[1]))
    return beta, sig


def ll(t, cols, beta, sig):
    X = design(t, cols)
    y = np.array([x["y"] for x in t])
    mu = X @ beta
    return -0.5 * math.log(2 * math.pi * sig * sig) - 0.5 * ((y - mu) / sig) ** 2


def ll_simple(t, key, sig):
    y = np.array([x["y"] for x in t])
    mu = np.array([x[key] for x in t])
    return -0.5 * math.log(2 * math.pi * sig * sig) - 0.5 * ((y - mu) / sig) ** 2


def sig_simple(t, key):
    y = np.array([x["y"] for x in t])
    mu = np.array([x[key] for x in t])
    return math.sqrt(float(np.mean((y - mu) ** 2)))


def boot(gains, groups, rng):
    keys = sorted(set(groups))
    g = np.array(groups)
    sums = {k: gains[g == k].sum() for k in keys}
    cnts = {k: (g == k).sum() for k in keys}
    vals = []
    for _ in range(NBOOT):
        pick = rng.choice(len(keys), len(keys), replace=True)
        s = sum(sums[keys[i]] for i in pick)
        c = sum(cnts[keys[i]] for i in pick)
        vals.append(s / c)
    return np.percentile(vals, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    pins = pinned(repo)
    p19 = os.path.join(a.data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    if sha(p19) != S19A_SHA:
        sys.exit("S19A checksum mismatch")
    say("# Own tempo momentum: results written by score.py")
    say("S19A sha256 ok; S04 worksheets checked against experiments/inputs.sha256")
    s19 = load_s19a(p19)
    say(f"S19A wearer rows with more than 41 clicks (unusable): {sum(r['n'] > 41 for r in s19)}")
    s04, used = load_s04(os.path.join(a.data, "S04"), pins)
    say(f"S04 worksheets read: {used}")
    mark_disputed(s19)
    mark_disputed(s04)
    say(f"wearer codas: S19A {len(s19)} (disputed {sum(r['disp'] for r in s19)}), "
        f"S04 {len(s04)} (disputed {sum(r['disp'] for r in s04)})")
    dev_rows = [r for r in s19 if r["date"] in DEV]
    lat_rows = [r for r in s19 if r["date"] in LATER]
    other = sorted({r["date"] for r in s19} - DEV - LATER)
    say(f"S19A dates outside both lists: {other}")
    # dev first pass (fallback means need dev targets; M_whale fallback only used where no other record)
    dev0, _ = targets(dev_rows)
    cm = {}
    for x in dev0:
        cm.setdefault(x["n"], []).append(x["y"])
    cm = {k: float(np.mean(v)) for k, v in cm.items()}
    am = float(np.mean([x["y"] for x in dev0]))
    dev, sd = targets(dev_rows, cm, am)
    lat, sl = targets(lat_rows, cm, am)
    s4, s4s = targets(s04, cm, am)
    for name, t, st, rows in [("dev S19A", dev, sd, dev_rows), ("later S19A", lat, sl, lat_rows),
                              ("S04", s4, s4s, s04)]:
        say(f"{name}: wearer codas {len(rows)}, usable {st['usable']}, same-count triples "
            f"{st['triples']}, dropped disputed {st['disputed']}, targets {len(t)}, "
            f"records {len({(x['tag'], x['rec']) for x in t})}, tags {len({x['tag'] for x in t})}, "
            f"dates {len({x['date'] for x in t})}, targets without other-record M_whale "
            f"{sum(not x['has_other'] for x in t)}")
    for tg in sorted({x["tag"] for x in s4}):
        say(f"  S04 targets on {tg}: {sum(x['tag'] == tg for x in s4)}")
    MO = RIV + ["D"]
    bR, sR = fit(dev, RIV)
    bM, sM = fit(dev, MO)
    s0 = sig_simple(dev, "L")
    s1 = sig_simple(dev, "Mw")
    say("dev fit R  : " + " ".join(f"{c}={v:+.4f}" for c, v in zip(["a"] + RIV, bR)) + f" sigma={sR:.5f}")
    say("dev fit Mo : " + " ".join(f"{c}={v:+.4f}" for c, v in zip(["a"] + MO, bM)) + f" sigma={sM:.5f}")
    e = bM[-1]
    say(f"momentum coefficient e = {e:+.4f} (momentum predicts > 0)")
    lodo = []
    for d in sorted(DEV):
        tr = [x for x in dev if x["date"] != d]
        if len(tr) > len(MO) + 5:
            lodo.append((d, fit(tr, MO)[0][-1]))
    say("leave-one-dev-date-out e: " + ", ".join(f"{d} {v:+.3f}" for d, v in lodo))
    rng = np.random.default_rng(SEED)
    res = {}
    for name, t, grp in [("S04", s4, "rec"), ("later S19A", lat, "date"), ("dev S19A (in-sample)", dev, "date")]:
        if not t:
            say(f"{name}: no targets")
            continue
        lR = ll(t, RIV, bR, sR)
        lM = ll(t, MO, bM, sM)
        l0 = ll_simple(t, "L", s0)
        l1 = ll_simple(t, "Mw", s1)
        gain = lM - lR
        ci = boot(gain, [x[grp] for x in t], rng)
        say(f"{name}: n={len(t)} meanLL R0 {l0.mean():+.5f} R1 {l1.mean():+.5f} R {lR.mean():+.5f} "
            f"Mo {lM.mean():+.5f} nats; gain Mo-R {gain.mean():+.5f} nats "
            f"({gain.mean() / math.log(2):+.5f} bits), {grp}-bootstrap 95% [{ci[0]:+.5f}, {ci[1]:+.5f}]")
        for key in ["tag", "date"]:
            parts = []
            for k in sorted({x[key] for x in t}):
                m = np.array([x[key] == k for x in t])
                parts.append(f"{k} {gain[m].mean():+.5f} (n={m.sum()})")
            say(f"  gain by {key}: " + "; ".join(parts))
        res[name] = (t, gain.mean(), l0.mean(), l1.mean(), lM.mean(), ci)
    # permutation null on S04 and later
    def permute(t, rng):
        t2 = [dict(x) for x in t]
        groups = {}
        for i, x in enumerate(t2):
            groups.setdefault((x["tag"], x["n"]), []).append(i)
        for idx in groups.values():
            vals = [t2[i]["D"] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                t2[i]["D"] = v
        return t2
    rng = np.random.default_rng(SEED)
    for name in ["S04", "later S19A"]:
        if name not in res:
            continue
        t, obs = res[name][0], res[name][1]
        ge = 0
        for _ in range(NPERM):
            pd_ = permute(dev, rng)
            pt = permute(t, rng)
            b, s = fit(pd_, MO)
            g = (ll(pt, MO, b, s) - ll(pt, RIV, bR, sR)).mean()
            ge += g >= obs
        pv = (1 + ge) / (NPERM + 1)
        res[name] = res[name] + (pv,)
        say(f"{name}: within (tag, click count) permutation p = {pv:.3f}")
    # verdict
    if "S04" in res:
        t, gmean, l0, l1, lM, ci, pv = res["S04"]
        lR4 = ll(t, RIV, bR, sR)
        lM4 = ll(t, MO, bM, sM)
        pos = 0
        for tg in sorted({x["tag"] for x in t}):
            m = np.array([x["tag"] == tg for x in t])
            pos += (lM4[m] - lR4[m]).mean() > 0
        say(f"criterion 3 gain>0 on >=2 of 3 S04 tags: {pos >= 2} ({pos} positive)")
        say(f"criterion 4 permutation p<0.05: {pv < 0.05}")
        if "later S19A" in res:
            say(f"criterion 6 later S19A gain>0: {res['later S19A'][1] > 0}")
        tags_n = {}
        for x in t:
            tags_n[x["tag"]] = tags_n.get(x["tag"], 0) + 1
        abstain = len(t) < 40 or sum(v >= 10 for v in tags_n.values()) < 2
        say(f"S04 abstain rule triggered: {abstain}")
        say(f"criterion 1 e>0: {e > 0}")
        say(f"criterion 2 S04 gain>0 and CI>0: {gmean > 0 and ci[0] > 0}")
        say(f"criterion 5 Mo beats R0 and R1 on S04: {lM > l0 and lM > l1}")
    with open(a.out, "w") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))


if __name__ == "__main__":
    main()
