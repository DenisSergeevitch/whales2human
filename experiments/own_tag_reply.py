"""Usage: python3 -I experiments/own_tag_reply.py DATA_DIR (--test | --step1 | --dev | --f04 | --diagnostics) [--hour] [--review]

Run of T-208's frozen plan (own-tag-reply-plan.md, @ifgolubev, commit 21ad6b8) as read in own-tag-reply-run.md:
does a tagged whale hold back its next coda after a call from another tagged whale reaches it? Step 1 ties the
two tag clocks by two-way travel time; step 2 scores the listener's starts against shifted clocks. DATA_DIR holds
S19A/, S01/ and S06/ files listed in own-tag-reply-run.sha256. Requires NumPy and SciPy (only to read the S06
.mat files); otherwise the standard library. Nothing is written.
"""

import argparse
import csv
import hashlib
import math
import random
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

SPEED = 1536.0
DEV = [("2014-04-16", "sw106a", "sw106b"), ("2014-04-24", "sw114a", "sw114b"), ("2014-04-29", "sw119a", "sw119b"),
       ("2015-03-19", "sw078a", "sw078b"), ("2015-03-19", "sw078a", "sw078c"), ("2015-03-19", "sw078b", "sw078c"),
       ("2015-03-31", "sw090a", "sw090b")]
F04 = [("2015-04-01", "sw091a", "sw091b"), ("2015-04-10", "sw100a", "sw100b"), ("2016-05-12", "sw133a", "sw133b")]
S06 = {"sw106a": "sw14_106aprh10.mat", "sw106b": "sw14_106bprh10.mat", "sw114a": "sw14_114aprh10.mat",
       "sw114b": "sw14_114bprh10.mat", "sw119a": "sw14_119aprh10.mat", "sw119b": "sw14_119bprh10.mat",
       "sw078a": "sw15_078aprh10.mat", "sw078b": "sw15_078bprh10.mat", "sw078c": "sw15_078cprh10.mat",
       "sw090a": "sw15_090aprh10.mat", "sw090b": "sw15_090bprh10.mat", "sw091a": "sw15_091aprh10.mat",
       "sw091b": "sw15_091bprh10.mat", "sw100a": "sw15_100aprh10.mat", "sw100b": "sw15_100bprh10.mat"}
WINDOWS = ((0.0, 0.25, True), (0.25, 2.0, False), (2.0, 5.0, False))   # (lo, hi, closed at lo)
SHIFTS1 = [s for k in range(8, 21) for s in (-k, k)]
SHIFTS2 = [s for k in range(101) for s in (-(5 + 0.25 * k), 5 + 0.25 * k)]
SEED, BOOT = 20261220, 2000


# ---------------------------------------------------------------- inputs

def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check_inputs(data):
    entries = (Path(__file__).with_name("own-tag-reply-run.sha256")).read_text().split()
    for digest, name in zip(entries[0::2], entries[1::2]):
        if sha256(data / name) != digest:
            raise SystemExit(f"SHA-256 mismatch for {name}")


def seconds(hms):
    h, m, s = (int(x) for x in hms.split(":"))
    return 3600 * h + 60 * m + s


def load_s19a(data):
    """{tag: [row]} with row = dict(id, start, n, gaps (None if incomplete), stored, focal, rec, tagon, end)."""
    tags = defaultdict(list)
    with (data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv").open(newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            n = int(float(r["nClicks"]))
            stored = []
            for k in range(1, min(n - 1, 40) + 1):
                v = (r.get(f"ICI{k}") or "").strip()
                if not v:
                    break
                x = float(v)
                if x <= 0:
                    break
                stored.append(x)
            complete = n <= 41 and len(stored) == n - 1
            fv = (r["Focal"] or "").strip()
            focal = None if fv == "" else int(float(fv))
            start = float(r["TsTo"])
            tags[r["Tag"]].append(dict(id=line, start=start, n=n, gaps=stored if complete else None,
                                       stored=stored, focal=focal, rec=r["REC"], tagon=(r["TagOnTime"] or "").strip(),
                                       end=start + sum(stored)))
    for rows in tags.values():
        rows.sort(key=lambda r: (r["start"], r["id"]))
    return tags


def load_depth(data, tag):
    import scipy.io as sio
    d = sio.loadmat(str(data / "S06" / S06[tag]), variable_names=["p", "fs"])
    return d["p"].ravel(), float(d["fs"].ravel()[0])


# ---------------------------------------------------------------- step 1

def median(v):
    v = sorted(v)
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def theil_sen(t, o):
    slopes = [(o[j] - o[i]) / (t[j] - t[i]) for i in range(len(t)) for j in range(i + 1, len(t)) if t[j] != t[i]]
    b = median(slopes)
    return median([oi - b * ti for ti, oi in zip(t, o)]), b


def label(a, b):
    fa, fb = a["focal"], b["focal"]
    if fa is None or fb is None:
        return "unknown"
    return {(1, 0): "A", (0, 1): "B", (0, 0): "third", (1, 1): "conflict"}[(fa, fb)]


def build_pair(rows_a, rows_b, depth_a=None, depth_b=None, hour=False):
    """Step 1 for one pair. Returns a dict with the instrument, or with 'failed' naming why it was not built.
    hour (Amendment A, after step 1, before any reply timing): the nominal may be off by k * 3600 s, k in
    {-1, 0, +1}; the k with the most candidates wins, ties preferring 0, then -1."""
    out = dict()
    ta = {r["tagon"] for r in rows_a} - {""}
    tb = {r["tagon"] for r in rows_b} - {""}
    if len(ta) != 1 or len(tb) != 1:
        out["failed"] = "no TagOnTime"
        return out
    base = seconds(ta.pop()) - seconds(tb.pop())
    by_n = defaultdict(list)
    for b in rows_b:
        if b["gaps"] is not None and b["n"] >= 4:
            by_n[b["n"]].append(b)

    def candidates(nominal):
        found = []
        for a in rows_a:
            if a["gaps"] is None or a["n"] < 4:
                continue
            for b in by_n.get(a["n"], ()):
                v = (b["start"] - a["start"]) - nominal
                if abs(v) <= 60 and all(abs(x - y) <= 0.001 for x, y in zip(a["gaps"], b["gaps"])):
                    found.append((v, a, b))
        return found
    k_hour = 0
    cands = candidates(base)
    if hour:
        for k in (-1, 1):
            alt = candidates(base + 3600 * k)
            if len(alt) > len(cands):
                k_hour, cands = k, alt
    nominal = base + 3600 * k_hour
    out.update(nominal=nominal, k_hour=k_hour)
    out["candidates"] = len(cands)
    if not cands:
        out["failed"] = "no candidates"
        return out
    vs = sorted(v for v, _, _ in cands)
    best, v0 = -1, None
    for v in vs:
        k = bisect_right(vs, v + 3) - bisect_left(vs, v)
        if k > best:
            best, v0 = k, v
    inwin = [(v, a, b) for v, a, b in cands if v0 <= v <= v0 + 3]
    ca, cb = Counter(a["id"] for _, a, _ in inwin), Counter(b["id"] for _, _, b in inwin)
    matches = [(a, b, label(a, b)) for _, a, b in inwin if ca[a["id"]] == 1 and cb[b["id"]] == 1]
    matches.sort(key=lambda m: m[0]["start"])
    out.update(window=(v0, v0 + 3), in_window=len(inwin), matches=matches,
               labels=Counter(lab for _, _, lab in matches))
    if len(matches) < 5:
        out["failed"] = "fewer than five matches"
        return out
    src_a = [m for m in matches if m[2] == "A"]
    src_b = [m for m in matches if m[2] == "B"]
    pairs = set()
    for xs, ys, flip in ((src_a, src_b, False), (src_b, src_a, True)):
        for x in xs:
            best_y, best_d = None, None
            for y in ys:
                d = abs(x[0]["start"] - y[0]["start"])
                if d <= 10 and (best_d is None or d < best_d or (d == best_d and y[0]["start"] < best_y[0]["start"])):
                    best_y, best_d = y, d
            if best_y is not None:
                pa, pb = (best_y, x) if flip else (x, best_y)
                pairs.add((pa[0]["id"], pb[0]["id"]))
    idx = {m[0]["id"]: m for m in matches}
    anchors = []
    for ia, ib in sorted(pairs):
        ma, mb = idx[ia], idx[ib]
        da = ma[1]["start"] - ma[0]["start"]
        db = mb[1]["start"] - mb[0]["start"]
        anchors.append(dict(time=(ma[0]["start"] + mb[0]["start"]) / 2, offset=(da + db) / 2, travel=(da - db) / 2,
                            rec=ma[0]["rec"] if ma[0]["rec"] == mb[0]["rec"] else None))
    anchors.sort(key=lambda x: x["time"])
    out["anchors"] = anchors
    if len(anchors) < 10:
        out["failed"] = "fewer than ten anchors"
        return out
    a0, b0 = theil_sen([x["time"] for x in anchors], [x["offset"] for x in anchors])
    out["clock"] = (a0, b0)
    for x in anchors:
        x["resid"] = x["offset"] - (a0 + b0 * x["time"])
    # per-file steps (readings 8 and 21): same-REC anchors only, files ordered by their first mark on A's tag
    spans_a = rec_spans(rows_a)
    out["spans_a"] = spans_a
    per = defaultdict(list)
    for x in anchors:
        if x["rec"] is not None:
            per[x["rec"]].append(x)
    files = sorted((kv for kv in per.items() if len(kv[1]) >= 3), key=lambda kv: (spans_a[kv[0]][0], kv[0]))
    meds = [(rec, median([x["resid"] for x in xs]), len(xs)) for rec, xs in files]
    steps = [(meds[k][0], meds[k + 1][0], meds[k + 1][1] - meds[k][1]) for k in range(len(meds) - 1)
             if abs(meds[k + 1][1] - meds[k][1]) > 0.002]
    out.update(file_medians=meds, steps=steps)
    file_clock = {}
    if steps:
        for rec, xs in per.items():
            if len(xs) >= 10:
                file_clock[rec] = theil_sen([x["time"] for x in xs], [x["offset"] for x in xs])
    out["file_clock"] = file_clock

    def clock_at(t):
        for rec, (s0, s1) in spans_a.items():
            if rec in file_clock and s0 <= t <= s1:
                return file_clock[rec]
        return a0, b0
    out["clock_at"] = clock_at
    fixes = []
    for a, b, lab in matches:
        if lab not in ("A", "B"):
            continue
        ca_, cb_ = clock_at(a["start"])
        off = ca_ + cb_ * a["start"]
        d = b["start"] - a["start"]
        tr = d - off if lab == "A" else off - d
        fixes.append(dict(time=a["start"], travel=tr, dist=tr * SPEED, a=a, b=b, lab=lab))
    out["fixes"] = fixes
    order = sum(x["travel"] > -0.0005 for x in anchors) / len(anchors)
    out["order"] = order
    checked = passed = unchecked = 0
    if depth_a is not None and depth_b is not None:
        (pa, fsa), (pb, fsb) = depth_a, depth_b
        for f in fixes:
            ia, ib = math.floor(fsa * f["a"]["start"]), math.floor(fsb * f["b"]["start"])
            if not (0 <= ia < len(pa) and 0 <= ib < len(pb)):
                unchecked += 1
                continue
            checked += 1
            dz = abs(float(pa[ia]) - float(pb[ib]))
            passed += f["dist"] >= dz - 5 - 0.02 * f["dist"]
    out.update(depth_checked=checked, depth_passed=passed, depth_unchecked=unchecked)
    depth_ok = checked > 0 and passed / checked >= 0.95
    out["order_ok"], out["depth_ok"] = order >= 0.90, depth_ok
    if not out["order_ok"] or not depth_ok:
        out["failed"] = "order check" if not out["order_ok"] else "depth check"
    return out


def rec_spans(rows):
    spans = {}
    for r in rows:
        s0, s1 = spans.get(r["rec"], (r["start"], r["end"]))
        spans[r["rec"]] = (min(s0, r["start"]), max(s1, r["end"]))
    return spans


def table_agreement(tags, s01_path, scored):
    by = defaultdict(list)
    with s01_path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            by[(r["REC"], int(float(r["nClicks"])))].append(r)
    paired = agree = 0
    bad = []
    for tag in scored:
        for row in tags[tag]:
            cand = by.get((row["rec"], row["n"]), [])
            best = min(cand, key=lambda r: abs(float(r["TsTo"]) - row["start"]), default=None)
            if best is None or abs(float(best["TsTo"]) - row["start"]) > 1:
                continue
            paired += 1
            g1 = float(best.get("ICI1") or 0)
            ok = abs(float(best["TsTo"]) - row["start"]) <= 0.001 and (
                not row["stored"] or abs(g1 - row["stored"][0]) <= 0.001)
            agree += ok
            if not ok:
                bad.append((tag, row["id"]))
    return paired, agree, bad


# ---------------------------------------------------------------- step 2

def travel_at(fixes, t):
    ts = [f["time"] for f in fixes]
    k = bisect_right(ts, t)
    lo, hi = (fixes[k - 1] if k else None), (fixes[k] if k < len(fixes) else None)
    if lo is not None and hi is not None and hi["time"] - lo["time"] <= 120:
        if hi["time"] == lo["time"]:
            return lo["travel"]
        w = (t - lo["time"]) / (hi["time"] - lo["time"])
        return lo["travel"] + w * (hi["travel"] - lo["travel"])
    near = [f for f in (lo, hi) if f is not None and abs(f["time"] - t) <= 120]
    if not near:
        return None
    return min(near, key=lambda f: (abs(f["time"] - t), f["time"]))["travel"]


class Listener:
    def __init__(self, rows):
        self.starts = sorted(r["start"] for r in rows if r["focal"] == 1)
        self.codas = sorted((r["start"], r["end"]) for r in rows if r["focal"] == 1)
        self.spans = sorted(rec_spans(rows).values())

    def span_of(self, a):
        for s0, s1 in self.spans:
            if s0 <= a and a + 5 <= s1:
                return s0, s1
        return None

    def window(self, a, k):
        lo, hi, closed = WINDOWS[k]
        x0, x1 = a + lo, a + hi
        i = bisect_left(self.starts, x0) if closed else bisect_right(self.starts, x0)
        return 1 if i < len(self.starts) and self.starts[i] <= x1 else 0

    def u(self, t):
        i = bisect_right(self.starts, t)
        if i == 0 or t - self.starts[i - 1] > 30:
            return None
        return t - self.starts[i - 1]

    def overlapped(self, a):
        return any(s <= a <= e for s, e in self.codas)


def score_call(L, a):
    """(eligible1, obs, exp1, eligible2, exp2) for arrival a on the listener's clock."""
    span = L.span_of(a)
    if span is None:
        return None
    s0, s1 = span
    obs = [L.window(a, k) for k in range(3)]
    ok1 = [s for s in SHIFTS1 if s0 <= a + s and a + s + 5 <= s1]
    u0 = L.u(a)
    ok2 = []
    for s in SHIFTS2:
        if s0 <= a + s and a + s + 5 <= s1:
            us = L.u(a + s)
            if (u0 is None and us is None) or (u0 is not None and us is not None and abs(us - u0) <= 0.5):
                ok2.append(s)
    e1 = [sum(L.window(a + s, k) for s in ok1) / len(ok1) for k in range(3)] if len(ok1) >= 8 else None
    e2 = [sum(L.window(a + s, k) for s in ok2) / len(ok2) for k in range(3)] if len(ok2) >= 5 else None
    return dict(obs=obs, e1=e1, e2=e2, n1=len(ok1), n2=len(ok2))


def calls_for(pair, tags, x_is_a, view):
    """Scored calls of one direction: list of dict(date, direction, time_a, arrival, travel, res, matched, emission)."""
    A, B = pair["A"], pair["B"]
    a0, b0 = pair["clock"]
    X, Y = (A, B) if x_is_a else (B, A)
    L = Listener(tags[Y])
    matched_ids = {(m[0] if x_is_a else m[1])["id"] for m in pair["matches"]}     # any unique match (reading 24)
    conflict_ids = {(m[0] if x_is_a else m[1])["id"] for m in pair["matches"] if m[2] == "conflict"}
    out = []
    if view == "own":
        for c in tags[X]:
            if c["focal"] != 1:
                continue
            if x_is_a:
                t_a = c["start"]
            else:
                ca, cb = a0, b0
                t_a = (c["start"] - ca) / (1 + cb)
                ca, cb = pair["clock_at"](t_a)
                t_a = (c["start"] - ca) / (1 + cb)
            tr = travel_at(pair["fixes"], t_a)
            if tr is None:
                continue
            ca, cb = pair["clock_at"](t_a)
            emission = t_a + ca + cb * t_a if x_is_a else t_a
            arrival = emission + tr
            res = score_call(L, arrival)
            if res is None:
                continue
            out.append(dict(date=pair["date"], direction=f"{X}->{Y}", time_a=t_a, arrival=arrival, travel=tr, res=res,
                            matched=c["id"] in matched_ids, overlapped=L.overlapped(arrival), emission=emission,
                            conflict=c["id"] in conflict_ids, L=L))
    else:
        lab = "A" if x_is_a else "B"
        for a, b, l in pair["matches"]:
            if l != lab:
                continue
            copy = b if x_is_a else a
            res = score_call(L, copy["start"])
            if res is None:
                continue
            if x_is_a:
                t_a = a["start"]
            else:
                ca, cb = pair["clock_at"]((b["start"] - pair["clock"][0]) / (1 + pair["clock"][1]))
                t_a = (b["start"] - ca) / (1 + cb)
            out.append(dict(date=pair["date"], direction=f"{X}->{Y}", time_a=t_a, arrival=copy["start"],
                            travel=None, res=res, matched=True, overlapped=L.overlapped(copy["start"]),
                            emission=None, conflict=False, L=L))
    return out


def oe(calls, comp, k):
    key = "e1" if comp == 1 else "e2"
    sel = [c for c in calls if c["res"][key] is not None]
    O = sum(c["res"]["obs"][k] for c in sel)
    E = sum(c["res"][key][k] for c in sel)
    return O, E, (O / E if E > 0 else float("nan")), len(sel)


def exchanges(calls, comp):
    key = "e1" if comp == 1 else "e2"
    by = defaultdict(list)
    for c in calls:
        if c["res"][key] is not None:
            by[(c["date"], c["pair"])].append(c)
    out = []
    for k in sorted(by):
        cs = sorted(by[k], key=lambda c: c["time_a"])
        cur = [cs[0]]
        for c in cs[1:]:
            if c["time_a"] - cur[-1]["time_a"] > 60:
                out.append(cur)
                cur = []
            cur.append(c)
        out.append(cur)
    return out


def boot(calls, comp, k, stat=None):
    """Exchange bootstrap (readings 17, 22, 23): (low, high, undefined draws); low and high are None if any draw
    is undefined or there are no exchanges."""
    ex = exchanges(calls, comp)
    if not ex:
        return None, None, BOOT
    rng = random.Random(SEED)
    key = "e1" if comp == 1 else "e2"
    vals, bad = [], 0
    for _ in range(BOOT):
        pick = [ex[rng.randrange(len(ex))] for _ in ex]
        if stat is None:
            O = sum(c["res"]["obs"][k] for e in pick for c in e)
            E = sum(c["res"][key][k] for e in pick for c in e)
            v = O / E if E > 0 else None
        else:
            v = stat([c for e in pick for c in e])
        if v is None or v != v:
            bad += 1
        else:
            vals.append(v)
    if bad:
        return None, None, bad
    vals.sort()
    return vals[50], vals[1949], 0


def masking_stat(calls):
    ov = [c for c in calls if c["overlapped"]]
    no = [c for c in calls if not c["overlapped"]]
    if not ov or not no:
        return float("nan")
    return sum(c["matched"] for c in no) / len(no) - sum(c["matched"] for c in ov) / len(ov)


def poisson_tail(o, e):
    """P(X >= o) for X ~ Poisson(e)."""
    if o <= 0:
        return 1.0
    term, cdf = math.exp(-e), 0.0
    for i in range(o):
        cdf += term
        term *= e / (i + 1)
    return max(0.0, 1.0 - cdf)


# ---------------------------------------------------------------- reporting

def step1(data, tags, plan, hour=False):
    built = []
    for date, A, B in plan:
        da = load_depth(data, A) if A in S06 else None
        db = load_depth(data, B) if B in S06 else None
        p = build_pair(tags[A], tags[B], da, db, hour=hour)
        p.update(date=date, A=A, B=B, pair=f"{A}/{B}")
        print(f"== {date} {A}/{B}: rows {len(tags[A])}/{len(tags[B])}")
        if "nominal" in p:
            print(f"   nominal Delta (TagOn A - TagOn B{' + k * 3600 s' if hour else ''}) {p['nominal']} s"
                  f"{' (k ' + str(p['k_hour']) + ')' if hour else ''}; candidates {p.get('candidates', 0)}")
        if "window" in p:
            print(f"   window {p['window'][0]:.6f} to {p['window'][1]:.6f} s; in window {p['in_window']}; matches "
                  f"{len(p['matches'])}: " + ", ".join(f"{k} {v}" for k, v in sorted(p['labels'].items())))
        if "anchors" in p:
            print(f"   anchors {len(p['anchors'])}")
        if "clock" in p:
            a0, b0 = p["clock"]
            rs = [x["resid"] for x in p["anchors"]]
            print(f"   clock offset = {a0:.6f} + {b0:.9f} t; residual median |r| {median([abs(r) for r in rs]) * 1000:.3f} ms, "
                  f"max |r| {max(abs(r) for r in rs) * 1000:.3f} ms")
            print("   file medians (ms): " + ", ".join(f"{rec} {m * 1000:.3f} (n {n})" for rec, m, n in p["file_medians"]))
            print(f"   per-file steps > 2 ms: {len(p['steps'])}" + ("" if not p["steps"] else " -> " + ", ".join(
                f"{r0}->{r1} {d * 1000:.3f} ms" for r0, r1, d in p["steps"])) + f"; per-file clocks fitted: {len(p['file_clock'])}")
            tr = sorted(x["travel"] for x in p["anchors"])
            print(f"   order check: {p['order']:.6f} of anchors with travel > -0.5 ms -> {'pass' if p['order_ok'] else 'FAIL'}; "
                  f"anchor travel median {median(tr) * 1000:.3f} ms")
            ds = sorted(f["dist"] for f in p["fixes"])
            print(f"   distance fixes {len(ds)}: median {median(ds):.3f} m, min {ds[0]:.3f}, max {ds[-1]:.3f}")
            print(f"   depth check: {p['depth_passed']} of {p['depth_checked']} checked fixes pass "
                  f"({(p['depth_passed'] / p['depth_checked']) if p['depth_checked'] else float('nan'):.6f}); unchecked "
                  f"{p['depth_unchecked']} -> {'pass' if p['depth_ok'] else 'FAIL'}")
        print(f"   STATUS: {'built' if 'failed' not in p else 'not built (' + p['failed'] + ')'}")
        built.append(p)
    scored = sorted({t for p in built if "failed" not in p for t in (p["A"], p["B"])})
    paired, agree, bad = table_agreement(tags, data / "S01" / "sperm-whale-dialogues.csv", scored)
    print(f"table agreement on scored tags {scored}: {agree} of {paired} paired rows within 1 ms on start and first gap; "
          f"exceptions {len(bad)}" + ("" if not bad else ": " + ", ".join(f"{t}:{i}" for t, i in bad[:20])))
    return built


def diagnostics(data, tags):
    """Added after the F04 test, following a review before merging. Prints the step-1 facts the result page uses beyond --step1: an offset scan of every pair, the anchor travel
    times, depth differences and third-whale bound on built pairs, and the rows left unpaired by the table check."""
    print("-- offset scan: rows with the same click count (>= 4) and every gap within 1 ms, at any offset")
    for date, A, B in DEV + F04:
        by_n = defaultdict(list)
        for b in tags[B]:
            if b["gaps"] is not None and b["n"] >= 4:
                by_n[b["n"]].append(b)
        vs = sorted(b["start"] - a["start"] for a in tags[A] if a["gaps"] is not None and a["n"] >= 4
                    for b in by_n.get(a["n"], ()) if all(abs(x - y) <= 0.001 for x, y in zip(a["gaps"], b["gaps"])))
        ta, tb = ({r["tagon"] for r in tags[t]} - {""} for t in (A, B))
        base = seconds(ta.pop()) - seconds(tb.pop()) if len(ta) == len(tb) == 1 else None
        if not vs:
            print(f"   {A}/{B}: 0 pairs")
            continue
        k, v0 = max((bisect_right(vs, v + 3) - bisect_left(vs, v), -v) for v in vs)
        where = f"{-v0 - base:.3f} s from the TagOnTime nominal" if base is not None else f"at {-v0:.3f} s (no TagOnTime)"
        print(f"   {A}/{B}: {len(vs)} pairs; densest 3 s window holds {k}, starting {where}")
    for p in (q for q in step1(data, tags, F04) if "failed" not in q):
        tr = sorted(x["travel"] * 1000 for x in p["anchors"])
        print(f"-- {p['pair']}: anchor travel times (ms) " + " ".join(f"{t:.2f}" for t in tr))
        (pa, fsa), (pb, fsb) = load_depth(data, p["A"]), load_depth(data, p["B"])
        dz = sorted(abs(float(pa[math.floor(fsa * f["a"]["start"])]) - float(pb[math.floor(fsb * f["b"]["start"])]))
                    for f in p["fixes"])
        print(f"   depth difference at the {len(dz)} fixes: median {median(dz):.3f} m, max {dz[-1]:.3f} m")
        bad = checked = 0
        for a, b, lab in p["matches"]:
            if lab != "third":
                continue
            tr_at = travel_at(p["fixes"], a["start"])
            if tr_at is None:
                continue
            ca, cb = p["clock_at"](a["start"])
            checked += 1
            bad += abs(b["start"] - a["start"] - (ca + cb * a["start"])) > tr_at
        print(f"   third-whale matches outside the travel bound: {bad} of {checked}")
        by = defaultdict(list)
        with (data / "S01" / "sperm-whale-dialogues.csv").open(newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                by[(r["REC"], int(float(r["nClicks"])))].append(float(r["TsTo"]))
        for tag in (p["A"], p["B"]):
            lone = [r for r in tags[tag] if min((abs(t - r["start"]) for t in by.get((r["rec"], r["n"]), ())),
                                                default=math.inf) > 1]
            print(f"   table check {tag}: {len(tags[tag]) - len(lone)} of {len(tags[tag])} rows paired; unpaired: "
                  + (", ".join(f"{r['rec']} TsTo {r['start']:.4f} nClicks {r['n']}" for r in lone) or "none"))


def step2(data, tags, plan, label, hour=False, review=False):
    built = [p for p in step1(data, tags, plan, hour) if "failed" not in p]
    print(f"######## {label}: reply test on {len(built)} built pairs")
    if not built:
        if label == "development":
            print("VERDICT: failed instrument (no development pair passed step 1)")
        return
    if review:   # asked in the maintainer's review of #208; run here after the F04 test, never in the verdict
        tags = dict(tags)
        for p in built:
            err = []
            for i, x in enumerate(p["anchors"]):
                rest = p["anchors"][:i] + p["anchors"][i + 1:]
                a0, b0 = theil_sen([y["time"] for y in rest], [y["offset"] for y in rest])
                err.append(abs(x["offset"] - (a0 + b0 * x["time"])) * 1000)
            print(f"-- review {p['pair']}: held-out anchor error (ms) median {median(err):.3f}, max {max(err):.3f} "
                  f"(n {len(err)})")
            for side, tag in ((0, p["A"]), (1, p["B"])):
                ids = {m[side]["id"] for m in p["matches"] if m[2] == "conflict"}
                tags[tag] = [dict(r, focal=0) if r["id"] in ids else r for r in tags[tag]]
                print(f"-- review {p['pair']}: {len(ids)} conflict copies on {tag} left out of its calls and starts")
    views = {}
    for view in ("own", "single"):
        calls = []
        for p in built:
            for x_is_a in (True, False):
                for c in calls_for(p, tags, x_is_a, view):
                    c["pair"] = p["pair"]
                    calls.append(c)
        views[view] = calls
        if view == "own":
            n_conf = sum(c["conflict"] for c in calls if c["res"]["e2"] is not None)
            n_el = sum(c["res"]["e2"] is not None for c in calls)
            extra = f"; conflict calls among the {n_el} comparison-2-eligible calls {n_conf}"
        else:
            extra = ""
        print(f"== view: {'own tags' if view == 'own' else 'single tag (copies on the listener tag)'}; scored calls "
              f"{len(calls)}{extra}")
        for comp in (2, 1):
            for k in range(3):
                O, E, r, n = oe(calls, comp, k)
                lab = ("0-0.25 s", "0.25-2 s", "2-5 s")[k]
                print(f"   comparison {comp}, {lab}: calls {n}, O {O}, E {E:.6f}, O/E {r:.6f} "
                      f"(exchange bootstrap {fmt(boot(calls, comp, k))})")
        for comp in (2, 1):
            dates = sorted({c["date"] for c in calls})
            per = []
            for d in dates:
                O, E, r, n = oe([c for c in calls if c["date"] == d], comp, 1)
                per.append(f"{d} O {O} E {E:.6f} O/E {r:.6f}")
            print(f"   comparison {comp}, 0.25-2 s by date: " + "; ".join(per))
            dirs = sorted({c["direction"] for c in calls})
            print(f"   comparison {comp}, 0.25-2 s by direction: " + "; ".join(
                f"{dr} O {oe([c for c in calls if c['direction'] == dr], comp, 1)[0]} E "
                f"{oe([c for c in calls if c['direction'] == dr], comp, 1)[1]:.6f}" for dr in dirs))
            print(f"   comparison {comp}, 0.25-2 s leaving one date out: " + "; ".join(
                f"without {d} {oe([c for c in calls if c['date'] != d], comp, 1)[2]:.6f}" for d in dates))
    own = views["own"]
    O, E, r, n = oe(own, 2, 1)
    lo, hi, bad = boot(own, 2, 1)
    dates = sorted({c["date"] for c in own})
    per = {d: oe([c for c in own if c["date"] == d], 2, 1) for d in dates}
    big = [d for d in dates if per[d][1] >= 5]
    if label == "development":
        if E < 15 or len(big) < 2:
            verdict = "no verdict, too few cases"
        elif hi is not None and hi < 1 and all(per[d][2] < 1 for d in big):
            verdict = "hold back supported on these pairs"
        elif r >= 1 or (lo is not None and lo > 0.61):
            verdict = "hold back fails on these pairs"
        else:
            verdict = "inconclusive"
        print(f"PRIMARY (own tags, comparison 2, 0.25-2 s, development): O {O}, E {E:.6f}, O/E {r:.6f} "
              f"({fmt((lo, hi, bad))}); dates with E >= 5: {big}")
        print(f"VERDICT: {verdict}")
    sel = [c for c in own if c["res"]["e2"] is not None]
    ms = masking_stat(sel)
    mlo, mhi, mbad = boot(sel, 2, 1, stat=masking_stat)
    nov = [c for c in sel if c["overlapped"]]
    nno = [c for c in sel if not c["overlapped"]]
    print(f"-- missed marks: share with a copy on the listener tag, overlapped {sum(c['matched'] for c in nov)}/{len(nov)}, "
          f"not overlapped {sum(c['matched'] for c in nno)}/{len(nno)}; difference {ms:.6f} ({fmt((mlo, mhi, mbad))}) -> "
          f"masking {'present' if ms == ms and ms >= 0.15 and mlo is not None and mlo > 0 else 'not shown'}")
    either = [c for c in own if c["res"]["e1"] is not None or c["res"]["e2"] is not None]
    if either:
        trs = sorted(c["travel"] for c in either)
        print(f"-- distance: own-tag calls eligible in either comparison {len(trs)}, travel median "
              f"{median(trs) * 1000:.3f} ms, share > 100 ms {sum(t > 0.1 for t in trs) / len(trs):.6f}")
        for d in sorted({c["date"] for c in either}):
            ds = sorted(c["travel"] * SPEED for c in either if c["date"] == d)
            print(f"   {d}: distance median {median(ds):.3f} m, range {ds[0]:.3f} to {ds[-1]:.3f} (n {len(ds)})")
    blind_o = blind_e = 0.0
    for c in [c for c in own if c["res"]["e1"] is not None]:
        L, a, em = c["L"], c["arrival"], c["emission"]
        blind_o += sum(1 for s in L.starts if em < s <= a)
        span = L.span_of(a)
        ok = [s for s in SHIFTS1 if span[0] <= a + s and a + s + 5 <= span[1]]
        blind_e += sum(sum(1 for t in L.starts if em + s < t <= a + s) for s in ok) / len(ok)
    print(f"-- mutually blind starts: O {int(blind_o)}, E {blind_e:.6f}, Poisson tail {poisson_tail(int(blind_o), blind_e):.6f}")
    if sel:
        med = median([c["travel"] for c in sel])
        near = [c for c in sel if c["travel"] < med]
        far = [c for c in sel if c["travel"] > med]
        print(f"-- near/far (comparison 2, 0.25-2 s; median travel {med * 1000:.3f} ms, calls at the median left out): "
              f"near O/E {oe(near, 2, 1)[2]:.6f} (n {len(near)}), far O/E {oe(far, 2, 1)[2]:.6f} (n {len(far)})")


def fmt(b):
    lo, hi, bad = b
    return f"{lo:.6f} to {hi:.6f}" if lo is not None else f"withheld, {bad} undefined draws"


# ---------------------------------------------------------------- self-test

def self_test():
    rng = random.Random(1)
    rows_a, rows_b = [], []
    off0, drift = 1000.0, 2e-6

    def row(i, start, focal, gaps, tagon):
        return dict(id=i, start=start, n=len(gaps) + 1, gaps=gaps, stored=gaps, focal=focal, rec="r1", tagon=tagon,
                    end=start + sum(gaps))
    t, i = 100.0, 0
    for k in range(60):
        t += rng.uniform(5, 15)
        gaps = [round(rng.uniform(0.1, 0.4), 4) for _ in range(4)]
        travel = 0.01 + 0.00001 * k
        src = k % 2
        if src == 0:                                     # A calls: on A at t, on B at t + off(t) + travel
            ta, tb = t, t + off0 + drift * t + travel
        else:                                            # B calls: on B at t + off(t), heard on A at t + travel
            ta, tb = t + travel, t + off0 + drift * t
        i += 1
        rows_a.append(row(i, ta, 1 if src == 0 else 0, gaps, "00:16:40"))
        rows_b.append(row(10000 + i, tb, 0 if src == 0 else 1, gaps, "00:00:00"))
    p = build_pair(rows_a, rows_b)
    assert p.get("failed") in (None, "depth check"), p.get("failed")
    a0, b0 = p["clock"]
    assert abs(a0 - off0) < 0.002 and abs(b0 - drift) < 1e-6, (a0, b0)
    assert all(abs(f["travel"] - (0.01 + 0.00001 * k)) < 0.003 for k, f in enumerate(p["fixes"])), "travel"
    assert p["order"] == 1.0
    L = Listener([dict(start=10.0, end=10.5, focal=1, rec="x"), dict(start=0.0, end=0.1, focal=0, rec="x"),
                  dict(start=100.0, end=100.1, focal=0, rec="x")])
    assert L.window(9.9, 0) == 1 and L.window(9.75, 0) == 1 and L.window(9.74, 0) == 0
    assert L.window(9.0, 1) == 1 and L.window(9.75, 1) == 0 and L.window(8.0, 1) == 1 and L.window(7.99, 1) == 0
    assert L.span_of(50.0) == (0.0, 100.1) and L.span_of(96.0) is None
    assert L.u(10.0) == 0.0 and L.u(40.0) == 30.0 and L.u(40.01) is None and L.u(5.0) is None
    print(f"self-tests passed (synthetic clock {a0:.6f} + {b0:.9f} t)")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path, nargs="?")
    mode = parser.add_mutually_exclusive_group(required=True)
    for m in ("--test", "--step1", "--dev", "--f04", "--diagnostics"):
        mode.add_argument(m, action="store_true")
    parser.add_argument("--hour", action="store_true",
                        help="Amendment A: allow a whole-hour TagOnTime error in step 1's nominal")
    parser.add_argument("--review", action="store_true",
                        help="checks from the maintainer's review of #208: held-out anchors, conflict copies left out")
    args = parser.parse_args()
    if args.test:
        return self_test()
    check_inputs(args.data_dir)
    tags = load_s19a(args.data_dir)
    tag = " (Amendment A: whole-hour nominal)" if args.hour else " (frozen plan)"
    print(f"run{tag}{' with the review checks' if args.review else ''}")
    if args.diagnostics:
        diagnostics(args.data_dir, tags)
    elif args.step1:
        step1(args.data_dir, tags, DEV + F04, args.hour)
    elif args.dev:
        step2(args.data_dir, tags, DEV, "development", args.hour, args.review)
    else:
        step2(args.data_dir, tags, F04, "F04 dates", args.hour, args.review)


if __name__ == "__main__":
    main()
