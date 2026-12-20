"""Does B copy the coda type it has just heard from A? See type-matching-plan.md.

Usage (from the repository root, D = folder holding S19A/ outside the checkout):
    python3 -I experiments/type_matching.py "$D"                # primary: expert types
    python3 -I experiments/type_matching.py "$D" --secondary    # click-count types
    python3 -I experiments/type_matching.py "$D" --later        # spent dates, sensitivity
    python3 -I experiments/type_matching.py "$D" --details      # largest case changes
Needs NumPy and SciPy.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

NAME = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
TRANSFER = {"103a": "2016-04-12"}
LATER_DAYS = "091 097 100 115 133 134".split()
MARGIN, MAXLAG, MAXPREV, WINDOW, DECOY_SEP = 0.5, 10.0, 30.0, 120.0, 60.0
L2, DRAWS, SEED = 0.01, 200, 20261220
FEATS = ["log_prior", "b_prev", "log_mix_all", "log_mix_b"]


def load(root):
    path = Path(root) / NAME
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit(f"checksum mismatch: {NAME}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Coda:
    def __init__(self, i, r, secondary):
        self.row = i + 2                      # header is row 1
        self.tag = r["Tag"][2:]
        self.rec = r["REC"]
        self.role = str(int(float(r["Whale"])))
        self.start = float(r["TsTo"])
        self.n = int(r["nClicks"])
        self.gaps = [float(r[f"ICI{k}"]) for k in range(1, min(self.n, 41))]
        self.end = self.start + sum(self.gaps)
        label = r["guy_coda_type"].strip()
        self.type = str(self.n) if secondary else (label or None)
        self.ok = (3 <= self.n <= 12 and all(0.02 <= g <= 1.5 for g in self.gaps)
                   and self.type is not None)


def disputed(rows):
    """Role-1 codas with an equal-length role-1 coda, all gaps within 2 ms, on another tag that day."""
    by_day = defaultdict(list)
    for i, r in enumerate(rows):
        n = int(r["nClicks"])
        if str(int(float(r["Whale"]))) == "1" and n >= 2:
            by_day[r["Tag"][2:5]].append((r["Tag"], i + 2, n, [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]))
    flagged = set()
    for rs in by_day.values():
        for a in range(len(rs)):
            for b in range(a + 1, len(rs)):
                x, y = rs[a], rs[b]
                if x[0] != y[0] and x[2] == y[2] and all(abs(g - h) <= 0.002 for g, h in zip(x[3], y[3])):
                    flagged.update((x[1], y[1]))
    return flagged


def dup(a, b):
    return a.n == b.n and abs(a.start - b.start) <= 1 and all(abs(g - h) <= 0.003 for g, h in zip(a.gaps, b.gaps))


def opportunities(codas_by_rec, date_of, flagged):
    out, abst = [], Counter()
    for rec, codas in sorted(codas_by_rec.items()):
        codas.sort(key=lambda c: (c.start, c.row))
        by_role = defaultdict(list)
        for c in codas:
            by_role[c.role].append(c)
        for x in codas:
            if not x.ok:
                abst["1 X_B ineligible"] += 1; continue
            mine = by_role[x.role]
            k = mine.index(x)
            pb = mine[k - 1] if k else None
            if pb is None or not pb.ok or x.start - pb.start > MAXPREV:
                abst["2 no eligible P_B within 30 s"] += 1; continue
            prior = [c for c in codas if c.role != x.role and c.end <= x.start - MARGIN]
            ca = max(prior, key=lambda c: (c.end, c.row)) if prior else None
            if ca is None or not ca.ok or ca.start <= pb.start or x.start - ca.end > MAXLAG:
                abst["3 no eligible cue after P_B within 10 s"] += 1; continue
            if any(c is not x and x.start - MARGIN <= c.start < x.start for c in codas):
                abst["4 a coda starts inside the margin"] += 1; continue
            if dup(ca, x) or dup(ca, pb):
                abst["5 possible duplicate view"] += 1; continue
            amine = by_role[ca.role]
            j = amine.index(ca)
            pa = amine[j - 1] if j else None
            if pa is None or not pa.ok or pa.end > ca.start or ca.start - pa.start > MAXPREV:
                abst["6 no eligible P_A"] += 1; continue
            if any(c.row in flagged for c in (pb, ca, pa, x)):
                abst["7 disputed role-1 credit"] += 1; continue
            cut = x.start - MARGIN
            recent = [c for c in codas if c.ok and cut - WINDOW <= c.end <= cut]
            fut = next((c for c in amine if c.start >= x.start), None)
            if fut is not None and (not fut.ok or fut.start - x.start > MAXPREV):
                fut = None
            decoys = [c for c in codas if c.role != x.role and c.ok and abs(c.start - x.start) >= DECOY_SEP]
            out.append(dict(date=date_of[x.tag], tag=x.tag, rec=rec, rows=(pb.row, pa.row, ca.row, x.row),
                            y=x.type, pb=pb.type, ca=ca.type, pa=pa.type, fut=fut.type if fut else None,
                            lag=x.start - ca.end, mix_all=Counter(c.type for c in recent),
                            mix_b=Counter(c.type for c in recent if c.role == x.role),
                            decoys=[c.type for c in decoys]))
    return out, abst


def classes_and_prior(train_codas):
    cnt = Counter(c.type for c in train_codas if c.ok)
    classes = sorted(cnt) + ["other"]
    prior = np.array([cnt.get(k, 0) + 0.5 for k in classes]); prior /= prior.sum()
    return classes, np.log(prior)


def tensor(ops, classes, logprior, cue):
    """X: (N, K, F) baseline features (+ cue indicator if cue); y: (N,) class index."""
    idx = {k: i for i, k in enumerate(classes)}
    K = len(classes)
    f = len(FEATS) + (1 if cue else 0)
    X = np.zeros((len(ops), K, f)); y = np.zeros(len(ops), int)
    for n, o in enumerate(ops):
        m = np.full(K, 0.5); b = np.full(K, 0.5)
        for t, v in o["mix_all"].items(): m[idx.get(t, K - 1)] += v
        for t, v in o["mix_b"].items(): b[idx.get(t, K - 1)] += v
        X[n, :, 0] = logprior
        X[n, idx.get(o["pb"], K - 1), 1] = 1
        X[n, :, 2] = np.log(m / m.sum())
        X[n, :, 3] = np.log(b / b.sum())
        if cue:
            t = o[cue] if isinstance(cue, str) else cue(n, o)
            if t is not None:
                X[n, idx.get(t, K - 1), 4] = 1
        y[n] = idx.get(o["y"], K - 1)
    return X, y


def nll(w, X, y):
    u = X @ w
    u -= u.max(1, keepdims=True)
    p = np.exp(u); p /= p.sum(1, keepdims=True)
    loss = -np.log(p[np.arange(len(y)), y]).sum() + L2 * w @ w
    g = np.einsum("nk,nkf->f", p, X) - X[np.arange(len(y)), y].sum(0) + 2 * L2 * w
    return loss, g


def fit(X, y):
    return minimize(nll, np.zeros(X.shape[2]), args=(X, y), jac=True, method="L-BFGS-B").x


def bits(w, X, y):
    u = X @ w
    u -= u.max(1, keepdims=True)
    lp = u - np.log(np.exp(u).sum(1, keepdims=True))
    return -lp[np.arange(len(y)), y] / math.log(2), np.exp(lp)


def loo(ops, codas_by_tag, cue, dates):
    """Per-case held-out loss in bits (leave one date out), baseline if cue is None."""
    loss = np.zeros(len(ops)); probs = [None] * len(ops)
    for d in dates:
        tr = [i for i, o in enumerate(ops) if o["date"] != d]
        te = [i for i, o in enumerate(ops) if o["date"] == d]
        if not te:
            continue
        classes, lp = classes_and_prior([c for t, cs in codas_by_tag.items() if DEV.get(t) != d for c in cs])
        Xtr, ytr = tensor([ops[i] for i in tr], classes, lp, cue)
        Xte, yte = tensor([ops[i] for i in te], classes, lp, cue)
        w = fit(Xtr, ytr)
        l, p = bits(w, Xte, yte)
        loss[te] = l
        for i, row in zip(te, p):
            probs[i] = (classes, row)
    return loss, probs


def date_mean(ops, v, dates):
    per = {d: float(np.mean([v[i] for i, o in enumerate(ops) if o["date"] == d]))
           for d in dates if any(o["date"] == d for o in ops)}
    return float(np.mean(list(per.values()))), per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--secondary", action="store_true", help="click count as the type")
    ap.add_argument("--later", action="store_true", help="score spent dates (sensitivity only)")
    ap.add_argument("--details", action="store_true")
    a = ap.parse_args()
    rows = load(a.root)
    flagged = disputed(rows)
    codas = [Coda(i, r, a.secondary) for i, r in enumerate(rows)]
    by_tag = defaultdict(list)
    for c in codas:
        by_tag[c.tag].append(c)
    dev_tags = {t: by_tag[t] for t in DEV}
    dates = sorted(DEV.values())

    def recs(tags):
        out = defaultdict(list)
        for t in tags:
            for c in by_tag[t]:
                out[c.rec].append(c)
        return out

    ops, abst = opportunities(recs(DEV), DEV, flagged)
    total = sum(len(v) for v in dev_tags.values())
    print(f"type = {'click count' if a.secondary else 'expert rhythm label (guy_coda_type)'}")
    print(f"flagged role-1 rows (all S19A tags): {len(flagged)}")
    print(f"[development] candidate codas {total} = retained {len(ops)} + excluded {sum(abst.values())}"
          f" ({'reconciled' if total == len(ops) + sum(abst.values()) else 'MISMATCH'})")
    for k in sorted(abst):
        print(f"   {k}: {abst[k]}")

    base, bprobs = loo(ops, dev_tags, None, dates)
    cue, cprobs = loo(ops, dev_tags, "ca", dates)
    gain = base - cue
    gm, per = date_mean(ops, gain, dates)

    # descriptives
    match = np.array([o["y"] == o["ca"] for o in ops])
    expm = np.array([dict(zip(*bprobs[i])).get(o["ca"], dict(zip(*bprobs[i]))["other"])
                     if o["ca"] in bprobs[i][0] else dict(zip(*bprobs[i]))["other"]
                     for i, o in enumerate(ops)])
    cexp = np.array([dict(zip(*cprobs[i])).get(o["ca"] if o["ca"] in cprobs[i][0] else "other")
                     for i, o in enumerate(ops)])
    print("\nDate | cases | B matched A | baseline expected | base bits | cue bits | gain")
    for d in dates:
        ii = [i for i, o in enumerate(ops) if o["date"] == d]
        if not ii:
            print(f"{d} | 0 | - | - | - | - | -"); continue
        print(f"{d} | {len(ii)} | {match[ii].sum()} | {expm[ii].sum():.2f} | {base[ii].mean():.5f} |"
              f" {cue[ii].mean():.5f} | {gain[ii].mean():+.5f}")
    print(f"All | {len(ops)} | {match.sum()} | {expm.sum():.2f} | {base.mean():.5f} | {cue.mean():.5f} |"
          f" {gain.mean():+.5f} (pooled)")
    print(f"DATE-MEAN GAIN (primary): {gm:+.5f} bits")
    big = [d for d in per if sum(o['date'] == d for o in ops) >= 20]
    pos = sum(per[d] > 0 for d in big)
    print(f"positive on {pos} of {len(big)} dates with >= 20 cases")
    vals = np.array(list(per.values()))
    signs = [np.mean(vals * np.array(s)) for s in np.array(np.meshgrid(*[[-1, 1]] * len(vals))).T.reshape(-1, len(vals))]
    print(f"sign-flip p (one-sided, over {len(vals)} dates): {np.mean(np.array(signs) >= gm - 1e-12):.3f}")
    rng = np.random.default_rng(SEED)
    boot = [np.mean(rng.choice(vals, len(vals))) for _ in range(2000)]
    print(f"bootstrap over dates 95%: [{np.percentile(boot, 2.5):+.5f}, {np.percentile(boot, 97.5):+.5f}]")
    rest = [d for d in per if d != "2015-03-02"]
    print(f"without 2015-03-02: {np.mean([per[d] for d in rest]):+.5f}")

    pbm = np.array([o["pb"] == o["ca"] for o in ops])
    print("\n2x2: B matched A | P_B already of A's type: "
          f"yes {match[pbm].sum()}/{pbm.sum()}, no {match[~pbm].sum()}/{(~pbm).sum()}")
    print(f"   when P_B differs from C_A, baseline expected {expm[~pbm].sum():.2f} matches,"
          f" cue-model expected {cexp[~pbm].sum():.2f}; held-out gain on these cases {gain[~pbm].mean():+.5f}")
    for name, cueb in (("baseline", None), ("cue", "ca")):
        cl, lp0 = classes_and_prior([c for cs in dev_tags.values() for c in cs])
        w = fit(*tensor(ops, cl, lp0, cueb))
        print(f"   {name} weights fit on all development cases:",
              ", ".join(f"{k} {v:+.3f}" for k, v in zip(FEATS + ["cue_latest_A"], w)))
    for lo, hi in ((0.5, 2), (2, 5), (5, 10.0001)):
        ii = [i for i, o in enumerate(ops) if lo <= o["lag"] < hi]
        if ii:
            print(f"lag {lo}-{hi:g} s: matched {match[ii].sum()}/{len(ii)}, baseline expected {expm[ii].sum():.2f},"
                  f" gain {gain[ii].mean():+.5f}")

    # controls
    print("\nControls (same baseline, cue indicator replaced, leave one date out)")
    old, _ = loo(ops, dev_tags, "pa", dates)
    og, oper = date_mean(ops, base - old, dates)
    print(f"older cue P_A: date-mean gain {og:+.5f}  (real cue {gm:+.5f})")
    fi = [i for i, o in enumerate(ops) if o["fut"] is not None]
    fops = [ops[i] for i in fi]
    fb, _ = loo(fops, dev_tags, None, dates)
    fr, _ = loo(fops, dev_tags, "ca", dates)
    ff, _ = loo(fops, dev_tags, "fut", dates)
    print(f"future placebo on {len(fops)} cases: placebo {date_mean(fops, fb - ff, dates)[0]:+.5f}"
          f" vs real {date_mean(fops, fb - fr, dates)[0]:+.5f} (secondary; A may answer B)")
    di = [i for i, o in enumerate(ops) if o["decoys"]]
    dops = [ops[i] for i in di]
    db, _ = loo(dops, dev_tags, None, dates)
    dr, _ = loo(dops, dev_tags, "ca", dates)
    real_d = date_mean(dops, db - dr, dates)[0]
    rnd = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        pick = [rnd.choice(o["decoys"]) for o in dops]
        dl, _ = loo(dops, dev_tags, lambda n, o, pick=pick: pick[n], dates)
        draws.append(date_mean(dops, db - dl, dates)[0])
    draws = np.array(draws)
    print(f"decoys on {len(dops)} cases ({len(ops) - len(dops)} without a decoy): real {real_d:+.5f};"
          f" decoy median {np.median(draws):+.5f}, 95th pct {np.percentile(draws, 95):+.5f};"
          f" real exceeds {np.mean(draws < real_d) * 100:.1f}% of {DRAWS}")

    c1 = gm >= 0.01
    c2 = pos >= 3
    c3 = np.mean(draws < real_d) >= 0.95
    c4 = gm > og
    verdict = ("REFUTED (date-mean gain <= 0)" if gm <= 0 else
               "CANDIDATE" if all((c1, c2, c3, c4)) else "INCONCLUSIVE")
    print(f"\nconditions: gain>=.01 {c1}, >=3 positive dates {c2}, beats 95% decoys {c3}, beats older cue {c4}")
    print(f"DEVELOPMENT VERDICT: {verdict}")

    # frozen transfer
    classes, lp = classes_and_prior([c for cs in dev_tags.values() for c in cs])
    for label, tags, dmap in (("transfer sw103a", TRANSFER, TRANSFER),) + ((
            ("spent S01 dates (sensitivity only)", None, None),) if a.later else ()):
        if tags is None:
            tags = {}
            for day in LATER_DAYS:
                t = max((t for t in by_tag if t[:3] == day), key=lambda t: (len(by_tag[t]), t))
                tags[t] = day
            dmap = tags
        tops, tab = opportunities(recs(tags), dmap, flagged)
        tot = sum(len(by_tag[t]) for t in tags)
        print(f"\n[{label}] tags {sorted(tags)}: candidate codas {tot} = retained {len(tops)} + excluded"
              f" {sum(tab.values())} ({'reconciled' if tot == len(tops) + sum(tab.values()) else 'MISMATCH'})")
        for k in sorted(tab):
            print(f"   {k}: {tab[k]}")
        if not tops:
            continue
        res = {}
        for name, cueb in (("base", None), ("cue", "ca"), ("older", "pa")):
            Xd, yd = tensor(ops, classes, lp, cueb)
            Xt, yt = tensor(tops, classes, lp, cueb)
            res[name] = bits(fit(Xd, yd), Xt, yt)[0]
        tm = np.array([o["y"] == o["ca"] for o in tops])
        g = res["base"] - res["cue"]
        print(f"matched {tm.sum()}/{len(tops)}; base {res['base'].mean():.5f}, cue {res['cue'].mean():.5f},"
              f" gain {g.mean():+.5f} bits; older-cue gain {(res['base'] - res['older']).mean():+.5f}")
        for d in sorted(set(o["date"] for o in tops)):
            ii = [i for i, o in enumerate(tops) if o["date"] == d]
            print(f"   {d}: {len(ii)} cases, matched {tm[ii].sum()}, gain {g[ii].mean():+.5f}")
        dt = [i for i, o in enumerate(tops) if o["decoys"]]
        if dt and label.startswith("transfer"):
            sub = [tops[i] for i in dt]
            Xd, yd = tensor(ops, classes, lp, "ca")
            w = fit(Xd, yd)
            Xb, yb = tensor(sub, classes, lp, None)
            wb = fit(*tensor(ops, classes, lp, None))
            bl = bits(wb, Xb, yb)[0]
            real = (bl - bits(w, *tensor(sub, classes, lp, "ca"))[0]).mean()
            rd = []
            for _ in range(DRAWS):
                pick = [rnd.choice(o["decoys"]) for o in sub]
                rd.append((bl - bits(w, *tensor(sub, classes, lp, lambda n, o, pick=pick: pick[n]))[0]).mean())
            rd = np.array(rd)
            print(f"   decoys on {len(sub)} cases: real {real:+.5f}, decoy 95th pct {np.percentile(rd, 95):+.5f},"
                  f" real exceeds {np.mean(rd < real) * 100:.1f}%")

    if a.details:
        print("\nLargest changes in held-out probability of B's actual type (rows: P_B, P_A, C_A, X_B)")
        delta = []
        for i, o in enumerate(ops):
            pb_ = dict(zip(*bprobs[i])); pc_ = dict(zip(*cprobs[i]))
            k = o["y"] if o["y"] in pb_ else "other"
            delta.append((pc_[k] - pb_[k], i))
        delta.sort()
        for dlt, i in delta[:5] + delta[-5:]:
            o = ops[i]
            print(f"{o['date']} {o['rec']} rows {o['rows']} P_B {o['pb']} P_A {o['pa']} C_A {o['ca']} -> X_B {o['y']}"
                  f" lag {o['lag']:.2f}s  dP {dlt:+.3f}")


if __name__ == "__main__":
    main()
