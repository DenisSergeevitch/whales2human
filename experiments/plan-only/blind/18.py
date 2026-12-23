"""Packet 18: does coda size predict the silence before another role's next start? Usage: calc.py DATA_DIR"""
import csv, json, math, sys
from collections import Counter, defaultdict
from itertools import product
from statistics import median
import numpy as np

root = sys.argv[1]
DATE = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02", "sw078": "2015-03-19",
        "sw085": "2015-03-26", "sw090": "2015-03-31", "sw091": "2015-04-01", "sw097": "2015-04-07", "sw100": "2015-04-10",
        "sw115": "2016-04-24", "sw133": "2016-05-12", "sw134": "2016-05-13", "sw103": "2016-04-12"}
LATER = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"}


def load(path, tag=None):
    recs = defaultdict(list)
    with open(f"{root}/{path}", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if tag is None or r["Tag"] == tag:
                s, d = float(r["TsTo"]), float(r["Duration"])
                recs[r["REC"]].append(dict(s=s, d=d, e=s + d, n=int(float(r["nClicks"])), role=r["Whale"]))
    return recs


def shared(small, big):
    a, b = np.array([c["s"] for c in small]), np.array([c["s"] for c in big])
    diffs = b[None, :] - a[:, None]
    return max(int((np.abs(diffs - o) <= 0.030 + 1e-9).any(1).sum()) for o in diffs.ravel())


def drop_repeats(recs):
    kept, dropped = [], {}
    for r in sorted(recs, key=lambda r: (-len(recs[r]), r)):
        for k in kept:
            if k[:5] == r[:5] and k[:6] != r[:6]:
                m = shared(recs[r], recs[k])
                if m >= 4 and m >= 0.8 * len(recs[r]):
                    dropped[r] = (k, m, len(recs[r]))
                    break
        else:
            kept.append(r)
    return kept, dropped


def codas(recs, kept, H=10.0, key="d", clean=False):
    out, why = [], Counter()
    for rec in kept:
        rows, roles = recs[rec], defaultdict(list)
        for c in rows:
            if c["d"] > 0: roles[c["role"]].append(c)
        for c in rows:
            why["codas"] += 1
            if c["d"] <= 0: why["zero duration"] += 1; continue
            if len(roles[c["role"]]) < 6: why["role under six codas"] += 1; continue
            others = [o for o in rows if o["role"] != c["role"]]
            if any(o["s"] < c["e"] and o["e"] > c["s"] for o in others): why["overlapped"] += 1; continue
            before = [o["e"] for o in others if o["e"] <= c["s"]]
            after = [o["s"] for o in others if o["s"] >= c["e"]]
            if not before or c["s"] - max(before) > H: why["no other role within H before"] += 1; continue
            if not after or min(after) - c["e"] > H: why["no other role within H after"] += 1; continue
            if clean and any(o is not c and o["role"] == c["role"] and o["s"] < min(after) and o["e"] > max(before) for o in rows):
                why["own coda in a silence"] += 1; continue
            med = median(math.log(o[key]) for o in roles[c["role"]])
            v = math.log(c[key])
            if v == med: why["at the median"] += 1; continue
            why["classified"] += 1
            gp, gm = min(after) - c["e"], c["s"] - max(before)
            out.append(dict(date=DATE[rec[:5]], rec=rec, role=c["role"], long=v > med, gp=gp, gm=gm, anchor=gp + c["d"], dur=c["d"]))
    return out, why


def strata(cs, value, cond):
    groups = defaultdict(lambda: ([], []))
    for c in cs:
        groups[c["date"], c["rec"], c["role"], c[cond] <= 2.0][c["long"]].append(c[value])
    acc = defaultdict(lambda: [0.0, 0.0, 0, 0])
    for k, (short, long) in groups.items():
        if short and long:
            w = len(short) * len(long) / (len(short) + len(long))
            a = acc[k[0]]
            a[0] += w * (np.mean(long) - np.mean(short)); a[1] += w; a[2] += len(long); a[3] += len(short)
    return {d: dict(delta=a[0] / a[1], w=a[1], n_long=a[2], n_short=a[3]) for d, a in sorted(acc.items())}


def signflip(v, w):
    v, w = np.array(v), np.array(w)
    x = v * w / w.sum()
    flips = np.array(list(product((1, -1), repeat=len(x)))) @ x
    return float(x.sum()), float((np.abs(flips) >= abs(x.sum()) - 1e-12).mean())


def score(cs):
    fwd, bwd = strata(cs, "gp", "gm"), strata(cs, "gm", "gp")
    anc, dur = strata(cs, "anchor", "gm"), strata(cs, "dur", "gm")
    test = lambda t, ds: signflip([t[d]["delta"] for d in ds], [t[d]["w"] for d in ds])
    both = [d for d in fwd if d in bwd]
    r = {}
    r["delta_plus"], r["p_plus"] = test(fwd, fwd)
    r["delta_minus"], r["p_minus"] = test(bwd, bwd)
    r["D"], r["p_D"] = signflip([fwd[d]["delta"] - bwd[d]["delta"] for d in both], [(fwd[d]["w"] + bwd[d]["w"]) / 2 for d in both])
    r["delta_plus_from_start"], r["p_from_start"] = test(anc, anc)
    r["m"] = test(dur, dur)[0]
    size = {d: f["n_long"] + f["n_short"] for d, f in fwd.items()}
    top = max(size, key=size.get)
    rest = [d for d in fwd if d != top]
    r["delta_plus_without_top"] = test(fwd, rest)[0] if rest else None
    qual = [d for d in fwd if fwd[d]["n_long"] >= 10 and fwd[d]["n_short"] >= 10]
    same = sum(fwd[d]["delta"] * r["delta_plus"] > 0 for d in qual)
    n = sum(size.values())
    ap, am = abs(r["delta_plus"]), abs(r["delta_minus"])
    if n < 200 or len(qual) < 5: reading = "Abstain"
    elif (r["p_plus"] < .05 and r["p_D"] < .05 and ap > am and r["delta_plus_from_start"] * r["delta_plus"] > 0
          and r["p_from_start"] < .05 and same >= (5 if len(qual) >= 6 else len(qual))
          and r["delta_plus_without_top"] * r["delta_plus"] > 0): reading = "Size predicts the next start and not the previous one"
    elif r["p_minus"] < .05 and r["p_D"] < .05 and am > ap: reading = "Size follows the other voice, it does not lead it"
    elif r["p_plus"] < .05 or r["p_minus"] < .05: reading = "A relation the test cannot attribute"
    else: reading = "No relation detected"
    r.update(reading=reading, n_forward=n, n_forward_long=sum(f["n_long"] for f in fwd.values()),
             n_backward=sum(f["n_long"] + f["n_short"] for f in bwd.values()), dates_forward=len(fwd), qualifying_dates=qual,
             qualifying_dates_same_sign=same, top_date=top, forward_by_date=fwd, backward_by_date=bwd)
    return r


def shuffle_p(cs, value, cond, n=10000):
    rng, groups = np.random.default_rng(20261223), defaultdict(list)
    for c in cs: groups[c["rec"], c["role"], c[cond] <= 2.0].append((c["long"], c[value]))
    num, den, null = 0.0, 0.0, np.zeros(n)
    for g in groups.values():
        l, v = np.array([x[0] for x in g]), np.array([x[1] for x in g])
        k = l.sum()
        if 0 < k < len(l):
            w = k * (len(l) - k) / len(l)
            f = lambda s: w * (s / k - (v.sum() - s) / (len(l) - k))
            num += f(v[l].sum()); den += w
            null += f(v[rng.random((n, len(l))).argsort(1)[:, :k]].sum(1))
    return float((1 + (np.abs(null) >= abs(num) - 1e-12).sum()) / (n + 1))


def main():
    recs = load("S01/sperm-whale-dialogues.csv")
    kept, dropped = drop_repeats(recs)
    cs, why = codas(recs, kept)
    main_ = score(cs)
    main_["shuffle_p_plus"], main_["shuffle_p_minus"] = shuffle_p(cs, "gp", "gm"), shuffle_p(cs, "gm", "gp")
    brief = lambda c: {k: v for k, v in score(c).items() if not k.endswith("by_date")}
    checks = {"H=5": brief(codas(recs, kept, 5.0)[0]), "H=20": brief(codas(recs, kept, 20.0)[0]),
              "no own coda in silences": brief(codas(recs, kept, clean=True)[0]),
              "click count": brief(codas(recs, kept, key="n")[0]),
              "development": brief([c for c in cs if c["date"] not in LATER]), "later": brief([c for c in cs if c["date"] in LATER]),
              "role 1": brief([c for c in cs if c["role"] == "1"]), "without top date": brief([c for c in cs if c["date"] != main_["top_date"]])}
    nozero = {r: [c for c in v if c["d"] > 0] for r, v in recs.items()}
    checks["my alternative: zero-duration rows removed"] = brief(codas(nozero, kept)[0])
    s = load("S19A/dswp-2014-2016-retagged-maor-2025.csv", "sw103a")
    x = codas(s, sorted(s))[0]
    counts = dict(rows=sum(map(len, recs.values())), recordings=len(recs), recordings_dropped=len(dropped),
                  codas_dropped=sum(len(recs[r]) for r in dropped), recordings_kept=len(kept), **why,
                  long=sum(c["long"] for c in cs), short=sum(not c["long"] for c in cs),
                  largest_recording_share=max(Counter(c["rec"] for c in cs).values()) / len(cs))
    print(json.dumps(dict(counts=counts, scores=main_, checks=checks,
                          sw103a=dict(n=len(x), forward=strata(x, "gp", "gm"), backward=strata(x, "gm", "gp")),
                          dropped=dropped), indent=1, default=float))


main()
