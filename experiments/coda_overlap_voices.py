"""T-104 check: do overlapping starts survive voices assigned without timing?

Implements experiments/coda-overlap-voices-plan.md on the S19A retagged table.
Standard library only.

    python3 -I experiments/coda_overlap_voices.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
        --dialogues "$D/S01/sperm-whale-dialogues.csv"
"""
import argparse
import csv
import hashlib
import random
import statistics as st
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTHS = {"מרץ": "03", "מאי": "05"}
DEV = {"2014-04-16", "2014-04-24", "2014-04-29",
       "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31"}
NEW = {"2016-04-12"}
WINDOWS = ("pre", "in", "post")
DRAWS, BOOT = 1000, 2000
MIN_W = 10


def iso(date):
    day, month, year = date.split("-")
    return f"{year}-{MONTHS.get(month, month)}-{day}"


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise SystemExit("Checksum mismatch for S19A table")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            n = int(float(r["nClicks"]))
            icis = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            ipis = [float(r[f"IPI{k}"]) for k in range(1, 41) if r[f"IPI{k}"] not in ("", "0", "0.0")]
            ipis = [x for x in ipis if 0 < x != 65535]
            ipi = st.median(ipis) if ipis else None
            rows.append(dict(line=line, tag=r["Tag"], date=iso(r["Date"]), rec=r["REC"],
                             t0=float(r["TsTo"]), n=n, icis=icis, d=sum(icis),
                             focal={"1.0": True, "0.0": False}.get(r["Focal"]),
                             ipi=ipi, nipi=len(ipis),
                             mad=st.median(abs(x - ipi) for x in ipis) if ipis else None))
    return rows


def classify(rows, tol):
    """Set r['cls'] to W, offW, O2 (two-voice), Oa (ambiguous) or None (blank Focal)."""
    sig = {}
    by = defaultdict(list)
    for r in rows:
        if r["focal"] and r["ipi"] is not None:
            by[r["tag"]].append(r["ipi"])
    for t, v in by.items():
        sig[t] = st.median(v)
    for r in rows:
        s = sig.get(r["tag"])
        if r["focal"] is None:
            r["cls"] = None
        elif r["focal"]:
            r["cls"] = "W" if s is not None and r["ipi"] is not None and abs(r["ipi"] - s) <= tol else "offW"
        else:
            r["cls"] = "O2" if s is not None and r["ipi"] is not None and abs(r["ipi"] - s) > tol else "Oa"
    return sig


def views(rows):
    per = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in rows:
        if r["cls"] == "W":
            per[r["date"]][r["tag"]][0] += 1
        if r["cls"] in ("O2", "Oa"):
            per[r["date"]][r["tag"]][1] += 1
    primary, alternate = {}, {}
    for date, tags in per.items():
        ok = sorted(((-(w + o), t) for t, (w, o) in tags.items() if w >= MIN_W))
        if ok:
            primary[date] = ok[0][1]
        if len(ok) > 1:
            alternate[date] = ok[1][1]
    return primary, alternate


def is_copy(o, w):
    return (abs(o["t0"] - w["t0"]) <= 1.0 and o["n"] == w["n"]
            and all(abs(x - y) <= 0.002 for x, y in zip(o["icis"], w["icis"])))


def build(rows, chosen):
    """Per REC on the chosen tags: W list, O list (copies dropped), span."""
    recs = defaultdict(lambda: {"W": [], "O": []})
    for r in rows:
        if chosen.get(r["date"]) != r["tag"]:
            continue
        if r["cls"] == "W":
            recs[r["rec"]]["W"].append(r)
        elif r["cls"] in ("O2", "Oa"):
            recs[r["rec"]]["O"].append(r)
    out, copies = [], 0
    for rec, v in sorted(recs.items()):
        kept = [o for o in v["O"] if not any(is_copy(o, w) for w in v["W"])]
        copies += len(v["O"]) - len(kept)
        if not v["W"] or not kept:
            continue
        allc = v["W"] + kept
        lo = min(c["t0"] for c in allc)
        hi = max(c["t0"] + c["d"] for c in allc)
        out.append(dict(rec=rec, date=v["W"][0]["date"], W=v["W"], O=kept, lo=lo, span=hi - lo))
    return out, copies


def windows(refs, starts):
    """refs: list of (start, span). starts: sorted onsets. Window counts as in T-104."""
    n = dict.fromkeys(WINDOWS, 0)
    for a0, d in refs:
        a1 = a0 + d
        n["pre"] += bisect_left(starts, a0) - bisect_left(starts, a0 - d)
        n["in"] += bisect_left(starts, a1) - bisect_right(starts, a0)
        n["post"] += bisect_left(starts, a1 + d) - bisect_left(starts, a1)
    return n


def count(rec, o_t0, keep):
    """Counts by (direction, window) for O codas passing keep, with O starts o_t0."""
    os_ = [(t, o) for t, o in zip(o_t0, rec["O"]) if keep(o)]
    w_refs = [(w["t0"], w["d"]) for w in rec["W"]]
    w_starts = sorted(w["t0"] for w in rec["W"])
    a = windows(w_refs, sorted(t for t, _ in os_))
    b = windows([(t, o["d"]) for t, o in os_], w_starts)
    out = {}
    for w in WINDOWS:
        out[("W>O", w)] = a[w]
        out[("O>W", w)] = b[w]
    return out


def score(recs, keep, seed=0):
    """Observed and null-mean counts per date, plus the null totals per draw."""
    obs = defaultdict(lambda: defaultdict(int))
    for r in recs:
        for k, v in count(r, [o["t0"] for o in r["O"]], keep).items():
            obs[r["date"]][k] += v
    rng = random.Random(seed)
    exp = defaultdict(lambda: defaultdict(float))
    draws = []
    for _ in range(DRAWS):
        tot = defaultdict(lambda: defaultdict(int))
        for r in recs:
            sh = rng.uniform(0, r["span"])
            t0 = [r["lo"] + ((o["t0"] - r["lo"] + sh) % r["span"]) for o in r["O"]]
            for k, v in count(r, t0, keep).items():
                tot[r["date"]][k] += v
        for d, kv in tot.items():
            for k, v in kv.items():
                exp[d][k] += v / DRAWS
        draws.append(tot)
    return obs, exp, draws


def summary(obs, exp, draws, dates, keys):
    o = sum(obs[d][k] for d in dates for k in keys)
    e = sum(exp[d][k] for d in dates for k in keys)
    ts = [sum(t[d][k] for d in dates for k in keys) for t in draws]
    p = (1 + sum(abs(t - e) >= abs(o - e) for t in ts)) / (len(ts) + 1)
    return o, e, (o / e if e else float("nan")), p


def boot(obs, exp, dates, keys, seed=1):
    dates = sorted(dates)
    rng = random.Random(seed)
    per = [(sum(obs[d][k] for k in keys), sum(exp[d][k] for k in keys)) for d in dates]
    vals = []
    for _ in range(BOOT):
        s = [per[rng.randrange(len(per))] for _ in per]
        e = sum(x[1] for x in s)
        if e:
            vals.append(sum(x[0] for x in s) / e)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def pooled(w):
    return (("W>O", w), ("O>W", w))


def line(label, obs, exp, draws, dates, keys, with_boot=False):
    o, e, r, p = summary(obs, exp, draws, dates, keys)
    s = f"{label}: {o} vs {e:.2f} (O/E {r:.3f}, p={p:.4f})"
    if with_boot:
        lo, hi = boot(obs, exp, dates, keys)
        s += f" date bootstrap 95% {lo:.2f}-{hi:.2f}"
        return s, (o, e, r, p, lo, hi)
    return s, (o, e, r, p)


def decide(r, p, lo):
    if r >= 1.30 and p < .05 and lo > 1.0:
        return "survives: chorus supported with voices assigned by tag and IPI"
    if r <= 1.10:
        return "falsified: labelling explains T-104"
    return "inconclusive"


TWO = lambda o: o["cls"] == "O2"  # noqa: E731
AMB = lambda o: o["cls"] == "Oa"  # noqa: E731
CLEAN = lambda o: o["cls"] == "O2" and o["nipi"] >= 3 and o["mad"] <= 0.02  # noqa: E731


def describe(rows, chosen, recs, copies):
    print("date        tag     W   O2   Oa  offW  RECs")
    for d in sorted(chosen):
        t = chosen[d]
        c = defaultdict(int)
        for r in rows:
            if r["tag"] == t and r["date"] == d:
                c[r["cls"]] += 1
        print(f"{d}  {t}  {c['W']:>3} {c['O2']:>4} {c['Oa']:>4} {c['offW']:>5} "
              f"{sum(1 for r in recs if r['date'] == d):>5}")
    print(f"O copies of a W coda dropped: {copies}")


def lags(recs, keep, dates):
    """Observed in-window overlaps whose start lies within 50 ms of the reference start."""
    close = total = 0
    for r in recs:
        if r["date"] not in dates:
            continue
        os_ = [o for o in r["O"] if keep(o)]
        for a, bs in ((r["W"], os_), (os_, r["W"])):
            for x in a:
                for y in bs:
                    if x["t0"] < y["t0"] < x["t0"] + x["d"]:
                        total += 1
                        close += y["t0"] - x["t0"] < 0.05
    return close, total


def bridge(rows, dialogues):
    """Classify T-104's development in-pairs by S19A voice class."""
    sys.path.insert(0, str(Path(__file__).parent))
    import coda_overlap as ov  # noqa: E402
    codas, _ = ov.load(dialogues)
    primary, _ = ov.choose_views(codas)
    recs, _ = ov.build(codas, {d: t for d, t in primary.items() if d in DEV})
    idx = defaultdict(list)  # by tag: S19A writes REC `sw061b00` for three S01 recordings
    for r in rows:
        idx[r["tag"]].append(r)

    def match(c):
        cands = [r for r in idx.get("sw" + c["tag"], []) if abs(r["t0"] - c["t0"]) < 0.005]
        return min(cands, key=lambda r: abs(r["t0"] - c["t0"])) if cands else None

    every = {id(c): c for r in recs for p in r["pairs"] for c in p[2]}  # each coda once
    present = [c for c in every.values() if "sw" + c["tag"] in idx]
    joined = sum(1 for c in present if match(c) is not None)
    kinds = defaultdict(int)
    n = 0
    for r in recs:
        for a, b, A, B in r["pairs"]:
            for x in A:
                for y in B:
                    if x["t0"] < y["t0"] < x["t0"] + x["d"]:
                        n += 1
                        mx, my = match(x), match(y)
                        if mx is None or my is None:
                            kinds["unmatched"] += 1
                            continue
                        cl = sorted(str(m["cls"]) for m in (mx, my))
                        kinds["/".join(cl)] += 1
    print(f"S01 development codas: {len(every)}; on tags S19A covers: {len(present)}; "
          f"joined within 5 ms: {joined}")  # tag-level join, corrected after review
    print(f"T-104 development in-pairs: {n}")
    for k, v in sorted(kinds.items(), key=lambda kv: -kv[1]):
        print(f"  {k:<10} {v}")


def run(rows, tol, dialogues=None, full=True):
    classify(rows, tol)
    chosen, alternate = views(rows)
    recs, copies = build(rows, chosen)
    dev = {d for d in chosen if d in DEV}
    later = {d for d in chosen if d not in DEV and d not in NEW}
    new = {d for d in chosen if d in NEW}
    print(f"\n=== Tolerance {tol:.2f} ms")
    describe(rows, chosen, recs, copies)
    obs, exp, draws = score(recs, TWO)
    s, (o, e, r, p, lo, hi) = line("PRIMARY development, in, both directions, two-voice O",
                                   obs, exp, draws, dev, pooled("in"), True)
    print(s)
    print("Decision:", decide(r, p, lo))
    if not full:
        return
    print("\nBy date (in, pooled, two-voice O):")
    for d in sorted(chosen):
        o_, e_, r_, _ = summary(obs, exp, draws, {d}, pooled("in"))
        print(f"  {d}  {o_:>4} vs {e_:7.2f}  O/E {r_:.2f}")
    print("\nSecondary")
    a_obs, a_exp, a_draws = score(recs, AMB)
    print("1.", line("ambiguous O, development, in", a_obs, a_exp, a_draws, dev, pooled("in"), True)[0])
    for w in WINDOWS:
        print("2.", line(f"two-voice O, development, {w}", obs, exp, draws, dev, pooled(w))[0])
    for k in ("W>O", "O>W"):
        print("3.", line(f"two-voice O, development, in, {k} only", obs, exp, draws, dev, ((k, "in"),))[0])
    for d in sorted(dev):
        print("4.", line(f"without {d}", obs, exp, draws, dev - {d}, pooled("in"))[0])
    print("5.", line("later dates (spent), two-voice O, in", obs, exp, draws, later, pooled("in"), True)[0])
    if new:
        print("5.", line("2016-04-12 sw103a alone, two-voice O, in", obs, exp, draws, new, pooled("in"))[0])
        print("5.", line("2016-04-12 sw103a alone, ambiguous O, in", a_obs, a_exp, a_draws, new, pooled("in"))[0])
    alt = {d: t for d, t in alternate.items()}
    if alt:
        arecs, _ = build(rows, alt)
        al_obs, al_exp, al_draws = score(arecs, TWO)
        adev = {d for d in alt if d in DEV}
        print(f"6. alternate tags {sorted(alt.items())}")
        print("6.", line("alternate view, development, in", al_obs, al_exp, al_draws, adev, pooled("in"))[0])
        print("6.", line("alternate view, all dates, in", al_obs, al_exp, al_draws, set(alt), pooled("in"))[0])
    for name, keep in (("two-voice", TWO), ("ambiguous", AMB)):
        c, t = lags(recs, keep, dev)
        print(f"7. {name} O, development in-overlaps starting within 50 ms of the reference start: {c}/{t}")
    c_obs, c_exp, c_draws = score(recs, CLEAN)
    print("9.", line("two-voice O with steady click IPI (MAD <= 0.02 ms, >= 3 IPIs), development, in",
                     c_obs, c_exp, c_draws, dev, pooled("in"), True)[0])
    if dialogues:
        print("10.")
        bridge(rows, dialogues)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("--dialogues")
    a = ap.parse_args()
    rows = load(a.table)
    run(rows, 0.10, a.dialogues)
    print("\n8. Sensitivity")
    run(rows, 0.20, full=False)


if __name__ == "__main__":
    main()
