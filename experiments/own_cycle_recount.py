"""T-1132: separate recount of T-516 (own-cycle shortage on the May 2018 S04 tags) and rival checks.

Written from T-516's frozen plan (experiments/may-own-cycle-plan.md) and its review corrections
1 and 4 only, without reading T-516's scorer or checker. Plan of this check:
experiments/own-cycle-recount-plan.md. Standard library only; the worksheets are read with
experiments/s04_biff.py (no xlrd).

Inputs: a directory with the 27 launch S04 worksheets (experiments/inputs.sha256, prefix S04/)
and sw140b_Coda_19/21/26.xls (experiments/sensor-shape.sha256). Every file is SHA-256-checked.

    python3 -I experiments/own_cycle_recount.py DIR            # primary + all variants (~8 min)
    python3 -I experiments/own_cycle_recount.py DIR --quick    # no rotation / shift / removal nulls
    python3 -I experiments/own_cycle_recount.py DIR --cases OUT.tsv   # also write the case table
    python3 -I experiments/own_cycle_recount.py --selftest
"""
import argparse
import bisect
import hashlib
import math
import os
import random
import statistics
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s04_biff import read_first_sheet  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SCREEN_ONLY = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")
DATE = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
UNCERTAIN = ("sw140b_Coda_27", "sw143a_Coda_8")


# ----------------------------------------------------------------------------- inputs
def manifest():
    want = {}
    with open(os.path.join(HERE, "inputs.sha256")) as fh:
        for line in fh:
            h, p = line.split()
            if p.startswith("S04/") and p.endswith(".xls"):
                want[p[4:-4]] = h
    with open(os.path.join(HERE, "sensor-shape.sha256")) as fh:
        for line in fh:
            h, p = line.split()
            if p[:-4] in SCREEN_ONLY and p.endswith(".xls"):
                want[p[:-4]] = h
    assert len(want) == 30, len(want)
    return want


def load(directory):
    want = manifest()
    sheets = {}
    for name in sorted(want):
        path = os.path.join(directory, name + ".xls")
        with open(path, "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        if got != want[name]:
            sys.exit("SHA-256 mismatch: %s" % name)
        cells = read_first_sheet(path)
        nrow = max(r for r, _ in cells) + 1
        ncol = max(c for _, c in cells) + 1
        rows = []
        for r in range(1, nrow):
            size = cells.get((r, 0))
            if size is None and all(cells.get((r, c)) is None for c in range(ncol)):
                continue
            focal = cells.get((r, 1))
            ipi = cells.get((r, 3))
            times = [Fraction(cells[(r, c)]) for c in range(4, ncol)
                     if isinstance(cells.get((r, c)), float)]
            rows.append({"sheet": name, "line": r, "size": size, "focal": focal,
                         "ipi": Fraction(str(round(ipi, 2))) if isinstance(ipi, float) else None,
                         "times": times})
        sheets[name] = rows
    return sheets


# ----------------------------------------------------------------------------- cohort
def tag_of(name):
    return name.split("_")[0]


def gaps(times):
    return [b - a for a, b in zip(times, times[1:])]


def build(sheets, cap=60, exclude_sheets=(), keep_tags=None):
    """Rows, screens, clusters and cases under T-516's rule. Returns a cohort dict."""
    roles = {}
    for name, rows in sheets.items():
        roles[name] = bool(rows) and all(r["focal"] in (0.0, 1.0) for r in rows)
    for name, rows in sheets.items():
        for r in rows:
            n = len(r["times"])
            r["unknown"] = (not isinstance(r["size"], float)) or int(r["size"]) != n or n < 2
            r["first"] = r["times"][0] if r["times"] else None
            r["last"] = r["times"][-1] if r["times"] else None
            r["wearer"] = roles[name] and r["focal"] == 1.0
            r["other"] = roles[name] and r["focal"] == 0.0
            r["flag"] = False
            r["screened"] = False
    # rule 3: cross-view duplicates, wearer row vs any row on another tag of the same date
    allrows = [r for rows in sheets.values() for r in rows if len(r["times"]) >= 2]
    two_ms = Fraction(2, 1000)
    for w in allrows:
        if not w["wearer"]:
            continue
        gw = gaps(w["times"])
        for o in allrows:
            if tag_of(o["sheet"]) == tag_of(w["sheet"]) or DATE[tag_of(o["sheet"])] != DATE[tag_of(w["sheet"])]:
                continue
            if len(o["times"]) != len(w["times"]):
                continue
            if all(abs(a - b) <= two_ms for a, b in zip(gw, gaps(o["times"]))):
                w["flag"] = o["flag"] = True
    one_ms = Fraction(1, 1000)
    # rules 4 and 5: shared clicks and echo copies (non-wearer rows, same sheet)
    for name, rows in sheets.items():
        if not roles[name]:
            continue
        wear = [w for w in rows if w["wearer"] and w["times"]]
        wclicks = sorted(t for w in wear for t in w["times"])
        for o in rows:
            if not o["other"] or not o["times"]:
                continue
            j = bisect.bisect_left(wclicks, o["first"] - one_ms)
            if j < len(wclicks) and wclicks[j] <= o["first"] + one_ms:
                o["screened"] = True
            for w in wear:
                shared = sum(1 for t in o["times"] if any(abs(t - u) <= one_ms for u in w["times"]))
                if shared >= 2:
                    o["screened"] = True
                if (len(w["times"]) == len(o["times"]) and len(o["times"]) >= 2
                        and 0 < o["first"] - w["first"] <= 1
                        and all(abs(a - b) <= two_ms for a, b in zip(gaps(w["times"]), gaps(o["times"])))):
                    o["screened"] = True
    scored = [n for n in sorted(sheets) if n not in SCREEN_ONLY and n not in exclude_sheets
              and (keep_tags is None or tag_of(n) in keep_tags)]
    cases, acct, streams = [], {}, {}
    for name in scored:
        rows = sheets[name]
        if not roles[name]:
            acct["focal unknown"] = acct.get("focal unknown", 0) + len(rows)
            continue
        order = sorted([r for r in rows if r["times"]], key=lambda r: (r["first"], r["line"]))
        clusters, cur = [], None
        for r in order:
            if cur is None or r["first"] > cur["maxlast"] + 30:
                cur = {"start": r["first"], "maxlast": r["last"], "rows": []}
                clusters.append(cur)
            cur["rows"].append(r)
            cur["maxlast"] = max(cur["maxlast"], r["last"])
            r["cluster"] = len(clusters) - 1
        for c in clusters:
            c["end"] = c["maxlast"]
        blocked = [(r["first"], r["last"] + 7) for r in order if r["unknown"]]
        flagged_firsts = sorted(r["first"] for r in order if r["flag"])
        wear = [r for r in order if r["wearer"]]
        for i, w in enumerate(wear):
            def excl(reason):
                acct[reason] = acct.get(reason, 0) + 1
            if w["unknown"]:
                excl("unknown end")
                continue
            E = w["last"]
            if w["flag"] or any(r["flag"] and r["first"] <= E and r["last"] >= E - 60 for r in order):
                excl("duplicate flag")
                continue
            nxt = wear[i + 1] if i + 1 < len(wear) else None
            if nxt is not None and nxt["first"] <= E:
                excl("own overlap")
                continue
            if any(a <= E <= b for a, b in blocked):
                excl("origin blocked")
                continue
            cl = clusters[w["cluster"]]
            stop = min(E + cap, cl["end"])
            for a, _ in blocked:
                if E < a < stop:
                    stop = a
            j = bisect.bisect_right(flagged_firsts, E)
            if j < len(flagged_firsts) and flagged_firsts[j] < stop:
                stop = flagged_firsts[j]
            event = False
            if nxt is not None and nxt["cluster"] == w["cluster"] and nxt["first"] - E <= cap:
                if nxt["first"] <= stop and not nxt["flag"] and not nxt["unknown"]:
                    # censors at a tie with a flagged first click or a blocked entry
                    tie = (any(a == nxt["first"] for a, _ in blocked)
                           or nxt["first"] in flagged_firsts)
                    if not tie or nxt["first"] < stop:
                        event, stop = True, nxt["first"]
            if stop <= E:
                excl("no follow-up")
                continue
            acct["retained"] = acct.get("retained", 0) + 1
            cases.append({"sheet": name, "tag": tag_of(name), "date": DATE[tag_of(name)],
                          "line": w["line"], "E": E, "S": w["first"], "stop": stop,
                          "event": event, "cluster": w["cluster"]})
        # non-wearer stream that enters covariates (flagged rows included, never rotated)
        stream = [r for r in order if r["other"] and not r["screened"] and not r["unknown"]]
        wstream = sorted(r["last"] for r in order if r["wearer"] and not r["unknown"])
        wspans = [(r["first"], r["last"]) for r in order if r["wearer"] and not r["unknown"]]
        wipi = [r["ipi"] for r in order if r["wearer"] and r["ipi"] is not None]
        med = statistics.median(wipi) if wipi else None
        for r in stream:
            r["cert_overlap"] = any(a <= r["last"] and r["first"] <= b for a, b in wspans)
            r["cert_ipi"] = (med is not None and r["ipi"] is not None
                             and abs(r["ipi"] - med) > Fraction(3, 10))
        streams[name] = {"other": stream, "wlast": wstream, "clusters": clusters}
    return {"cases": cases, "acct": acct, "streams": streams, "sheets": scored, "roles": roles}


# ----------------------------------------------------------------------------- design
def risk_design(cohort, ends, clock="end", win=(0, 2), cue_sets=None):
    """Event list per stratum with covariate rows for each risk-set member.

    ends: {sheet: sorted list of (last click) of the non-wearer stream} for z and a, or a dict
    with keys per cue set when cue_sets is given (then z has one column per set).
    Returns list of (stratum, x_event, [x_j], z_event_any, mean_z_any).
    """
    lo, hi = Fraction(win[0]), Fraction(win[1])
    cases = cohort["cases"]
    for c in cases:
        c["org"] = c["E"] if clock == "end" else c["S"]
        c["entry"] = c["E"] - c["org"]
        c["exit"] = c["stop"] - c["org"]
    bystr = {}
    for c in cases:
        bystr.setdefault(c["tag"], []).append(c)
    sets = cue_sets or ["all"]
    out = []
    for s, cs in sorted(bystr.items()):
        for ev in cs:
            if not ev["event"]:
                continue
            e = ev["exit"]
            members = [c for c in cs if c["entry"] < e <= c["exit"]]
            xs = []
            for c in members:
                t = c["org"] + e
                zs = []
                for k in sets:
                    arr = ends[c["sheet"]][k]
                    i1 = bisect.bisect_right(arr, t - lo)
                    i0 = bisect.bisect_right(arr, t - hi)
                    zs.append(1.0 if i1 > i0 else 0.0)
                allarr = ends[c["sheet"]]["a"]
                n = bisect.bisect_right(allarr, t - hi) - bisect.bisect_right(allarr, t - 60)
                wl = cohort["streams"][c["sheet"]]["wlast"]
                m = bisect.bisect_right(wl, t) - bisect.bisect_right(wl, t - 60)
                xs.append(zs + [math.log1p(n), math.log1p(m)])
            xe = xs[members.index(ev)]
            out.append((s, ev, xe, xs))
    return out


def stream_ends(cohort, shift=None, split=None, drop=None, drop_a=False):
    """Per sheet: sorted last clicks of the cue stream(s) and the activity stream 'a'.

    shift: {(sheet, cluster): u} applied as a block to unflagged rows, wrapped into the cluster.
    split: function row -> key for cue sets; drop: set of row ids removed from the cue only.
    """
    ends = {}
    for name, st in cohort["streams"].items():
        d = {"a": [], "all": []} if split is None else {"a": []}
        for r in st["other"]:
            last = r["last"]
            if shift is not None and not r["flag"]:
                cl = st["clusters"][r["cluster"]]
                L = cl["end"] - cl["start"]
                u = shift.get((name, r["cluster"]), 0)
                first = r["first"] + u
                last = r["last"] + u
                if L > 0:
                    while first >= cl["end"]:
                        first -= L
                        last -= L
                    while first < cl["start"]:
                        first += L
                        last += L
            if drop is not None and id(r) in drop:
                if not drop_a:
                    d["a"].append(last)
                continue
            d["a"].append(last)
            key = split(r) if split else "all"
            d.setdefault(key, []).append(last)
        for k in d:
            d[k].sort()
        ends[name] = d
    return ends


# ----------------------------------------------------------------------------- Cox
def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for c in range(i, n + 1):
                    M[r][c] -= f * M[i][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def loglik(design, beta, lam=1.0, cols=None):
    cols = cols if cols is not None else range(len(beta))
    ll = 0.0
    for _, _, xe, xs in design:
        xe2 = [xe[c] for c in cols]
        ll += sum(b * x for b, x in zip(beta, xe2))
        ll -= math.log(sum(math.exp(sum(b * x[c] for b, c in zip(beta, cols))) for x in xs))
    return ll - lam / 2 * sum(b * b for b in beta)


def fit(design, cols, lam=1.0, fixed=None):
    """Penalised stratified Cox (Breslow). fixed = (index_in_cols, value) holds one coefficient."""
    k = len(cols)
    beta = [0.0] * k
    if fixed:
        beta[fixed[0]] = fixed[1]
    free = [i for i in range(k) if not fixed or i != fixed[0]]
    for _ in range(100):
        g = [0.0] * k
        H = [[0.0] * k for _ in range(k)]
        for _, _, xe, xs in design:
            ws, s0, s1, s2 = [], 0.0, [0.0] * k, [[0.0] * k for _ in range(k)]
            for x in xs:
                v = [x[c] for c in cols]
                w = math.exp(sum(b * y for b, y in zip(beta, v)))
                s0 += w
                for i in range(k):
                    s1[i] += w * v[i]
                    for j in range(k):
                        s2[i][j] += w * v[i] * v[j]
            for i in range(k):
                g[i] += xe[cols[i]] - s1[i] / s0
                for j in range(k):
                    H[i][j] -= s2[i][j] / s0 - s1[i] * s1[j] / (s0 * s0)
        for i in range(k):
            g[i] -= lam * beta[i]
            H[i][i] -= lam
        Hf = [[-H[i][j] for j in free] for i in free]
        step = solve(Hf, [g[i] for i in free])
        for s, i in zip(step, free):
            beta[i] += s
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def counts(design, col=0):
    O = sum(1 for _, _, xe, _ in design if xe[col] == 1.0)
    E = sum(sum(x[col] for x in xs) / len(xs) for _, _, _, xs in design)
    return O, E


def profile(design, cols, bhat, lam=1.0):
    top = loglik(design, bhat, lam, cols)

    def drop(v):
        b = fit(design, cols, lam, fixed=(0, v))
        return 2 * (top - loglik(design, b, lam, cols))

    out = []
    for sign in (-1, 1):
        a, b = bhat[0], bhat[0] + sign * 0.5
        while drop(b) <= 3.8415:
            b += sign * 0.5
        for _ in range(40):
            m = (a + b) / 2
            if drop(m) <= 3.8415:
                a = m
            else:
                b = m
        out.append((a + b) / 2)
    return math.exp(out[0]), math.exp(out[1])


def subset(design, pred):
    return [d for d in design if pred(d[1])]


def heldout_gain(design, cols_full, cols_base):
    per, allg = {}, []
    dates = sorted({d[1]["date"] for d in design})
    for held in dates:
        tr = subset(design, lambda c: c["date"] != held)
        te = subset(design, lambda c: c["date"] == held)
        bf, bb = fit(tr, cols_full), fit(tr, cols_base)
        gs = []
        for d in te:
            gs.append(loglik([d], bf, 0.0, cols_full) - loglik([d], bb, 0.0, cols_base))
        per[held] = sum(gs) / len(gs)
        allg += gs
    return sum(allg) / len(allg), per


# ----------------------------------------------------------------------------- reports
def summary(label, design, cols=(0, 1, 2), ci=False):
    cols = list(cols)
    b = fit(design, cols)
    O, E = counts(design, cols[0])
    hr = math.exp(b[0])
    s = "%-46s starts %3d  O %3d  E_own %6.2f  HR %.3f" % (label, len(design), O, E, hr)
    if ci:
        lo, hi = profile(design, cols, b)
        s += "  (profile %.3f-%.3f)" % (lo, hi)
    dates = sorted({d[1]["date"] for d in design})
    if len(dates) > 1:
        hs = []
        for dt in dates:
            sub = subset(design, lambda c, dt=dt: c["date"] == dt)
            hs.append("%s %.3f" % (dt[5:], math.exp(fit(sub, cols)[0])))
        s += "  by date: " + ", ".join(hs)
    print(s)
    return b, hr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", nargs="?")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--cases")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--rotations", type=int, default=499)
    ap.add_argument("--removals", type=int, default=200)
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    sheets = load(args.directory)
    print("worksheets read and SHA-256-verified: %d (27 scored + 3 screen-only)" % len(sheets))
    co = build(sheets)
    flags = sum(1 for n in co["sheets"] for r in sheets[n] if r["flag"])
    nw = sum(len(st["other"]) for st in co["streams"].values())
    print("role sheets %d; wearer rows %d; retained non-wearer rows %d (flagged %d); flags in scored sheets %d"
          % (len(co["streams"]), sum(1 for n in co["streams"] for r in sheets[n] if r["wearer"]), nw,
             sum(1 for st in co["streams"].values() for r in st["other"] if r["flag"]), flags))
    print("accounting:", ", ".join("%s %d" % kv for kv in sorted(co["acct"].items())),
          "| total", sum(co["acct"].values()))
    cs = co["cases"]
    print("cases %d, starts %d" % (len(cs), sum(c["event"] for c in cs)))
    for key in ("date", "tag"):
        for v in sorted({c[key] for c in cs}):
            sub = [c for c in cs if c[key] == v]
            print("  %-10s cases %3d starts %3d" % (v, len(sub), sum(c["event"] for c in sub)))
    if args.cases:
        with open(args.cases, "w") as fh:
            fh.write("sheet\tline\torigin\tfollow_up\tevent\n")
            for c in sorted(cs, key=lambda c: (c["sheet"], c["line"])):
                fh.write("%s\t%d\t%.6f\t%.6f\t%d\n" % (c["sheet"], c["line"], float(c["E"]),
                                                     float(c["stop"] - c["E"]), c["event"]))
    ends0 = stream_ends(co)
    D = risk_design(co, ends0)
    print("\n== P0 primary (T-516 rule)")
    b0, hr0 = summary("P0 full model (z, a, w)", D, ci=True)
    for tg in sorted({d[1]["tag"] for d in D}):
        sub = subset(D, lambda c, tg=tg: c["tag"] == tg)
        O, E = counts(sub)
        print("  %-8s starts %3d  O %3d  E_own %6.2f" % (tg, len(sub), O, E))
    g, per = heldout_gain(D, [0, 1, 2], [1, 2])
    print("  held-out gain %+.4f nats/start (%s)" % (g, ", ".join("%s %+.4f" % (k[5:], v) for k, v in per.items())))
    summary("P0 without w", D, cols=(0, 1))

    print("\n== Caller rival")
    coA1 = build(load_cache(sheets), exclude_sheets=UNCERTAIN)
    summary("A1 without sw140b/27 and sw143a/8", risk_design(coA1, stream_ends(coA1)), ci=True)
    for lab, fn in (("A2 certified by overlap with a wearer coda", lambda r: "c" if r["cert_overlap"] else "u"),
                    ("A3 certified by overlap or worksheet IPI >0.30 ms", lambda r: "c" if (r["cert_overlap"] or r["cert_ipi"]) else "u")):
        ncert = sum(1 for st in co["streams"].values() for r in st["other"] if fn(r) == "c")
        e2 = stream_ends(co, split=fn)
        for n in e2:
            e2[n].setdefault("c", [])
            e2[n].setdefault("u", [])
        D2 = risk_design(co, e2, cue_sets=["c", "u"])
        b = fit(D2, [0, 1, 2, 3])
        Oc, Ec = counts(D2, 0)
        Ou, Eu = counts(D2, 1)
        lo, hi = profile(D2, [0, 1, 2, 3], b)
        lo2, hi2 = profile(D2, [1, 0, 2, 3], [b[1], b[0], b[2], b[3]])
        print("%s: certified rows %d of %d" % (lab, ncert, nw))
        print("   certified cue: O %d E_own %.2f HR %.3f (profile %.3f-%.3f)" % (Oc, Ec, math.exp(b[0]), lo, hi))
        print("   other cue    : O %d E_own %.2f HR %.3f (profile %.3f-%.3f)" % (Ou, Eu, math.exp(b[1]), lo2, hi2))
        for dt in sorted({d[1]["date"] for d in D2}):
            sub = subset(D2, lambda c, dt=dt: c["date"] == dt)
            bb = fit(sub, [0, 1, 2, 3])
            print("   %s: certified O %d E_own %.2f HR %.3f | other O %d E_own %.2f HR %.3f"
                  % (dt, *counts(sub, 0), math.exp(bb[0]), *counts(sub, 1), math.exp(bb[1])))

    print("\n== Published worksheet-IPI caller checks, recomputed (post hoc comparison, not in the plan)")
    tenth = Fraction(1, 10)
    near516, near738 = set(), set()
    for n, st in co["streams"].items():
        wrows = sorted([r for r in sheets[n] if r["wearer"] and r["ipi"] is not None and r["times"]],
                       key=lambda r: r["last"])
        others = [r for m_, rs in sheets.items() if m_ != n and m_ in co["streams"] and tag_of(m_) == tag_of(n)
                  for r in rs if r["wearer"] and r["ipi"] is not None]
        sig = statistics.median([r["ipi"] for r in others]) if len(others) >= 10 else None
        for r in st["other"]:
            if r["ipi"] is None:
                continue
            prior = [w["ipi"] for w in wrows if w["last"] <= r["last"] and not w["unknown"]][-5:]
            if prior and abs(r["ipi"] - statistics.median(prior)) <= tenth:
                near516.add(id(r))
            if sig is not None and abs(r["ipi"] - sig) <= tenth:
                near738.add(id(r))
    for lab, near, da in (("T-516 rule (latest five, same sheet; out of a too)", near516, True),
                          ("T-738/#1059 rule (tag's other clips; kept in a)", near738, False)):
        per = {t: sum(1 for n, st in co["streams"].items() if tag_of(n) == t for r in st["other"] if id(r) in near)
               for t in ("sw140a", "sw140b", "sw143a")}
        Dn = risk_design(co, stream_ends(co, drop=near, drop_a=da))
        summary("%s: %d near (%s)" % (lab, len(near), "/".join(str(per[t]) for t in sorted(per))), Dn)

    print("\n== Diagnostics (post hoc, not in the plan)")
    ev = [c["stop"] - c["E"] for c in cs if c["event"]]
    print("wearer own gaps (end to next start, events): <=1 s %d, (1,2] %d, (2,4] %d, >4 %d; median %.2f s"
          % (sum(e <= 1 for e in ev), sum(1 < e <= 2 for e in ev), sum(2 < e <= 4 for e in ev),
             sum(e > 4 for e in ev), float(statistics.median(ev))))
    for b in (Fraction(1, 10), Fraction(3, 10)):
        tot = far = 0
        for n in co["streams"]:
            w = [r["ipi"] for r in sheets[n] if r["wearer"] and r["ipi"] is not None]
            med = statistics.median(w)
            tot += len(w)
            far += sum(abs(x - med) > b for x in w)
        print("wearer rows with worksheet IPI more than %.2f ms from their sheet median: %d of %d" % (float(b), far, tot))
    for win in ((0, 1), (1, 2), (2, 4)):
        Dw = risk_design(co, ends0, win=win)
        print("window (%s, %s] s by tag: " % win + ", ".join(
            "%s O %d E_own %.2f" % (t, *counts(subset(Dw, lambda c, t=t: c["tag"] == t)))
            for t in ("sw140a", "sw140b", "sw143a")))
    print("the %d starts with a cue (sheet/line of the wearer origin, elapsed since own end, lag since the latest other end, certified by overlap):" % counts(D)[0])
    items = []
    for s_, c, xe, _ in D:
        if xe[0] != 1.0:
            continue
        t = c["stop"]
        prev = [r for r in co["streams"][c["sheet"]]["other"] if t - 2 < r["last"] <= t]
        r = max(prev, key=lambda r: r["last"])
        items.append("%s/%d e=%.2f lag=%.2f%s" % (c["sheet"].replace("_Coda_", "/"), c["line"], float(c["stop"] - c["E"]),
                                                 float(t - r["last"]), " cert" if r["cert_overlap"] else ""))
    for i in range(0, len(items), 4):
        print("   " + "; ".join(items[i:i + 4]))

    print("\n== Structure rival: definitions")
    summary("B2 clock from own last start", risk_design(co, ends0, clock="start"))
    for cap in (30, 20):
        c2 = build(load_cache(sheets), cap=cap)
        summary("B2 follow-up cap %d s" % cap, risk_design(c2, stream_ends(c2)))
    for win in ((Fraction(1, 4), 2), (0, 1), (1, 2), (2, 4)):
        summary("B3 cue window (%s, %s] s" % (float(win[0]), win[1]), risk_design(co, ends0, win=win))
    print("  B3 profile 95% intervals, same method as P0 (post hoc, not in the plan):")
    for win in ((Fraction(1, 4), 2), (0, 1), (1, 2), (2, 4)):
        Dw = risk_design(co, ends0, win=win)
        bw = fit(Dw, [0, 1, 2])
        lo, hi = profile(Dw, [0, 1, 2], bw)
        print("   (%s, %s] s  HR %.3f (profile %.3f-%.3f)" % (float(win[0]), win[1], math.exp(bw[0]), lo, hi))
    for keep, lab in (({"sw140b", "sw143a"}, "B4 without sw140a"), ({"sw140a", "sw143a"}, "B4 without sw140b")):
        c4 = build(load_cache(sheets), keep_tags=keep)
        summary(lab, risk_design(c4, stream_ends(c4)))
    print("  leave-one-clip-out (descriptive):")
    hrs = []
    for n in sorted(co["streams"]):
        c5 = build(load_cache(sheets), exclude_sheets=(n,))
        D5 = risk_design(c5, stream_ends(c5))
        h = math.exp(fit(D5, [0, 1, 2])[0])
        hrs.append((h, n))
    print("   " + ", ".join("%s %.3f" % (n.replace("_Coda_", "/"), h) for h, n in hrs))
    print("   range %.3f (without %s) to %.3f (without %s)" % (min(hrs)[0], min(hrs)[1], max(hrs)[0], max(hrs)[1]))
    if args.quick:
        return

    print("\n== Nulls")
    rng = random.Random(20261221)
    role_sheets = sorted(co["streams"])
    O0, _ = counts(D)
    rb, ro = [], []
    for _ in range(args.rotations):
        sh = {}
        for n in role_sheets:
            for ci, cl in enumerate(co["streams"][n]["clusters"]):
                L = cl["end"] - cl["start"]
                if L > 0:
                    sh[(n, ci)] = Fraction(rng.randrange(1000000), 1000000) * L
        Dr = risk_design(co, stream_ends(co, shift=sh))
        rb.append(fit(Dr, [0, 1, 2])[0])
        ro.append(counts(Dr)[0])
    erot = sum(ro) / len(ro)
    print("Rotation (%d): E_rot %.2f, O/E_rot %.3f, p_lower %.3f, p_upper %.3f, median rotated HR %.3f"
          % (len(rb), erot, O0 / erot, (1 + sum(b <= b0[0] for b in rb)) / (len(rb) + 1),
             (1 + sum(b >= b0[0] for b in rb)) / (len(rb) + 1), math.exp(statistics.median(rb))))
    rng = random.Random(516)
    nb, no = [], []
    for _ in range(args.rotations):
        sh = {}
        for n in role_sheets:
            for ci, cl in enumerate(co["streams"][n]["clusters"]):
                s = 3 + Fraction(7 * rng.randrange(1000000), 1000000)
                sh[(n, ci)] = s if rng.randrange(2) else -s
        Dn = risk_design(co, stream_ends(co, shift=sh))
        nb.append(fit(Dn, [0, 1, 2])[0])
        no.append(counts(Dn)[0])
    print("B1 near shift 3-10 s (%d): mean O %.2f, O/E_near %.3f, p_near %.3f, median shifted HR %.3f (2.5-97.5%%: %.3f-%.3f)"
          % (len(nb), sum(no) / len(no), O0 / (sum(no) / len(no)),
             (1 + sum(b <= b0[0] for b in nb)) / (len(nb) + 1), math.exp(statistics.median(nb)),
             math.exp(sorted(nb)[int(0.025 * len(nb))]), math.exp(sorted(nb)[int(0.975 * len(nb)) - 1])))
    rng = random.Random(1059)
    per_tag = {"sw140a": 37, "sw140b": 61, "sw143a": 27}
    pool = {t: [r for n, st in sorted(co["streams"].items()) if tag_of(n) == t for r in st["other"]]
            for t in per_tag}
    hs = []
    for _ in range(args.removals):
        drop = set()
        for t in sorted(per_tag):
            drop |= {id(r) for r in rng.sample(pool[t], per_tag[t])}
        Dd = risk_design(co, stream_ends(co, drop=drop))
        hs.append(math.exp(fit(Dd, [0, 1, 2])[0]))
    hs.sort()
    print("A4 random removal 37/61/27 of %s (%d draws): median HR %.3f (2.5-97.5%%: %.3f-%.3f); HR >= 0.937 in %d, >= 0.90 in %d"
          % ("/".join(str(len(pool[t])) for t in sorted(pool)), len(hs), statistics.median(hs),
             hs[int(0.025 * len(hs))], hs[int(0.975 * len(hs)) - 1], sum(h >= 0.937 for h in hs), sum(h >= 0.90 for h in hs)))


_CACHE = {}


def load_cache(sheets):
    """build() annotates rows in place; give each variant a fresh copy of the parsed rows."""
    return {n: [dict(r) for r in rows] for n, rows in sheets.items()}


def selftest():
    # 1. cue edge: an end exactly at t counts, an end after t does not, an end at t-2 does not
    arr = [Fraction(10)]
    for t, want in ((Fraction(10), 1), (Fraction(9), 0), (Fraction(12), 0), (Fraction(11), 1)):
        got = 1 if bisect.bisect_right(arr, t) > bisect.bisect_right(arr, t - 2) else 0
        assert got == want, (t, got)
    # 2. Newton fit equals a grid optimum on a toy one-covariate design
    toy = [("s", None, [1.0], [[1.0], [0.0], [0.0]]), ("s", None, [0.0], [[0.0], [1.0], [1.0]]),
           ("s", None, [0.0], [[0.0], [1.0]])]
    b = fit(toy, [0])[0]
    grid = max((loglik(toy, [v / 1000], 1.0, [0]), v / 1000) for v in range(-3000, 3001))[1]
    assert abs(b - grid) < 2e-3, (b, grid)
    # 3. planted shortage: events never in a cue window give beta < 0
    toy2 = [("s", None, [0.0], [[0.0]] + [[1.0], [0.0]] * 3) for _ in range(20)]
    assert fit(toy2, [0])[0] < 0
    toy3 = [("s", None, [1.0], [[1.0]] + [[1.0], [0.0]] * 3) for _ in range(20)]
    assert fit(toy3, [0])[0] > 0
    print("selftest ok")


if __name__ == "__main__":
    main()
