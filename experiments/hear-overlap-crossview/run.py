"""Overlapping codas checked against the second same-day tag (S19A).

Implements plan.md in this folder. Usage:
    python3 -I experiments/hear-overlap-crossview/run.py S19A.csv --out DIR
Writes DIR/results.txt and DIR/clusters.tsv.
"""
import argparse, hashlib, os, sys
import numpy as np
import pandas as pd

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = [("sw090a", "sw090b")]
HELD = [("sw119a", "sw119b"), ("sw078a", "sw078c"), ("sw078b", "sw078c"),
        ("sw091a", "sw091b"), ("sw133a", "sw133b")]
TOL = 0.003
LAGS = np.round(np.arange(-300, 301) / 1000.0, 3)
CLUSTER_GAP = 1.0
ISO = 1.0
DUPFIX = False  # POST HOC switch, set by --dup-fix


def load(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA:
        sys.exit(f"checksum mismatch {h}")
    d = pd.read_csv(path)
    d["Date"] = d.Date.str.replace("מרץ", "03").str.replace("מאי", "05")
    ici = d[[f"ICI{i}" for i in range(1, 41)]].to_numpy(float)
    rows, excl = {}, []
    for i, r in d.iterrows():
        n = int(r.nClicks)
        g = ici[i, :n - 1] if n >= 2 else np.array([])
        if n < 3 or (g <= 0).any() or len(g) != n - 1:
            excl.append(i)
            continue
        rows[i] = dict(tag=r.Tag, date=r.Date, clicks=r.TsTo + np.concatenate([[0.0], np.cumsum(g)]),
                       n=n, maxici=g.max())
    return d, rows, excl


def offset(rows, a, b):
    A = [k for k, r in rows.items() if r["tag"] == a]
    B = [k for k, r in rows.items() if r["tag"] == b]
    dl = []
    for ka in A:
        ga = np.diff(rows[ka]["clicks"])
        for kb in B:
            if rows[kb]["n"] != rows[ka]["n"]:
                continue
            if np.abs(np.diff(rows[kb]["clicks"]) - ga).max() <= 0.002:
                dl.append(rows[kb]["clicks"][0] - rows[ka]["clicks"][0])
    dl = np.array(dl)
    cnt = (np.abs(dl[:, None] - dl[None]) < 0.5).sum(1)
    mode = np.median(dl[cnt == cnt.max()])
    return float(np.median(dl[np.abs(dl - mode) < 1.0])), len(dl), int((np.abs(dl - mode) < 1.0).sum())


def tag_clicks(rows, tag):
    ks = [k for k, r in rows.items() if r["tag"] == tag]
    t = np.concatenate([rows[k]["clicks"] for k in ks])
    own = np.concatenate([[k] * rows[k]["n"] for k in ks])
    o = np.argsort(t, kind="stable")
    return t[o], own[o]


def best_lag(c, bt):
    hit = np.zeros((len(c), len(LAGS)), bool)
    for j, ck in enumerate(c):
        lo, hi = np.searchsorted(bt, [ck - 0.3 - TOL, ck + 0.3 + TOL])
        for b in bt[lo:hi]:
            d = b - ck
            hit[j] |= np.abs(LAGS - d) <= TOL + 1e-9
    cnt = hit.sum(0)
    best = np.flatnonzero(cnt == cnt.max())
    j = best[np.argmin(np.abs(LAGS[best]))]
    return LAGS[j], int(cnt[j])


def nearest(x, bt):
    i = np.searchsorted(bt, x)
    c = [k for k in (i - 1, i) if 0 <= k < len(bt)]
    k = min(c, key=lambda k: abs(bt[k] - x)) if c else None
    return k if k is not None and abs(bt[k] - x) <= TOL + 1e-9 else None


def outcomes(rows, a, b, o):
    """Outcome of every row of tag a, reference tag b; o = B minus A."""
    bt, bown = tag_clicks(rows, b)
    bt = bt - o
    A = [k for k, r in rows.items() if r["tag"] == a]
    lag, matched = {}, {}
    for k in A:
        c = rows[k]["clicks"]
        dlt, m = best_lag(c, bt)
        lag[k] = dlt
        idx = [nearest(x + dlt, bt) for x in c]
        matched[k] = idx
    out = {}
    for k in A:
        n = rows[k]["n"]
        idx = [i for i in matched[k] if i is not None]
        if DUPFIX and idx:
            # POST HOC (after the pre-registered run): a matched click listed in two
            # reference rows (copies within 1 ms) is credited to the majority row.
            own = [int(bown[i]) for i in idx]
            maj = max(set(own), key=own.count)
            mt = bt[bown == maj]
            mi = np.flatnonzero(bown == maj)
            for j, i in enumerate(idx):
                if bown[i] != maj and np.abs(mt - bt[i]).min() <= 0.001:
                    idx[j] = int(mi[np.argmin(np.abs(mt - bt[i]))])
        m = len(set(idx))
        if m < 3 or m < n / 2:
            out[k] = "absent"
            continue
        S = set(int(bown[i]) for i in idx)
        if len(S) >= 2:
            out[k] = "split"
            continue
        s = S.pop()
        nb = rows[s]["n"]
        if m < n:
            out[k] = "missing"
        elif nb == n:
            out[k] = "same"
        elif nb > n:
            extra = [i for i in np.flatnonzero(bown == s) if i not in set(idx)]
            merged = False
            for q in A:
                if q == k:
                    continue
                cq = rows[q]["clicks"] + lag[q]
                if cq[-1] < bt[extra].min() - 1 or cq[0] > bt[extra].max() + 1:
                    continue
                hits = sum(np.abs(cq - bt[i]).min() <= TOL + 1e-9 for i in extra)
                if hits >= 2:
                    merged = True
                    break
            out[k] = "merged" if merged else "extended"
        else:
            out[k] = "missing"
    return out


def status(rows, tag):
    ks = [k for k, r in rows.items() if r["tag"] == tag]
    st = {}
    for k in ks:
        s0, e0 = rows[k]["clicks"][0], rows[k]["clicks"][-1]
        ov = near = False
        for q in ks:
            if q == k:
                continue
            s1, e1 = rows[q]["clicks"][0], rows[q]["clicks"][-1]
            if s1 <= e0 and s0 <= e1:
                ov = True
                break
            if np.any((rows[q]["clicks"] >= s0 - ISO) & (rows[q]["clicks"] <= e0 + ISO)):
                near = True
        st[k] = "overlapping" if ov else ("near" if near else "isolated")
    return st


def clusters(rows, tag):
    t, own = tag_clicks(rows, tag)
    cuts = np.flatnonzero(np.diff(t) > CLUSTER_GAP) + 1
    out = []
    for seg in np.split(np.arange(len(t)), cuts):
        ct, co = t[seg], own[seg]
        truth = frozenset(frozenset(np.flatnonzero(co == k).tolist()) for k in set(co.tolist()))
        out.append(dict(tag=tag, t=ct, rows=sorted(set(co.tolist())), truth=truth))
    return out


def gap_rule(t, g):
    cuts = np.flatnonzero(np.diff(t) > g) + 1
    return frozenset(frozenset(s.tolist()) for s in np.split(np.arange(len(t)), cuts))


def tracker(t, tau, gmax, c1):
    tracks = []  # [last, interval, members]
    for i, x in enumerate(t):
        best, bc = None, None
        for tr in tracks:
            dt = x - tr[0]
            if not (0 < dt <= gmax):
                continue
            cost = abs(np.log(dt / tr[1])) if tr[1] is not None else c1
            if bc is None or cost < bc - 1e-12 or (abs(cost - bc) <= 1e-12 and tr[0] > best[0]):
                best, bc = tr, cost
        if best is not None and bc <= tau:
            best[1] = x - best[0]
            best[0] = x
            best[2].append(i)
        else:
            tracks.append([x, None, [i]])
    return frozenset(frozenset(tr[2]) for tr in tracks)


def ctype(rows, cl):
    if len(cl["rows"]) == 1:
        return "single"
    for i, a in enumerate(cl["rows"]):
        for b in cl["rows"][i + 1:]:
            ca, cb = rows[a]["clicks"], rows[b]["clicks"]
            if ca[0] <= cb[-1] and cb[0] <= ca[-1]:
                return "overlapping"
    return "sequential"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dup-fix", action="store_true", help="POST HOC: credit clicks listed in two reference rows to the majority row")
    a = ap.parse_args()
    global DUPFIX
    DUPFIX = a.dup_fix
    os.makedirs(a.out, exist_ok=True)
    lines = []
    P = lambda *x: lines.append(" ".join(str(v) for v in x))
    d, rows, excl = load(a.csv)
    P("rows", len(d), "kept", len(rows), "excluded(n<3 or bad ICI)", len(excl))
    pairs = [(p, "dev") for p in DEV] + [(p, "held") for p in HELD]
    off, outc = {}, {}
    for (ta, tb), role in pairs:
        o, nm, nn = offset(rows, ta, tb)
        off[(ta, tb)] = o
        P("offset", role, ta, tb, f"{o:.3f}", "strict_matches", nm, "near_mode", nn)
        outc[(ta, tb)] = outcomes(rows, ta, tb, o)
        outc[(tb, ta)] = outcomes(rows, tb, ta, -o)
    # M1
    P("\nM1 outcome counts by own-view status (rows of the viewed tag, reference tag)")
    cats = ["same", "missing", "extended", "merged", "split", "absent"]
    P("role date view ref status n " + " ".join(cats))
    tot = {}
    for (ta, tb), role in pairs:
        for v, r in ((ta, tb), (tb, ta)):
            st = status(rows, v)
            date = rows[next(k for k in st)]["date"]
            for s in ("overlapping", "near", "isolated"):
                ks = [k for k in st if st[k] == s]
                c = [sum(outc[(v, r)][k] == x for k in ks) for x in cats]
                P(role, date, v, r, s, len(ks), *c)
                key = (role, s)
                tot[key] = [x + y for x, y in zip(tot.get(key, [0] * 6), c)]
    P("\nM1 totals: role status n " + " ".join(cats) + " | absent share, discordant share of present")
    for (role, s), c in sorted(tot.items()):
        n = sum(c); pres = n - c[5]
        P(role, s, n, *c, "|", f"{c[5]/n:.3f}" if n else "na", f"{(pres-c[0])/pres:.3f}" if pres else "na")
    # M2 clusters
    refs = {}
    for (ta, tb), _ in pairs:
        refs.setdefault(ta, []).append(tb)
        refs.setdefault(tb, []).append(ta)
    role_of = {}
    for (ta, tb), role in pairs:
        role_of[ta] = role_of[tb] = role
    # date clock: map each tag onto one reference tag of its date
    clock = {"sw090a": 0.0, "sw090b": -off[("sw090a", "sw090b")], "sw119a": 0.0,
             "sw119b": -off[("sw119a", "sw119b")], "sw078c": 0.0,
             "sw078a": off[("sw078a", "sw078c")], "sw078b": off[("sw078b", "sw078c")],
             "sw091a": 0.0, "sw091b": -off[("sw091a", "sw091b")], "sw133a": 0.0,
             "sw133b": -off[("sw133a", "sw133b")]}
    allc = []
    for tag in sorted(refs):
        for cl in clusters(rows, tag):
            cl["role"] = role_of[tag]
            cl["date"] = rows[cl["rows"][0]]["date"]
            cl["type"] = ctype(rows, cl)
            cl["unscorable"] = any(rows[k]["maxici"] > CLUSTER_GAP for k in cl["rows"])
            cl["confirmed"] = all(any(outc[(tag, r)][k] == "same" for r in refs[tag]) for k in cl["rows"])
            cl["block"] = (cl["date"], int(np.floor((cl["t"][0] + clock[tag]) / 600)))
            allc.append(cl)
    P("\nclusters: role type total unscorable confirmed")
    for role in ("dev", "held"):
        for ty in ("single", "sequential", "overlapping"):
            cs = [c for c in allc if c["role"] == role and c["type"] == ty]
            P(role, ty, len(cs), sum(c["unscorable"] for c in cs),
              sum(c["confirmed"] and not c["unscorable"] for c in cs))
    dev = [c for c in allc if c["role"] == "dev" and c["confirmed"] and not c["unscorable"]]
    gg = np.round(np.arange(5, 101) / 100.0, 2)
    gs = np.array([sum(gap_rule(c["t"], g) == c["truth"] for c in dev) for g in gg])
    tied = gg[gs == gs.max()]
    g_best = gg[gg <= np.median(tied)].max()
    P("\ndev gap grid best", gs.max(), "of", len(dev), "tied g", tied.min(), "-", tied.max(), "chosen", g_best)
    best = None
    for tau in np.round(np.arange(2, 13) / 10.0, 1):
        for gmax in np.round(np.arange(3, 11) / 10.0, 1):
            for c1 in (0.1, 0.3, 0.5, 0.7, 0.9):
                s = sum(tracker(c["t"], tau, gmax, c1) == c["truth"] for c in dev)
                if best is None or s > best[0]:
                    best = (s, tau, gmax, c1)
    P("dev tracker best", best[0], "of", len(dev), "tau", best[1], "gmax", best[2], "c1", best[3])
    _, tau, gmax, c1 = best
    for c in allc:
        if c["unscorable"]:
            c["G"] = c["T"] = None
            continue
        c["G"] = int(gap_rule(c["t"], g_best) == c["truth"])
        c["T"] = int(tracker(c["t"], tau, gmax, c1) == c["truth"])

    def score(cs, label):
        n = len(cs)
        g = sum(c["G"] for c in cs); t = sum(c["T"] for c in cs)
        P(label, "n", n, "tracker", t, "gap", g, "D", t - g, f"D/N {((t-g)/n if n else float('nan')):.4f}")
        return n, t, g

    for role in ("dev", "held"):
        P(f"\nM2 {role} confirmed clusters")
        cs = [c for c in allc if c["role"] == role and c["confirmed"] and not c["unscorable"]]
        score(cs, f"{role} all")
        for ty in ("single", "sequential", "overlapping"):
            score([c for c in cs if c["type"] == ty], f"{role} {ty}")
        nono = [c for c in cs if c["type"] != "overlapping"]
        if nono:
            P(f"{role} non-overlapping tracker share {sum(c['T'] for c in nono)/len(nono):.4f} gap share {sum(c['G'] for c in nono)/len(nono):.4f}")
        for date in sorted(set(c["date"] for c in cs)):
            score([c for c in cs if c["date"] == date], f"{role} date {date}")
            score([c for c in cs if c["date"] == date and c["type"] == "overlapping"], f"{role} date {date} overlapping")
        P(f"{role} sensitivity: all scorable clusters, confirmed or not")
        cs2 = [c for c in allc if c["role"] == role and not c["unscorable"]]
        score(cs2, f"{role} all-unconfirmed-included")
        score([c for c in cs2 if c["type"] == "overlapping"], f"{role} overlapping-unconfirmed-included")
    held = [c for c in allc if c["role"] == "held" and c["confirmed"] and not c["unscorable"]]
    blocks = sorted(set(c["block"] for c in held))
    bi = {b: i for i, b in enumerate(blocks)}
    nb = np.zeros(len(blocks)); db = np.zeros(len(blocks))
    for c in held:
        nb[bi[c["block"]]] += 1; db[bi[c["block"]]] += c["T"] - c["G"]
    rng = np.random.default_rng(2026)
    bs = []
    for _ in range(2000):
        s = rng.integers(0, len(blocks), len(blocks))
        bs.append(db[s].sum() / nb[s].sum())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    P(f"\nheld block bootstrap: blocks {len(blocks)} D/N {db.sum()/nb.sum():.4f} 95% [{lo:.4f}, {hi:.4f}]")
    ov = [c for c in held if c["type"] == "overlapping"]
    nono = [c for c in held if c["type"] != "overlapping"]
    t_ov = sum(c["T"] for c in ov) / len(ov) if ov else float("nan")
    loss = (sum(c["G"] for c in nono) - sum(c["T"] for c in nono)) / len(nono) if nono else float("nan")
    ndates = len(set(c["date"] for c in ov))
    P(f"held overlapping confirmed {len(ov)} on {ndates} dates; tracker share on them {t_ov:.4f}; tracker loss vs gap on non-overlapping {loss:.4f}")
    if len(ov) < 20 or ndates < 3:
        verdict = "UNINFORMATIVE"
    elif db.sum() > 0 and lo > 0 and t_ov >= 0.5 and loss <= 0.02:
        verdict = "PASS"
    else:
        verdict = "FAIL"
    P("VERDICT", verdict)
    open(os.path.join(a.out, "results.txt"), "w").write("\n".join(lines) + "\n")
    with open(os.path.join(a.out, "clusters.tsv"), "w") as f:
        f.write("role\tdate\ttag\tstart_TsTo\tn_clicks\tn_rows\ttype\tunscorable\tconfirmed\ttracker_right\tgap_right\tS19A_rows\n")
        for c in allc:
            f.write(f"{c['role']}\t{c['date']}\t{c['tag']}\t{c['t'][0]:.4f}\t{len(c['t'])}\t{len(c['rows'])}\t{c['type']}\t"
                    f"{int(c['unscorable'])}\t{int(c['confirmed'])}\t{c['T']}\t{c['G']}\t{','.join(str(k + 2) for k in c['rows'])}\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
