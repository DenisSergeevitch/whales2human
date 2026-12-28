#!/usr/bin/env python3
"""T02 follow-up of T-2332. Rules and constants are in plan.md.
  python score.py count|worlds|score --s19a table.csv --s04 folder --s62r folder
count and worlds never compare a coda with its true partner. Needs numpy and xlrd 2.0.2."""
import argparse, collections, csv, hashlib, pathlib, re
import numpy as np
import xlrd

HERE = pathlib.Path(__file__).resolve().parents[1]
MOTION = HERE / "galapagos-ocean/extensions/dominica/retag_context.csv"
SKIP = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
NEAR, HEARD, COPY, WINDOW, CLIP, SETS = .003, .1, .002, 60, .3, 20


def digests(name):
    out = {}
    for line in (HERE / name).read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            h, p = line.split(None, 1)
            out[p.strip()] = h
    return out


def checked(path, want):
    if hashlib.sha256(path.read_bytes()).hexdigest() != want:
        raise SystemExit(f"{path.name}: other version")
    return path


def s19a(path):
    checked(path, digests("inputs.sha256")["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    out = []
    with open(path) as f:
        for i, r in enumerate(csv.DictReader(f)):
            g = [float(r.get(f"ICI{k}") or 0) for k in range(1, 41)]
            g = np.array([x for x in g if x > 0])
            if len(g) < 2 or "NOISE" in r["guy_coda_type"].upper():
                continue
            out.append(dict(row=i + 2, tag=r["Tag"], rec=r["REC"], side=r["Focal"][:1], label=r["guy_coda_type"],
                            t=float(r["TsTo"]) + np.r_[0, np.cumsum(g)], g=np.log(g)))
    return out


def centres(codas):
    """Median share of each gap for the listed types with 20 codas or more of one click count (4 to 10 clicks)."""
    by = collections.defaultdict(list)
    for c in codas:
        if 3 <= len(c["g"]) <= 9:
            by[len(c["g"]), c["label"]].append(np.exp(c["g"]) / np.exp(c["g"]).sum())
    return {k: np.median(v, 0) for k, v in by.items() if len(v) >= 20}


def kind(g, cen):
    s = np.exp(g) / np.exp(g).sum()
    d = sorted((np.abs(s - v).max(), k) for k, v in cen.items() if k[0] == len(g))
    return d[0][1] if d and d[0][0] < .08 else None


def sheets(folder, source, cen):
    want = digests("inputs.sha256") if source == "S04" else digests("paired-opening.sha256")
    out = []
    for p, h in sorted(want.items()):
        if not re.match(r"(S04|Remote)/.*\.xls$", p) or pathlib.Path(p).stem in SKIP:
            continue
        name = pathlib.Path(p).stem
        s = xlrd.open_workbook(checked(folder / f"{name}.xls", h)).sheet_by_index(0)
        first = []
        for i in range(source == "S04", s.nrows):
            v = s.row_values(i)
            t = np.array([float(x) for x in (v[4:] if source == "S04" else v) if x != ""])
            if len(t) < 4 or (np.diff(t) <= 0).any():
                continue
            if any(len(o) == len(t) and np.abs(o - t).max() < NEAR for o in first):
                continue
            first.append(t)
            side = str(v[1])[:1] if source == "S04" else "?"
            g = np.log(np.diff(t))
            unit = name[:6] if source == "S04" else re.sub(r"[a-z]$", "", name)
            out.append(dict(src=source, tag=unit, rec=name, side=side, t=t, g=g, label=kind(g, cen)))
    return [c for c in out if c["label"]]


def slips(codas):
    """Log gaps minus the mean of the other codas of this unit, caller side and kind (5 or more codas), clipped."""
    by = collections.defaultdict(list)
    for c in codas:
        by[c["tag"], c["side"], c["label"], len(c["t"])].append(c)
    for v in by.values():
        total = sum(c["g"] for c in v)
        for c in v:
            dev = c["g"] - (total - c["g"]) / (len(v) - 1) if len(v) >= 5 else None
            c["r"] = None if dev is None else np.clip(dev, -CLIP, CLIP)
            c["z"] = None if dev is None else dev.mean()
            c["z1"] = None if dev is None else dev[0]


def pairs(codas):
    """B started during A, same kind and count. A = the latest start before B. Alternates = A's side, 60 s."""
    recs = collections.defaultdict(list)
    for c in codas:
        if c["r"] is not None:
            recs[c["tag"], c["rec"]].append(c)
    out, copies = [], 0
    for v in recs.values():
        for b in v:
            q = [a for a in v if a["label"] == b["label"] and len(a["t"]) == len(b["t"])
                 and a["t"][0] < b["t"][0] < a["t"][-1] and np.abs(a["t"][:, None] - b["t"]).min() > NEAR
                 and (a["side"] != b["side"] or "?" in a["side"] + b["side"] or "" in (a["side"], b["side"]))]
            if not q:
                continue
            a = max(q, key=lambda a: a["t"][0])
            if np.ptp(b["t"] - a["t"]) < COPY:
                copies += 1
                continue
            alt = [c for c in v if c is not a and c is not b and c["side"] == a["side"] and c["label"] == a["label"]
                   and len(c["t"]) == len(a["t"]) and abs(c["t"][0] - a["t"][0]) < WINDOW]
            if alt:
                out.append((a, b, alt))
    return out, copies


def table(P, first=1):
    """One row per gap that ended in A 100 ms or more before B's own click: unit, pair, gap, lead."""
    J, K = [], []
    for j, (a, b, _) in enumerate(P):
        for k in range(first, len(b["r"])):
            if b["t"][k + 1] - a["t"][k + 1] >= HEARD:
                J.append(j)
                K.append(k)
    J, K = np.array(J), np.array(K)
    y = np.array([P[j][1]["r"][k] for j, k in zip(J, K)])
    past = np.array([P[j][1]["r"][:k].mean() if k else 0 for j, k in zip(J, K)])
    src = np.array([P[j][1].get("src", "S19A") for j in J])
    base = np.c_[past, np.eye(K.max() + 1)[K][:, first:], (src == "S62R")]
    units = np.array([P[j][1]["tag"] for j in J])
    return J, K, y, base[:, np.abs(base).sum(0) > 0], units


def cue(ch, J, K):
    return np.array([(ch[j]["r"][k], ch[j]["r"][:k].mean() if k else 0) for j, k in zip(J, K)])


def slope(y, x, base, w):
    Z = np.c_[x, base]
    # einsum: numpy's matmul raises false overflow warnings on some Macs
    A = np.einsum("ij,i,ik->jk", Z, w, Z)
    out = np.linalg.lstsq(A, np.einsum("ij,i,i->j", Z, w, y), rcond=1e-10)[0][0]
    assert np.isfinite(out)
    return out


def follow(P, partner, y_add, rng, draws):
    J, K, y, base, units = table(P)
    y = y + y_add(J, K)
    x = cue(partner, J, K)
    alts = [cue([p[2][rng.integers(len(p[2]))] for p in P], J, K) for _ in range(SETS)]

    def excess(w):
        return slope(y, x, base, w) - np.mean([slope(y, a, base, w) for a in alts])

    names, idx = np.unique(units, return_inverse=True)
    one = excess(np.ones(len(y)))
    bs = [excess(np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[idx].astype(float))
          for _ in range(draws)]
    return one, *np.quantile(bs, [.025, .975]), len(y), len(names), slope(y, x, base, np.ones(len(y)))


def verdict(e, lo, hi):
    return "following" if lo > 0 and e >= .1 else "share of .3 excluded" if hi < .3 and lo <= 0 else "undecided"


def motion_pairs(codas):
    m = {int(r["row"]): r for r in csv.DictReader(open(MOTION)) if r["motion"] == "ok" and r["dual_credit"] == "0"}
    P, _ = pairs(codas)
    out = []
    for a, b, _ in P:
        w, o = (a, b) if a["side"] == "1" else (b, a)
        if w["label"] == "1+1+3" and w["row"] in m:
            r = m[w["row"]]
            out.append((w, o, float(r["vertical_ms"]), np.log1p(max(0, float(r["depth_m"])))))
    return out


def fall(zw, zo, M, units, rng, draws):
    """k without and with the wearer's motion; the share of k that motion takes away; dates redrawn."""
    names, idx = np.unique(units, return_inverse=True)
    one = np.ones((len(zw), 1))

    def ks(w):
        return slope(zw, zo[:, None], one, w), slope(zw, zo[:, None], np.c_[one, M], w)

    k0, k1 = ks(np.ones(len(zw)))
    bs = np.array([ks(np.bincount(rng.integers(len(names), size=len(names)), minlength=len(names))[idx].astype(float))
                   for _ in range(draws)])
    half = np.quantile(bs[:, 1] - .5 * bs[:, 0], [.025, .975])
    return k0, k1, np.quantile(bs[:, 0], [.025, .975]), half


def verdict_b(k0, k1, r0, half):
    if r0[0] <= 0:
        return "no agreement to explain"
    return "mostly the dive" if half[1] < 0 else "mostly not the dive" if half[0] > 0 else "undecided"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["count", "worlds", "score"])
    for a in ("s19a", "s04", "s62r"):
        p.add_argument("--" + a, type=pathlib.Path, required=True)
    p.add_argument("--worlds", type=int, default=200)
    a = p.parse_args()
    rng = np.random.default_rng(20261226)
    dom = s19a(a.s19a)
    cen = centres(dom)
    slips(dom)
    new = sheets(a.s04, "S04", cen) + sheets(a.s62r, "S62R", cen)
    slips(new)
    P, copies = pairs(new)
    Q, copies_q = pairs(dom)
    W = motion_pairs(dom)
    zw, zo = np.array([w[0]["z"] for w in W]), np.array([w[1]["z"] for w in W])
    M = np.array([w[2:] for w in W])
    days = np.array([re.sub(r"[a-z]$", "", w[0]["tag"]) for w in W])
    none = lambda J, K: 0
    if a.mode == "count":
        J, K, *_, units = table(P)
        print("A new recordings:", len(P), "pairs,", len(J), "gaps,", len(set(units)), "units; copies left out", copies)
        print("  pairs by unit", collections.Counter(b["tag"] for _, b, _ in P).most_common())
        print("  kinds", collections.Counter(b["label"] for _, b, _ in P).most_common())
        J, K, *_, units = table(Q)
        print("A S19A (seen before):", len(Q), "pairs,", len(J), "gaps,", len(set(units)), "tags; copies", copies_q)
        print("B S19A 1+1+3 with the wearer's motion:", len(W), "pairs,", len(set(days)), "dates",
              collections.Counter(days).most_common())
    if a.mode == "worlds":
        print("A: true partners replaced by alternates, then B's gap moved by share x cue")
        for share in (0, .1, .2, .3, .5):
            c = collections.Counter()
            es = []
            for _ in range(a.worlds):
                fake = [q[2][rng.integers(len(q[2]))] for q in P]
                e, lo, hi, *_ = follow(P, fake, lambda J, K: share * cue(fake, J, K)[:, 0], rng, 200)
                c[verdict(e, lo, hi)] += 1
                es.append(e)
            print(f"  share {share}: mean excess {np.mean(es):+.3f}", dict(c))
        print("B: the other whale's tempo is made up; k near .4 in both worlds")
        one = np.c_[np.ones(len(zw)), M]
        fit = (one * np.linalg.lstsq(one, zw, rcond=None)[0]).sum(1)
        print(f"  motion explains {np.var(fit) / np.var(zw):.3f} of the wearer's tempo variance")
        for name, src in (("dive", fit - fit.mean()), ("tempo beyond the dive", zw - fit)):
            c = collections.Counter()
            for _ in range(a.worlds):
                v = np.var(src)
                # slope of zw on zo is v/(v+n); n set for .4
                fake = src + rng.normal(0, np.sqrt(v * 1.5), len(zw))
                c[verdict_b(*fall(zw, fake, M, days, rng, 400))] += 1
            print(f"  agreement by {name}:", dict(c))
    if a.mode == "score":
        for name, X in (("A new recordings", P), ("  S04 alone", [q for q in P if q[1]["src"] == "S04"]),
                        ("  S62R alone", [q for q in P if q[1]["src"] == "S62R"]), ("  S19A, seen before", Q)):
            e, lo, hi, n, u, b = follow(X, [q[0] for q in X], none, rng, 2000)
            print(f"{name}: {len(X)} pairs, {n} gaps, {u} units; slope {b:+.3f}, excess {e:+.3f} ({lo:+.3f} to {hi:+.3f}) {verdict(e, lo, hi)}")
        for name, z1, z2 in (("B whole tempo", zw, zo),
                             ("  first gap", np.array([w[0]["z1"] for w in W]), np.array([w[1]["z1"] for w in W]))):
            k0, k1, r0, half = fall(z1, z2, M, days, rng, 4000)
            print(f"{name}: {len(W)} pairs; k {k0:+.3f} ({r0[0]:+.3f} to {r0[1]:+.3f}), with motion {k1:+.3f}; "
                  f"k1 - k0/2 ({half[0]:+.3f} to {half[1]:+.3f}) {verdict_b(k0, k1, r0, half)}")


if __name__ == "__main__":
    main()
