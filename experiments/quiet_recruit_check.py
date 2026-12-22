"""Independent check of the quiet-recruit plan (experiments/quiet-recruit-plan.md).

Written from the plan alone, without importing the scorer. Pure standard
library: own CSV handling, interval logic and ridge-logistic Newton solver.
Rotation null and bootstrap are not repeated here.

Usage: python3 -I experiments/quiet_recruit_check.py DATA_DIR [--dump FILE] [--as-released]

Post hoc correction (PR #417 review), written here from the rule text and not
copied from the scorer: every S19A row whose REC is the truncated label
sw061b00 takes the one S01 sperm-whale-dialogues.csv REC on the same tag
whose TsTo is the same decimal number. No match or several matches stop the
run. --as-released skips this step (the earlier, first-scored version).
"""

import csv
import decimal
import hashlib
import math
import os
import sys
from collections import Counter, defaultdict

S19A = os.path.join("S19A", "dswp-2014-2016-retagged-maor-2025.csv")
S01 = os.path.join("S01", "DominicaCodas.csv")
DIALOGUES = os.path.join("S01", "sperm-whale-dialogues.csv")
DIALOGUES_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
BROKEN_REC = "sw061b00"
SHA = {
    S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    S01: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
DEV_DATES = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
             "2015-03-19", "2015-03-26", "2015-03-31"]
REASONS = ["no focal label", "coda end unknown", "wearer calling or recent",
           "duplicate in history", "duplicate in target", "outcome unknown"]
LAMBDA = 1.0
TOL = 1e-10


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def num(s):
    """Finite float or None."""
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def coda_key(s):
    v = num(s)
    if v is None or v != int(v):
        return (s or "").strip()
    return str(int(v))


def parse_date(s):
    s = (s or "").strip()
    for sep in ("/", "-"):
        parts = s.split(sep)
        if len(parts) == 3 and all(p.isdigit() for p in parts) and len(parts[2]) == 4:
            d, m, y = (int(p) for p in parts)
            return "%04d-%02d-%02d" % (y, m, d)
    return None


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Row:
    __slots__ = ("idx", "tag", "rec", "start", "nclicks", "gaps", "end",
                 "focal", "code", "dup", "ts")


def split_broken_rec(rows, dialogue_rows):
    """dialogue_rows: (REC, TsTo string) pairs from S01. Relabel each row of
    BROKEN_REC in place with the only dialogue REC that belongs to the same
    tag and has an equal decimal TsTo. Returns {new REC: row count}."""
    index = {}
    for rec, ts in dialogue_rows:
        try:
            key = decimal.Decimal(ts.strip())
        except decimal.InvalidOperation:
            continue
        index.setdefault(key, set()).add(rec)
    out = Counter()
    for x in rows:
        if x.rec != BROKEN_REC:
            continue
        cands = [r for r in index.get(decimal.Decimal(x.ts.strip()), ())
                 if r.startswith(x.tag)]
        if len(cands) != 1:
            sys.exit("row %d (%s %s): %d S01 candidates" % (x.idx, x.tag, x.ts, len(cands)))
        x.rec = cands[0]
        out[x.rec] += 1
    return dict(out)


def restore_from_s01(data_dir, rows):
    path = os.path.join(data_dir, DIALOGUES)
    if sha256(path) != DIALOGUES_SHA:
        sys.exit("SHA-256 mismatch for %s" % DIALOGUES)
    pairs = [(r["REC"].strip(), r["TsTo"]) for r in read_rows(path)]
    return split_broken_rec(rows, pairs)


def load(data_dir):
    for rel, want in SHA.items():
        got = sha256(os.path.join(data_dir, rel))
        if got != want:
            sys.exit("SHA-256 mismatch for %s: %s" % (rel, got))

    s01_date = {}
    for r in read_rows(os.path.join(data_dir, S01)):
        s01_date[coda_key(r.get("codaNUM2018"))] = parse_date(r.get("Date"))

    rows = []
    for i, r in enumerate(read_rows(os.path.join(data_dir, S19A))):
        x = Row()
        x.idx = i
        x.tag = (r.get("Tag") or "").strip()
        x.rec = (r.get("REC") or "").strip()
        x.ts = r.get("TsTo") or ""
        x.start = num(x.ts)
        nc = num(r.get("nClicks"))
        x.nclicks = nc
        gaps = []
        if nc is not None:
            upper = int(min(nc, 41)) - 1
            for j in range(1, upper + 1):
                g = num(r.get("ICI%d" % j))
                if g is None or g <= 0:
                    break
                gaps.append(g)
        x.gaps = gaps
        if (x.start is not None and nc is not None and nc <= 41
                and len(gaps) == nc - 1):
            x.end = x.start + sum(gaps)
        else:
            x.end = None
        x.focal = (r.get("Focal") or "").strip()
        x.code = coda_key(r.get("codaNUM2018"))
        x.dup = False
        rows.append(x)
    bad = [x for x in rows if x.start is None]
    if bad:
        sys.exit("%d rows have no numeric TsTo" % len(bad))

    # tag date = most common S01 date of its joined codas
    per_tag = defaultdict(Counter)
    for x in rows:
        d = s01_date.get(x.code)
        if d:
            per_tag[x.tag][d] += 1
    tag_date = {}
    for tag in sorted({x.tag for x in rows}):
        c = per_tag.get(tag)
        if not c:
            tag_date[tag] = "unknown"
            continue
        best = max(c.values())
        tag_date[tag] = min(d for d, v in c.items() if v == best)
    return rows, tag_date


def flag_duplicates(rows, tag_date):
    by_date = defaultdict(list)
    for x in rows:
        by_date[tag_date[x.tag]].append(x)
    for date, rs in by_date.items():
        for a in rs:
            if a.focal != "1.0":
                continue
            for b in rs:
                if b.tag == a.tag or b.nclicks != a.nclicks:
                    continue
                if len(b.gaps) != len(a.gaps):
                    continue
                if all(abs(p - q) <= 0.002 + 1e-9 for p, q in zip(a.gaps, b.gaps)):
                    a.dup = True
                    b.dup = True


def evaluate_point(t, first, srows, has_focal):
    """Return (reason or '', y or None, feats dict or None)."""
    if not has_focal:
        return "no focal label", None, None
    started = [x for x in srows if x.start <= t]
    # 2 coda end unknown (started within (t-90, t])
    for x in started:
        if x.end is None and x.start > t - 90:
            return "coda end unknown", None, None
    # 3 wearer calling or recent
    for x in started:
        if x.focal == "1.0" and x.end is not None and x.end > t - 30:
            return "wearer calling or recent", None, None
    # latest-starting wearer row with unknown end -> quiet duration undefined
    latest_start = None
    for x in started:
        if x.focal == "1.0" and (latest_start is None or x.start > latest_start.start):
            latest_start = x
    if latest_start is not None and latest_start.end is None:
        return "coda end unknown", None, None
    # features (only rows finished by t)
    last_w = None
    n3_30 = n30_60 = 0
    fresh = old = 0
    for x in started:
        if x.end is None or x.end > t:
            continue
        if x.focal == "1.0":
            if last_w is None or x.end > last_w.end:
                last_w = x
        elif x.focal == "0.0":
            e = x.end
            if t - 30 < e <= t - 3:
                n3_30 += 1
            if t - 60 < e <= t - 30:
                n30_60 += 1
            if e > t - 3:
                fresh = 1
            if t - 13 < e <= t - 10:
                old = 1
    if last_w is None:
        q, nowy = t - first, 1
    else:
        q, nowy = t - last_w.end, 0
    feats = {"fresh": fresh, "old": old,
             "x": [math.log10(q), float(nowy), float(n3_30), float(n30_60)]}
    # outcome
    y = None
    for x in srows:
        if x.focal == "1.0" and t < x.start <= t + 5:
            y = 1
            break
    if y is None and any(x.start > t + 5 for x in srows):
        y = 0
    # 4 duplicate in history
    for x in started:
        if x.dup and (x.end is None or x.end >= t - 60):
            return "duplicate in history", y, feats
    if last_w is not None and last_w.dup:
        return "duplicate in history", y, feats
    # 5 duplicate in target
    for x in srows:
        if x.dup and t < x.start <= t + 5:
            return "duplicate in target", y, feats
    # 6 outcome unknown
    if y is None:
        return "outcome unknown", None, feats
    return "", y, feats


def build_grid(rows, tag_date):
    focal_tags = {x.tag for x in rows if x.focal != ""}
    streams = defaultdict(list)
    for x in rows:
        streams[(x.tag, x.rec)].append(x)
    points = []
    for (tag, rec), srows in streams.items():
        if len(srows) < 2:
            continue
        srows.sort(key=lambda r: (r.start, r.idx))
        first = min(x.start for x in srows)
        last = max(x.start for x in srows)
        k = 0
        while True:
            t = first + 30 + k
            if not t < last:
                break
            reason, y, feats = evaluate_point(t, first, srows, tag in focal_tags)
            points.append({"tag": tag, "rec": rec, "k": k, "t": t,
                           "date": tag_date[tag], "reason": reason,
                           "y": y, "feats": feats})
            k += 1
    return points


# ---------------- ridge logistic regression ----------------

def solve(a, b):
    """Gaussian elimination with partial pivoting; a is n x n, b length n."""
    n = len(b)
    m = [list(a[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if m[p][c] == 0:
            raise ZeroDivisionError("singular system")
        m[c], m[p] = m[p], m[c]
        piv = m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / piv
            if f:
                rr, rc = m[r], m[c]
                for j in range(c, n + 1):
                    rr[j] -= f * rc[j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))
        x[i] = s / m[i][i]
    return x


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def standardizer(X):
    n, p = len(X), len(X[0])
    mu = [sum(r[j] for r in X) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = sum((r[j] - mu[j]) ** 2 for r in X) / n
        s = math.sqrt(v)
        sd.append(s if s > 0 else 1.0)
    return mu, sd


def fit(X, y):
    mu, sd = standardizer(X)
    Z = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(len(r))] for r in X]
    d = len(Z[0])
    w = [0.0] * d
    for _ in range(200):
        g = [LAMBDA * w[j] if j else 0.0 for j in range(d)]
        H = [[(LAMBDA if (i == j and i) else 0.0) for j in range(d)] for i in range(d)]
        for z, yi in zip(Z, y):
            pr = sigmoid(sum(a * b for a, b in zip(w, z)))
            r = pr - yi
            s = pr * (1.0 - pr)
            for i in range(d):
                zi = z[i]
                g[i] += r * zi
                si = s * zi
                Hi = H[i]
                for j in range(i, d):
                    Hi[j] += si * z[j]
        for i in range(d):
            for j in range(i):
                H[i][j] = H[j][i]
        step = solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(s) for s in step) < TOL:
            return mu, sd, w
    raise RuntimeError("Newton did not converge")


def predict(model, X):
    mu, sd, w = model
    out = []
    for r in X:
        z = w[0] + sum(w[j + 1] * (r[j] - mu[j]) / sd[j] for j in range(len(r)))
        out.append(sigmoid(z))
    return out


def brier(p, y):
    return sum((a - b) ** 2 for a, b in zip(p, y)) / len(y)


def mh_rd(pts, key):
    num_, den = 0.0, 0.0
    strata = defaultdict(list)
    for p in pts:
        strata[key(p)].append(p)
    for s in strata.values():
        n1 = sum(1 for p in s if p["feats"]["fresh"])
        n0 = len(s) - n1
        if n1 == 0 or n0 == 0:
            continue
        a = sum(p["y"] for p in s if p["feats"]["fresh"])
        c = sum(p["y"] for p in s if not p["feats"]["fresh"])
        N = n1 + n0
        num_ += (a * n0 - c * n1) / N
        den += n1 * n0 / N
    return num_ / den if den else float("nan")


def main(argv):
    args = list(argv[1:])
    dump = None
    if "--dump" in args:
        i = args.index("--dump")
        dump = args[i + 1]
        del args[i:i + 2]
    as_released = "--as-released" in args
    if as_released:
        args.remove("--as-released")
    if args == ["--self-test"]:
        return self_test()
    if len(args) != 1:
        sys.exit(__doc__)
    rows, tag_date = load(args[0])
    if as_released:
        print("REC labels as released (earlier version)")
    else:
        moved = restore_from_s01(args[0], rows)
        print("sw061b00 split by S01 sections: " +
              ", ".join("%s=%d" % kv for kv in sorted(moved.items())))
    flag_duplicates(rows, tag_date)
    points = build_grid(rows, tag_date)

    print("rows %d, duplicate-flagged rows %d" % (len(rows), sum(x.dup for x in rows)))
    print("tag dates: " + ", ".join("%s=%s" % kv for kv in sorted(tag_date.items())))
    print()
    print("Grid accounting per date")
    hdr = ["date", "candidates", "retained"] + REASONS
    print("\t".join(hdr))
    tot = Counter()
    for d in sorted({p["date"] for p in points}):
        ps = [p for p in points if p["date"] == d]
        c = Counter(p["reason"] for p in ps)
        tot["candidates"] += len(ps)
        tot[""] += c[""]
        for r in REASONS:
            tot[r] += c[r]
        print("\t".join([d, str(len(ps)), str(c[""])] + [str(c[r]) for r in REASONS]))
    print("\t".join(["TOTAL", str(tot["candidates"]), str(tot[""])] +
                    [str(tot[r]) for r in REASONS]))
    recon = tot[""] + sum(tot[r] for r in REASONS)
    print("reconciled: retained + reasons = %d, candidates = %d, %s" %
          (recon, tot["candidates"], "OK" if recon == tot["candidates"] else "MISMATCH"))
    print()

    dev = [p for p in points if p["reason"] == "" and p["date"] in DEV_DATES]
    dates = [d for d in DEV_DATES if any(p["date"] == d for p in dev)]

    def design(ps, cue):
        return [p["feats"]["x"] + ([float(p["feats"][cue])] if cue else []) for p in ps]

    print("Leave-one-development-date-out Brier")
    print("date\tn\tbaseline\tfresh\tplacebo\tfresh_coef_std")
    gains, gains_p = [], []
    for d in dates:
        tr = [p for p in dev if p["date"] != d]
        te = [p for p in dev if p["date"] == d]
        ytr = [p["y"] for p in tr]
        yte = [p["y"] for p in te]
        res = {}
        coef = None
        for name, cue in (("baseline", None), ("fresh", "fresh"), ("placebo", "old")):
            m = fit(design(tr, cue), ytr)
            res[name] = brier(predict(m, design(te, cue)), yte)
            if name == "fresh":
                coef = m[2][-1]
        gains.append(res["baseline"] - res["fresh"])
        gains_p.append(res["baseline"] - res["placebo"])
        print("%s\t%d\t%.10f\t%.10f\t%.10f\t%+.6f" %
              (d, len(te), res["baseline"], res["fresh"], res["placebo"], coef))
    G = sum(gains) / len(gains)
    Gp = sum(gains_p) / len(gains_p)
    print("G  (baseline - fresh)   = %.10e" % G)
    print("Gp (baseline - placebo) = %.10e" % Gp)
    print("per-date fresh gain > 0 on %d of %d dates" % (sum(g > 0 for g in gains), len(gains)))
    print()
    print("retained dev points %d, Y=1 %d, fresh=1 %d" %
          (len(dev), sum(p["y"] for p in dev), sum(p["feats"]["fresh"] for p in dev)))
    print("MH risk difference (fresh - not), tag-stratified  = %.10f" %
          mh_rd(dev, lambda p: p["tag"]))
    print("MH risk difference (fresh - not), date-stratified = %.10f" %
          mh_rd(dev, lambda p: p["date"]))

    if dump:
        points.sort(key=lambda p: (p["tag"], p["rec"], p["k"]))
        with open(dump, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["tag", "rec", "k", "reason", "y", "fresh", "old",
                        "x0", "x1", "x2", "x3"])
            for p in points:
                fe = p["feats"]
                w.writerow([p["tag"], p["rec"], p["k"], p["reason"],
                            "" if p["y"] is None else p["y"],
                            "" if fe is None else fe["fresh"],
                            "" if fe is None else fe["old"]] +
                           (["", "", "", ""] if fe is None else [repr(v) for v in fe["x"]]))
        print("dump written: %d points" % len(points))


def self_test():
    def row(i, tag, rec, ts, focal="0.0"):
        x = Row()
        x.idx, x.tag, x.rec, x.ts, x.start = i, tag, rec, ts, float(ts)
        x.nclicks, x.gaps, x.focal, x.code, x.dup = 5.0, [0.2] * 4, focal, "", False
        x.end = x.start + 0.8
        return x
    pairs = [("sw061b002", "50.0"), ("sw061b002", "80.125"), ("sw061b003", "1000"),
             ("sw061b003", "1040.5"), ("sw070a002", "50.0")]
    rs = [row(0, "sw061b", BROKEN_REC, "50"), row(1, "sw061b", BROKEN_REC, "80.1250"),
          row(2, "sw061b", BROKEN_REC, "1000.0", "1.0"), row(3, "sw061b", BROKEN_REC, "1040.50"),
          row(4, "sw061b", "sw061b001_7", "50.0")]
    before = build_grid(rs, {"sw061b": "d"})
    assert any(p["reason"] == "" and p["y"] == 0 and 81 < p["t"] < 999 for p in before)
    assert split_broken_rec(rs, pairs) == {"sw061b002": 2, "sw061b003": 2}
    assert [x.rec for x in rs] == ["sw061b002"] * 2 + ["sw061b003"] * 2 + ["sw061b001_7"]
    after = build_grid(rs, {"sw061b": "d"})
    assert not any(80.125 < p["t"] < 1000 for p in after)
    print("checker self-test passed")


if __name__ == "__main__":
    main(sys.argv)
