"""POST HOC checks of 26 December 2026, written after an independent review of the result.

Nothing here was planned and nothing here changes the frozen verdict. The frozen plan, scorer
and output stay as they were. Section 6 (pooled piece of 061b), the unfinished dives in section 7 and
section 10 were added after a second review the same day. Units, features and fits come from score.py, unchanged.

  python3 -I experiments/caller-ascent-stay/posthoc.py D > experiments/caller-ascent-stay/output-posthoc.txt

D holds S01/retag.csv and S06/*.mat, as for score.py.
"""
import copy, math, os, sys
import numpy as np
from scipy import stats as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as K

JOINT_S = 60.0          # one shared stay: two tags of a date arrive and go down again this close on one clock
MATCH_S = 0.002         # a coda is shared if every gap agrees within 2 ms (rule of experiments/README.md)
# Hours to add to TagOnTime. 091a, 091b, 097a, 100a, 100b: T-2023 (dive-order.md, camera and sun).
# 078a, 090b: #345, #979 and T-1229 (shared codas). 133a is blank: 9:46:51 by camera (dive-order.md).
ADD_HOUR = {"sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw078a", "sw090b"}
FILL = {"sw133a": 9 + 46 / 60 + 51 / 3600}


def ols(units, feats, cue, std=None):
    """Least squares of Y on the rival features and one cue. Returns b, its SE, t limits, df, residual SD."""
    mu, sd = K.stats(units if std is None else std, feats)
    X = K.design(units, feats, mu, sd, [K.CUES[cue]])
    y = np.array([u["Y"] for u in units])
    b = K.fit(X, y); df = len(y) - np.linalg.matrix_rank(X)
    s2 = ((y - X @ b) ** 2).sum() / df
    se = math.sqrt(s2 * np.linalg.pinv(X.T @ X)[-1, -1]); t = st.t.ppf(0.975, df)
    return b[-1], se, b[-1] - t * se, b[-1] + t * se, df, math.sqrt(s2)


def line(name, units, feats=K.FEATS, cue="C", std=None):
    b, se, lo, hi, df, s = ols(units, feats, cue, std)
    n1 = sum(1 for u in units if K.CUES[cue](u))
    print(f"  {name}: n={len(units)} with cue {n1}  coef {b:+.4f}  SE {se:.3f}  95% {lo:+.2f} to {hi:+.2f} (t, df {df})")


def refit(name, dev, later, feats=K.FEATS):
    m = K.models(dev, feats, "C"); _, eR, eC = K.score(later, feats, "C", *m)
    lo, hi = K.boot(later, eR, eC)
    print(f"  {name}: dev {len(dev)} later {len(later)}  coef {m[3][-1]:+.4f}  MSE_R {eR.mean():.4f}  "
          f"MSE_RC {eC.mean():.4f}  G {1 - eC.mean() / eR.mean():+.4f}  boot of MSE_R-MSE_RC {lo:+.4f} to {hi:+.4f}")


def gaps(r):
    n = int(float(r["nClicks"]))
    return n, np.array([float(r[f"ICI{k}"]) for k in range(1, n)]) if 3 <= n <= 41 else None


def offset(ra, rb):
    """Seconds to add to the clock of tag b to get the clock of tag a, from codas listed on both."""
    A = [(float(r["TsTo"]),) + gaps(r) for r in ra]; B = [(float(r["TsTo"]),) + gaps(r) for r in rb]
    d = np.array(sorted(ta - tb for ta, na, ga in A for tb, nb, gb in B
                        if ga is not None and gb is not None and na == nb and np.abs(ga - gb).max() < MATCH_S))
    if not len(d):
        return None, 0, 0
    votes = np.array([(np.abs(d - x) <= 1.0).sum() for x in d]); k = votes.argmax()
    near = d[np.abs(d - d[k]) <= 1.0]
    return float(np.median(near)), len(near), len(d)


def hour_fixed(units, rows):
    out = copy.deepcopy(units)
    for u in out:
        h0 = K.tagon_hours(rows[u["tag"]])
        h0 = FILL.get(u["tag"]) if h0 is None else h0 + (u["tag"] in ADD_HOUR)
        a = 2 * math.pi * ((h0 + u["tA"] / 3600) % 24) / 24
        u["tod_s"], u["tod_c"] = math.sin(a), math.cos(a)
    return out


def dives(d, fs):
    """All dives by rules 3 to 5 of the plan, before the span rule: (t0, first and last 100 m crossing, tA, stay or None)."""
    e = np.diff(np.r_[0, (d > 10).astype(int), 0]); out = []
    for i, j in zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1)):
        if j < len(d) and d[i:j].max() >= 100 and (j - i) / fs >= 300:
            deep = i + np.flatnonzero(d[i:j] >= 100); nxt = np.flatnonzero(d[j:] > 30)
            out.append((i / fs, deep[0] / fs, deep[-1] / fs, j / fs, nxt[0] / fs if len(nxt) else None, i, j))
    return out


def main():
    D = sys.argv[1]
    rows = K.read_s19a(os.path.join(D, "S01", "retag.csv")); S6 = os.path.join(D, "S06")
    dev, _ = K.collect(rows, S6, K.DEV); later, _ = K.collect(rows, S6, K.LATER)
    print("POST HOC after review, 26 December 2026. Not planned. The frozen verdict (INCONCLUSIVE) is not changed.")

    print("\n1. How well is the development coefficient known? (P1 asks only for its sign)")
    line("as published", dev)
    line("S2, without the pitch proxy", dev, [f for f in K.FEATS if f != "hz60"])
    line("S3, one tag per date", K.one_per_date(dev))
    for t in sorted({u["tag"] for u in dev}):
        line(f"without {t}", [u for u in dev if u["tag"] != t])

    print("\n2. Returns of two tags of one date within 10 min of each other, clocks aligned by codas listed on both")
    off, drop_b, drop_a = {}, set(), set()
    for a, b in [("sw078b", "sw078c"), ("sw090a", "sw090b"), ("sw091a", "sw091b"), ("sw100a", "sw100b"), ("sw133a", "sw133b")]:
        o, n, m = offset(rows[a], rows[b])
        src = f"{n} of {m} coda matches agree within 1 s"
        if n < 3:
            ha, hb = K.tagon_hours(rows[a]), K.tagon_hours(rows[b])
            o = (hb - ha) * 3600; src += "; TagOnTime used instead"
        print(f"  {a} and {b}: clock of {b} + {o:.1f} s = clock of {a} ({src})")
        ua = [u for u in dev + later if u["tag"] == a]; ub = [u for u in dev + later if u["tag"] == b]
        for x in ua:
            for y in ub:
                g = y["tA"] + o - x["tA"]
                if abs(g) <= 600:
                    joint = abs(g) <= JOINT_S and abs(y["tN"] + o - x["tN"]) <= JOINT_S
                    print(f"    {'SHARED STAY' if joint else 'near       '} {a} {x['tA']:.1f} s and {b} {y['tA']:.1f} s: arrivals {g:+.1f} s apart, "
                          f"depth {x['maxd']:.0f} and {y['maxd']:.0f} m, stay {(x['tN'] - x['tA']) / 60:.2f} and "
                          f"{(y['tN'] - y['tA']) / 60:.2f} min, C {x['C']} and {y['C']}")
                    if joint:
                        drop_a.add((a, x["tA"])); drop_b.add((b, y["tA"]))
    key = lambda u: (u["tag"], u["tA"])
    dev_b, dev_a = [u for u in dev if key(u) not in drop_b], [u for u in dev if key(u) not in drop_a]
    lat_b, lat_a = [u for u in later if key(u) not in drop_b], [u for u in later if key(u) not in drop_a]
    print("  Each shared stay counted once:")
    line("development, second tag's copy dropped", dev_b); line("development, first tag's copy dropped", dev_a)
    refit("as published", dev, later); refit("second tag's copy dropped", dev_b, lat_b); refit("first tag's copy dropped", dev_a, lat_a)

    print("\n3. TagOnTime corrected (one hour added on 091a, 091b, 097a, 100a, 100b, 078a, 090b; 133a set to 9:46:51)")
    for name, us in (("development", dev), ("later", later)):
        w = [u["tag"] for u in us if u["tag"] in ADD_HOUR]; m = [u["tag"] for u in us if u["tag"] in FILL]
        print(f"  {name}: {len(w)} returns with a wrong hour, {len(m)} with none, of {len(us)}")
    dh, lh = hour_fixed(dev, rows), hour_fixed(later, rows)
    line("development, corrected clock", dh); refit("corrected clock", dh, lh)
    refit("corrected clock, second copy dropped", [u for u in dh if key(u) not in drop_b], [u for u in lh if key(u) not in drop_b])
    refit("corrected clock, first copy dropped", [u for u in dh if key(u) not in drop_a], [u for u in lh if key(u) not in drop_a])

    print("\n4. The rival against no model at all, later returns")
    mu, sd, bR, bC = K.models(dev, K.FEATS, "C"); y, eR, eC = K.score(later, K.FEATS, "C", mu, sd, bR, bC)
    yd = np.array([u["Y"] for u in dev]); c0 = ((y - yd.mean()) ** 2).mean()
    mh = K.models(dh, K.FEATS, "C"); _, eRh, _ = K.score(lh, K.FEATS, "C", *mh)
    print(f"  mean squared error: rival {eR.mean():.4f}, cue model {eC.mean():.4f}, development mean for every return {c0:.4f}; "
          f"rival with corrected clock {eRh.mean():.4f}")
    for f in K.FEATS:
        zd = [(u[f] - mu[f]) / sd[f] for u in dev if u[f] is not None]; zl = [(u[f] - mu[f]) / sd[f] for u in later if u[f] is not None]
        print(f"  {f}: development {min(zd):+.1f} to {max(zd):+.1f} SD, later {min(zl):+.1f} to {max(zl):+.1f} SD")
    pR = K.design(later, K.FEATS, mu, sd) @ bR
    big = [(u, p) for u, p in zip(later, pR) if u["tag"] in ("sw091a", "sw100b", "sw133b")]
    print("  sw091a, sw100b, sw133b, stay and rival forecast in min: " + ", ".join(f"{math.exp(u['Y']) / 60:.1f} ({math.exp(p) / 60:.1f})" for u, p in big))
    i = int(np.argmax([u["Y"] for u in later])); print(f"  the {math.exp(y[i]) / 60:.0f} min stay is {eR[i] / eR.sum():.1%} of the rival's error")
    lo, hi = K.boot(later, eR, eC); print(f"  main gain in % of the rival's error {(1 - eC.mean() / eR.mean()) * 100:+.2f}, bootstrap limits {lo / eR.mean() * 100:+.2f} to {hi / eR.mean() * 100:+.2f}")
    for name, cue, dv, lt, fe in (("placebo", "P", dev, later, K.FEATS), ("without the pitch proxy", "C", dev, later, [f for f in K.FEATS if f != "hz60"]),
                                  ("one tag per date", "C", K.one_per_date(dev), K.one_per_date(later), K.FEATS), ("count cue", "lnC", dev, later, K.FEATS)):
        m = K.models(dv, fe, cue); _, a, b = K.score(lt, fe, cue, *m); l, h = K.boot(lt, a, b)
        print(f"  {name}: gain {(1 - b.mean() / a.mean()) * 100:+.2f}%, limits {l / a.mean() * 100:+.2f}% to {h / a.mean() * 100:+.2f}%")

    print("\n5. The placebo (own coda earlier in the dive), fitted on each set")
    line("development", dev, cue="P"); line("later", later, cue="P", std=dev)
    r = y - pR; P = np.array([u["P"] for u in later])
    print(f"  later, stay minus rival forecast in log units: placebo {r[P == 1].mean():+.2f} (n={P.sum()}), none {r[P == 0].mean():+.2f} (n={(1 - P).sum()})")

    lead = {}
    for t in rows:
        for q in rows[t]:
            p = q["REC"].split("_")
            if len(p) == 2:
                lead[q["REC"]] = min(lead.get(q["REC"], 1e9), float(q["TsTo"]) - float(p[1]))
    print("\n6. Is the ascent annotated at all? Listed codas of any whale on the same tag, and annotated pieces (REC)")
    print(f"  the number in REC is read as the second at which a piece starts: on {len(lead)} pieces it lies {min(lead.values()):.1f} to {max(lead.values()):.1f} s before the first coda; sw061b00 has no number and pools many bouts, so each bout is one piece there")
    for name, us in (("development", dev), ("later", later)):
        none = far = inside = c1 = 0
        for u in us:
            R = rows[u["tag"]]; t = np.array([float(q["TsTo"]) for q in R])
            none += not ((t >= u["tU"]) & (t <= u["tA"])).any(); far += not ((t >= u["tU"] - 600) & (t <= u["tA"] + 600)).any()
            seg = {}
            for q in R:
                p = q["REC"].split("_"); s = float(p[1]) if len(p) == 2 else float(q["TsTo"])
                k = q["REC"] if len(p) == 2 else (q["REC"], q["Bout"])  # sw061b00 pools many bouts under one name
                lo_, hi_ = seg.get(k, (s, s)); seg[k] = (min(lo_, s), max(hi_, float(q["TsTo"])))
            ok = any(a <= u["tU"] and u["tA"] <= b for a, b in seg.values()); inside += ok; c1 += ok and u["C"]
        print(f"  {name}: of {len(us)} returns {none} have no listed coda of any whale on the ascent, {far} none within 10 min either side; "
              f"in {inside} the whole ascent lies between the start of one REC piece and its last coda ({c1} of these with the cue)")

    print("\n7. Exclusions by set (plan rules 3 to 6)")
    ph = np.zeros(3, int); rec = {}
    for name, tags in (("development", K.DEV), ("later", K.LATER)):
        tot = out = cens = cue_out = unf = cut = 0
        for t in sorted(tags):
            rec[t] = K.load_tag(S6, t); fs = rec[t]["fs"]; T = [float(q["TsTo"]) for q in rows[t]]; s0, s1 = min(T), max(T)
            own = [(float(q["TsTo"]), float(q["TsTo"]) + float(q["Duration"])) for q in rows[t] if q["Whale"].strip() == "1" and float(q["nClicks"]) >= 3]
            n = o = c = 0
            for t0, tF, tU, tA, stay, _, _ in dives(rec[t]["depth"], fs):
                n += 1; bad = tU < s0 or tA > s1; o += bad; unf += bad and stay is None; c += (not bad) and stay is None
                cue_out += bad and any(s >= tU and e <= tA for s, e in own)
                if not bad and stay is not None:
                    ph += [sum(t0 <= s < tF for s, _ in own), sum(tF <= s < tU for s, _ in own), sum(tU <= s <= tA for s, _ in own)]
            z = np.flatnonzero(rec[t]["depth"] <= 10); last = rec[t]["depth"][z[-1] + 1:] if len(z) else rec[t]["depth"]
            cut += len(last) >= 300 * fs and last.max() >= 100  # a deep dive still under way when the record or the tag ends
            tot += n; out += o; cens += c
            print(f"  {t}: {n} deep dives, {o} outside the annotated span ({s0:.0f} to {s1:.0f} s, {s1 - s0:.0f} s long), {c} censored, {n - o - c} used")
        print(f"  {name}: {tot} deep dives, {out} outside the span ({cue_out} of them with an own ascent coda), {cens} censored, {tot - out - cens} used")
        print(f"  {name}: of those outside the span {unf} have no finished stay; {cut} more deep dives never came back to 10 m before the record or tag ended and are not counted above")
    print(f"  own codas in the used dives by start: {ph[0]} before the first 100 m, {ph[1]} between first and last 100 m, {ph[2]} on the ascent")

    print("\n8. The window of the cue")
    dur = np.array([u["tA"] - u["tU"] for u in dev + later]); print(f"  ascent from the last 100 m to 10 m: {dur.min():.0f} to {dur.max():.0f} s, median {np.median(dur):.0f} s")
    for z in (50, 100, 200):
        res = []
        for tags, us in ((K.DEV, dev), (K.LATER, later)):
            n = c = 0
            for u in us:
                d, fs = rec[u["tag"]]["depth"], rec[u["tag"]]["fs"]; i, j = int(round(u["t0"] * fs)), int(round(u["tA"] * fs))
                deep = np.flatnonzero(d[i:j] >= z)
                if u["maxd"] < z:
                    continue
                t = (i + deep[-1]) / fs; n += 1
                c += any(q["Whale"].strip() == "1" and float(q["nClicks"]) >= 3 and float(q["TsTo"]) >= t and float(q["TsTo"]) + float(q["Duration"]) <= u["tA"] for q in rows[u["tag"]])
            res.append(f"{c} of {n}")
        print(f"  own coda in the last {z} m: development {res[0]}, later {res[1]}")
    near = [(u["tA"], min(max(u["tU"] - float(q["TsTo"]), float(q["TsTo"]) - u["tA"], 0) for q in rows["sw091a"] if q["Whale"].strip() == "1")) for u in later if u["tag"] == "sw091a"]
    print("  sw091a after the 11.23 s skip, return and distance of the nearest own coda from the ascent: " + ", ".join(f"{a:.0f} s {b:.0f} s" for a, b in near))

    print("\n9. How many returns with the cue would be needed? 80% power, two-sided 5%, independent returns, many more without the cue")
    s = ols(dev, K.FEATS, "C")[5]; z = st.norm.ppf(0.975) + st.norm.ppf(0.8)
    print(f"  residual SD on development {s:.3f} log units")
    for p in (22, 35, 50, 65, 100):
        print(f"  a stay {p}% longer: {math.ceil((z * s / math.log(1 + p / 100)) ** 2)}")
    print(f"  with 30 returns: {100 * (math.exp(z * s / math.sqrt(30)) - 1):.0f}% longer or more; with 5: {100 * (math.exp(z * s / math.sqrt(5)) - 1):.0f}%")

    print("\n10. Tags on which no coda is credited to the wearer (Whale = 1): their returns could not have the cue")
    mute = {t for t in rows if not any(q["Whale"].strip() == "1" for q in rows[t])}
    for t in sorted(mute):
        w = [q["Whale"].strip() for q in rows[t]]; print(f"  {t}: {len(w)} listed codas, Whale " + ", ".join(f"{k} on {w.count(k)}" for k in sorted(set(w))))
    lm = [u for u in later if u["tag"] not in mute]; dm = [u for u in dev if u["tag"] not in mute]
    print(f"  returns left: development {len(dm)} of {len(dev)}, later {len(lm)} of {len(later)} on {len({u['date'] for u in lm})} dates, {sum(u['C'] for u in lm)} with the cue")
    refit("later returns without these tags", dev, lm); ym = np.array([u["Y"] for u in lm])
    m = K.models(dev, K.FEATS, "C"); _, a, b = K.score(lm, K.FEATS, "C", *m)
    print(f"  gain {(1 - b.mean() / a.mean()) * 100:+.2f}% of the rival's error; development mean for every return {((ym - yd.mean()) ** 2).mean():.4f}")
    none = far = 0
    for u in lm:
        t = np.array([float(q["TsTo"]) for q in rows[u["tag"]]])
        none += not ((t >= u["tU"]) & (t <= u["tA"])).any(); far += not ((t >= u["tU"] - 600) & (t <= u["tA"] + 600)).any()
    print(f"  {none} have no listed coda of any whale on the ascent, {far} none within 10 min either side")
    print(f"  geometric mean stay without the cue {math.exp(np.mean([u['Y'] for u in lm if not u['C']])) / 60:.1f} min")


if __name__ == "__main__":
    main()
