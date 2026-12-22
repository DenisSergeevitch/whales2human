"""Identity coda and the other whale's next coda. See identity-reply-plan.md.

Standard library only. Usage:
    python3 -I experiments/identity_reply.py "$D" [--shuffles 1000] [--details]
"""
import argparse
import csv
import hashlib
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S05 = "S05/Haifa_annotations.csv"
SHA = {S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       S05: "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
DEV = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split()
LATER = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
UNSCORED = ["sw103a"]
ACTIVE, HISTORY, HORIZON = 10.0, 30.0, 10.0
FLOOR = 0.001  # seconds, guards log10 of zero; counted when used
# Time precision (post hoc, review of #189). Start and end times are computed
# as math.fsum(start, intervals) and rounded to 1 ns, below the 0.1 us resolution of S19A times and
# far above the ~1e-14 s float noise in S05 intervals. Times that are equal
# after rounding are ties: a coda ending exactly at t0 counts as finished, a
# coda starting exactly at t0 does not start after t0, and among tied recipient
# ends the later CSV row is the recipient. identity_reply_check.py does the same.
DIGITS = 9
DOMINANT = "sw061b"


def checked(root, path):
    file = Path(root) / path
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA[path]:
        raise SystemExit(f"checksum mismatch for {path}")
    return file


class Coda:
    __slots__ = ("row", "role", "start", "end", "ident", "clicks")

    def __init__(self, row, role, start, gaps, ident):
        self.row, self.role = row, role
        self.start = round(start, DIGITS)
        self.end = round(math.fsum([start, *gaps]), DIGITS)
        self.ident, self.clicks = ident, len(gaps) + 1


def gaps_of(r, n, prefix="ICI"):
    out = []
    for k in range(1, n):
        v = r.get(f"{prefix}{k}", "")
        out.append(float(v) if v not in ("", "NaN") else 0.0)
    return out


def load_s19a(root):
    recs = defaultdict(list)
    labels = []  # (tag, gaps, is113) for threshold calibration
    with checked(root, S19A).open(newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"]
            g = gaps_of(r, int(r["nClicks"]))
            c = Coda(n, r["Whale"], float(r["TsTo"]), g, r["guy_coda_type"] == "1+1+3")
            recs[tag, r["REC"]].append(c)
            labels.append((tag, g, c.ident))
    return recs, labels


def disputed_rows(root, tol=0.002):
    """Post hoc (review of #189): role-1 rows whose wearer credit is disputed.

    Same screen as latest-gap.md "Checking both tags": compare every S19A tag
    view on a date (the tag number, e.g. sw090a/sw090b), and flag both role-1
    rows when they have equal click counts (>= 2) and every gap within 2 ms.
    """
    by = defaultdict(list)
    with checked(root, S19A).open(newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            if r["Whale"] == "1" and int(r["nClicks"]) >= 2:
                by[r["Tag"][:5], int(r["nClicks"])].append((r["Tag"], n, gaps_of(r, int(r["nClicks"]))))
    out, links = set(), 0
    for rows in by.values():
        for i, (t1, n1, g1) in enumerate(rows):
            for t2, n2, g2 in rows[i + 1:]:
                if t1 != t2 and all(abs(x - y) <= tol for x, y in zip(g1, g2)):
                    out.update((n1, n2))
                    links += 1
    return out, links


def ratio(g):
    if len(g) != 4:
        return None
    return min(g[0], g[1]) / max(g[2], g[3]) if max(g[2], g[3]) > 0 else None


def calibrate(labels):
    """Choose the ICI ratio threshold from S19A labels on development tags only."""
    rows = [(ratio(g), y) for tag, g, y in labels if tag in DEV]
    best = None
    for k in range(100, 401, 5):
        t = k / 100
        hit = sum(((q is not None and q > t) == y) for q, y in rows)
        if best is None or hit > best[1]:
            best = (t, hit)
    return best[0], best[1], len(rows)


def load_s05(root, thr):
    recs = defaultdict(list)
    with checked(root, S05).open(newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            g = []
            for k in range(1, 40):
                v = r.get(f"ICI{k}", "")
                if v in ("", "NaN") or float(v) == 0:
                    break
                g.append(float(v))
            q = ratio(g)
            recs[r["Recording"], r["Recording"]].append(
                Coda(n, r["SegmentWhale"], float(r["TfS"]), g, q is not None and q > thr))
    return recs


def events(codas, why, floors, rule="conservative"):
    """Yield scored or unknown trigger events for one recording.

    rule="conservative" (what was scored in the first version): exclude when a
    recipient coda starts inside the caller's coda, starts exactly at t0, or is
    an earlier recipient coda still active at t0. rule="plan" (plan step 3):
    exclude only when a recipient coda starts strictly inside (start, t0).
    """
    codas = sorted(codas, key=lambda c: (c.start, c.row))
    for c in codas:
        t0 = c.end
        prior = [x for x in codas if x is not c and x.role != c.role and x.end <= t0]
        if not prior:
            why["no recipient"] += 1
            continue
        last = max(prior, key=lambda x: (x.end, x.row))
        b = last.role
        if t0 - last.end > ACTIVE:
            why["recipient inactive"] += 1
            continue
        own = sorted((x for x in codas if x.role == b and x.end <= t0), key=lambda x: x.start)
        if len(own) < 2 or not 0 < own[-1].start - own[-2].start <= HISTORY:
            why["recipient history short"] += 1
            continue
        inside = [x for x in codas if x.role == b and c.start < x.start < t0]
        busy = [x for x in codas if x.role == b and x.start <= t0 and
                (x.start > c.start or x.end > t0)]
        if inside:
            why["recipient already calling", c.ident] += 1
            continue
        if busy and rule == "conservative":
            # Post hoc label (review of #189): not in the plan's step 3.
            why["extra screen: active at t0 or starts at t0", c.ident] += 1
            continue
        nxt = [x.start for x in codas if x.role == b and x.start > t0]
        lat = min(nxt) - t0 if nxt else None
        since = t0 - last.end
        dur = t0 - c.start
        if since < FLOOR:
            floors["since"] += 1
        if dur < FLOOR:
            floors["duration"] += 1
        feats = [math.log10(max(since, FLOOR)),
                 math.log10(own[-1].start - own[-2].start),
                 math.log10(max(dur, FLOOR)),
                 1.0 if last.ident else 0.0]
        nrow = min((x for x in codas if x.role == b and x.start > t0),
                   key=lambda x: (x.start, x.row)).row if nxt else None
        yield dict(row=c.row, caller=c.role, recipient=b, ident=c.ident, x=feats,
                   used={c.row, last.row, own[-1].row, own[-2].row} | ({nrow} if nrow else set()),
                   lat=lat if lat is not None and lat <= HORIZON else None)


def collect(recs, tags, rule="conservative"):
    by_tag, why, floors = defaultdict(list), Counter(), Counter()
    totals = Counter()
    for (tag, rec), codas in sorted(recs.items()):
        if tag not in tags:
            continue
        totals[tag] += len(codas)
        for e in events(codas, why, floors, rule):
            e["rec"] = rec
            by_tag[tag].append(e)
    return by_tag, why, floors, totals


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        if abs(M[i][i]) < 1e-12:
            raise ValueError("singular")
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for k in range(i, n + 1):
                    M[r][k] -= f * M[i][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def design(e, full, ident=None):
    v = [1.0] + e["x"]
    if full:
        v.append(1.0 if (e["ident"] if ident is None else ident) else 0.0)
    return v


def fit(rows, full, idents=None):
    X = [design(e, full, None if idents is None else idents[id(e)]) for e in rows]
    y = [math.log10(e["y"]) for e in rows]
    k = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) for j in range(k)] for i in range(k)]
    b = [sum(r[i] * yy for r, yy in zip(X, y)) for i in range(k)]
    return solve(A, b)


def mae(beta, rows, full, idents=None):
    errs = [abs(sum(w * v for w, v in zip(beta, design(e, full, None if idents is None
                                                          else idents[id(e)])))
                - math.log10(e["y"])) for e in rows]
    return sum(errs) / len(errs)


def scored(by_tag, bound=False):
    out = {}
    for tag, evs in by_tag.items():
        rows = []
        for e in evs:
            if e["lat"] is not None:
                rows.append(dict(e, y=e["lat"]))
            elif bound:
                rows.append(dict(e, y=HORIZON))
        out[tag] = rows
    return out


def lodo(data, dates, idents=None):
    res = {}
    for d in dates:
        train = [e for t in dates if t != d for e in data[t]]
        test = data[d]
        b0, b1 = fit(train, False), fit(train, True, idents)
        res[d] = (mae(b0, test, False), mae(b1, test, True, idents), b1[-1], len(test))
    return res


def shuffled(data, dates, rng):
    idents = {}
    for d in dates:
        groups = defaultdict(list)
        for e in data[d]:
            groups[e["rec"]].append(e)
        for g in groups.values():
            labs = [e["ident"] for e in g]
            rng.shuffle(labs)
            for e, v in zip(g, labs):
                idents[id(e)] = v
    return idents


def gain(res):
    return statistics.mean(r[0] - r[1] for r in res.values())


def null(data, dates, n, seed):
    rng = random.Random(seed)
    return sorted(gain(lodo(data, dates, shuffled(data, dates, rng))) for _ in range(n))


def report_lodo(title, data, dates, nshuf, seed):
    res = lodo(data, dates)
    print(f"\n== {title}")
    print("date n baseline_MAE full_MAE gain coef_1+1+3")
    for d in dates:
        b0, b1, coef, n = res[d]
        print(d, n, f"{b0:.4f}", f"{b1:.4f}", f"{b0 - b1:+.4f}", f"{coef:+.4f}")
    g = gain(res)
    pos = sum(r[0] - r[1] > 0 for r in res.values())
    neg = sum(r[2] < 0 for r in res.values())
    print(f"date-averaged gain {g:+.4f} log10 units; positive on {pos}/{len(dates)} dates; "
          f"negative coefficient in {neg}/{len(dates)} folds")
    q = None
    if nshuf:
        sh = null(data, dates, nshuf, seed)
        q = sh[int(0.95 * nshuf) - 1]
        above = sum(s >= g for s in sh)
        print(f"shuffle 95th percentile {q:+.4f}; shuffles >= observed {above}/{nshuf}")
    return g, pos, neg, q


def describe(by_tag, why, totals, dates, label):
    print(f"\n== {label}: accounting and descriptive latencies by date")
    print("date coda_rows events scored_113 scored_other unknown_113 unknown_other "
          "median_L_113 median_L_other annotated_rate_113 annotated_rate_other")
    for d in dates:
        evs = by_tag.get(d, [])
        s = {k: [e["lat"] for e in evs if e["ident"] == k and e["lat"] is not None]
             for k in (True, False)}
        u = {k: sum(1 for e in evs if e["ident"] == k and e["lat"] is None) for k in (True, False)}

        def med(v):
            return f"{statistics.median(v):.3f}" if v else "NA"

        def rate(k):
            n = len(s[k]) + u[k]
            return f"{len(s[k]) / n:.3f}" if n else "NA"
        print(d, totals[d], len(evs), len(s[True]), len(s[False]), u[True], u[False],
              med(s[True]), med(s[False]), rate(True), rate(False))
    nev = sum(len(by_tag.get(d, [])) for d in dates)
    nrows = sum(totals[d] for d in dates)
    excl = sum(why.values())
    print("exclusions", {(" ".join(map(str, k)) if isinstance(k, tuple) else k): v
                         for k, v in sorted(why.items(), key=str)})
    print(f"reconciliation: {nrows} coda rows = {nev} events (scored + unknown) + "
          f"{excl} excluded -> {'OK' if nrows == nev + excl else 'MISMATCH'}")


def wearer_split(data, dates, disputed):
    """Descriptive only. Role 1 is the tag wearer only when its credit is undisputed."""
    print("\n== descriptive, earlier version (no screen; role 1 treated as wearer)")
    print("== median latency (s) by caller type when local role 1 is / is not the recipient")
    for w in (True, False):
        for k in (True, False):
            v = [e["y"] for d in dates for e in data[d] if (e["recipient"] == "1") == w and e["ident"] == k]
            print("role1_recipient" if w else "other_recipient", "1+1+3" if k else "other",
                  len(v), f"{statistics.median(v):.3f}" if v else "NA")
    print("\n== descriptive, post hoc: disputed role-1 credits screened across all S19A tag views")
    print("events whose trigger, recipient history or reply row is a disputed credit are removed")
    hit = Counter(d for d in dates for e in data[d] if e["used"] & disputed)
    print("scored events removed by date", {d: hit[d] for d in dates if hit[d]},
          "total", sum(hit.values()))
    for w in (True, False):
        for k in (True, False):
            v = [e["y"] for d in dates for e in data[d] if not e["used"] & disputed
                 and (e["recipient"] == "1") == w and e["ident"] == k]
            print("wearer_recipient" if w else "other_recipient", "1+1+3" if k else "other",
                  len(v), f"{statistics.median(v):.3f}" if v else "NA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=20261220)
    ap.add_argument("--details", action="store_true")
    a = ap.parse_args()

    recs, labels = load_s19a(a.root)
    all_tags = DEV + LATER + UNSCORED
    by_tag, why, floors, totals = collect(recs, set(all_tags))
    # Rows from S19A tags that the plan does not select (alternate views).
    other = Counter(t for (t, _), c in recs.items() for _ in c if t not in all_tags)
    print("S19A rows", sum(len(c) for c in recs.values()), "selected tags",
          sum(totals.values()), "alternate-view rows not used", sum(other.values()))
    print("unscored date sw103a: rows", totals["sw103a"], "labelled 1+1+3",
          sum(c.ident for (t, _), cs in recs.items() if t == "sw103a" for c in cs))
    describe(by_tag, why_for(recs, DEV), totals, DEV, "development")
    print("log floors used", dict(floors))

    data = scored(by_tag)
    n113 = sum(e["ident"] for d in DEV for e in data[d])
    nother = sum(not e["ident"] for d in DEV for e in data[d])
    print(f"\nscored development triggers: 1+1+3 {n113}, other {nother}")
    if min(n113, nother) < 20:
        print("VERDICT: evidence gap (fewer than 20 scored triggers of a class)")
        return
    g, pos, neg, q = report_lodo("primary: leave one development date out", data, DEV,
                                 a.shuffles, a.seed)
    rest = [d for d in DEV if d != DOMINANT]
    g2, _, _, q2 = report_lodo(f"dominant date {DOMINANT} removed from training and testing",
                               data, rest, a.shuffles, a.seed + 1)
    bound = scored(by_tag, bound=True)
    report_lodo("bound only: unknown outcomes placed at the 10 s horizon", bound, DEV, 0, a.seed)
    disputed, links = disputed_rows(a.root)
    print(f"\ndisputed role-1 credits (post hoc screen, all tag views): {links} links "
          f"touching {len(disputed)} rows")
    wearer_split(data, DEV, disputed)
    screened = {d: [e for e in data[d] if not e["used"] & disputed] for d in DEV}
    report_lodo("post hoc sensitivity: events touching disputed credits removed", screened, DEV,
                0, a.seed)

    ok = g > 0 and q is not None and g > q and pos >= 5 and neg >= 5 and g2 > 0 and g2 > q2
    print("\nVERDICT:", "supported" if ok else "fails", f"(a gain>0 & >q95: {g > 0 and g > q}; "
          f"b dates>=5: {pos >= 5}; c coef<0 folds>=5: {neg >= 5}; d without {DOMINANT}: {g2 > 0 and g2 > q2})")

    # Transfer to later dates, fit once on all development dates.
    train = [e for d in DEV for e in data[d]]
    b0, b1 = fit(train, False), fit(train, True)
    names = "intercept log_since_recipient_end log_recipient_interval log_caller_duration recipient_last_113"
    print("\n== exploratory after scoring: coefficients fitted on all development dates")
    print("baseline", names, " ".join(f"{v:+.4f}" for v in b0))
    print("full    ", names, "caller_113", " ".join(f"{v:+.4f}" for v in b1))
    ys = {k: [math.log10(e["y"]) for e in train if e["ident"] == k] for k in (True, False)}
    print(f"raw mean log10 latency 1+1+3 {statistics.mean(ys[True]):.4f} (n {len(ys[True])}), "
          f"other {statistics.mean(ys[False]):.4f} (n {len(ys[False])})")
    why = why_for(recs, DEV)
    for k in (True, False):
        busy = why["recipient already calling", k]
        extra = why["extra screen: active at t0 or starts at t0", k]
        ev = sum(1 for d in DEV for e in by_tag[d] if e["ident"] == k)
        print(f"after {'1+1+3' if k else 'other'}: recipient already calling (plan step 3) {busy}, "
              f"extra conservative screen {extra}, of {busy + extra + ev} "
              f"triggers that passed the recipient checks")
    print(f"\n== transfer: fit on all development dates (1+1+3 coefficient {b1[-1]:+.4f})")
    describe(by_tag, why_for(recs, LATER), totals, LATER, "later dates")
    print("date n_113 n_other baseline_MAE full_MAE gain")
    for d in LATER:
        rows = data[d]
        k1 = sum(e["ident"] for e in rows)
        k0 = len(rows) - k1
        if min(k1, k0) < 5:
            print(d, k1, k0, "not scored (fewer than 5 of a class)")
            continue
        m0, m1 = mae(b0, rows, False), mae(b1, rows, True)
        print(d, k1, k0, f"{m0:.4f}", f"{m1:.4f}", f"{m0 - m1:+.4f}")

    # S05 (2023): annotation-consistency check only. SegmentWhale numbers are
    # reconstructed from timing and row order (#159), not independent speaker
    # identities, so this is not recipient or transfer evidence.
    thr, hit, n5 = calibrate(labels)
    print(f"\n== S05 (2023) annotation-consistency check only, not recipient evidence: "
          f"ratio threshold {thr:.2f} matches "
          f"{hit}/{n5} S19A development labels")
    s05 = load_s05(a.root, thr)
    tags05 = sorted({t for t, _ in s05})
    by05, why05, fl05, tot05 = collect(s05, set(tags05))
    describe(by05, why05, tot05, tags05, "S05 recordings")
    print("log floors used", dict(fl05))
    d05 = scored(by05)
    print("recording n_113 n_other baseline_MAE full_MAE gain")
    gains = []
    for t in tags05:
        rows = d05.get(t, [])
        k1 = sum(e["ident"] for e in rows)
        k0 = len(rows) - k1
        if min(k1, k0) < 5:
            print(t, k1, k0, "not scored (fewer than 5 of a class)")
            continue
        m0, m1 = mae(b0, rows, False), mae(b1, rows, True)
        gains.append(m0 - m1)
        print(t, k1, k0, f"{m0:.4f}", f"{m1:.4f}", f"{m0 - m1:+.4f}")
    if gains:
        print(f"S05 recording-averaged gain {statistics.mean(gains):+.4f}; positive on "
              f"{sum(x > 0 for x in gains)}/{len(gains)} scored recordings")
    planned_rule(a, recs, s05, tags05)

    if a.details:
        print("\ndate rec row caller recipient ident latency")
        for d in DEV:
            for e in by_tag[d]:
                print(d, e["rec"], e["row"], e["caller"], e["recipient"], int(e["ident"]),
                      "unknown" if e["lat"] is None else f"{e['lat']:.4f}")


def planned_rule(a, recs, s05, tags05):
    """Post hoc sensitivity (review of #189): the plan's step 3 as written.

    Only a recipient coda that starts strictly inside the caller's coda excludes
    a trigger. Earlier recipient codas still active at t0 and starts exactly at
    t0 are kept. Everything else is unchanged.
    """
    print("\n== post hoc sensitivity: planned rule (exclude only starts strictly inside the caller's coda)")
    by_tag, _, floors, totals = collect(recs, set(DEV + LATER), "plan")
    describe(by_tag, why_for(recs, DEV, "plan"), totals, DEV, "development, planned rule")
    print("log floors used", dict(floors))
    data = scored(by_tag)
    n113 = sum(e["ident"] for d in DEV for e in data[d])
    print(f"scored development triggers: 1+1+3 {n113}, "
          f"other {sum(not e['ident'] for d in DEV for e in data[d])}")
    g, pos, neg, q = report_lodo("planned rule: leave one development date out", data, DEV,
                                 a.shuffles, a.seed)
    rest = [d for d in DEV if d != DOMINANT]
    g2, _, _, q2 = report_lodo(f"planned rule: {DOMINANT} removed", data, rest,
                               a.shuffles, a.seed + 1)
    report_lodo("planned rule, bound only: unknowns at 10 s", scored(by_tag, bound=True), DEV,
                0, a.seed)
    ok = g > 0 and q is not None and g > q and pos >= 5 and neg >= 5 and g2 > 0 and g2 > q2
    print("planned-rule criteria:", "supported" if ok else "fails",
          f"(a {g > 0 and q is not None and g > q}; b {pos >= 5}; c {neg >= 5}; d {g2 > 0 and g2 > q2})")
    train = [e for d in DEV for e in data[d]]
    b0, b1 = fit(train, False), fit(train, True)
    print(f"planned rule, transfer (development-fit 1+1+3 coefficient {b1[-1]:+.4f})")
    describe(by_tag, why_for(recs, LATER, "plan"), totals, LATER, "later dates, planned rule")
    for d in LATER:
        rows = data[d]
        k1 = sum(e["ident"] for e in rows)
        if min(k1, len(rows) - k1) < 5:
            print(d, k1, len(rows) - k1, "not scored (fewer than 5 of a class)")
            continue
        m0, m1 = mae(b0, rows, False), mae(b1, rows, True)
        print(d, k1, len(rows) - k1, f"{m0:.4f}", f"{m1:.4f}", f"{m0 - m1:+.4f}")
    by05, why05, _, tot05 = collect(s05, set(tags05), "plan")
    describe(by05, why05, tot05, tags05, "S05 recordings, planned rule (annotation check only)")
    d05 = scored(by05)
    gains = []
    for t in tags05:
        rows = d05.get(t, [])
        k1 = sum(e["ident"] for e in rows)
        if min(k1, len(rows) - k1) >= 5:
            gains.append(mae(b0, rows, False) - mae(b1, rows, True))
    print(f"S05 planned rule: recording-averaged gain {statistics.mean(gains):+.4f}; positive on "
          f"{sum(x > 0 for x in gains)}/{len(gains)} scored recordings")


def why_for(recs, tags, rule="conservative"):
    why, floors = Counter(), Counter()
    for (tag, _), codas in recs.items():
        if tag in tags:
            for _ in events(codas, why, floors, rule):
                pass
    return why


if __name__ == "__main__":
    main()
