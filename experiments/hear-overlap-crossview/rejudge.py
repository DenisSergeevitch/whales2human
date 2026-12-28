"""POST HOC AFTER THE SECOND REVIEW (26 December 2026): the one-click splits judged again.

Usage: python3 -I experiments/hear-overlap-crossview/rejudge.py S19A.csv --out DIR
Writes DIR/rejudge.txt and DIR/rejudge_rows.tsv. Uses run.py for the clock, the lag,
the outcomes and the clusters. recheck.py recounts J1, J2, J3, J5 and J6 without run.py.

A one-click split is a planned 'split' in which fewer than two reference rows hold two or
more of the coda's clicks. The majority row is the reference row with most of them.
J1 Four readings of 'not the same on the other tag', among present rows:
   planned    the plan's outcomes;
   dup-fix    run.py --dup-fix (a click listed in two rows goes to the majority row);
   rejudged   each one-click split is compared with its majority row alone, at the same
              lag, 3 ms per click: every click there and equal length = same;
   left-out   one-click splits removed above and below the line (reviewfix.py R5).
   Overlapping minus isolated, percentile interval from 10,000 draws (seed 2026) of 600 s
   blocks on one clock per date (posthoc.py P4 cut two 2015-03-19 pairs on two clocks).
J2 The same by date, and the held difference with one date left out.
J3 What the one-click splits become, by whether the matched foreign click itself is also
   in the majority row (within 1 ms).
J4 Expected rows with a foreign click by chance (lag moved by +-10 to +-30 ms, as in
   reviewfix.py R1), without and with the rule that a foreign click is only taken when
   the majority row has no click as near at the true lag. The second line of each pair
   uses +-10 to +-60 ms in 5 ms steps, to show how much the choice of shifts matters.
J5 Merged and absent rows by date. 'Covered' = the other tag has a row starting within 30 s.
J6 Codas of 3 to 5 clicks and of 6 or more, rejudged reading.
J7 Tracker and gap by held date and cluster type; best overlapping score of any of the 440
   tracker settings (chosen on the scored clusters themselves, so an upper limit).
J8 Other readings of unwritten rules: a foreign click within 3 ms counts even if it is not
   the nearest; clock offsets rounded to 1 ms or moved by 0.5 ms.
J9 The four rows of T-658's worked example.
J10 Strict splits whose foreign clicks are all double-listed. If two reference rows tie for
   the majority, both choices are tried and the range is printed.
"""
import argparse, collections, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R

SHIFTS = [-0.030, -0.025, -0.020, -0.015, -0.010, 0.010, 0.015, 0.020, 0.025, 0.030]
WIDER = [z * s / 1000 for z in (-1, 1) for s in range(10, 61, 5)]
PAIRS = [(p, "dev") for p in R.DEV] + [(p, "held") for p in R.HELD]
EPS = 1e-9
READINGS = ["planned", "dup-fix", "rejudged", "left-out"]


def iso(date):
    return "-".join(reversed(date.split("-")))


def records(rows, offs):
    clock = {"sw090a": 0.0, "sw119a": 0.0, "sw078c": 0.0, "sw091a": 0.0, "sw133a": 0.0,
             "sw090b": -offs[("sw090a", "sw090b")], "sw119b": -offs[("sw119a", "sw119b")],
             "sw078a": offs[("sw078a", "sw078c")], "sw078b": offs[("sw078b", "sw078c")],
             "sw091b": -offs[("sw091a", "sw091b")], "sw133b": -offs[("sw133a", "sw133b")]}
    recs = []
    for (ta, tb), role in PAIRS:
        o = offs[(ta, tb)]
        for v, ref, oo in ((ta, tb, o), (tb, ta, -o)):
            R.DUPFIX = True
            fixed = R.outcomes(rows, v, ref, oo)
            R.DUPFIX = False
            out = R.outcomes(rows, v, ref, oo)
            st = R.status(rows, v)
            bt, bown = R.tag_clicks(rows, ref)
            bt = bt - oo
            starts = np.array([r["clicks"][0] for r in rows.values() if r["tag"] == ref]) - oo
            for k in out:
                c = rows[k]["clicks"]
                e = dict(role=role, date=iso(rows[k]["date"]), view=v, ref=ref, k=k, st=st[k], n=len(c),
                         planned=out[k], dupfix=fixed[k], rejudged=out[k], one=False, strict=False,
                         block=(rows[k]["date"], int(np.floor((c[0] + clock[v]) / 600))),
                         covered=bool((np.abs(starts - c[0]) <= 30.0).any()))
                recs.append(e)
                if out[k] == "absent":
                    continue
                lag, _ = R.best_lag(c, bt)
                idx = [i for i in (R.nearest(x + lag, bt) for x in c) if i is not None]
                own = [int(bown[i]) for i in idx]
                cnt = collections.Counter(own)
                maj = max(set(own), key=own.count)
                mt = bt[bown == maj]
                dist = np.array([np.abs(mt - (x + lag)).min() for x in c])
                hit = dist <= R.TOL + EPS
                foreign = [i for i in idx if bown[i] != maj]
                e["dup"] = bool(foreign) and all(np.abs(mt - bt[i]).min() <= 0.001 for i in foreign)
                e["dups"] = []
                for q in (q for q in cnt if cnt[q] == max(cnt.values())):
                    f = [i for i in idx if bown[i] != q]
                    e["dups"].append(bool(f) and all(np.abs(bt[bown == q] - bt[i]).min() <= 0.001 for i in f))
                e["owners"] = ";".join(f"{q + 2}:{m}" for q, m in sorted(cnt.items()))
                e["strict"] = out[k] == "split" and sum(m >= 2 for m in cnt.values()) >= 2
                e["one"] = out[k] == "split" and not e["strict"]
                if e["one"]:
                    e["rejudged"] = "missing" if not hit.all() else ("same" if len(mt) == len(c) else "extended")
                for name, shifts in (("", SHIFTS), ("_wide", WIDER)):
                    free = comp = 0
                    for s in shifts:
                        f = g = False
                        for x, h, near in zip(c, hit, dist):
                            i = R.nearest(x + lag + s, bt)
                            if i is not None and bown[i] != maj:
                                f = True
                                g |= bool(not h or abs(bt[i] - (x + lag + s)) < near)
                        free += f
                        comp += g
                    e["free" + name], e["comp" + name] = free / len(shifts), comp / len(shifts)
    return recs


def bad(e, reading):
    """1 if the row is not the same on the other tag, None if the reading leaves it out."""
    if reading == "left-out" and e["one"]:
        return None
    key = {"planned": "planned", "dup-fix": "dupfix", "rejudged": "rejudged", "left-out": "planned"}[reading]
    return int(e[key] != "same")


def tally(recs, reading):
    t = {"overlapping": [0, 0], "isolated": [0, 0]}
    for e in recs:
        if e["planned"] == "absent" or e["st"] not in t:
            continue
        b = bad(e, reading)
        if b is not None:
            t[e["st"]][0] += b
            t[e["st"]][1] += 1
    return t


def frac(c):
    return f"{c[0]}/{c[1]} {c[0] / c[1]:.3f}" if c[1] else "0/0 none"


def diff(t):
    o, i = t["overlapping"], t["isolated"]
    return o[0] / o[1] - i[0] / i[1] if o[1] and i[1] else float("nan")


def interval(recs, reading):
    bl = {}
    for e in recs:
        if e["planned"] == "absent" or e["st"] not in ("overlapping", "isolated"):
            continue
        b = bad(e, reading)
        if b is not None:
            m = bl.setdefault(e["block"], np.zeros(4))
            j = 0 if e["st"] == "overlapping" else 2
            m[j] += b
            m[j + 1] += 1
    M = np.array([bl[k] for k in sorted(bl)])
    rng = np.random.default_rng(2026)
    d = []
    for _ in range(10000):
        s = M[rng.integers(0, len(M), len(M))].sum(0)
        if s[1] and s[3]:
            d.append(s[0] / s[1] - s[2] / s[3])
    lo, hi = np.percentile(d, [2.5, 97.5])
    return lo, hi, len(M), int((M[:, 1] > 0).sum())


def wide_outcomes(rows, a, b, o):
    """Plan read literally: any click of another row within 3 ms makes a split."""
    out = R.outcomes(rows, a, b, o)
    bt, bown = R.tag_clicks(rows, b)
    bt = bt - o
    for k in out:
        if out[k] != "absent":
            c = rows[k]["clicks"]
            lag, _ = R.best_lag(c, bt)
            if len({int(q) for x in c for q in bown[np.abs(bt - (x + lag)) <= R.TOL + EPS]}) >= 2:
                out[k] = "split"
    return out


def confirmed(rows, outc):
    refs, role = {}, {}
    for (ta, tb), r in PAIRS:
        refs.setdefault(ta, []).append(tb)
        refs.setdefault(tb, []).append(ta)
        role[ta] = role[tb] = r
    res = []
    for tag in sorted(refs):
        for cl in R.clusters(rows, tag):
            if all(any(outc[(tag, r)][k] == "same" for r in refs[tag]) for k in cl["rows"]):
                cl.update(role=role[tag], type=R.ctype(rows, cl), date=iso(rows[cl["rows"][0]]["date"]))
                res.append(cl)
    return res


def all_outcomes(rows, offs, f):
    outc = {}
    for (ta, tb), _ in PAIRS:
        outc[(ta, tb)] = f(rows, ta, tb, offs[(ta, tb)])
        outc[(tb, ta)] = f(rows, tb, ta, -offs[(ta, tb)])
    return outc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d, rows, excl = R.load(a.csv)
    L = []
    P = lambda *x: L.append(" ".join(str(v) for v in x))
    offs = {p: R.offset(rows, *p)[0] for p, _ in PAIRS}
    recs = records(rows, offs)

    P("POST HOC after the second review, 26 December 2026. Rows are counted in both directions of each pair.")
    P("\nJ1 not the same / present: role reading | overlapping | isolated | difference [95% block range] blocks, blocks with overlapping rows")
    for role in ("held", "dev"):
        rr = [e for e in recs if e["role"] == role]
        for q in READINGS:
            t = tally(rr, q)
            lo, hi, nb, no = interval(rr, q)
            P(role, q, "|", frac(t["overlapping"]), "|", frac(t["isolated"]), "|",
              f"{diff(t):.4f} [{lo:.4f}, {hi:.4f}] {nb} {no}")

    dates = sorted({e["date"] for e in recs})
    P("\nJ2 by date: date reading | overlapping | isolated")
    for dt in dates:
        for q in READINGS:
            t = tally([e for e in recs if e["date"] == dt], q)
            P(dt, q, "|", frac(t["overlapping"]), "|", frac(t["isolated"]))
    P("held with one date left out: date reading | overlapping | isolated | difference")
    for dt in dates:
        if any(e["date"] == dt and e["role"] == "held" for e in recs):
            for q in ("planned", "rejudged", "left-out"):
                t = tally([e for e in recs if e["role"] == "held" and e["date"] != dt], q)
                P("without", dt, q, "|", frac(t["overlapping"]), "|", frac(t["isolated"]), "|", f"{diff(t):.4f}")

    P("\nJ3 one-click splits against the majority row alone: role status foreign_click result rows")
    j3 = collections.Counter((e["role"], e["st"], "double-listed" if e["dup"] else "not-double-listed", e["rejudged"])
                             for e in recs if e["one"])
    for key, v in sorted(j3.items()):
        P(*key, v)

    P("\nJ4 role status present | expected by chance, own click ignored | own click competing | one-click splits, not double-listed")
    for role in ("dev", "held"):
        for s in ("overlapping", "isolated"):
            q = [e for e in recs if e["role"] == role and e["st"] == s and e["planned"] != "absent"]
            P(role, s, len(q), "|", f"{sum(e['free'] for e in q):.1f}", "|", f"{sum(e['comp'] for e in q):.1f}", "|",
              sum(e["one"] for e in q), sum(e["one"] and not e["dup"] for e in q))
            P(role, s, "shifts to 60 ms", "|", f"{sum(e['free_wide'] for e in q):.1f}", "|", f"{sum(e['comp_wide'] for e in q):.1f}")

    P("\nJ5 date status rows merged absent | covered rows, absent among them")
    for dt in dates:
        for s in ("overlapping", "isolated"):
            q = [e for e in recs if e["date"] == dt and e["st"] == s]
            cv = [e for e in q if e["covered"]]
            P(dt, s, len(q), sum(e["planned"] == "merged" for e in q), sum(e["planned"] == "absent" for e in q), "|",
              len(cv), sum(e["planned"] == "absent" for e in cv))

    P("\nJ6 rejudged, by number of clicks: role clicks | overlapping | isolated")
    for role in ("held", "dev"):
        for name, lo, hi in (("3-5", 3, 5), ("6+", 6, 99)):
            t = tally([e for e in recs if e["role"] == role and lo <= e["n"] <= hi], "rejudged")
            P(role, name, "|", frac(t["overlapping"]), "|", frac(t["isolated"]))
        m = [np.mean([e["n"] for e in recs if e["role"] == role and e["st"] == s and e["planned"] != "absent"])
             for s in ("overlapping", "isolated")]
        P(role, "mean clicks of present rows |", f"{m[0]:.2f}", "|", f"{m[1]:.2f}")

    outc = all_outcomes(rows, offs, R.outcomes)
    conf = confirmed(rows, outc)
    P("\nJ7 held confirmed clusters, frozen rules: date type n tracker gap")
    for dt in dates:
        for ty in ("single", "sequential", "overlapping"):
            q = [c for c in conf if c["role"] == "held" and c["date"] == dt and c["type"] == ty]
            if q:
                P(dt, ty, len(q), sum(R.tracker(c["t"], 1.1, 0.6, 0.9) == c["truth"] for c in q),
                  sum(R.gap_rule(c["t"], 0.71) == c["truth"] for c in q))
    best = {"dev": 0, "held": 0}
    for tau in np.round(np.arange(2, 13) / 10.0, 1):
        for gmax in np.round(np.arange(3, 11) / 10.0, 1):
            for c1 in (0.1, 0.3, 0.5, 0.7, 0.9):
                for role in best:
                    s = sum(R.tracker(c["t"], tau, gmax, c1) == c["truth"]
                            for c in conf if c["role"] == role and c["type"] == "overlapping")
                    best[role] = max(best[role], s)
    for role in best:
        P("most overlapping clusters right under any of the 440 settings:", role, best[role], "of",
          sum(c["role"] == role and c["type"] == "overlapping" for c in conf))

    P("\nJ8 reading | not the same / present: held overlapping, held isolated, dev overlapping, dev isolated | confirmed held overlapping clusters, dates")
    for name, f, shift in (("as run (nearest click)", R.outcomes, None), ("any click within 3 ms", wide_outcomes, None),
                           ("offsets rounded to 1 ms", R.outcomes, "round"), ("offsets +0.5 ms", R.outcomes, 0.0005),
                           ("offsets -0.5 ms", R.outcomes, -0.0005)):
        oo = {p: (o if shift is None else round(o, 3) if shift == "round" else o + shift) for p, o in offs.items()}
        x = all_outcomes(rows, oo, f)
        cells = []
        for role in ("held", "dev"):
            for s in ("overlapping", "isolated"):
                n = b = 0
                for (ta, tb), r in PAIRS:
                    if r == role:
                        for v, ref in ((ta, tb), (tb, ta)):
                            st = R.status(rows, v)
                            for k, z in x[(v, ref)].items():
                                if st[k] == s and z != "absent":
                                    n += 1
                                    b += z != "same"
                cells.append(f"{b}/{n}")
        ov = [c for c in confirmed(rows, x) if c["role"] == "held" and c["type"] == "overlapping"]
        P(name, "|", *cells, "|", len(ov), len({c["date"] for c in ov}))

    P("\nJ9 T-658's worked example: view S19A_line | owners line:clicks | planned rejudged")
    for e in recs:
        if e["k"] + 2 in (2213, 2214, 2500, 2501):
            P(e["view"], e["k"] + 2, "|", e["owners"], "|", e["planned"], e["rejudged"], "one-click" if e["one"] else "")

    P("\nJ10 strict splits: role status rows | of them with every foreign click double-listed, least and most over ties")
    for role in ("dev", "held"):
        for s in ("overlapping", "isolated"):
            q = [e for e in recs if e["role"] == role and e["st"] == s and e["strict"]]
            P(role, s, len(q), "|", sum(all(e["dups"]) for e in q), sum(any(e["dups"]) for e in q))

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "rejudge.txt"), "w") as f:
        f.write("\n".join(L) + "\n")
    with open(os.path.join(a.out, "rejudge_rows.tsv"), "w") as f:
        f.write("role\tdate\tview\tref\tS19A_line\tstatus\tref_line:matched_clicks\tkind\tforeign_click_double_listed\trejudged\n")
        for e in recs:
            if e["planned"] == "split":
                f.write("\t".join([e["role"], e["date"], e["view"], e["ref"], str(e["k"] + 2), e["st"], e["owners"],
                                   "strict" if e["strict"] else "one-click", str(int(e["dup"])),
                                   e["rejudged"] if e["one"] else "not rejudged"]) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
