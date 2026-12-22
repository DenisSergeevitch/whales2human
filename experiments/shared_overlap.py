"""Are other-voice onsets inside the tag wearer's codas re-annotated wearer clicks?

Implements experiments/shared-overlap-plan.md. Standard library only:

    python3 -I experiments/shared_overlap.py "$D" [--cases FILE]
    python3 -I experiments/shared_overlap.py --test

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv,
checked against experiments/shared-overlap.sha256.
"""
import argparse
import bisect
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SEED = 20261221
B_DRAWS = 10000
TOL = Fraction(2, 1000)          # duplicate and echo rule: every ICI within 2 ms
ECHO_START = Fraction(1)         # echo-like copy starts within 1 s
BLOCK_PAD = Fraction(5)          # unknown-end rows block to last known click + 5 s
MIN_SPAN = Fraction(10)          # shortest usable cluster
PRIMARY = dict(G=Fraction(30), m=Fraction(2), share_tol=Fraction(1, 1000),
               share_k=2, bout=False)
NEAR_START = Fraction(1, 2)      # post hoc split only (review of #457, after T-124)
REASONS = ("focal unknown", "duplicate flag", "short cluster",
           "no wearer coda in cluster", "onset in blocked time", "retained")


# ---------------------------------------------------------------- inputs

def manifest():
    out = {}
    for line in Path(__file__).with_name("shared-overlap.sha256").read_text().splitlines():
        if line.strip():
            h, name = line.split()
            out[name] = h
    return out


def checked(root, name, hashes):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected input: {name}")
    return path


def iso(s):
    d, m, y = s.strip().replace("/", "-").split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def make_row(line, tag, n, gap_strings, start, focal, date=None, bout=None):
    """Known click times: onset plus stored ICIs up to the first non-positive
    one. Complete only if all n clicks are known (n <= 40)."""
    gaps = [Fraction(g) for g in gap_strings[:min(n - 1, 40)]]
    start = Fraction(start)
    clicks = [start]
    for g in gaps:
        if g <= 0:
            break
        clicks.append(clicks[-1] + g)
    complete = n <= 40 and len(clicks) == n
    return dict(line=line, tag=tag, n=n, gaps=gaps, start=start, clicks=clicks,
                complete=complete, end=clicks[-1] if complete else None,
                focal=focal, date=date, tdate=date, bout=bout)


def load(root, hashes):
    dates = {}
    with checked(root, S01, hashes).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    rows = []
    with checked(root, S19A, hashes).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"].strip())
            rows.append(make_row(line, r["Tag"], int(r["nClicks"]),
                                 [r[f"ICI{j}"] for j in range(1, 41)], r["TsTo"], focal,
                                 dates.get(r["codaNUM2018"]), r["Bout"].strip()))
    assign_dates(rows)
    return rows


def assign_dates(rows):
    tagdate = {}
    for t in sorted({r["tag"] for r in rows}):
        c = Counter(r["date"] for r in rows if r["tag"] == t and r["date"])
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["tdate"] = tagdate[r["tag"]]
    return tagdate


# ---------------------------------------------------------------- flags

def same_gaps(a, b):
    return (a["n"] == b["n"] and len(a["gaps"]) == len(b["gaps"])
            and all(abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"])))


def flag_duplicates(rows):
    """Wearer row matched (same count, every ICI within 2 ms) on another tag
    of the same date: both rows flagged."""
    by_date = defaultdict(list)
    for r in rows:
        if r["tdate"]:
            by_date[r["tdate"]].append(r)
    flagged = set()
    for group in by_date.values():
        for a in group:
            if a["focal"] != 1:
                continue
            for b in group:
                if b["tag"] != a["tag"] and same_gaps(a, b):
                    flagged.add(a["line"])
                    flagged.add(b["line"])
    return flagged


def near_count(clicks, ref, tol):
    """Number of clicks within tol of some click in sorted ref."""
    k = 0
    for c in clicks:
        i = bisect.bisect_left(ref, c - tol)
        if i < len(ref) and ref[i] <= c + tol:
            k += 1
    return k


def flag_shared(rows, tol, kmin):
    """Other-voice rows with >= kmin clicks within tol of one wearer row's clicks."""
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    out = set()
    for group in by_tag.values():
        wear = [r for r in group if r["focal"] == 1]
        for b in group:
            if b["focal"] != 0:
                continue
            lo, hi = b["clicks"][0] - tol, b["clicks"][-1] + tol
            for a in wear:
                if a["clicks"][-1] < lo or a["clicks"][0] > hi:
                    continue
                if near_count(b["clicks"], a["clicks"], tol) >= kmin:
                    out.add(b["line"])
                    break
    return out


def flag_echoes(rows):
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    out = set()
    for group in by_tag.values():
        wear = [r for r in group if r["focal"] == 1]
        for b in group:
            if b["focal"] != 0:
                continue
            if any(abs(b["start"] - a["start"]) <= ECHO_START and same_gaps(a, b) for a in wear):
                out.add(b["line"])
    return out


# ---------------------------------------------------------------- intervals

def reach(r):
    return r["end"] if r["complete"] else r["clicks"][-1]


def union(iv):
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


def subtract(a, b):
    """Union a minus union b (both sorted, disjoint)."""
    out = []
    for s, e in a:
        cur = s
        for bs, be in b:
            if be <= cur or bs >= e:
                continue
            if bs > cur:
                out.append((cur, bs))
            cur = max(cur, be)
        if cur < e:
            out.append((cur, e))
    return out


def measure(iv):
    return sum((e - s for s, e in iv), Fraction(0))


def clip(iv, lo, hi):
    return [(max(s, lo), min(e, hi)) for s, e in iv if min(e, hi) > max(s, lo)]


def inside(x, iv):
    return any(s <= x <= e for s, e in iv)


def kept_measure(iv, u, L, m):
    """Measure of iv (local coords in [0, L]) outside the open arc (u-m, u+m) mod L."""
    arcs = []
    lo, hi = u - m, u + m
    for k in (-1, 0, 1):
        arcs.append((lo + k * L, hi + k * L))
    arcs = clip(arcs, Fraction(0), L)
    return measure(iv) - measure([(max(s, a), min(e, b)) for s, e in iv for a, b in arcs
                                  if min(e, b) > max(s, a)])


def clusters(group, G, bout):
    """Lists of rows. Gap rule: start more than G after the reach so far."""
    if bout:
        by = defaultdict(list)
        for r in group:
            by[r["bout"]].append(r)
        return [sorted(v, key=lambda r: (r["start"], r["line"])) for _, v in sorted(by.items())]
    out = []
    for r in sorted(group, key=lambda r: (r["start"], r["line"])):
        if out and r["start"] <= out[-1][1] + G:
            out[-1][0].append(r)
            out[-1][1] = max(out[-1][1], reach(r))
        else:
            out.append([[r], reach(r)])
    return [c for c, _ in out]


# ---------------------------------------------------------------- cases

def build(rows, G, m, share_tol, share_k, bout, flagged=None):
    """Return (cases, other_reasons Counter, wearer Counter, extra)."""
    if flagged is None:
        flagged = flag_duplicates(rows)
    shared = flag_shared(rows, share_tol, share_k)
    echoes = flag_echoes(rows)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    cases, why, wear = [], Counter(), Counter()
    for tag in sorted(by_tag):
        for ci, cl in enumerate(clusters(by_tag[tag], G, bout)):
            a = min(r["start"] for r in cl)
            b = max(reach(r) for r in cl)
            L = b - a
            W, Bk = [], []
            for r in cl:
                ext = (r["start"], r["end"] if r["complete"] else r["clicks"][-1] + BLOCK_PAD)
                if r["focal"] == 1:
                    if not r["complete"]:
                        wear["unknown end"] += 1
                        Bk.append(ext)
                    elif r["line"] in flagged:
                        wear["duplicate flag"] += 1
                        Bk.append(ext)
                    else:
                        wear["retained"] += 1
                        W.append(ext)
                elif r["focal"] is None:
                    Bk.append(ext)
            # post hoc (review of #457): first NEAR_START s of each retained wearer coda
            Wn = union(clip([(s, min(s + NEAR_START, e)) for s, e in W], a, b))
            Bk = union(clip(Bk, a, b))
            W = union(clip(W, a, b))
            R = subtract(W, Bk)
            Rn = subtract(Wn, Bk)
            for r in cl:
                if r["focal"] == 1:
                    continue
                if r["focal"] is None:
                    why["focal unknown"] += 1
                    continue
                if r["line"] in flagged:
                    why["duplicate flag"] += 1
                    continue
                if L < MIN_SPAN:
                    why["short cluster"] += 1
                    continue
                if not R:
                    why["no wearer coda in cluster"] += 1
                    continue
                if inside(r["start"], Bk):
                    why["onset in blocked time"] += 1
                    continue
                u = r["start"] - a
                loc = lambda iv: [(s - a, e - a) for s, e in iv]
                den = L - 2 * m
                q = kept_measure(loc(R), u, L, m) / den
                bb = kept_measure(loc(Bk), u, L, m) / den
                qn = kept_measure(loc(Rn), u, L, m) / den
                assert bb < 1, (tag, r["line"])
                why["retained"] += 1
                cases.append(dict(line=r["line"], tag=tag, date=r["tdate"], cluster=ci,
                                  onset=r["start"], inside=int(inside(r["start"], W)),
                                  e=q / (1 - bb), shared=int(r["line"] in shared),
                                  echo=int(r["line"] in echoes), span=(a, b), R=R, Bk=Bk,
                                  near=int(inside(r["start"], Wn)), e_near=qn / (1 - bb)))
    nflag_other = sum(1 for r in rows if r["focal"] == 0 and r["line"] in flagged)
    return cases, why, wear, dict(flagged=len(flagged), flagged_other=nflag_other,
                                  shared=len(shared), echoes=len(echoes))


def screened(c):
    return not c["shared"] and not c["echo"]


def by_date(cases):
    out = defaultdict(lambda: [0, Fraction(0), 0, Fraction(0)])
    for c in cases:
        t = out[c["date"]]
        t[0] += c["inside"]
        t[1] += c["e"]
        if screened(c):
            t[2] += c["inside"]
            t[3] += c["e"]
    return dict(out)


def point(tab):
    oa = sum(v[0] for v in tab.values())
    ea = sum((v[1] for v in tab.values()), Fraction(0))
    os_ = sum(v[2] for v in tab.values())
    es = sum((v[3] for v in tab.values()), Fraction(0))
    da, ds = oa - ea, os_ - es
    return dict(O_all=oa, E_all=ea, O_scr=os_, E_scr=es,
                R_all=oa / ea if ea else None, R_scr=os_ / es if es else None,
                F=(da - ds) / da if da > 0 else None)


def bootstrap(tab, draws=B_DRAWS, seed=SEED):
    """95% date-bootstrap intervals for R_all, R_scr, F (None if unknown)."""
    if draws <= 0:
        return dict(R_all=None, R_scr=None, F=None, undefined=None)
    dates = sorted(tab)
    vals = [[float(x) for x in tab[d]] for d in dates]
    n = len(dates)
    rng = random.Random(seed)
    ra, rs, ff, undef = [], [], [], 0
    for _ in range(draws):
        s = [0.0, 0.0, 0.0, 0.0]
        for _ in range(n):
            v = vals[rng.randrange(n)]
            for j in range(4):
                s[j] += v[j]
        ra.append(s[0] / s[1] if s[1] > 0 else float("inf"))
        rs.append(s[2] / s[3] if s[3] > 0 else float("inf"))
        da, ds = s[0] - s[1], s[2] - s[3]
        if da > 0:
            ff.append((da - ds) / da)
        else:
            undef += 1
    lo, hi = int(0.025 * draws) - 1, int(0.975 * draws) - 1
    lo = max(lo, 0)
    ci = lambda x: (sorted(x)[lo], sorted(x)[hi])
    fci = None
    if undef <= 0.05 * draws and ff:
        s = sorted(ff)
        # same 0-based indices on the defined draws, scaled to their number
        k = len(s)
        fci = (s[max(int(0.025 * k) - 1, 0)], s[int(0.975 * k) - 1])
    return dict(R_all=ci(ra), R_scr=ci(rs), F=fci, undefined=undef)


def verdict(pt, ci, drop):
    """pt, drop: point dicts; ci: bootstrap dict."""
    if ci["R_all"] is None or ci["R_scr"] is None:
        return "inconclusive"
    if ci["R_all"][0] <= 1:
        return "no reliable excess"
    if pt["F"] is None or drop is None:
        return "inconclusive"
    if pt["F"] >= Fraction(1, 2) and ci["R_scr"][0] <= 1 and (
            drop["F"] is not None and drop["F"] >= Fraction(1, 2)):
        return "annotation explains"
    if (pt["F"] < Fraction(1, 2) and ci["R_scr"][0] > 1 and drop["R_scr"] is not None
            and drop["R_scr"] > 1 and drop["F"] is not None and drop["F"] < Fraction(1, 2)):
        return "annotation does not explain"
    return "inconclusive"


def analyse(rows, params, draws=B_DRAWS, flagged=None):
    cases, why, wear, extra = build(rows, flagged=flagged, **params)
    tab = by_date(cases)
    pt = point(tab)
    ci = bootstrap(tab, draws)
    cnt = Counter(c["date"] for c in cases)
    dom = max(sorted(cnt), key=lambda d: cnt[d]) if cnt else None
    drop = point({d: v for d, v in tab.items() if d != dom}) if dom else None
    return dict(cases=cases, why=why, wear=wear, extra=extra, tab=tab, pt=pt, ci=ci,
                dom=dom, domn=cnt.get(dom, 0), drop=drop, v=verdict(pt, ci, drop))


# ---------------------------------------------------------------- report

def f6(x):
    return "unknown" if x is None else f"{float(x):.6f}"


def civ(x):
    return "unknown" if x is None else f"[{x[0]:.4f}, {x[1]:.4f}]"


def report(res, rows, cases_path=None):
    why, wear, ex = res["why"], res["wear"], res["extra"]
    n_other = sum(1 for r in rows if r["focal"] != 1)
    n_wear = sum(1 for r in rows if r["focal"] == 1)
    print(f"Rows: {len(rows)} = {n_wear} wearer + {n_other} other or unknown-role rows")
    print("Other-voice and unknown-role rows, by first reason:")
    for k in REASONS:
        print(f"  {k:28s} {why[k]}")
    tot = sum(why.values())
    print(f"  {'total':28s} {tot}  (reconciles: {tot == n_other})")
    print(f"Wearer rows: retained {wear['retained']}, unknown end {wear['unknown end']}, "
          f"duplicate flag {wear['duplicate flag']}, total {sum(wear.values())} "
          f"(reconciles: {sum(wear.values()) == n_wear})")
    print(f"Cross-view flags: {ex['flagged']} rows; {ex['flagged_other']} other-voice rows "
          f"removed as cases by the cross-view rule")
    cs = res["cases"]
    sh = sum(c["shared"] for c in cs)
    eo = sum(1 for c in cs if c["echo"] and not c["shared"])
    print(f"Retained cases {len(cs)} = shared {sh} + echo-only {eo} + screened "
          f"{sum(screened(c) for c in cs)}")
    print(f"Retained cases inside wearer codas: shared {sum(c['inside'] for c in cs if c['shared'])}, "
          f"echo-only {sum(c['inside'] for c in cs if c['echo'] and not c['shared'])}, "
          f"screened {sum(c['inside'] for c in cs if screened(c))}")
    print("\nBy date: cases | O_all E_all | O_scr E_scr | shared echo-only")
    for d in sorted(res["tab"]):
        v = res["tab"][d]
        sub = [c for c in cs if c["date"] == d]
        print(f"  {d} {len(sub):5d} | {v[0]:4d} {float(v[1]):8.3f} | {v[2]:4d} {float(v[3]):8.3f}"
              f" | {sum(c['shared'] for c in sub):3d} {sum(1 for c in sub if c['echo'] and not c['shared']):3d}")
    print("By tag: date cases | O_all E_all | O_scr E_scr | shared")
    for t in sorted({c["tag"] for c in cs}):
        sub = [c for c in cs if c["tag"] == t]
        oa = sum(c["inside"] for c in sub)
        ea = sum((c["e"] for c in sub), Fraction(0))
        sc = [c for c in sub if screened(c)]
        print(f"  {t} {sub[0]['date']} {len(sub):5d} | {oa:4d} {float(ea):8.3f} | "
              f"{sum(c['inside'] for c in sc):4d} {float(sum((c['e'] for c in sc), Fraction(0))):8.3f}"
              f" | {sum(c['shared'] for c in sub):3d}")
    pt, ci, dr = res["pt"], res["ci"], res["drop"]
    print(f"\nO_all {pt['O_all']}  E_all {f6(pt['E_all'])}  R_all {f6(pt['R_all'])}  "
          f"D_all {f6(pt['O_all'] - pt['E_all'])}")
    print(f"O_scr {pt['O_scr']}  E_scr {f6(pt['E_scr'])}  R_scr {f6(pt['R_scr'])}  "
          f"D_scr {f6(pt['O_scr'] - pt['E_scr'])}")
    print(f"F (share of excess removed by the screen) {f6(pt['F'])}")
    print(f"Date bootstrap ({B_DRAWS} draws): R_all {civ(ci['R_all'])}  R_scr {civ(ci['R_scr'])}"
          f"  F {civ(ci['F'])}  (F undefined in {ci['undefined']} draws)")
    print(f"Dominant date {res['dom']} ({res['domn']} of {len(cs)} cases) dropped: "
          f"R_all {f6(dr['R_all'])}  R_scr {f6(dr['R_scr'])}  F {f6(dr['F'])}")
    print(f"Verdict: {res['v']}")
    if cases_path:
        with open(cases_path, "w", newline="") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["line", "tag", "date", "cluster", "onset", "inside", "e", "shared", "echo"])
            for c in sorted(cs, key=lambda c: c["line"]):
                w.writerow([c["line"], c["tag"], c["date"], c["cluster"], str(c["onset"]),
                            c["inside"], f"{float(c['e']):.12f}", c["shared"], c["echo"]])


SENS = [("G = 15 s", dict(G=Fraction(15))), ("G = 60 s", dict(G=Fraction(60))),
        ("S19A Bout as cluster", dict(bout=True)),
        ("shared tolerance 0.5 ms", dict(share_tol=Fraction(1, 2000))),
        ("shared tolerance 2 ms", dict(share_tol=Fraction(2, 1000))),
        ("shared needs 1 click", dict(share_k=1)), ("m = 1 s", dict(m=Fraction(1)))]


def sensitivity(rows, flagged):
    print("\nSensitivity analyses (not used in the verdict):")
    for name, ch in SENS:
        p = dict(PRIMARY, **ch)
        res = analyse(rows, p, draws=0, flagged=flagged)
        pt = res["pt"]
        print(f"  {name:26s} cases {len(res['cases']):4d}  O/E all {pt['O_all']}/{float(pt['E_all']):.2f}"
              f" = {f6(pt['R_all'])}  screened {pt['O_scr']}/{float(pt['E_scr']):.2f} = {f6(pt['R_scr'])}"
              f"  F {f6(pt['F'])}")


# ---------------------------------------------------------------- self-tests

def synth(spec):
    """spec: list of (tag, focal, start, gaps as strings). Dates all 2015-03-02
    unless tag ends with a digit-date marker 'tX@date'."""
    rows = []
    for i, (tag, focal, start, gaps) in enumerate(spec, 2):
        t, _, d = tag.partition("@")
        rows.append(make_row(i, t, len(gaps) + 1, gaps, start, focal, d or "2015-03-02"))
    return rows


def planted(kind, seed=1, ndates=6):
    """Synthetic tags with wearer codas every 6 s for 600 s in each date."""
    rng = random.Random(seed)
    spec = []
    g = ["0.2", "0.2", "0.2", "0.2"]
    for di in range(ndates):
        tag = f"t{di}@2015-03-{di + 10:02d}"
        for k in range(100):
            t0 = Fraction(6 * k)
            spec.append((tag, 1, str(t0), g))
            if kind == "shared" and k % 3 == 0:          # copy of wearer clicks
                spec.append((tag, 0, str(t0 + Fraction(2, 10)), ["0.2", "0.2", "0.4"]))
            if kind in ("shared", "real", "avoid", "outside"):
                # independent background voices placed uniformly
                spec.append((tag, 0, str(Fraction(rng.randrange(600000), 1000)), ["0.31", "0.29", "0.33"]))
            if kind == "real" and k % 3 == 0:            # genuine overlap
                spec.append((tag, 0, str(t0 + Fraction(rng.randrange(100, 700), 1000)),
                             ["0.31", "0.29", "0.33"]))
            if kind == "avoid":
                spec.pop() if spec[-1][1] == 0 and inside_gap(spec[-1][2]) else None
            if kind == "outside" and k % 3 == 0:
                # genuine overlap plus echo-like copies that start after the coda ended
                spec.append((tag, 0, str(t0 + Fraction(rng.randrange(100, 700), 1000)),
                             ["0.31", "0.29", "0.33"]))
                spec.append((tag, 0, str(t0 + Fraction(9, 10)), g))
    return synth(spec)


def inside_gap(s):
    x = Fraction(s) % 6
    return x <= Fraction(8, 10)


def selftest():
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok &= bool(cond)

    p = dict(PRIMARY)
    # exact expectation vs Monte Carlo on one cluster
    rows = synth([("a", 1, "0", ["0.5", "0.5"]), ("a", 1, "7", ["1", "1"]),
                  ("a", 1, "20", ["0.2"] * 10), ("a", 0, "3.3", ["0.1"]),
                  ("a", 0, "29", ["0.4"]), ("a", None, "12", ["0.3", "0.3"])])
    res = analyse(rows, p, draws=0)
    a, b = Fraction(0), Fraction(29) + Fraction(4, 10)
    L = b - a
    W = [(0, 1), (7, 9), (20, 22)]
    Bk = [(12, Fraction(126, 10))]
    rng = random.Random(5)
    for c in res["cases"]:
        u = c["onset"] - a
        hit = blk = 0
        for _ in range(200000):
            d = 2 + rng.random() * float(L - 4)
            x = (float(u) + d) % float(L)
            if any(s <= x <= e for s, e in Bk):
                blk += 1
            elif any(s <= x <= e for s, e in W):
                hit += 1
        mc = hit / (200000 - blk)
        check(f"exact expectation {float(c['e']):.4f} matches Monte Carlo {mc:.4f}",
              abs(float(c["e"]) - mc) < 0.005)
    check("blank focal row is blocked and excluded", res["why"]["focal unknown"] == 1)
    # shared click edge: exactly 1 ms counts
    rows = synth([("a", 1, "0", ["0.2", "0.2"]), ("a", 0, "0.201", ["0.2"]),
                  ("a", 0, "0.2011", ["0.2"]), ("a", 1, "15", ["0.2"])])
    sh = flag_shared(rows, Fraction(1, 1000), 2)
    check("click exactly 1 ms away is shared, 1.1 ms is not", sh == {3})
    # duplicate edge: ICI difference exactly 2 ms is a duplicate; flagged row rejected
    rows = synth([("a", 1, "0", ["0.2", "0.3"]), ("b", 0, "500", ["0.202", "0.298"]),
                  ("b", 1, "100", ["0.2"]), ("b", 0, "100.1", ["0.25"]),
                  ("c", 1, "0", ["0.25", "0.35"]), ("d", 0, "0", ["0.2521", "0.35"])])
    fl = flag_duplicates(rows)
    check("ICI difference of exactly 2 ms flags both sides", {2, 3} <= fl)
    check("2.1 ms difference is not a duplicate", 7 not in fl and 6 not in fl)
    res = analyse(rows, p, draws=0)
    check("flagged row outside any wearer cluster is rejected as duplicate",
          res["why"]["duplicate flag"] == 1 and 3 not in {c["line"] for c in res["cases"]})
    # unknown-end wearer row blocks and is not retained
    rows = synth([("a", 1, "0", ["0.1"] * 45), ("a", 0, "2", ["0.1"]), ("a", 1, "20", ["0.2"]),
                  ("a", 0, "21", ["0.1"])])
    res = analyse(rows, p, draws=0)
    check("unknown-end wearer row counted and blocks onset",
          res["wear"]["unknown end"] == 1 and res["why"]["onset in blocked time"] == 1)
    check("missing ICIs never become zero", rows[0]["end"] is None and len(rows[0]["clicks"]) == 41)
    # planted scenarios
    r = analyse(planted("shared"), p)
    check(f"planted shared rows -> annotation explains ({r['v']}, F {f6(r['pt']['F'])})",
          r["v"] == "annotation explains")
    r = analyse(planted("real"), p)
    check(f"independent overlap -> does not explain ({r['v']}, R_scr {f6(r['pt']['R_scr'])})",
          r["v"] == "annotation does not explain")
    r = analyse(planted("avoid"), p)
    check(f"reverse direction (avoidance) -> no reliable excess ({r['v']}, R_all {f6(r['pt']['R_all'])})",
          r["v"] == "no reliable excess")
    r = analyse(planted("outside"), p)
    check(f"screen removing cases outside codas (F < 0) never 'annotation explains' ({r['v']})",
          r["v"] != "annotation explains")
    # post hoc local window: retained [10, 11], blocked [11.5, 12], cluster [9, 30]
    c = dict(span=(Fraction(9), Fraction(30)), onset=Fraction(10, 1) + Fraction(1, 2),
             R=[(Fraction(10), Fraction(11))], Bk=[(Fraction(23, 2), Fraction(12))])
    # w = 1: window [9.5, 10.25] u [10.75, 11.5]; retained 0.25 + 0.25; free 1.5
    check("local window expectation (w 1 s) is 1/3", local_expect(c, Fraction(1)) == Fraction(1, 3))
    # w = 2: [9, 10.25] (clipped) u [10.75, 12.5]; retained 0.5; free 1.25 + 1.75 - 0.5
    check("local window clips to cluster and removes blocked time",
          local_expect(c, Fraction(2)) == Fraction(1, 5))
    r = analyse(planted("real"), p, draws=0)
    check("zero bootstrap draws -> inconclusive", r["v"] == "inconclusive")
    check("near-start split is a part of each case (0 <= e_near <= e, near <= inside)",
          all(0 <= c["e_near"] <= c["e"] and c["near"] <= c["inside"] for c in r["cases"]))
    print("Self-tests:", "all passed" if ok else "FAILED")
    return ok


# ---------------------------------------------------------------- post hoc

def lagged_copies(rows, cases, maxlag=Fraction(5, 100), tol=Fraction(1, 1000), kmin=3):
    """Post hoc: cases whose clicks repeat >= kmin clicks of one wearer row on
    the same tag after a constant lag of at most 50 ms (each within 1 ms)."""
    by_tag = defaultdict(list)
    for r in rows:
        if r["focal"] == 1:
            by_tag[r["tag"]].append(r)
    line = {r["line"]: r for r in rows}
    out = set()
    for c in cases:
        b = line[c["line"]]
        for a in by_tag[c["tag"]]:
            if a["clicks"][-1] + maxlag < b["clicks"][0] - tol or a["clicks"][0] > b["clicks"][-1] + tol:
                continue
            lags = {y - x for x in a["clicks"] for y in b["clicks"] if abs(y - x) <= maxlag}
            if any(near_count([y - g for y in b["clicks"]], a["clicks"], tol) >= kmin for g in lags):
                out.add(c["line"])
                break
    return out


def chance_single(rows, cases, shifts=(-3, -2, 2, 3)):
    """Post hoc: share of cases inside wearer codas with >= 1 click within 1 ms of a
    wearer click, observed and after shifting the case's clicks by +-2 s and +-3 s
    (counted only when the shifted onset is still inside some wearer coda).
    The shifted rate is returned for three populations: all retained cases, only
    the cases inside wearer codas, and only the inside cases that coincide."""
    by_tag = defaultdict(list)
    for r in rows:
        if r["focal"] == 1 and r["complete"]:
            by_tag[r["tag"]].append(r)
    line = {r["line"]: r for r in rows}
    tol = Fraction(1, 1000)

    def hit(tag, clicks):
        wear = [a for a in by_tag[tag] if a["start"] <= clicks[0] <= a["end"]]
        if not wear:
            return None
        allc = sorted(x for a in by_tag[tag] for x in a["clicks"])
        return near_count(clicks, allc, tol) >= 1
    ins = [c for c in cases if c["inside"]]
    obs = [hit(c["tag"], line[c["line"]]["clicks"]) for c in ins]
    coin = [c for c, h in zip(ins, obs) if h]

    def shifted(sub):
        sh = []
        for c in sub:
            for d in shifts:
                h = hit(c["tag"], [x + d for x in line[c["line"]]["clicks"]])
                if h is not None:
                    sh.append(h)
        return sum(sh), len(sh)
    return sum(obs), len(obs), dict(all=shifted(cases), inside=shifted(ins),
                                    coinciding=shifted(coin)), {c["line"] for c in coin}


LOCAL_W = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(4))
LOCAL_GAP = Fraction(1, 4)


def local_expect(c, w, gap=LOCAL_GAP):
    """Post hoc (review of #457): chance of landing in retained wearer time when
    the onset is moved within [u-w, u-gap] or [u+gap, u+w], clipped to the
    cluster without wrapping, blocked time removed. None if no unblocked time."""
    a, b = c["span"]
    u = c["onset"]
    win = clip([(u - w, u - gap), (u + gap, u + w)], a, b)
    free = measure(win) - measure([(max(s, x), min(e, y)) for s, e in win
                                   for x, y in c["Bk"] if min(e, y) > max(s, x)])
    if free <= 0:
        return None
    hit = measure([(max(s, x), min(e, y)) for s, e in win
                   for x, y in c["R"] if min(e, y) > max(s, x)])
    return hit / free


def local_scale(cases, ws=LOCAL_W, gap=LOCAL_GAP):
    """Return {w: (O, E, dates with O > E, dates, cases without free time)}."""
    out = {}
    for w in ws:
        o, e, nz = 0, Fraction(0), 0
        per = defaultdict(lambda: [0, Fraction(0)])
        for c in cases:
            q = local_expect(c, w, gap)
            if q is None:
                nz += 1
                continue
            o += c["inside"]
            e += q
            per[c["date"]][0] += c["inside"]
            per[c["date"]][1] += q
        out[w] = (o, e, sum(v[0] > v[1] for v in per.values()), len(per), nz)
    return out


def posthoc(rows, flagged):
    print("\nPost hoc checks (added after scoring, not in the frozen plan):")
    res = analyse(rows, PRIMARY, draws=0, flagged=flagged)
    cs = res["cases"]
    lag = lagged_copies(rows, cs)
    extra = [c for c in cs if c["line"] in lag and screened(c)]
    keep = [c for c in cs if screened(c) and c["line"] not in lag]
    o = sum(c["inside"] for c in keep)
    e = sum((c["e"] for c in keep), Fraction(0))
    pt = res["pt"]
    da = pt["O_all"] - pt["E_all"]
    print(f"  Lagged copies (>= 3 clicks repeated within 1 ms after a lag <= 50 ms): {len(lag)} cases, "
          f"{len(extra)} not already screened, {sum(c['inside'] for c in extra)} inside wearer codas")
    print(f"  Screened minus lagged copies: O/E {o}/{float(e):.3f} = {float(o / e):.6f}, "
          f"F {float((da - (o - e)) / da):.6f}")
    a, n, shp, coin = chance_single(rows, cs)
    print(f"  Single-click coincidence (>= 1 click within 1 ms of a wearer click): observed "
          f"{a}/{n} = {a / n:.3f} of cases inside wearer codas; shifted by +-2 s or +-3 s and "
          f"still inside a wearer coda:")
    for k, (b, m) in shp.items():
        print(f"    shifting {k:10s} cases: {b}/{m} = {b / m:.3f}")
    scr_in = [c for c in cs if screened(c) and c["inside"]]
    print(f"  Screened onsets inside wearer codas with >= 1 click within 1 ms of a wearer click: "
          f"{sum(c['line'] in coin for c in scr_in)}/{len(scr_in)}")
    print("  Local time scale (review of #457; a description, not a null): onset moved within "
          "0.25 s to w s on either side, clipped to the cluster, no wrap, blocked time removed")
    scr = [c for c in cs if screened(c)]
    one = analyse(rows, dict(PRIMARY, share_k=1), draws=0, flagged=flagged)["cases"]
    for label, sub in (("screened", scr), ("1-click screen", [c for c in one if screened(c)])):
        for w, (o, e, up, nd, nz) in local_scale(sub).items():
            print(f"    {label:14s} w {float(w):3g} s: O/E {o}/{float(e):.3f} = {float(o / e):.3f}, "
                  f"dates with O > E {up}/{nd}, cases without free time {nz}")
    print("  Near-start split (review of #457, after T-124; post hoc): inside onsets in the first "
          f"{float(NEAR_START):g} s of a retained wearer coda vs later, 30 s rotation null")
    near_split(cs, "all")
    near_split(scr, "screened")
    near_split([c for c in one if screened(c)], "1-click")
    dom = res["dom"]
    near_split([c for c in cs if c["date"] != dom], f"no {dom}")
    per = defaultdict(list)
    for c in cs:
        per[c["date"]].append(c)
    up_n = sum(sum(c["near"] for c in v) > sum((c["e_near"] for c in v), Fraction(0)) for v in per.values())
    up_l = sum(sum(c["inside"] - c["near"] for c in v) > sum((c["e"] - c["e_near"] for c in v), Fraction(0))
               for v in per.values())
    print(f"    dates with O > E (all cases): first {float(NEAR_START):g} s {up_n}/{len(per)}, later {up_l}/{len(per)}")


def near_split(cs, label):
    """Post hoc (review of #457, after T-124): O and E split into onsets in the first
    NEAR_START s of a retained wearer coda and later onsets, same rotation null."""
    on = sum(c["near"] for c in cs)
    en = sum((c["e_near"] for c in cs), Fraction(0))
    o = sum(c["inside"] for c in cs)
    e = sum((c["e"] for c in cs), Fraction(0))
    ol, el = o - on, e - en
    print(f"    {label:13s} first {float(NEAR_START):g} s: O/E {on}/{float(en):.3f} = {float(on / en):.3f}; "
          f"later: {ol}/{float(el):.3f} = {float(ol / el):.3f}; "
          f"share of excess near the start {float((on - en) / (o - e)):.3f}")
    return on, en, ol, el


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--cases")
    ap.add_argument("--posthoc", action="store_true")
    a = ap.parse_args()
    if a.test and not selftest():
        sys.exit(1)
    if not a.root:
        return
    rows = load(Path(a.root), manifest())
    flagged = flag_duplicates(rows)
    res = analyse(rows, PRIMARY, flagged=flagged)
    report(res, rows, a.cases)
    sensitivity(rows, flagged)
    if a.posthoc:
        posthoc(rows, flagged)


if __name__ == "__main__":
    main()
