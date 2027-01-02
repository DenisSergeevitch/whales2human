"""POST HOC after the second review (2026-12-26). Decides nothing; the planned verdict stays in score.txt.
1 the clock of sw15_091a; 2 the planned score on the corrected clock; 3 where own deep codas lie in the dive;
4 own codas credited to two tags, on clocks from shared codas; 5 clicks listed on two tags; 6 short gaps and what the
cue rows can tell. Prints counts and rounded summaries only: the terms of S429C forbid rows, click times and anything
that locates a click.

python3 -I experiments/caller-pause-resume/second_review_fixes.py --repo . --s06 "$D/S06" --s19a ... --clall ... --out ...
"""
import argparse, csv, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S

SKIP, LOST = 6433, 11.23      # T-429: the depth record and the codas of sw15_091a skip 11.23 s here, the click list does not
out = []


def say(*x):
    out.append(" ".join(str(v) for v in x))
    print(*x)


def sensor_clock(D, K):
    """Undo the planned rule for sw15_091a and take 11.23 s off its later clicks instead (T-429, T-1623, T-2415)."""
    D, K = dict(D), dict(K)
    z, f = D["sw15_091a"]
    assert len(set(z[SKIP - 1:SKIP + 11])) == 1             # the 11 filled seconds of score.py
    D["sw15_091a"] = (np.r_[z[:SKIP], z[SKIP + 11:]], f)
    k = K["sw15_091a"].copy()
    t = np.where(k[:, 0] > SKIP + 11, k[:, 0] - 11, k[:, 0])     # back to the click list's own seconds
    assert not ((t > SKIP) & (t < SKIP + LOST)).any()       # no click is listed inside the skipped stretch
    K["raw"] = np.c_[t, k[:, 1]]
    k[:, 0] = np.where(t > SKIP, t - LOST, t)
    K["sw15_091a"] = k
    return D, K


def regular(R, k):
    keep = np.ones(len(k), bool)
    for r in R:
        keep &= ~((k >= r["t"] - .05) & (k <= r["t"] + r["dur"] + .05))
    return k[keep]


def full_score(name, D, R, K, use):
    """The planned score, gate, bootstrap and rotation, copied from score.py's main()."""
    res = S.run(D, R, K, use)
    dev, lat, g = res["dev"], res["lat"], res["g"]
    c, G = lat["o"] == 1, res["g"].sum()
    dates = sorted({t[:8] for t in lat["tag"][c]})
    n1, n0 = int(lat["y"][c].sum()), int((1 - lat["y"][c]).sum())
    say(f"   {name}: development rows {len(dev['y'])}, after an own coda {int(dev['o'].sum())}, restarts {int(dev['y'][dev['o'] == 1].sum())}; slope {res['wf'][-1]:+.4f}")
    say(f"     later rows {len(lat['y'])}, pause episodes {len(set(lat['ep']))}; after an own coda {int(c.sum())} on {len(dates)} dates, restarts {n1}, none {n0}; other times {int(lat['y'][~c].sum())} of {int((~c).sum())}")
    gate = c.sum() >= 20 and len(dates) >= 3 and n1 >= 5 and n0 >= 5
    _, inv = np.unique(lat["ep"], return_inverse=True)
    ge = np.bincount(inv, weights=g)
    rng = np.random.default_rng(S.SEED)
    lo, hi = np.percentile([ge[rng.integers(0, len(ge), len(ge))].sum() for _ in range(2000)], [2.5, 97.5])
    rng, rot = np.random.default_rng(S.SEED), []
    for _ in range(1000):
        o2 = lat["o"].copy()
        for t in [t for t in use if t[:8] in S.LATER]:
            own = np.array([r["t"] for r in R[t] if r["own"]])
            idx = np.flatnonzero(lat["tag"] == t)
            if not len(own) or not len(idx):
                continue
            allr = np.array([r["t"] for r in R[t]])
            a, b = allr.min(), allr.max()
            o3 = a + (own - a + rng.uniform(0, b - a)) % (b - a)
            o2[idx] = [((o3 > x - 10) & (o3 <= x)).any() for x in lat["t"][idx]]
        rot.append((S.loglik(res["wf"], np.c_[res["Zl"], o2], lat["y"]) - S.loglik(res["wr"], res["Zl"], lat["y"])).sum())
    p = (1 + (np.array(rot) >= G).sum()) / 1001
    say(f"     G {G:+.4f} (95% {lo:+.4f} to {hi:+.4f}), rotation p {p:.4f}, " +
        ", ".join(f"{d} {g[np.array([t[:8] == d for t in lat['tag']])].sum():+.4f}" for d in sorted({t[:8] for t in lat['tag']})))
    say(f"     gate {'passed' if gate else 'FAILED -> inconclusive'}")
    return res


def icis(path):
    """Click gaps of each S19A row with a Focal value, in the order of score.rows()."""
    Q = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["Focal"]:
            v = [float(r[c]) for c in r if re.fullmatch(r"ICI\d+", c) and r[c] not in ("", "NaN")]
            Q.setdefault("sw%s_%s" % (r["Date"][-2:], r["Tag"].removeprefix("sw")), []).append([x for x in v if x > 0])
    return Q


def main():
    ap = argparse.ArgumentParser()
    for k in ("repo", "s06", "s19a", "clall", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    D0 = S.depths(a.s06, a.repo)
    R = S.rows(a.s19a)
    tags = sorted(t for t in R if t in D0)
    K0 = S.clicks(a.clall, tags)
    use = [t for t in tags if len(K0[t])]
    D, K = sensor_clock(D0, K0)
    sys.path.insert(0, os.path.join(a.repo, "experiments"))
    import next_click as N                                   # T-429: shared() and the clocks between tags
    raw = N.read(a.clall, sorted({t for p in N.EXACT for t in p if t < "sw16"}))
    Q = icis(a.s19a)

    say("POST HOC after the second review. Counts and rounded summaries only; per-coda rows are withheld (S429C terms).")
    say("\n1. The clock of sw15_091a")
    d = [r["t"] - q["t"] for r, x in zip(R["sw15_091a"], Q["sw15_091a"]) for q, y in zip(R["sw15_091b"], Q["sw15_091b"])
         if len(x) == len(y) >= 3 and r["n"] == q["n"] and np.abs(np.subtract(x, y)).max() <= .004]
    v, c = np.unique(np.round(d), return_counts=True)
    d = [x for x in d if abs(x - v[c.argmax()]) <= 2]
    ka, kb = raw["sw15_091a"], raw["sw15_091b"]
    off = N.EXACT["sw15_091a", "sw15_091b"]
    m = N.shared(ka, kb + off)
    near = lambda o: int(N.shared(ka, kb + o, near=.5).sum())
    say(f"   091a minus 091b: {np.median(d):.2f} s by {len(d)} shared codas. Shared click runs: {near(off)} clicks at {off:.2f} s, {near(np.median(d))} at the offset of the codas")
    z, k = D["sw15_091a"][0], K["raw"]
    k = k[(k[:, 0] > SKIP + LOST) & (k[:, 0] < len(z) - 1)]
    at = lambda s: np.median(np.abs(z[(k[:, 0] - s).astype(int)] - k[:, 1]))
    say(f"   After the skip, depth listed with a click against S06: {at(0):.2f} m at the same second, {at(LOST):.2f} m at 11.23 s earlier.")
    say("   The listed depths were read at the unshifted second (T-429, T-1623), so this agreement cannot test the clock.")
    jump = np.abs(np.diff(z)) * (z[:-1] > 20)
    say(f"   Largest change of S06 depth within 1 s below 20 m: {jump.max():.1f} m, at second {jump.argmax()}; next largest {np.sort(jump)[-2]:.1f} m")

    say("\n2. The planned score with sw15_091a on the sensor clock: depth and codas as recorded, 11.23 s off its later clicks")
    full_score("as planned (score.txt)", D0, R, K0, use)
    res = full_score("corrected clock", D, R, K, use)
    S.HORIZON = 60
    r60 = S.run(D, R, K, use)
    S.HORIZON = 30
    say(f"     with a 60 s horizon: slope {r60['wf'][-1]:+.4f}, G {r60['g'].sum():+.4f}")
    cue = {t: [x[0] for x in res["per"][t] if x[3]] for t in use}

    say("\n3. Where the wearer's own codas lie in the dive (corrected clock, all tags with depth)")
    for floor in (100, 10):
        n = dict(before=0, between=0, after=0, none=0)
        mid, cues, rule = [], {"development": [], "later": []}, 0
        for t in use:
            z, k = D[t][0], regular(R[t], K[t][:, 0])
            for r in R[t]:
                i = int(r["t"])
                if not r["own"] or i >= len(z) - 1 or i < 10 or z[i] < floor or z[i] <= 10:
                    continue
                sh, up = np.flatnonzero(z[:i + 1] <= 10), np.flatnonzero(z[i:] <= 10)
                if not len(sh):
                    n["none"] += 1; continue
                e = i + up[0] if len(up) else len(z)
                b, f = k[(k > sh[-1]) & (k < r["t"])], k[(k > r["t"]) & (k < e)]
                n["between" if len(b) and len(f) else "after" if len(b) else "before" if len(f) else "none"] += 1
                vz = (z[i] - z[i - 10]) / 10
                if len(b) and 10 <= r["t"] - b[-1] <= 600:
                    cues["development" if t[:8] in S.DEV else "later"].append((vz < 0, len(up) and not len(f)))
                rule += len(b) >= 200 and r["t"] - b[-1] <= 120 and vz >= 0
                if len(b) and len(f):
                    mid.append((t, r["t"], i - sh[-1], len(b), len(f), z[i] / z[sh[-1]:e].max(), r["t"] - b[-1], vz))
        bouts = sum(1 for p, q in zip([None] + mid, mid) if p is None or p[0] != q[0] or q[1] - p[1] >= 60)
        say(f"   Own codas at {floor} m or deeper: {sum(n.values())}. Before the first regular click of the dive {n['before']}, between two of its regular clicks {n['between']}, after the last {n['after']}, no dive start or no click {n['none']}")
        if floor == 10:
            continue
        up50 = lambda x: 50 * math.ceil(x / 50)
        say(f"   The {len(mid)} between clicks form {bouts} bouts on {len({x[0] for x in mid})} tags (own codas less than 60 s apart): {', '.join(sorted({x[0] for x in mid}))}")
        say(f"   All of them within {up50(max(x[2] for x in mid))} s of leaving 10 m, at most {up50(max(x[3] for x in mid))} regular clicks earlier in the dive and more than {1000 * (min(x[4] for x in mid) // 1000)} later, sinking {sum(x[7] > 0 for x in mid)} of {len(mid)}, none deeper than {100 * max(x[5] for x in mid):.0f}% of the dive's greatest depth")
        q = [x for x in mid if x[6] >= 10]
        say(f"   After a pause of 10 s or more: {len(q)} codas, {len({x[0] for x in q})} bouts ({', '.join(sorted({x[0] for x in q}))})")
        say(f"   Between two clicks and with at least 200 regular clicks earlier in the dive: {sum(x[3] >= 200 for x in mid)}")
        say("   Codas behind the forecast times (10 to 600 s after the last regular click): " + "; ".join(
            f"{g} {len(v)}, rising {sum(x[0] for x in v)}, back at 10 m before any click {sum(bool(x[1]) for x in v)}" for g, v in cues.items()))
        say(f"   Codas that meet the proposed next rule (at least 200 regular clicks earlier in the dive, one in the last 120 s, not rising): {rule}")

    say("\n4. Own codas (Focal = 1) credited to two tags, clocks from shared codas (T-429 CLOCK, click counts equal, within 1 s)")
    sec = lambda x: sum(int(v) * m for v, m in zip(x.split(":"), (3600, 60, 1)))
    say("   score.py used TagOnTime + TsTo within 5 s instead")
    tot = 0
    for (x, y), o in sorted(N.CLOCK.items()):
        cnt = []
        for s, t, sg in ((x, y, -1), (y, x, 1)):
            if s not in use or t not in R:
                continue
            hit = [r["t"] for r in R[s] if r["own"] and any(q["own"] and q["n"] == r["n"] and abs(q["t"] - r["t"] - sg * o) <= 1 for q in R[t])]
            tot += len(hit)
            cnt.append(f"{s} {len(hit)} (on forecast times {sum(any(g - 10 < h <= g for g in cue[s]) for h in hit)})")
        on = [next((r["on"] for r in R[t] if r["on"]), None) for t in (x, y)]
        planned = sum(r["own"] and bool(r["on"]) and any(q["own"] and q["on"] and q["n"] == r["n"] and abs(sec(q["on"]) + q["t"] - sec(r["on"]) - r["t"]) <= 5
                                                         for q in R[t]) for s, t in ((x, y), (y, x)) for r in R[s])
        say("   " + ", ".join(cnt) + (f"; TagOnTime is {abs(sec(on[1]) - sec(on[0]) - o):.1f} s off this clock, planned matches on this pair {planned}" if all(on) else ""))
    say(f"   together {tot}")

    say("\n5. Clicks listed on two tags of one day (T-429 shared() and EXACT clocks): is a restart credited to the wearer in doubt?")
    both = {t: np.zeros(len(raw[t]), bool) for t in raw}
    for (x, y), o in N.EXACT.items():
        if x in raw and y in raw:
            both[x] |= N.shared(raw[x], raw[y] + o)
            both[y] |= N.shared(raw[y], raw[x] - o)
    doubt = set()
    for t in use:
        if t not in both or not both[t].any():
            continue
        s = raw[t][both[t]]
        s = np.where(s > SKIP, s - LOST, s) if t == "sw15_091a" else s
        one = lambda q: np.abs(s[np.clip(np.searchsorted(s, q), 0, len(s) - 1)] - q) < 1e-6
        kr, n = regular(R[t], K[t][:, 0]), [0, 0, 0]
        for g, last, y, o, _ in res["per"][t]:
            r, l = bool(one(kr[(kr > g) & (kr <= g + S.HORIZON)]).any()), bool(one(np.array([last]))[0])
            n = [n[0] + r, n[1] + l, n[2] + (o and (r or l))]
            if r or l:
                doubt.add((t, g))
        say(f"   {t}: {int(both[t].sum())} clicks listed twice; forecast rows with such a click in the next 30 s {n[0]}, as the last click before the pause {n[1]}, either one after an own coda {n[2]}")
    dev, lat = ({k: v[np.array([x not in doubt for x in zip(d["tag"], d["t"])])] for k, v in d.items()} for d in (res["dev"], res["lat"]))
    mu, sd = dev["X"].mean(0), dev["X"].std(0)
    Zd, Zl = (dev["X"] - mu) / sd, (lat["X"] - mu) / sd
    g = S.loglik(S.fit(np.c_[Zd, dev["o"]], dev["y"]), np.c_[Zl, lat["o"]], lat["y"]) - S.loglik(S.fit(Zd, dev["y"]), Zl, lat["y"])
    say(f"   Without those rows: development {len(dev['y'])}, later {len(lat['y'])}, later rows after an own coda {int(lat['o'].sum())}, restarts {int(lat['y'][lat['o'] == 1].sum())}, G {g.sum():+.4f}")

    say("\n6. Short gaps, and what the rows after an own coda can tell (corrected clock)")
    sh = [np.mean(np.diff(np.sort(K[t][:, 0])) <= .25) for t in use]
    say(f"   Gaps of 0.25 s or less (buzz clicks) make at most {100 * max(sh):.2f}% of the listed gaps on any of the {len(use)} tags")
    for name, d in (("development", res["dev"]), ("later", res["lat"])):
        L, y, o, vz = np.exp(d["X"][:, 3]), d["y"], d["o"] == 1, d["X"][:, 1]
        say(f"   {name}: restarts at other times {int(y[~o].sum())}, of them after a gap under 30 s {int(y[~o & (L < 30)].sum())}; "
            f"rows after an own coda {int(o.sum())}, at a pause of 120 s or more {int((o & (L >= 120)).sum())}")
        m = ~o & (L >= 120) & (vz < -1)
        say(f"     other times with such a pause and a climb faster than 1 m/s: {int(m.sum())} rows, {int(y[m].sum())} restarts")
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
