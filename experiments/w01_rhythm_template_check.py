"""Separately written recount of w01_rhythm_template.py, plus a post hoc
two-way year bootstrap (written after the first run; see the results page).

It parses the CSV itself (no closing.py), rebuilds the W01 selection and
trigger, the template peers and the primary verdict. The two-way bootstrap
resamples years once per draw and applies that draw to both the forecasts
and the peer pool, so peers reused across forecasts are resampled with
their own year.

python3 -I experiments/w01_rhythm_template_check.py S02/pacific_coda_data.csv
"""
import csv
import hashlib
import math
import random
import statistics
import sys
from pathlib import Path

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        sys.exit("S02 checksum mismatch")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            ici = [float(r[f"ICI{i}"] or 0) for i in range(1, 31)]
            while ici and ici[-1] == 0:
                ici.pop()
            if len(ici) < 8:
                continue
            first = ici[:8]
            if min(first) < .015 - 1e-8 or max(first[:2]) > .23 + 1e-7:
                continue
            j = 1 if first[1] > first[0] else 0
            seg = first[j + 1:j + 7] if first[j] >= .1 - 1e-10 else first[:6]
            pace = statistics.median(seg)
            if not .030 <= pace <= .060:
                continue
            trig = None
            for i in range(7, len(ici)):
                if ici[i] >= .1:
                    trig = i + 1
                    break
            out.append(dict(line=line, year=r["date"][:4], loc=r["loc"], ici=ici, trig=trig))
    return out


def candidates(f, pool):
    """All other-year eligible peers sorted by distance (ties by CSV line)."""
    k = f["trig"]
    a = [math.log(x) for x in f["ici"][:k - 1]]
    res = []
    for p in pool:
        q = p["ici"]
        if p["year"] == f["year"] or len(q) < k:
            continue
        if k - 1 > 7 and max(q[7:k - 1]) >= .1:
            continue
        b = [math.log(x) for x in q[:k - 1]]
        d = math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))
        res.append((d, p["line"], p["year"], len(q) - k <= 2, q[k - 1] >= .1))
    res.sort(key=lambda t: (t[0], t[1]))
    return res


def evaluate(forecasts, w, K=10, minpeers=5):
    """w maps year -> copies. Returns excess and contrast C."""
    num = den = 0.0
    cs = []
    for f, cand in forecasts:
        wf = w.get(f["year"], 0)
        if not wf:
            continue
        got = hit = 0.0
        tr = [0.0, 0.0]
        un = [0.0, 0.0]
        for d, line, yr, ok, trig in cand:
            c = w.get(yr, 0)
            if not c:
                continue
            take = min(c, K - got)
            got += take
            hit += take * ok
            (tr if trig else un)[0] += take * ok
            (tr if trig else un)[1] += take
            if got >= K:
                break
        if got < minpeers:
            continue
        e = hit / got
        num += wf * ((len(f["ici"]) - f["trig"] <= 2) - e)
        den += wf
        if tr[1] and un[1]:
            cs.append((wf, tr[0] / tr[1] - un[0] / un[1]))
    ex = num / den if den else None
    c = sum(a * b for a, b in cs) / sum(a for a, _ in cs) if cs else None
    return ex, c, den


def main():
    rows = read(Path(sys.argv[1]))
    fc = [(f, candidates(f, rows)) for f in rows if f["trig"]]
    years = sorted({r["year"] for r in rows})
    ones = {y: 1 for y in years}
    print(f"recount: {len(rows)} eligible, {len(fc)} forecasts, "
          f"{sum(len(f['ici']) - f['trig'] <= 2 for f, _ in fc)} within two")
    scored = [(f, c) for f, c in fc if len(c) >= 5]
    O = sum(len(f["ici"]) - f["trig"] <= 2 for f, _ in scored)
    E = sum(statistics.mean(t[3] for t in c[:10]) for _, c in scored)
    ex, cval, n = evaluate(fc, ones)
    print(f"recount primary: {O}/{len(scored)} vs {E:.2f}, excess {ex:+.4f}; contrast {cval:+.4f}")

    def without(f_ok):
        sub = [(f, c) for f, c in scored if f_ok(f)]
        o = sum(len(f["ici"]) - f["trig"] <= 2 for f, _ in sub)
        e = sum(statistics.mean(t[3] for t in c[:10]) for _, c in sub)
        return (o - e) / len(sub)
    d1 = without(lambda f: not (f["loc"] == "GAL" and f["year"] == "2013"))
    d2 = without(lambda f: not (f["loc"] == "JPN_Og" and f["year"] in ("2007", "2008")))
    print(f"recount without GAL 2013 {d1:+.4f}; without JPN_Og 2007-2008 {d2:+.4f}")

    # One-way (focal years only), as in the main scorer but recomputed here.
    rng = random.Random(7)
    fy = sorted({f["year"] for f, _ in scored})
    one = []
    for _ in range(9999):
        draw = [rng.choice(fy) for _ in fy]
        num = den = 0.0
        for y in draw:
            for f, c in scored:
                if f["year"] == y:
                    num += (len(f["ici"]) - f["trig"] <= 2) - statistics.mean(t[3] for t in c[:10])
                    den += 1
        one.append(num / den)
    one.sort()
    lo, hi = one[249], one[9749]
    print(f"recount one-way year bootstrap: {lo:+.4f} to {hi:+.4f}")
    verdict = ("SURVIVES" if ex >= .03 and lo > 0 and d1 > 0 and d2 > 0 else
               "RIVAL EXPLAINS" if ex <= .01 or (lo <= 0 and ex < .03) else "INCONCLUSIVE")
    print("recount verdict:", verdict)

    # Post hoc, after the blind review: abstentions, per-year counts,
    # the wider 2007-2008 drop, leaving out 1985, and peers restricted to
    # those that also crossed 100 ms at the trigger gap. Such peers are
    # themselves W01 forecasts at the same click in other years, so the
    # last line compares W01 with W01 (is its hit rate similar across
    # years?). Post hoc, after independent review: it is not a rival and
    # gives no verdict.
    print(f"POST HOC abstain {len(fc) - len(scored)} (fewer than 5 peers)")
    byy = {}
    for f, c in scored:
        o, e = byy.get(f["year"], (0, 0.0))
        byy[f["year"]] = (o + (len(f["ici"]) - f["trig"] <= 2),
                          e + statistics.mean(t[3] for t in c[:10]))
    for y in sorted(byy):
        n = sum(1 for f, _ in scored if f["year"] == y)
        print(f"POST HOC year {y}: {byy[y][0]}/{n} vs {byy[y][1]:.2f}")
    d3 = without(lambda f: not (f["year"] in ("2007", "2008") and f["loc"] != "GAL"))
    print(f"POST HOC without all non-GAL 2007-2008 blocks {d3:+.4f}")
    no85 = [(f, c) for f, c in scored if f["year"] != "1985"]
    e85 = without(lambda f: f["year"] != "1985")
    fy2 = sorted({f["year"] for f, _ in no85})
    rng = random.Random(13)
    vals = []
    for _ in range(9999):
        num = den = 0.0
        for y in (rng.choice(fy2) for _ in fy2):
            for f, c in no85:
                if f["year"] == y:
                    num += (len(f["ici"]) - f["trig"] <= 2) - statistics.mean(t[3] for t in c[:10])
                    den += 1
        vals.append(num / den)
    vals.sort()
    print(f"POST HOC without 1985: excess {e85:+.4f} on {len(no85)} "
          f"(one-way year bootstrap {vals[249]:+.4f} to {vals[9749]:+.4f})")
    so = se = sn = 0
    for f, c in fc:
        tp = [t for t in c if t[4]][:10]
        if len(tp) >= 5:
            so += len(f["ici"]) - f["trig"] <= 2
            se += statistics.mean(t[3] for t in tp)
            sn += 1
    print(f"POST HOC W01 against other-year W01 forecasts at the same click "
          f"(peers that also crossed 100 ms at the trigger gap): "
          f"{so}/{sn} vs {se:.2f}, difference {(so - se) / sn:+.4f}")

    # Post hoc: two-way bootstrap over all years in the pool.
    rng = random.Random(11)
    exs, cs = [], []
    for _ in range(1999):
        w = {}
        for _ in years:
            y = rng.choice(years)
            w[y] = w.get(y, 0) + 1
        e, c, _ = evaluate(fc, w)
        if e is not None:
            exs.append(e)
        if c is not None:
            cs.append(c)
    exs.sort()
    cs.sort()
    q = lambda v, p: v[int(p * len(v))]
    print(f"POST HOC two-way year bootstrap (1,999 draws, {len(years)} years): "
          f"excess {q(exs, .025):+.4f} to {q(exs, .975):+.4f}; "
          f"contrast {q(cs, .025):+.4f} to {q(cs, .975):+.4f}")


if __name__ == "__main__":
    main()
