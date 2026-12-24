"""Independent checker for experiments/may-join-plan.md (S04 May 2018 onset-join transfer).

Written from the frozen plan only (does not read may_join.py or its output).
Standard library plus xlrd. Exact arithmetic with fractions.Fraction of the
stored doubles; per-clip rotation distributions by brute-force breakpoint sweep
with midpoint evaluation; convolution across clips.

Run from the repository root:  python -I experiments/may_join_check.py "$D"
"""
import datetime
import hashlib
import os
import random
import sys
from decimal import Decimal
from fractions import Fraction as F

import xlrd

HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 2:
    sys.exit("usage: may_join_check.py D  (folder holding S04/*.xls)")
D = sys.argv[1]
MANIFEST = os.path.join(HERE, "inputs.sha256")
# Review correction: the omitted same-day views are read for the cross-view
# wearer-credit screen only, under their existing checksums.
SCREEN_MANIFEST = os.path.join(HERE, "sensor-shape.sha256")
EXCLUDED = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
ONE = F(1)
MS1 = F(1, 1000)
MS2 = F(2, 1000)
YEAR = 2018
SHIFTS = [-5, -4, -3, -2, 2, 3, 4, 5]
SEED = 20261221
DRAWS = 2000
RATIO = 1.78


# ---------------------------------------------------------------- loading
def manifest_files():
    out = []
    with open(MANIFEST) as fh:
        for line in fh:
            parts = line.split()
            if len(parts) == 2 and parts[1].startswith("S04/"):
                out.append((parts[0], parts[1]))
    return out


def load():
    files = manifest_files()
    assert len(files) == 27, len(files)
    sheets = []
    for digest, rel in files:
        path = os.path.join(D, rel)
        with open(path, "rb") as fh:
            got = hashlib.sha256(fh.read()).hexdigest()
        if got != digest:
            sys.exit("SHA-256 mismatch: " + rel)
        stem = os.path.basename(rel)[:-4]
        assert stem not in EXCLUDED
        sh = xlrd.open_workbook(path).sheet_by_index(0)
        rows = []
        for r in range(1, sh.nrows):
            vals = sh.row_values(r)
            types = [sh.cell_type(r, c) for c in range(sh.ncols)]
            times = [F(vals[c]) for c in range(4, sh.ncols)
                     if types[c] == xlrd.XL_CELL_NUMBER]
            rows.append(dict(
                idx=r,
                size=vals[0] if types[0] == xlrd.XL_CELL_NUMBER else None,
                focal=vals[1] if types[1] == xlrd.XL_CELL_NUMBER else None,
                ipi=vals[3] if types[3] == xlrd.XL_CELL_NUMBER else None,
                times=times,
                blank=all(t in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK) for t in types),
            ))
        tag = stem.split("_Coda")[0]
        doy = int(tag[2:5])
        date = datetime.date(YEAR, 1, 1) + datetime.timedelta(days=doy - 1)
        sheets.append(dict(stem=stem, tag=tag, date=date, rows=rows))
    sheets.sort(key=lambda s: s["stem"])
    return sheets


def load_screen_views():
    """sw140b 19, 21, 26: wearer rows with complete click lists, for the
    cross-view duplicate screen only. Never scored."""
    views = []
    with open(SCREEN_MANIFEST) as fh:
        for line in fh:
            digest, name = line.split()
            stem = name[:-4]
            if not name.endswith(".xls") or stem not in EXCLUDED:
                continue
            path = os.path.join(D, "S04", name)
            with open(path, "rb") as f2:
                if hashlib.sha256(f2.read()).hexdigest() != digest:
                    sys.exit("SHA-256 mismatch: " + name)
            sh = xlrd.open_workbook(path).sheet_by_index(0)
            wearers = []
            for r in range(1, sh.nrows):
                vals = sh.row_values(r)
                if sh.cell_type(r, 1) != xlrd.XL_CELL_NUMBER or vals[1] != 1.0:
                    continue
                ts = sorted(F(vals[c]) for c in range(4, sh.ncols)
                            if sh.cell_type(r, c) == xlrd.XL_CELL_NUMBER)
                if len(ts) >= 2 and vals[0] == len(ts):
                    wearers.append(dict(times=ts))
            tag = stem.split("_Coda")[0]
            date = datetime.date(YEAR, 1, 1) + datetime.timedelta(days=int(tag[2:5]) - 1)
            views.append(dict(stem=stem, tag=tag, date=date, wearers=wearers))
    assert len(views) == 3, len(views)
    return views


# ---------------------------------------------------------------- intervals
# All interval sets are lists of disjoint, sorted, left-open right-closed (a, b].
def union(ivs):
    ivs = sorted((a, b) for a, b in ivs if b > a)
    out = []
    for a, b in ivs:
        if out and a <= out[-1][1]:
            if b > out[-1][1]:
                out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def subtract(A, B):
    out = []
    for a, b in A:
        pieces = [(a, b)]
        for c, d in B:
            nxt = []
            for x, y in pieces:
                # (x,y] minus (c,d] = (x, min(y,c)] U (max(x,d), y]
                if min(y, c) > x:
                    nxt.append((x, min(y, c)))
                if y > max(x, d):
                    nxt.append((max(x, d), y))
            pieces = nxt
        out.extend(pieces)
    return union(out)


def length(ivs):
    return sum((b - a for a, b in ivs), F(0))


def member(x, ivs):
    return any(a < x <= b for a, b in ivs)


def count_in(xs, ivs):
    return sum(1 for x in xs if member(x, ivs))


# ---------------------------------------------------------------- screens
def gaps(ts):
    return [ts[i + 1] - ts[i] for i in range(len(ts) - 1)]


def same_shape(t1, t2):
    if len(t1) != len(t2):
        return False
    return all(abs(g1 - g2) <= MS2 for g1, g2 in zip(gaps(t1), gaps(t2)))


def shared(other, wearers):
    allw = [t for w in wearers for t in w["times"]]
    if any(abs(other["times"][0] - t) <= MS1 for t in allw):
        return True
    for w in wearers:
        n = sum(1 for c in other["times"] if any(abs(c - t) <= MS1 for t in w["times"]))
        if n >= 2:
            return True
    return False


def echo(other, wearers):
    for w in wearers:
        lag = other["times"][0] - w["times"][0]
        if 0 < lag <= ONE and same_shape(other["times"], w["times"]):
            return True
    return False


# ---------------------------------------------------------------- rotation null
def clip_dist(xs, W, S0, L):
    """Exact distribution of #rotated onsets in W, u ~ U[0, L)."""
    if not xs or not W:
        return {0: F(1)}
    bps = {F(0)}
    for x in xs:
        r = x - S0
        bps.add((-r) % L)                       # circle seam
        for a, b in W:
            bps.add((a - S0 - r) % L)
            bps.add((b - S0 - r) % L)
    bps = sorted(bps)
    bps.append(L)
    dist = {}
    for lo, hi in zip(bps, bps[1:]):
        if hi <= lo:
            continue
        m = (lo + hi) / 2
        c = sum(1 for x in xs if member(S0 + (x - S0 + m) % L, W))
        dist[c] = dist.get(c, F(0)) + (hi - lo) / L
    assert sum(dist.values()) == 1
    return dist


def convolve(dists):
    tot = {0: F(1)}
    for d in dists:
        new = {}
        for a, pa in tot.items():
            for b, pb in d.items():
                new[a + b] = new.get(a + b, F(0)) + pa * pb
        tot = new
    return tot


def tails(dist, O):
    up = sum((p for k, p in dist.items() if k >= O), F(0))
    lo = sum((p for k, p in dist.items() if k <= O), F(0))
    return up, lo


# ---------------------------------------------------------------- build clips
def build(sheets, screen_views=()):
    acc = dict(sheets=len(sheets), noroles=0, rows=0, blank_rows=0, rows_noroles=0,
               mismatch=0, wearer=0, flagged=0, other=0, shared=0, echo=0, kept=0,
               screen_views=len(screen_views),
               screen_wearers=sum(len(v["wearers"]) for v in screen_views))
    clips = []
    for s in sheets:
        rows = s["rows"]
        acc["rows"] += len(rows)
        if any(r["focal"] not in (0.0, 1.0) for r in rows):
            acc["noroles"] += 1
            acc["rows_noroles"] += len(rows)
            continue
        alltimes = [t for r in rows for t in r["times"]]
        S0, S1 = min(alltimes), max(alltimes)
        valid = []
        for r in rows:
            n = len(r["times"])
            if r["size"] is None or r["size"] != n or n < 2:
                acc["mismatch"] += 1
                continue
            assert r["times"] == sorted(r["times"]), (s["stem"], r["idx"])
            valid.append(r)
        valid.sort(key=lambda r: (r["times"][0], r["idx"]))
        wearers = [r for r in valid if r["focal"] == 1.0]
        others = [r for r in valid if r["focal"] == 0.0]
        clips.append(dict(stem=s["stem"], tag=s["tag"], date=s["date"], S0=S0, S1=S1,
                          L=S1 - S0, wearers=wearers, others_all=others))
    # cross-view duplicates: both sides, same date, other tag, any time
    for c in clips:
        for w in c["wearers"]:
            w["flag"] = False
    for c1 in clips:
        for c2 in clips:
            if c1["date"] != c2["date"] or c1["tag"] == c2["tag"]:
                continue
            for w1 in c1["wearers"]:
                for w2 in c2["wearers"]:
                    if same_shape(w1["times"], w2["times"]):
                        w1["flag"] = True
                        w2["flag"] = True
    for v in screen_views:
        for c in clips:
            if c["date"] != v["date"] or c["tag"] == v["tag"]:
                continue
            for w1 in c["wearers"]:
                if any(same_shape(w1["times"], w2["times"]) for w2 in v["wearers"]):
                    w1["flag"] = True
    for c in clips:
        kept = []
        c["n_shared"] = c["n_echo"] = 0
        for o in c["others_all"]:
            if shared(o, c["wearers"]):
                c["n_shared"] += 1
            elif echo(o, c["wearers"]):
                c["n_echo"] += 1
            else:
                kept.append(o)
        c["others"] = kept
        c["xs"] = [o["times"][0] for o in kept]
        S1 = c["S1"]
        c["B"] = union([(w["times"][0], min(w["times"][0] + 1, S1))
                        for w in c["wearers"] if w["flag"]])
        U = union([(w["times"][0], min(w["times"][0] + 1, S1))
                   for w in c["wearers"] if not w["flag"]])
        c["W"] = subtract(U, c["B"])
        c["Wlen"] = length(c["W"])
        c["N"] = len(kept)
        c["O"] = count_in(c["xs"], c["W"])
        c["E"] = c["N"] * c["Wlen"] / c["L"]
        acc["wearer"] += len(c["wearers"])
        acc["flagged"] += sum(w["flag"] for w in c["wearers"])
        acc["other"] += len(c["others_all"])
        acc["shared"] += c["n_shared"]
        acc["echo"] += c["n_echo"]
        acc["kept"] += c["N"]
    acc["blank_rows"] = sum(1 for s in sheets for r in s["rows"] if r["blank"])
    return clips, acc


def score(group, key_xs="xs", key_W="W"):
    O = sum(count_in(c[key_xs], c[key_W]) for c in group)
    E = sum((len(c[key_xs]) * length(c[key_W]) / c["L"] for c in group), F(0))
    dist = convolve([clip_dist(c[key_xs], c[key_W], c["S0"], c["L"]) for c in group])
    informative = any(len(c[key_xs]) > 0 and length(c[key_W]) > 0 for c in group)
    if informative:
        up, lo = tails(dist, O)
    else:
        up = lo = None
    R = (F(O) / E) if E > 0 else None
    return dict(O=O, E=E, R=R, up=up, lo=lo, dist=dist)


def fmt(x, nd=6):
    if x is None:
        return "unknown"
    return f"{float(x):.{nd}f}"


# ---------------------------------------------------------------- placebo
def placebo(clips):
    out = {}
    for d in SHIFTS:
        tot = 0
        for c in clips:
            S0, S1 = c["S0"], c["S1"]
            def win(s):
                a, b = s + d, min(s + d + 1, S1)
                return (a, b)  # lower side: no onset lies below S0, so no truncation needed
            Bd = union([win(w["times"][0]) for w in c["wearers"] if w["flag"]])
            Ud = union([win(w["times"][0]) for w in c["wearers"] if not w["flag"]])
            Wd = subtract(Ud, Bd)
            tot += count_in(c["xs"], Wd)
        out[d] = tot
    return out


def placebo_matched(clips):
    """POST HOC (review of #493): only unflagged cues whose windows at all
    shifts lie inside [S0, S1]; the real count uses the same cues, so the
    exposure is identical at every shift."""
    real, out, ncue = 0, {d: 0 for d in SHIFTS}, 0
    for c in clips:
        S0, S1 = c["S0"], c["S1"]
        cues = [w["times"][0] for w in c["wearers"] if not w["flag"]
                and w["times"][0] + min(SHIFTS) >= S0 and w["times"][0] + max(SHIFTS) + 1 <= S1]
        ncue += len(cues)
        blk = [w["times"][0] for w in c["wearers"] if w["flag"]]
        def W(d):
            return subtract(union([(x + d, x + d + 1) for x in cues]),
                            union([(x + d, min(x + d + 1, S1)) for x in blk]))
        L0 = length(W(0))
        real += count_in(c["xs"], W(0))
        for d in SHIFTS:
            Wd = W(d)
            assert length(Wd) == L0
            out[d] += count_in(c["xs"], Wd)
    El = F(sum(out.values()), len(out))
    return ncue, real, out, El, (F(real) / El if El else None)


# ---------------------------------------------------------------- power
def fdist(xs, W, L):
    """Rotation count distribution in floats for one planted clip
    (coordinates relative to S0): +1/-1 events at entry and exit of each
    onset-window pair, swept over u in [0, L)."""
    ev = []
    start = 0
    for x in xs:
        for a, b in W:
            e_in, e_out = (a - x) % L, (b - x) % L
            ev.append((e_in, 1))
            ev.append((e_out, -1))
            if e_out < e_in:
                start += 1
    ev.sort()
    out = [0.0] * (len(xs) + 1)
    cur, last = start, 0.0
    i = 0
    while i < len(ev):
        u = ev[i][0]
        out[cur] += (u - last) / L
        while i < len(ev) and ev[i][0] == u:
            cur += ev[i][1]
            i += 1
        last = u
    out[cur] += (L - last) / L
    return out


def power(clips, null_dist=None):
    """Review correction: the rotation null is rebuilt from each planted
    draw's onset positions (the test the plan names), not taken from the
    observed stream. Planted positions come from Random(SEED + 1)."""
    rng = random.Random(SEED)
    rpos = random.Random(SEED + 1)
    info = [c for c in clips if c["N"] > 0 and c["Wlen"] > 0]
    for c in info:
        c["fS0"], c["fL"] = float(c["S0"]), float(c["L"])
        c["rW"] = [(float(a) - c["fS0"], float(b) - c["fS0"]) for a, b in c["W"]]
        c["rxs"] = sorted(float(x) - c["fS0"] for x in c["xs"])
        wl = float(c["Wlen"])
        c["fWlen"] = wl
        c["q"] = min(1.0, (RATIO - 1) * wl / (c["fL"] - wl))
    hits = 0
    for _ in range(DRAWS):
        t = 0
        tot = [1.0]
        for c in info:
            L = c["fL"]
            u = rng.random() * L
            ys = []
            for x in c["rxs"]:
                y = (x + u) % L
                if any(a < y <= b for a, b in c["rW"]):
                    t += 1
                elif rng.random() < c["q"]:
                    t += 1
                    v = rpos.random() * c["fWlen"]
                    for a, b in c["rW"]:
                        if v < b - a:
                            y = b - v
                            break
                        v -= b - a
                    else:
                        y = c["rW"][-1][1]
                ys.append(y)
            d = fdist(ys, c["rW"], L)
            nt = [0.0] * (len(tot) + len(d) - 1)
            for i, pa in enumerate(tot):
                for j, pb in enumerate(d):
                    nt[i + j] += pa * pb
            tot = nt
        if sum(tot[t:]) <= 0.05:
            hits += 1
    return hits / DRAWS


# ---------------------------------------------------------------- IPI secondary
def qipi(v):
    return Decimal(repr(v)).quantize(Decimal("0.01"))


def median(vals):
    v = sorted(vals)
    n = len(v)
    if n % 2:
        return v[n // 2]
    return (v[n // 2 - 1] + v[n // 2]) / 2


def ipi_filter(clips):
    dropped = 0
    for c in clips:
        wq = [qipi(w["ipi"]) for w in c["wearers"] if w["ipi"] is not None]
        if not wq:
            c["xs_ipi"] = list(c["xs"])
            continue
        med = median(wq)
        keep = []
        for o in c["others"]:
            if o["ipi"] is not None and abs(qipi(o["ipi"]) - med) <= Decimal("0.10"):
                dropped += 1
            else:
                keep.append(o["times"][0])
        c["xs_ipi"] = keep
    return dropped


# ---------------------------------------------------------------- self-tests
def selftests():
    S0, S1 = F(0), F(10)
    W = union([(F(2), F(3))])
    assert not member(F(2), W) and member(F(3), W) and not member(F(3) + F(1, 10**9), W)
    # blocking removes the window
    Bk = union([(F(2), F(3))])
    assert length(subtract(W, Bk)) == 0
    # rotation distribution mean equals N|W|/L
    xs = [F(1), F(5), F(7, 2)]
    d = clip_dist(xs, W, S0, S1 - S0)
    assert sum(k * p for k, p in d.items()) == F(3) * 1 / 10
    # no informative clip -> p unknown
    g = score([dict(xs=[], W=W, S0=S0, L=S1 - S0)])
    assert g["up"] is None
    # a screening-only view flags a matching wearer on another tag that day
    day = datetime.date(2018, 5, 20)
    sh = [dict(stem="sw900a_Coda_1", tag="sw900a", date=day, rows=[
        dict(idx=1, size=3.0, focal=1.0, ipi=3.0, times=[F(1), F("1.2"), F("1.5")], blank=False),
        dict(idx=2, size=2.0, focal=0.0, ipi=3.0, times=[F(5), F("5.3")], blank=False)])]
    view = [dict(stem="sw900b_Coda_1", tag="sw900b", date=day,
                 wearers=[dict(times=[F(9), F("9.2"), F("9.5")])])]
    cl, ac = build(sh, view)
    assert cl[0]["wearers"][0]["flag"] and ac["flagged"] == 1
    assert len(cl) == 1 and ac["rows"] == 2
    cl, ac = build(sh)
    assert not cl[0]["wearers"][0]["flag"]
    # float planted-null sweep agrees with the exact distribution
    fx = fdist([1.0, 5.0, 3.5], [(2.0, 3.0)], 10.0)
    assert all(abs(fx[k] - float(d.get(k, 0))) < 1e-12 for k in range(len(fx)))
    print("self-tests: ok")


# ---------------------------------------------------------------- post hoc
# POST HOC (review of #493): sheets earlier S04 tracks omit for uncertain
# assignments. The frozen plan does not exclude them; sensitivity only.
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}


def core(sheets, views):
    """Primary pipeline on a sheet subset: pooled, dates, drop-dominant,
    placebo, power and the frozen gates."""
    clips, acc = build(sheets, views)
    pooled = score(clips)
    dateR = {d: score([c for c in clips if c["date"] == d])["R"]
             for d in sorted({c["date"] for c in clips})}
    tags = sorted({c["tag"] for c in clips})
    nt = {t: sum(c["N"] for c in clips if c["tag"] == t) for t in tags}
    dom = max(tags, key=lambda t: (nt[t], t))
    gwo = score([c for c in clips if c["tag"] != dom])
    pl = placebo(clips)
    El = F(sum(pl.values()), len(pl))
    Rl = F(pooled["O"]) / El if El > 0 else None
    pw = power(clips, pooled["dist"])
    return dict(clips=clips, acc=acc, pooled=pooled, dateR=dateR, dom=dom, gwo=gwo,
                pl=pl, Rl=Rl, pw=pw,
                v=verdict(pooled["R"], pooled["up"], pooled["lo"], dateR, gwo["R"], Rl, pw))


def disputed_sensitivity(sheets, views):
    kept = [s for s in sheets if s["stem"] not in DISPUTED]
    extra = [dict(stem=s["stem"], tag=s["tag"], date=s["date"],
                  wearers=[dict(times=sorted(r["times"])) for r in s["rows"]
                           if r["focal"] == 1.0 and r["size"] == len(r["times"])
                           and len(r["times"]) >= 2])
             for s in sheets if s["stem"] in DISPUTED]
    return core(kept, list(views) + extra)


def show(label, r):
    p = r["pooled"]
    print(f"  {label}: cases {r['acc']['wearer'] - r['acc']['flagged']} N {r['acc']['kept']} "
          f"O={p['O']} E={fmt(p['E'],4)} R={fmt(p['R'],4)} p_upper={fmt(p['up'])} "
          f"p_lower={fmt(p['lo'])}")
    print("    dates " + " ".join(f"{d}:R={fmt(x,4)}" for d, x in r["dateR"].items())
          + f" without {r['dom']}: R={fmt(r['gwo']['R'],4)} p_upper={fmt(r['gwo']['up'])}")
    print("    placebo " + " ".join(f"{d:+d}:{r['pl'][d]}" for d in SHIFTS)
          + f" R_local={fmt(r['Rl'],4)} power={r['pw']:.4f} gates -> {r['v']}")


# ---------------------------------------------------------------- main
def verdict(R, up, lo, dateR, R_wo, R_local, pw):
    if up is None:
        sup = False
    else:
        sup = (R is not None and R >= F(5, 4) and up <= F(5, 100)
               and all(r is not None and r > 1 for r in dateR.values())
               and R_wo is not None and R_wo > 1 and R_local is not None and R_local > 1)
    fail = (R is not None and R <= 1) or (lo is not None and lo <= F(5, 100)) or \
           (pw >= 0.80 and up is not None and up > F(5, 100))
    if sup:
        return "SUPPORTED (transferred, exploratory)"
    if fail:
        return "FAILED TRANSFER"
    return "INCONCLUSIVE"


def main():
    selftests()
    sheets = load()
    views = load_screen_views()
    clips, acc = build(sheets, views)
    print("== accounting ==")
    for k in ["sheets", "noroles", "rows", "blank_rows", "rows_noroles", "mismatch", "wearer",
              "flagged", "other", "shared", "echo", "kept", "screen_views", "screen_wearers"]:
        print(f"  {k:13s} {acc[k]}")
    ok_rows = acc["rows"] == acc["rows_noroles"] + acc["mismatch"] + acc["wearer"] + acc["other"]
    ok_oth = acc["other"] == acc["shared"] + acc["echo"] + acc["kept"]
    print(f"  reconcile rows={ok_rows} others={ok_oth}")

    print("== per clip ==")
    print("  stem             tag     date        wear flag  N  |W|       L          O  E")
    for c in clips:
        print(f"  {c['stem']:16s} {c['tag']:7s} {c['date']} {len(c['wearers']):4d} "
              f"{sum(w['flag'] for w in c['wearers']):4d} {c['N']:3d} {fmt(c['Wlen'],4):9s} "
              f"{fmt(c['L'],4):10s} {c['O']:2d} {fmt(c['E'],4)}")

    pooled = score(clips)
    print("== per tag ==")
    tags = sorted({c["tag"] for c in clips})
    for t in tags:
        g = score([c for c in clips if c["tag"] == t])
        print(f"  {t}: O={g['O']} E={fmt(g['E'],4)} R={fmt(g['R'],4)} p_upper={fmt(g['up'])}")
    print("== per date ==")
    dateR = {}
    for d in sorted({c["date"] for c in clips}):
        g = score([c for c in clips if c["date"] == d])
        dateR[d] = g["R"]
        print(f"  {d}: O={g['O']} E={fmt(g['E'],4)} R={fmt(g['R'],4)} p_upper={fmt(g['up'])}")
    print("== pooled ==")
    print(f"  O={pooled['O']} E={fmt(pooled['E'])} R={fmt(pooled['R'])} "
          f"p_upper={fmt(pooled['up'])} p_lower={fmt(pooled['lo'])}")
    per_tag_N = {t: sum(c["N"] for c in clips if c["tag"] == t) for t in tags}
    dom = max(tags, key=lambda t: (per_tag_N[t], t))
    gwo = score([c for c in clips if c["tag"] != dom])
    print(f"  dominant tag={dom} (retained other rows {per_tag_N})")
    print(f"  without {dom}: O={gwo['O']} E={fmt(gwo['E'],4)} R={fmt(gwo['R'],4)} "
          f"p_upper={fmt(gwo['up'])}")
    pl = placebo(clips)
    E_local = F(sum(pl.values()), len(pl))
    R_local = F(pooled["O"]) / E_local if E_local > 0 else None
    print("== placebo ==")
    print("  " + " ".join(f"{d:+d}:{pl[d]}" for d in SHIFTS))
    print(f"  E_local={fmt(E_local,4)} R_local={fmt(R_local,4)}")
    pw = power(clips, pooled["dist"])
    print(f"== power (ratio {RATIO}, {DRAWS} draws, seed {SEED}) == {pw:.4f}")

    print("== secondary: inside wearer coda ==")
    for c in clips:
        U = union([(w["times"][0], w["times"][-1]) for w in c["wearers"] if not w["flag"]])
        c["Win"] = subtract(U, c["B"])
    gi = score(clips, key_W="Win")
    print(f"  O={gi['O']} E={fmt(gi['E'],4)} R={fmt(gi['R'],4)} p_upper={fmt(gi['up'])} "
          f"p_lower={fmt(gi['lo'])}")
    print("== secondary: IPI sensitivity ==")
    dropped = ipi_filter(clips)
    gp = score(clips, key_xs="xs_ipi")
    print(f"  dropped={dropped} N={sum(len(c['xs_ipi']) for c in clips)} O={gp['O']} "
          f"E={fmt(gp['E'],4)} R={fmt(gp['R'],4)} p_upper={fmt(gp['up'])} p_lower={fmt(gp['lo'])}")

    print("== verdict ==")
    print("  " + verdict(pooled["R"], pooled["up"], pooled["lo"], dateR, gwo["R"], R_local, pw))

    nc, rm, plm, Elm, Rlm = placebo_matched(clips)
    print(f"== post hoc sensitivity (review of #493): matched fully covered placebo, {nc} cues ==")
    print(f"  real O={rm} " + " ".join(f"{d:+d}:{plm[d]}" for d in SHIFTS)
          + f" E_local={fmt(Elm,4)} R_local={fmt(Rlm,4)}")
    print("== post hoc sensitivity (review of #493): without sw140b_Coda_27, sw143a_Coda_8 ==")
    show("disputed removed", disputed_sensitivity(sheets, views))


if __name__ == "__main__":
    main()
