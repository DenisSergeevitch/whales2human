"""Independent recount for the review of T-2758, written from plan.md and not from relief.py or sandpiper.py.

  python3 -I check.py data_lapwing.RData FOLDER_WITH_BOTH_TABLES

Own reader of the R file, own rows, own fit. Intervals leave out one pair at a time and refit (jackknife),
where the author uses one influence value per pair. Parts marked REVIEW are not in the plan.
"""
import csv
import datetime as dt
import gzip
import math
import os
import re
import struct
import sys

import numpy as np
from scipy.stats import t as student

T62 = student.ppf(.975, 62)


# ---------------------------------------------------------------- the R file: numbers and text only
def rfile(path):
    d = gzip.decompress(open(path, "rb").read())
    pos, syms = [d.index(b"X\n") + 2], []

    def i4():
        pos[0] += 4
        return struct.unpack(">i", d[pos[0] - 4:pos[0]])[0]

    def pairs(f):
        got = []
        while f & 255 != 254:
            assert f & 255 == 2, "only lists are read"
            if f & 512:
                read(i4())
            tag = read(i4()) if f & 1024 else None
            got.append((tag, read(i4())))
            f = i4()
        return got

    def read(f):
        k = f & 255
        if k == 254:
            return None
        if k == 255:
            return syms[(f >> 8) - 1]
        if k == 1:
            syms.append(read(i4()))
            return syms[-1]
        if k == 2:
            return pairs(f)
        n = i4()
        if k == 9:
            pos[0] += max(n, 0)
            return d[pos[0] - n:pos[0]].decode() if n >= 0 else None
        if k in (10, 13, 14):
            w, c = (8, "f8") if k == 14 else (4, "i4")
            v = np.frombuffer(d, ">" + c, n, pos[0]).astype(float)
            pos[0] += w * n
        elif k in (16, 19):
            v = [read(i4()) for _ in range(n)]
        else:
            raise ValueError("refused type %d" % k)
        return (v, dict(read(i4()))) if f & 512 else (v, {})

    assert i4() == 2 or i4() is not None
    i4(), i4()
    top = dict(pairs(i4()))
    cols, attr = top["dd"]
    out = {}
    for name, (v, a) in zip(attr["names"][0], cols):
        out[name] = [a["levels"][0][int(x) - 1] for x in v] if "levels" in a else v
        if a.get("tzone"):
            out["tz " + name] = a["tzone"][0]
    return out


# ---------------------------------------------------------------- one line per departure, as the plan's text says
def lines(f):
    order = sorted(range(len(f["sex"])), key=lambda i: (f["ID_Nest"][i], f["datetime_start_recess"][i]))
    out, now = [], None
    for i in order:
        nest, sex = f["ID_Nest"][i], f["sex"][i]
        sit, go, gap = f["datetime_start_bout"][i], f["datetime_start_recess"][i], f["length"][i]
        if nest != now:
            now, first, end, history, left, own = nest, sit, None, {"F": [], "M": []}, {}, {"F": [], "M": []}
            before = None
        hole = end is None or abs(sit - end) > 60
        if hole:
            history, left = {"F": [], "M": []}, {}
        mine, other = history[sex], left.get("M" if sex == "F" else "F")
        r = dict(nest=nest, sex=sex, sit=sit, go=go, gap=gap, call=float(f["voc"][i]), fly=float(f["left_type"][i] == "F"),
                 change=float(f["type_recess"][i] == "exch"), hole=float(hole), first=end is None,
                 relieved=float(not hole and before["change"]), day=(go - first) / 86400,
                 away=math.log(max((go - other) / 60, 1)) if other is not None else math.log(1440.), noaway=float(other is None),
                 e1=mine[-1][0] if mine else 0., c1=mine[-1][1] if mine else 0., n1=float(not mine),
                 e2=mine[-2][0] if len(mine) > 1 else 0., n2=float(len(mine) < 2), own=list(own[sex]))
        r["prev"] = mine[-1][2] if mine else None
        mine.append((r["change"], r["call"], len(out)))
        own[sex].append((r["change"], r["call"]))
        left[sex] = go
        end, before = go + 60 * gap, r
        out.append(r)
    return out


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def hours(rows):
    h = ((col(rows, "go") + 7200) % 86400) / 86400 * 2 * np.pi
    return [np.sin(h), np.cos(h), np.sin(2 * h), np.cos(2 * h)]


def known(rows):
    sat = np.log(np.maximum((col(rows, "go") - col(rows, "sit")) / 60, .1))
    aw = col(rows, "away")
    return np.column_stack(hours(rows) + [col(rows, k) for k in ("day", "fly", "noaway", "relieved", "hole", "e1", "c1", "n1", "e2", "n2")]
                           + [sat, sat ** 2, aw, aw ** 2])


def logit_fit(X, y, pen):
    b = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-(X @ b)))
        step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen), X.T @ (y - p) - pen * b)
        b += step
        if abs(step).max() < 1e-8:
            break
    return b


def points(call, y, Z, nest):
    Z = Z[:, Z.std(0) > 1e-9]
    Z = (Z - Z.mean(0)) / Z.std(0)
    u, g = np.unique(nest, return_inverse=True)
    X = np.column_stack([call, Z, np.eye(len(u))[g]])
    b = logit_fit(X, y, np.r_[1e-6, np.full(X.shape[1] - 1, .01)])
    rest = X[:, 1:] @ b[1:]
    return float(np.mean(1 / (1 + np.exp(-rest - b[0])) - 1 / (1 + np.exp(-rest))))


def jack(fun, nest):
    """Value and interval, leaving out one pair at a time."""
    v = fun(np.ones(len(nest), bool))
    u = np.unique(nest)
    one = np.array([fun(nest != g) for g in u])
    se = np.sqrt((len(u) - 1) / len(u) * ((one - one.mean(0)) ** 2).sum(0))
    q = student.ppf(.975, len(u) - 1)
    return v, v - q * se, v + q * se, one


def say(v, lo, hi, *_):
    return "%+.1f points (%+.1f to %+.1f)" % (100 * v, 100 * lo, 100 * hi)


def judge(call, y, Z, nest):
    return jack(lambda k: points(call[k], y[k], Z[k], nest[k]), nest)


def lapwings(path):
    f = rfile(path)
    rows = lines(f)
    print("LAPWINGS. time zone written in the file:", {k: v for k, v in f.items() if k.startswith("tz")})
    her, him = [r for r in rows if r["sex"] == "F"], [r for r in rows if r["sex"] == "M"]
    print("departures %d, pairs %d, hers %d, his %d, holes %d" % (len(rows), len({r["nest"] for r in rows}), len(her), len(him),
                                                              sum(r["hole"] and not r["first"] for r in rows)))
    ok = bad = 0
    for a, b in zip(rows, rows[1:]):
        if a["nest"] == b["nest"] and not b["hole"]:
            good = (a["change"] == 1) == (a["sex"] != b["sex"])
            ok, bad = ok + good, bad + (not good)
    print("REVIEW 'mate sits next' agrees with the sex of the next row: %d yes, %d no" % (ok, bad))
    c, y, nest, w = col(her, "call"), col(her, "change"), np.array([r["nest"] for r in her]), col(her, "fly")
    for name, k in (("call", c == 1), ("silent", c == 0), ("call, flies", (c == 1) & (w == 1)), ("silent, flies", (c == 0) & (w == 1))):
        print("  he takes over after %-14s %d of %d = %.1f%%" % (name, y[k].sum(), k.sum(), 100 * y[k].mean()))
    print("  his last turn unknown at %d of her %d departures (%.0f%%)" % (col(her, "noaway").sum(), len(her), 100 * col(her, "noaway").mean()))
    Z = known(her)
    d = judge(c, y, Z, nest)
    print("1. beyond the past", say(*d), "| one pair left out %.1f to %.1f" % (100 * d[3].min(), 100 * d[3].max()))
    print("   REVIEW pair terms only", say(*judge(c, y, Z[:, :0], nest)))
    # forecast for unseen pairs; the plan does not say which pairs share a group, so 20 random ways
    ry, rc = y.mean(), c.mean()
    hab = np.array([[(sum(o[0] for o in r["own"]) + 4 * ry) / (len(r["own"]) + 4), (sum(o[1] for o in r["own"]) + 4 * rc) / (len(r["own"]) + 4)] for r in her])
    W = np.column_stack([Z, hab, c])
    u = np.unique(nest)
    res = []
    for seed in range(20):
        fold = dict(zip(np.random.default_rng(seed).permutation(u), np.arange(len(u)) % 9))
        fo, bits = np.array([fold[n] for n in nest]), np.zeros(len(y))
        for q in range(9):
            tr = fo != q
            for V, sign in ((W[:, :-1], 1), (W, -1)):
                m, s = V[tr].mean(0), V[tr].std(0)
                A = np.column_stack([np.ones(len(y)), (V - m) / np.where(s > 0, s, 1)])
                b = logit_fit(A[tr], y[tr], np.r_[0, np.ones(V.shape[1])])
                p = 1 / (1 + np.exp(-(A[~tr] @ b)))
                bits[~tr] -= sign * np.log2(np.where(y[~tr] == 1, p, 1 - p))
        g = np.array([(bits[nest == n].sum(), (nest == n).sum()) for n in u])
        v = g[:, 0].sum() / g[:, 1].sum()
        e = (g[:, 0] - v * g[:, 1]) / g[:, 1].sum()
        se = math.sqrt(len(u) / (len(u) - 1) * (e ** 2).sum())
        res.append((v, v - T62 * se, v + T62 * se))
    res = np.array(res)
    print("   gain in bits, 20 random groupings: %.4f to %.4f, lowest lower bound %.4f" % (res[:, 0].min(), res[:, 0].max(), res[:, 1].min()))

    # question 2
    S = np.column_stack(hours(her) + [col(her, "day"), w])
    at = {id(r): i for i, r in enumerate(her)}
    link = [(i, at[id(rows[r["prev"]])]) for i, r in enumerate(her) if r["prev"] is not None]
    near = [(i, j) for i, j in link if her[i]["go"] - her[j]["go"] <= 1200]
    I = np.array([i for i, j in near] + [j for i, j in near])          # whose call
    J = np.array([j for i, j in near] + [i for i, j in near])          # whose outcome
    way = np.r_[-np.ones(len(near)), np.ones(len(near))]
    far = np.abs(col(her, "go")[J] - col(her, "go")[I])
    SS = np.column_stack([S[I], way, far])
    both = lambda k: np.array([points(c[k], y[k], S[k], nest[k]), points(c[I][k[I]], y[J][k[I]], SS[k[I]], nest[I][k[I]])])
    v, _, _, one = jack(both, nest)
    for name, z in (("now", one[:, 0]), ("close (n=%d)" % len(I), one[:, 1]), ("now - 3 x close", one[:, 0] - 3 * one[:, 1])):
        mid = {"n": v[0], "c": v[1]}[name[0]] if " x " not in name else v[0] - 3 * v[1]
        se = math.sqrt((len(u) - 1) / len(u) * ((z - z.mean()) ** 2).sum())
        print("2. %-16s" % name, say(mid, mid - T62 * se, mid + T62 * se))
    print("REVIEW what the close departures look like (a change of duty puts his sitting between two of hers):")
    for s, t in ((-1, "her call, her departure before"), (1, "her call, her next departure  ")):
        k = way == s
        print("   %s n=%d: he took over at the other departure in %.1f%%; change now %.1f%%" % (t, k.sum(), 100 * y[J][k].mean(), 100 * y[I][k].mean()))
        print("      call against the other outcome", say(*judge(c[I][k], y[J][k], SS[k][:, [0, 1, 2, 3, 4, 5, 7]], nest[I][k])))
    late = col(her, "gap") > 3
    print("3. nest still empty after 3 min (n=%d)" % late.sum(), say(*judge(c[late], y[late], Z[late], nest[late])))
    c2, y2, n2 = col(him, "call"), col(him, "change"), np.array([r["nest"] for r in him])
    print("his calls, she takes over", say(*judge(c2, y2, known(him), n2)), "| raw %.1f%% after a call (n=%d), %.1f%% after silence" % (
        100 * y2[c2 == 1].mean(), c2.sum(), 100 * y2[c2 == 0].mean()))
    # REVIEW: which pairs go the same way once the past is held? one slope per pair is too noisy, so: residuals
    base = np.column_stack([(Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1), np.eye(len(u))[np.searchsorted(u, nest)]])
    b = logit_fit(base, y, np.full(base.shape[1], .01))
    e = y - 1 / (1 + np.exp(-(base @ b)))
    raw = [np.sign(y[(nest == n) & (c == 1)].mean() - y[(nest == n) & (c == 0)].mean()) for n in u if 0 < c[nest == n].sum() < (nest == n).sum()]
    adj = [np.sign(e[(nest == n) & (c == 1)].mean() - e[(nest == n) & (c == 0)].mean()) for n in u if 0 < c[nest == n].sum() < (nest == n).sum()]
    print("REVIEW pairs up/down/equal: raw shares %d/%d/%d, after the past is taken out %d/%d/%d" % tuple(
        [raw.count(s) for s in (1, -1, 0)] + [adj.count(s) for s in (1, -1, 0)]))
    return rows


# ---------------------------------------------------------------- sandpipers
def sandpipers(folder):
    rd = lambda n: list(csv.DictReader(open(os.path.join(folder, n), encoding="utf-8-sig")))
    out = {r["obs_ID"] for r in rd("exclusions.csv") if "y" in (r["total_exclusion"], r["close_to_exchange"])}

    def clock(s):
        m = re.match(r"(\d+)-(\w+)-(\d\d) ?(\d+):(\d+):(\d+)$", s.strip())
        if not m:
            return None
        mon = "JanFebMarAprMayJunJulAugSepOctNovDec".index(m[2]) // 3 + 1
        return (dt.datetime(int(m[1]), mon, int(m[3]), int(m[4]), int(m[5]), int(m[6])) - dt.datetime(2000, 1, 1)).total_seconds() / 60

    keep = [r for r in rd("observations.csv") if r["type"] == "ex" and r["obs_ID"] not in out and r["obs_ID"] not in ("", "NA")]
    fl = lambda s: None if s in ("", "NA") else float(s)
    sits = {}
    for r in keep:
        r["pair"] = (r["year"], r["nest"].lower())
        r["comer"] = {"f": "m", "m": "f"}[r["sex"]]
        fix = clock(r["reality_dt"]) - clock(r["video_dt"]) if clock(r["reality_dt"]) and clock(r["video_dt"]) else 0
        on, left = clock(r["dt_on"]), clock(r["dt_left"])
        r["n"], r["c"] = fl(r["next_bout"]), fl(r["current_bout"])
        if r["n"] and on:
            sits.setdefault((r["pair"], r["comer"]), []).append((on + fix, r["n"], id(r), "n"))
        if r["c"] and left:
            sits.setdefault((r["pair"], r["sex"]), []).append((left + fix - r["c"], r["c"], id(r), "c"))
    single = {}
    for bird, s in sits.items():
        s.sort()
        groups = [[s[0]]]
        for x in s[1:]:
            groups[-1].append(x) if x[0] - groups[-1][0][0] < 90 else groups.append([x])
        single[bird] = groups
    avg = {sx: np.mean([np.mean([x[1] for x in g]) for (p, q), gs in single.items() if q == sx for g in gs]) for sx in "fm"}
    dev = {}
    for (p, sx), gs in single.items():
        m = [np.mean([x[1] for x in g]) for g in gs]
        for j, g in enumerate(gs):
            for x in g:
                dev[x[2], x[3]] = x[1] - (sum(m) - m[j] + avg[sx]) / len(m)
    print("\nSANDPIPERS. changes of duty", len(keep), "pairs", len({r["pair"] for r in keep}))

    def after(r):
        l, a, s = clock(r["dt_left"]), clock(r["dt_arrive"]), clock(r["dt_1st_presence"])
        return l is not None and a is not None and l >= a and not (s is not None and l < s)
    use = [r for r in keep if after(r)]
    called = [r for r in use if r["with_calling"] == "y" and r["o_replies"] in ("y", "n")]
    print("left after the partner set out", len(use), "| comer called, answer scored", len(called), "answers", sum(r["o_replies"] == "y" for r in called))
    rng = np.random.default_rng(5)
    for title, kind, raw in (("next time away, as measured", "n", True), ("next time away, beyond habit", "n", False), ("duty just finished, beyond habit", "c", False)):
        q = [r for r in called if r[kind] is not None and (id(r), kind) in dev]
        v = np.array([r[kind] if raw else dev[id(r), kind] for r in q])
        a, sx = np.array([r["o_replies"] == "y" for r in q]), np.array([r["sex"] for r in q])
        d = v[a].mean() - v[~a].mean()
        hit = 0
        for _ in range(10000):
            z = v.copy()
            for s in "fm":
                z[sx == s] = rng.permutation(z[sx == s])
            hit += abs(z[a].mean() - z[~a].mean()) >= abs(d) - 1e-9
        print("  %-34s n=%d, answers %d: %+.0f min, p=%.4f | mean after an answer %+.0f, without %+.0f" % (title, len(v), a.sum(), d, (hit + 1) / 10001, v[a].mean(), v[~a].mean()))


if __name__ == "__main__":
    lapwings(sys.argv[1])
    sandpipers(sys.argv[2])
