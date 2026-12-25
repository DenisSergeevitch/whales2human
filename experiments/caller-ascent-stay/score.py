"""Ascent coda against the caller's own surface stay. See plan.md (frozen first).

The script reads S06 through tools/s06.py itself, with repair=faults,end:
  python3 -I experiments/caller-ascent-stay/score.py D --dev|--later
D holds S01/retag.csv and S06/*.mat.
"""
import csv, glob, hashlib, math, os, sys
import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import s06  # repaired S06 reader (tools/s06.md); used with repair=faults,end as the plan says


def loadmat(path, **kw):
    m = s06.loadmat(path, repair=("faults", "end"), **kw)
    print(f"s06: {os.path.basename(path)}: {'; '.join(s06.notes(m)) or 'nothing to repair'}", file=sys.stderr)
    return m

DEV = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
       "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}
LATER = {"sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw103a", "sw115b",
         "sw133a", "sw133b", "sw134a"}
SHA = {
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_133bprh13.mat": "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}
FEATS = ["lnmax", "lndur", "vz60", "hz60", "elapsed", "tod_s", "tod_c"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(path):
    want = SHA[os.path.basename(path)]
    if sha(path) != want:
        sys.exit(f"checksum mismatch: {path}")


def read_s19a(path):
    check(path)
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["Tag"], []).append(r)
    return rows


def tagon_hours(rows):
    for r in rows:
        v = r.get("TagOnTime", "")
        if v and v != "nan" and ":" in v:
            h, m, s = (float(x) for x in v.split(":"))
            return h + m / 60 + s / 3600
    return None


def load_tag(folder, tag):
    cands = sorted(glob.glob(os.path.join(folder, f"sw??_{tag[2:]}prh*.mat")))
    if not cands:
        return None
    check(cands[0])
    m = loadmat(cands[0], squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(m["fs"])
    p = np.asarray(m["p"], float)
    p = np.where(np.isfinite(p), p, np.nan)
    if np.isnan(p).any():  # fill gaps linearly before the median (none expected after repair)
        idx = np.arange(len(p)); ok = ~np.isnan(p)
        p = np.interp(idx, idx[ok], p[ok])
    depth = median_filter(p, 5, mode="nearest")  # centred running median of 5 samples
    pitch = np.asarray(m["pitch"], float)
    return {"file": os.path.basename(cands[0]), "fs": fs, "depth": depth, "pitch": pitch}


def units_for_tag(tag, rows, rec):
    fs, d, pitch = rec["fs"], rec["depth"], rec["pitch"]
    n = len(d)
    ts = [float(r["TsTo"]) for r in rows]
    span0, span1 = min(ts), max(ts)
    own = []
    for r in rows:
        if r["Whale"].strip() == "1" and float(r["nClicks"]) >= 3:
            own.append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"])))
    h0 = tagon_hours(rows)
    below = d > 10
    out, cens = [], 0
    i = 0
    while i < n:
        if not below[i]:
            i += 1; continue
        j = i
        while j < n and below[j]:
            j += 1
        # run i..j-1 below 10 m; j = arrival sample (<= 10 m) or n (record end)
        if j >= n:
            break
        seg = d[i:j]
        if seg.max() >= 100 and (j - i) / fs >= 300:
            t0, tA = i / fs, j / fs
            deep = np.nonzero(seg >= 100)[0]
            tU = (i + deep[-1]) / fs
            later = np.nonzero(d[j:] > 30)[0]
            ok_span = tU >= span0 and tA <= span1
            if ok_span and len(later) == 0:
                cens += 1
            if ok_span and len(later):
                tN = (j + later[0]) / fs
                c = [s for s, e in own if s >= tU and e <= tA]
                plac = [s for s, e in own if s >= t0 and e < tU]
                # rival features
                a60 = j - int(round(60 * fs))
                vz60 = (d[j] - d[a60]) / 60.0
                ks = [int(round(a60 + k * fs)) for k in range(61)]
                hz = []
                for k in range(60):
                    vz = abs(d[ks[k + 1]] - d[ks[k]])
                    pt = max(abs(pitch[ks[k + 1]]), math.radians(15))
                    hz.append(vz / math.tan(pt))
                hz60 = min(float(np.mean(hz)), 4.0)
                if h0 is None:
                    ts_, tc_ = None, None
                else:
                    hh = (h0 + tA / 3600) % 24
                    ts_, tc_ = math.sin(2 * math.pi * hh / 24), math.cos(2 * math.pi * hh / 24)
                out.append({"tag": tag, "t0": t0, "tU": tU, "tA": tA, "tN": tN,
                            "maxd": float(seg.max()), "Y": math.log(tN - tA),
                            "C": int(len(c) > 0), "nC": len(c), "P": int(len(plac) > 0),
                            "nP": len(plac),
                            "lnmax": math.log(float(seg.max())), "lndur": math.log(tA - t0),
                            "vz60": vz60, "hz60": hz60, "elapsed": tA / 3600,
                            "tod_s": ts_, "tod_c": tc_})
        i = j
    return out, cens, (span0, span1)


def design(units, feats, mu, sd, extra=None):
    X = []
    for u in units:
        row = [1.0]
        for f in feats:
            v = u[f]
            row.append(0.0 if v is None else (v - mu[f]) / sd[f])
        if extra:
            for e in extra:
                row.append(float(e(u)))
        X.append(row)
    return np.array(X)


def fit(X, y):
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return b


def stats(units, feats):
    mu, sd = {}, {}
    for f in feats:
        v = np.array([u[f] for u in units if u[f] is not None], float)
        mu[f], sd[f] = float(v.mean()), float(v.std(ddof=0)) or 1.0
    return mu, sd


CUES = {"C": lambda u: u["C"], "P": lambda u: u["P"], "lnC": lambda u: math.log(1 + u["nC"])}


def models(dev, feats, cue):
    mu, sd = stats(dev, feats)
    y = np.array([u["Y"] for u in dev])
    XR = design(dev, feats, mu, sd)
    XC = design(dev, feats, mu, sd, [CUES[cue]])
    return mu, sd, fit(XR, y), fit(XC, y)


def score(test, feats, cue, mu, sd, bR, bC):
    y = np.array([u["Y"] for u in test])
    eR = (y - design(test, feats, mu, sd) @ bR) ** 2
    eC = (y - design(test, feats, mu, sd, [CUES[cue]]) @ bC) ** 2
    return y, eR, eC


def date_of(rows):
    return rows[0]["Date"]


def collect(rows_by_tag, folder, tags):
    units, report = [], []
    for tag in sorted(tags):
        rows = rows_by_tag.get(tag)
        if not rows:
            report.append(f"{tag}: no S19A rows, skipped"); continue
        rec = load_tag(folder, tag)
        if rec is None:
            report.append(f"{tag}: no S06 file, skipped"); continue
        u, cens, span = units_for_tag(tag, rows, rec)
        dkey = tag_date(tag)
        for x in u:
            x["date"] = dkey
        units += u
        report.append(f"{tag} {rec['file']} fs={rec['fs']:g} span {span[0]:.0f}-{span[1]:.0f} s "
                      f"units {len(u)} (C=1 {sum(x['C'] for x in u)}) censored {cens}")
    return units, report


DATES = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
         "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw061b": "2015-03-02", "sw078a": "2015-03-19",
         "sw078b": "2015-03-19", "sw078c": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31",
         "sw090b": "2015-03-31", "sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
         "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw103a": "2016-04-12", "sw115b": "2016-04-24",
         "sw133a": "2016-05-12", "sw133b": "2016-05-12", "sw134a": "2016-05-13"}


def tag_date(tag):
    return DATES[tag]


def boot(test, eR, eC, seed=20261225, draws=2000):
    dates = sorted({u["date"] for u in test})
    idx = {d: [k for k, u in enumerate(test) if u["date"] == d] for d in dates}
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(draws):
        pick = rng.integers(0, len(dates), len(dates))
        ks = [k for p in pick for k in idx[dates[p]]]
        out.append(float(np.mean(eR[ks]) - np.mean(eC[ks])))
    return np.percentile(out, [2.5, 97.5])


def one_per_date(units):
    keep = {}
    for u in units:
        keep.setdefault(u["date"], set()).add(u["tag"])
    first = {d: sorted(t)[0] for d, t in keep.items()}
    return [u for u in units if u["tag"] == first[u["date"]]]


def main():
    folder, mode = sys.argv[1], sys.argv[2]
    rows = read_s19a(os.path.join(folder, "S01", "retag.csv"))
    s06 = os.path.join(folder, "S06")
    dev, rep = collect(rows, s06, DEV)
    print("DEVELOPMENT"); [print("  " + r) for r in rep]
    print(f"dev units {len(dev)}, C=1 {sum(u['C'] for u in dev)}, dates {len({u['date'] for u in dev})}")
    mu, sd, bR, bC = models(dev, FEATS, "C")
    print("dev coef of C (RC):", f"{bC[-1]:+.4f}", " rival coefs:", " ".join(f"{b:+.3f}" for b in bR))
    # S5 leave-one-date-out on development
    dd = sorted({u["date"] for u in dev}); num = 0.0; den = 0.0; pos = 0
    for d0 in dd:
        tr = [u for u in dev if u["date"] != d0]; te = [u for u in dev if u["date"] == d0]
        m_ = models(tr, FEATS, "C"); _, eR, eC = score(te, FEATS, "C", *m_)
        num += eR.sum() - eC.sum(); den += eR.sum(); pos += (eR.mean() - eC.mean()) > 0
    print(f"S5 dev leave-one-date-out pooled gain {num / den:+.4f}, dates positive {pos}/{len(dd)}")
    if mode == "--dev":
        return
    later, rep = collect(rows, s06, LATER)
    print("LATER"); [print("  " + r) for r in rep]
    n1 = sum(u["C"] for u in later); n0 = len(later) - n1
    nd = len({u["date"] for u in later})
    print(f"later units {len(later)}, C=1 {n1}, C=0 {n0}, dates {nd}")
    if len(later) < 20 or nd < 4 or n1 < 5 or n0 < 5:
        print("VERDICT: INCONCLUSIVE (support rule)")
    y, eR, eC = score(later, FEATS, "C", mu, sd, bR, bC)
    G = 1 - eC.mean() / eR.mean()
    lo, hi = boot(later, eR, eC)
    both = [d for d in sorted({u['date'] for u in later})
            if len({u['C'] for u in later if u['date'] == d}) == 2]
    posd = [d for d in both if np.mean([eR[k] - eC[k] for k, u in enumerate(later) if u['date'] == d]) > 0]
    print(f"MSE_R {eR.mean():.5f}  MSE_RC {eC.mean():.5f}  G {G:+.4f}  "
          f"boot 95% of MSE_R-MSE_RC [{lo:+.5f}, {hi:+.5f}]  dates with both cue levels {len(both)}, positive {len(posd)}")
    print("per date:")
    for d in sorted({u['date'] for u in later}):
        ks = [k for k, u in enumerate(later) if u['date'] == d]
        print(f"  {d} n={len(ks)} C=1 {sum(later[k]['C'] for k in ks)}  dMSE {np.mean(eR[ks] - eC[ks]):+.5f}")
    P1, P2, P3, P4 = bC[-1] > 0, G >= 0.03, lo > 0, len(both) > 0 and 2 * len(posd) >= len(both)
    print(f"P1 {P1}  P2 {P2}  P3 {P3}  P4 {P4}")
    if not (len(later) < 20 or nd < 4 or n1 < 5 or n0 < 5):
        print("VERDICT:", "PASS" if (P1 and P2 and P3 and P4) else "FAIL")
    # secondary
    print("SECONDARY (do not change the verdict)")
    for name, feats, cue, dv, lt in [
            ("S1 placebo earlier own coda", FEATS, "P", dev, later),
            ("S2 rival without R4", [f for f in FEATS if f != "hz60"], "C", dev, later),
            ("S3 one tag per date", FEATS, "C", one_per_date(dev), one_per_date(later)),
            ("S4 cue ln(1+n)", FEATS, "lnC", dev, later)]:
        m_ = models(dv, feats, cue); _, a, b = score(lt, feats, cue, *m_)
        l2, h2 = boot(lt, a, b)
        print(f"  {name}: n={len(lt)} dev coef {m_[3][-1]:+.4f}  G {1 - b.mean() / a.mean():+.4f}  "
              f"boot [{l2:+.5f}, {h2:+.5f}]")
    m1 = np.mean([u['Y'] for u in later if u['C']]); m0 = np.mean([u['Y'] for u in later if not u['C']])
    print(f"  raw later mean ln stay: C=1 {m1:.3f} ({math.exp(m1)/60:.1f} min)  C=0 {m0:.3f} ({math.exp(m0)/60:.1f} min)")
    print("S6 later units: tag tA_s maxd_m C nC P stay_min forecastR_min forecastRC_min")
    pR = design(later, FEATS, mu, sd) @ bR; pC = design(later, FEATS, mu, sd, [CUES['C']]) @ bC
    for k, u in enumerate(later):
        print(f"  {u['tag']} {u['tA']:.1f} {u['maxd']:.0f} {u['C']} {u['nC']} {u['P']} "
              f"{(u['tN'] - u['tA']) / 60:.2f} {math.exp(pR[k]) / 60:.2f} {math.exp(pC[k]) / 60:.2f}")


if __name__ == "__main__":
    main()
