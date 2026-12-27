"""Foreign-type adoption by the tag wearer (plan.md in this folder).

Usage: python3 -I score.py --data PATH/TO/dswp-2014-2016-retagged-maor-2025.csv --out results.txt
Writes every printed line to --out as well.
"""
import argparse
import csv
import hashlib
import random
import sys

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
MONTHS = {"מרץ": "03", "מאי": "05"}  # Hebrew March, May
CUE_MAX = 10.0
HIST_K = 5
HIST_MIN = 2
DECOY_WIN = 60.0
ECHO_TOL = 0.002
SEED = 20261226
NBOOT = 2000

OUT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    OUT.append(s)


def iso(d):
    for k, v in MONTHS.items():
        d = d.replace(k, v)
    dd, mm, yy = d.split("-")
    return f"{yy}-{int(mm):02d}-{int(dd):02d}"


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            foc = r["Focal"].strip()
            n = int(float(r["nClicks"]))
            icis = [float(r[f"ICI{i}"]) for i in range(1, min(n, 41))] if n > 1 else []
            rows.append({
                "tag": r["Tag"], "rec": r["REC"], "t0": float(r["TsTo"]),
                "t1": float(r["TsTo"]) + float(r["Duration"]),
                "type": r["guy_coda_type"].strip() or None,
                "focal": None if foc in ("", "nan", "NaN") else int(float(foc)),
                "idn": r["IDN"].strip(), "date": iso(r["Date"].strip()),
                "n": n, "icis": icis,
            })
    return rows


def groups(rows):
    """Connected groups of tags sharing a date or a known wearer IDN (9999 = unknown)."""
    tags = sorted({r["tag"] for r in rows})
    parent = {t: t for t in tags}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    key_tags = {}
    for r in rows:
        keys = [("d", r["date"])]
        if r["focal"] == 1 and r["idn"] not in ("", "0", "9999", "nan"):
            keys.append(("i", r["idn"]))
        for k in keys:
            key_tags.setdefault(k, set()).add(r["tag"])
    for ts in key_tags.values():
        ts = sorted(ts)
        for t in ts[1:]:
            union(ts[0], t)
    comp = {}
    for t in tags:
        comp.setdefault(find(t), []).append(t)
    name = {}
    for members in comp.values():
        label = "+".join(sorted(members))
        for t in members:
            name[t] = label
    return name


def is_echo(a, b):
    if a["n"] != b["n"]:
        return False
    return all(abs(x - y) <= ECHO_TOL for x, y in zip(a["icis"], b["icis"]))


def build(rows, decoy_win=DECOY_WIN, placebo=False):
    """Return list of target records and abstention counts."""
    byrec = {}
    for r in rows:
        byrec.setdefault(r["rec"], []).append(r)
    counts = {}

    def c(k):
        counts[k] = counts.get(k, 0) + 1

    out = []
    for rec, lst in byrec.items():
        lst.sort(key=lambda r: (r["t0"], r["t1"]))
        for i, t in enumerate(lst):
            if t["focal"] != 1 or t["type"] is None:
                continue
            c("wearer codas")
            hist = [r["type"] for r in lst[:i] if r["focal"] == 1 and r["type"]][-HIST_K:]
            if True:  # the placebo uses the same targets as the primary
                if i == 0:
                    c("abstain: no earlier coda in excerpt")
                    continue
                cue = lst[i - 1]
                if cue["focal"] != 0:
                    c("abstain: previous coda not a credited non-wearer coda")
                    continue
                if cue["t1"] > t["t0"]:
                    c("abstain: cue overlaps target")
                    continue
                if t["t0"] - cue["t1"] > CUE_MAX:
                    c("abstain: cue ended > 10 s before target")
                    continue
                if cue["type"] is None:
                    c("abstain: cue type missing")
                    continue
            if len(hist) < HIST_MIN:
                c("abstain: < 2 earlier wearer codas")
                continue
            H = set(hist)
            if cue["type"] in H:
                c("not scored: cue type in wearer's last 5")
                continue
            if placebo:
                # first non-wearer coda starting after t ends, within 10 s, type not in H
                later = [r for r in lst[i + 1:] if r["t0"] >= t["t1"] and r["t0"] - t["t1"] <= CUE_MAX]
                cand = [r for r in later if r["focal"] == 0 and r["type"] and r["type"] not in H]
                if not cand:
                    c("placebo: no later foreign coda")
                    continue
                cue = cand[0]
                dec = {r["type"] for r in lst if r["focal"] == 0 and r["type"] and r["t0"] > cue["t0"]
                       and r["t0"] - t["t1"] <= decoy_win and r["type"] not in H and r["type"] != cue["type"]}
            else:
                dec ={r["type"] for r in lst[:i - 1] if r["focal"] == 0 and r["type"]
                       and r["t0"] < cue["t0"] and t["t0"] - r["t0"] <= decoy_win
                       and r["type"] not in H and r["type"] != cue["type"]}
            c("foreign cue scored")
            S = {cue["type"]} | dec
            if len(S) < 2:
                c("uninformative: no decoy type")
                out.append({"tag": t["tag"], "date": t["date"], "S": len(S), "x": int(t["type"] == cue["type"]),
                            "inS": t["type"] in S, "info": False, "new": t["type"] not in H,
                            "t0": t["t0"], "ttype": t["type"], "ctype": cue["type"]})
                continue
            c("informative target")
            prev_own = [r for r in lst[:i] if r["focal"] == 1]
            gap_own = t["t0"] - prev_own[-1]["t0"] if prev_own else None
            out.append({
                "tag": t["tag"], "date": t["date"], "rec": rec, "S": len(S),
                "x": int(t["type"] == cue["type"]), "inS": t["type"] in S,
                "p": (1.0 / len(S)) if t["type"] in S else 0.0,
                "info": True, "echo": is_echo(t, cue), "gap_own": gap_own,
                "ttype": t["type"], "ctype": cue["type"], "t0": t["t0"], "new": t["type"] not in H,
            })
    return out, counts


def pbinom_tail(ps, m):
    """P(sum of independent Bernoulli(ps) >= m)."""
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            new[k] += v * (1 - p)
            new[k + 1] += v * p
        dist = new
    return sum(dist[m:]) if m < len(dist) else 0.0


def summary(label, recs):
    inf = [r for r in recs if r["info"]]
    M = sum(r["x"] for r in inf)
    E = sum(r["p"] for r in inf)
    p = pbinom_tail([r["p"] for r in inf], M) if inf else float("nan")
    dates = sorted({r["date"] for r in inf})
    say(f"{label}: N={len(inf)} informative on {len(dates)} dates; adoptions M={M}; expected E={E:.3f}; "
        f"M-E={M - E:+.3f}; exact one-sided p={p:.4f}")
    return inf, M, E, p, dates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--posthoc", help="post hoc checks (added after the primary score) written here")
    ap.add_argument("--review", help="post hoc checks added after the branch review, written here")
    a = ap.parse_args()
    h = hashlib.sha256(open(a.data, "rb").read()).hexdigest()
    say(f"input sha256 {h} {'OK' if h == SHA else 'MISMATCH'}")
    if h != SHA:
        sys.exit(1)
    rows = load(a.data)
    grp = groups(rows)
    say(f"rows {len(rows)}; tags {len({r['tag'] for r in rows})}; connected groups {len(set(grp.values()))}")
    for g in sorted(set(grp.values())):
        say(f"  group {g}")

    recs, counts = build(rows)
    say("counts:", {k: counts[k] for k in sorted(counts)})
    unin = [r for r in recs if not r["info"]]
    say(f"uninformative foreign-cue targets: {len(unin)}, of which adopted the cue type: {sum(r['x'] for r in unin)}")
    inf, M, E, p, dates = summary("PRIMARY", recs)

    # per group
    say("per connected group: N, M, E, M-E")
    byg = {}
    for r in inf:
        byg.setdefault(grp[r["tag"]], []).append(r)
    for g in sorted(byg):
        rr = byg[g]
        say(f"  {g}: {len(rr)}, {sum(r['x'] for r in rr)}, {sum(r['p'] for r in rr):.3f}, "
            f"{sum(r['x'] for r in rr) - sum(r['p'] for r in rr):+.3f}")
    say("per date: N, M, E")
    for d in sorted({r["date"] for r in inf}):
        rr = [r for r in inf if r["date"] == d]
        say(f"  {d}{' dev' if d in DEV else ' later'}: {len(rr)}, {sum(r['x'] for r in rr)}, {sum(r['p'] for r in rr):.3f}")

    # leave one group out
    contrib = {g: sum(r["x"] - r["p"] for r in rr) for g, rr in byg.items()}
    top = max(contrib, key=lambda g: contrib[g]) if contrib else None
    loo_vals = {}
    for g in sorted(byg):
        rest = [r for r in inf if grp[r["tag"]] != g]
        loo_vals[g] = sum(r["x"] - r["p"] for r in rest)
        say(f"  without {g}: M-E={loo_vals[g]:+.3f} (N={len(rest)})")
    drop_top = loo_vals.get(top, float("nan"))
    say(f"largest-contribution group: {top}; M-E without it {drop_top:+.3f}")

    # bootstrap of groups
    rng = random.Random(SEED)
    gl = sorted(byg)
    bs = []
    for _ in range(NBOOT):
        pick = [rng.choice(gl) for _ in gl]
        rr = [r for g in pick for r in byg[g]]
        if rr:
            bs.append(sum(r["x"] - r["p"] for r in rr) / len(rr))
    bs.sort()
    if bs:
        lo, hi = bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]
        say(f"group bootstrap (M-E)/N: {((M - E) / len(inf)) if inf else float('nan'):+.4f}, 95% {lo:+.4f} to {hi:+.4f}")

    # S1 echo screen
    inf1, M1, E1, p1, _ = summary("S1 echo screen", [r for r in recs if not (r["info"] and r["echo"])])
    say(f"  echo-flagged targets removed: {sum(1 for r in inf if r['echo'])}")
    # S2 decoy window 20 s
    r2, _ = build(rows, decoy_win=20.0)
    summary("S2 decoy window 20 s", r2)
    # S3 drop 29 April 2014
    summary("S3 without 2014-04-29", [r for r in recs if r["date"] != "2014-04-29"])
    # S4 one tag per date
    first = {}
    for t in sorted({r["tag"] for r in rows}):
        d = next(r["date"] for r in rows if r["tag"] == t)
        first.setdefault(d, t)
    summary("S4 one tag per date", [r for r in recs if first.get(r["date"]) == r["tag"]])
    # S5 time since own last coda
    summary("S5 own last coda < 10 s before", [r for r in recs if r["info"] and r["gap_own"] is not None and r["gap_own"] < 10])
    summary("S5 own last coda >= 10 s before", [r for r in recs if r["info"] and (r["gap_own"] is None or r["gap_own"] >= 10)])
    # dev / later
    summary("development dates", [r for r in recs if r["date"] in DEV])
    summary("later dates", [r for r in recs if r["date"] not in DEV])
    # placebo P1
    rp, cp = build(rows, placebo=True)
    say("placebo counts:", {k: cp[k] for k in sorted(cp)})
    summary("P1 placebo (later non-wearer coda takes the wearer's type)", rp)

    say("informative targets (date, tag, cue type -> target type, |S|, adopted, echo):")
    for r in sorted(inf, key=lambda r: (r["date"], r["tag"], r["t0"])):
        say(f"  {r['date']} {r['tag']} t={r['t0']:.2f} {r['ctype']} -> {r['ttype']} |S|={r['S']} x={r['x']} echo={int(r['echo'])}")

    c1 = len(inf) >= 20 and len(dates) >= 3
    c2 = M > E and p < 0.05
    c3 = drop_top > 0
    c4 = M1 > E1 and p1 < 0.05
    say(f"conditions: 1 (N>=20 on >=3 dates) {c1}; 2 (M>E, p<0.05) {c2}; 3 (positive without top group) {c3}; 4 (echo screen) {c4}")
    if c1 and c2 and c3 and c4:
        say("FOUND: PASS")
    elif not c1:
        say("FOUND: NOT PASSED (evidence gap)")
    else:
        say("FOUND: NOT PASSED")
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    if a.posthoc:
        posthoc(recs, a.posthoc)
    if a.review:
        review(rows, recs, a.review)


def review(rows, recs, path):
    """Added after the branch review (post hoc after review). Writes its own file."""
    OUT.clear()
    say("POST HOC AFTER REVIEW, added 2026-12-26 after the result and the review were seen")
    inf = [r for r in recs if r["info"]]
    ins = [r for r in inf if r["inS"]]
    say(f"informative targets {len(inf)}; target type inside the candidate set S: {len(ins)}; "
        f"these carry all of E; adopted among them {sum(r['x'] for r in ins)}")
    for r in ins:
        say(f"  {r['date']} {r['tag']} t={r['t0']:.2f} cue {r['ctype']} -> {r['ttype']} |S|={r['S']} p={r['p']:.3f} x={r['x']}")
    say(f"informative targets whose type is neither the cue's nor any decoy's: {len(inf) - len(ins)}")
    # chance level for the raw take-up: how often the wearer's next type is new (not in H) at all
    new = [r for r in recs if r["new"]]
    say(f"foreign-cue targets {len(recs)}; wearer's next type new (not in its last 5): {len(new)}; "
        f"of these, the cue's type: {sum(r['x'] for r in new)}")
    say("the four take-ups (date, tag, time, cue -> target, |S|, informative):")
    for r in recs:
        if r["x"]:
            say(f"  {r['date']} {r['tag']} t={r['t0']:.2f} {r['ctype']} -> {r['ttype']} |S|={r['S']} {r['info']}")
    byrec = {}
    for r in rows:
        byrec.setdefault(r["rec"], []).append(r)
    for lst in byrec.values():
        lst.sort(key=lambda r: (r["t0"], r["t1"]))
    # P1 under the other reading of the plan: every wearer coda with >= 2 earlier wearer codas
    alt = []
    for lst in byrec.values():
        for i, t in enumerate(lst):
            if t["focal"] != 1 or t["type"] is None:
                continue
            hist = [x["type"] for x in lst[:i] if x["focal"] == 1 and x["type"]][-HIST_K:]
            if len(hist) < HIST_MIN:
                continue
            H = set(hist)
            later = [x for x in lst[i + 1:] if x["t0"] >= t["t1"] and x["t0"] - t["t1"] <= CUE_MAX]
            cand = [x for x in later if x["focal"] == 0 and x["type"] and x["type"] not in H]
            if not cand:
                continue
            cue = cand[0]
            dec = {x["type"] for x in lst if x["focal"] == 0 and x["type"] and x["t0"] > cue["t0"]
                   and x["t0"] - t["t1"] <= DECOY_WIN and x["type"] not in H and x["type"] != cue["type"]}
            S = {cue["type"]} | dec
            if len(S) < 2:
                continue
            alt.append({"info": True, "date": t["date"], "x": int(t["type"] == cue["type"]),
                        "p": (1.0 / len(S)) if t["type"] in S else 0.0})
    summary("P1 other reading (all wearer codas with >= 2 earlier wearer codas)", alt)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


def clopper_upper(k, n, alpha=0.05):
    """One-sided upper (1-alpha) Clopper-Pearson bound by bisection on the binomial cdf."""
    from math import comb
    def cdf(p):
        return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    lo, hi = k / n, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if cdf(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def posthoc(recs, path):
    """Added after the primary score was seen (post hoc). Writes its own file."""
    OUT.clear()
    say("POST HOC checks, added 2026-12-26 after the primary result was seen")
    allf = recs  # every foreign-cue target, informative or not
    k = sum(r["x"] for r in allf)
    say(f"foreign-cue targets {len(allf)}; cue type adopted {k}; raw rate {k / len(allf):.4f}; "
        f"one-sided 95% upper bound {clopper_upper(k, len(allf)):.4f}")
    inf = [r for r in recs if r["info"]]
    m_needed = next(m for m in range(len(inf) + 1) if pbinom_tail([r["p"] for r in inf], m) < 0.05)
    say(f"informative targets {len(inf)}; adoptions needed for p<0.05: {m_needed}")
    rng = random.Random(SEED + 1)
    for q in (0.05, 0.10, 0.20, 0.30):
        hits = 0
        for _ in range(1000):
            M = 0
            ps = []
            for r in inf:
                if rng.random() < q:
                    M += 1  # planted: wearer copies the latest foreign cue, so its type is in S
                    ps.append(1.0 / r["S"])
                else:
                    M += r["x"]
                    ps.append(r["p"])
            hits += pbinom_tail(ps, M) < 0.05
        say(f"planted copy rate {q:.2f}: p<0.05 in {hits} of 1000 simulated data sets")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
