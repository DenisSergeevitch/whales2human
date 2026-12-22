"""Two-way timing on two-tag dates: emission lag and travel time from codas
recorded on both tags, without synchronising the tags' clocks.

Plan: experiments/two-way-timing-plan.md (frozen before the lags were computed).
Input: S19A retagged table (SOURCES.md#s19a-retagged-deployment), outside the
checkout. Standard library only.

    python3 -I experiments/two_way_timing.py "$D/S19A/retag.csv"
"""
import collections
import csv
import hashlib
import itertools
import math
import sys

SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {"sw106a": "2014-04-16", "sw106b": "2014-04-16", "sw114a": "2014-04-24", "sw114b": "2014-04-24",
         "sw119a": "2014-04-29", "sw119b": "2014-04-29", "sw078a": "2015-03-19", "sw078b": "2015-03-19",
         "sw078c": "2015-03-19", "sw090a": "2015-03-31", "sw090b": "2015-03-31", "sw091a": "2015-04-01",
         "sw091b": "2015-04-01", "sw100a": "2015-04-10", "sw100b": "2015-04-10"}
# Post hoc, after review: per-wearer IPI signatures (ms) published by #747 (theories/current/pair-voice.md)
SIGNATURES = {"sw090a": 3.458, "sw090b": 3.342, "sw091a": 2.917, "sw091b": 3.108, "sw119a": 3.150, "sw119b": 2.933}
GAP_TOL, MIN_MATCH, OFF_WIN, PAIR_WIN, CLOSE, SLACK = 0.001, 5, 1.5, 2.0, 0.5, 0.002


def read(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        sys.exit("S19A checksum mismatch")
    recs = collections.defaultdict(list)
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8").splitlines()), start=2):
        if r["Tag"] not in DATES or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        if n < 4 or n - 1 > 40:
            continue
        ici = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
        if any(g <= 0 for g in ici):
            continue
        ipis = sorted(float(r[f"IPI{k}"]) for k in range(1, n + 1) if r.get(f"IPI{k}") and float(r[f"IPI{k}"]) > 0)
        ipi = (ipis[len(ipis) // 2] if len(ipis) % 2 else (ipis[len(ipis) // 2 - 1] + ipis[len(ipis) // 2]) / 2) \
            if len(ipis) >= 3 else None
        recs[(r["Tag"], r["REC"])].append(dict(row=i, t=float(r["TsTo"]), n=n, ici=ici, focal=r["Focal"] == "1.0", ipi=ipi))
    return recs


def same(a, b):
    return a["n"] == b["n"] and all(abs(x - y) < GAP_TOL for x, y in zip(a["ici"], b["ici"]))


def matches(ca, cb):
    cand = [(a, b) for a in ca for b in cb if same(a, b)]
    if len(cand) < MIN_MATCH:
        return []
    off, cnt = collections.Counter(round(b["t"] - a["t"]) for a, b in cand).most_common(1)[0]
    if cnt < MIN_MATCH:
        return []
    keep = [(a, b) for a, b in cand if abs(b["t"] - a["t"] - off) <= OFF_WIN]
    na = collections.Counter(a["row"] for a, _ in keep)
    nb = collections.Counter(b["row"] for _, b in keep)
    return [(a, b) for a, b in keep if na[a["row"]] == 1 and nb[b["row"]] == 1]


def main():
    recs = read(sys.argv[1])
    by_date = collections.defaultdict(list)
    for k in recs:
        by_date[DATES[k[0]]].append(k)
    pairs, summary = [], []
    for d in sorted(by_date):
        nm = na = nb = nd = 0
        for ka, kb in itertools.combinations(sorted(by_date[d]), 2):
            if ka[0] == kb[0]:
                continue
            m = matches(recs[ka], recs[kb])
            X = [(a, b) for a, b in m if a["focal"] and not b["focal"]]   # credited to wearer of ka
            Y = [(a, b) for a, b in m if b["focal"] and not a["focal"]]   # credited to wearer of kb
            nm, na, nb, nd = nm + len(m), na + len(X), nb + len(Y), nd + sum(a["focal"] and b["focal"] for a, b in m)
            for (xa, xb), (ya, yb) in itertools.product(X, Y):
                da, db = ya["t"] - xa["t"], yb["t"] - xb["t"]
                if abs(da) <= PAIR_WIN and abs(db) <= PAIR_WIN:
                    tau, lag = (da - db) / 2, (da + db) / 2
                    pairs.append(dict(date=d, A=ka[0], B=kb[0], views=((xa, xb), (ya, yb)), rec=(ka[1], kb[1]), rows=(xa["row"], xb["row"], ya["row"], yb["row"]),
                                      da=da, db=db, tau=tau, L=lag, t=xa["t"],
                                      close=abs(da) <= CLOSE and abs(db) <= CLOSE,
                                      blind=abs(lag) <= tau + SLACK))
        summary.append((d, nm, na, nb, nd))
    print("date        matched  credited-to-first-tag  credited-to-second-tag  disputed(both Focal)")
    for d, nm, na, nb, nd in summary:
        print(f"  {d}  {nm:5d}  {na:5d}  {nb:5d}  {nd:5d}")
    print(f"\ncross-wearer pairs (|delta| <= {PAIR_WIN} s on both tags): {len(pairs)}")
    print("date        A       B       rows X(a,b) Y(a,b)        delta_a ms  delta_b ms  2tau ms   L ms    class  close")
    for p in sorted(pairs, key=lambda p: (p["date"], p["rec"], p["t"])):
        print(f"  {p['date']}  {p['A']}  {p['B']}  {p['rows']}  {p['da']*1e3:+9.1f}  {p['db']*1e3:+9.1f}  "
              f"{2*p['tau']*1e3:+6.1f}  {p['L']*1e3:+8.1f}  {'blind' if p['blind'] else 'seq'}   {p['close']}")
    # validity checks (plan: falsify the approach)
    bad = [p for p in pairs if 2 * p["tau"] < -SLACK]
    jumps = []
    srt = sorted(pairs, key=lambda p: (p["rec"], p["t"]))
    for p, q in zip(srt, srt[1:]):
        if p["rec"] == q["rec"] and abs(q["t"] - p["t"]) < 10 and abs(q["tau"] - p["tau"]) > 0.010:
            jumps.append((p["rows"], q["rows"]))
    print(f"\nvalidity: 2tau < -2 ms in {len(bad)} pairs; tau jumps > 10 ms within 10 s: {len(jumps)}")
    print(f"2tau positive in {sum(p['tau'] > 0 for p in pairs)}/{len(pairs)}; tau range "
          f"{min(p['tau'] for p in pairs)*1e3:.2f} to {max(p['tau'] for p in pairs)*1e3:.2f} ms" if pairs else "")
    close = [p for p in pairs if p["close"]]
    nb_ = sum(p["blind"] for p in close)
    print(f"\nclose pairs (|delta| <= {CLOSE} s on both tags): {len(close)}; blind {nb_}, sequential {len(close) - nb_}")
    if close:
        absl = sorted(abs(p["L"]) * 1e3 for p in close)
        print("  |L| ms sorted: " + ", ".join(f"{x:.2f}" for x in absl))
    if bad or jumps:
        verdict = "inconclusive (matches or credits unreliable)"
    elif len(close) < 8:
        verdict = "inconclusive (too few close pairs)"
    elif nb_ >= len(close) / 2:
        verdict = "simultaneous emission supported for these tagged pairs (exploratory)"
    elif len(close) - nb_ >= 0.8 * len(close):
        verdict = "travel time cannot explain the arrival order for these pairs"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")
    print("\ndescriptive: leader in close pairs (L > 0 means the first-tag wearer A started first)")
    for d in sorted({p["date"] for p in close}):
        cs = [p for p in close if p["date"] == d]
        k, n = sum(p["L"] > 0 for p in cs), len(cs)
        pv = min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n)
        print(f"  {d} {cs[0]['A']} first {k}, {cs[0]['B']} first {n - k} (two-sided binomial p {pv:.3f})")
    if "--ipi" in sys.argv:
        ipi_check(pairs)


def ipi_check(pairs):
    """Post hoc, after review (2026-12-22): does each coda's pulse interval sit nearer the
    signature of the wearer it is credited to? Rule and signatures from #747."""
    print("\nPOST HOC (after review): IPI of each paired coda against #747's signatures")
    print("date        pair rows (X on a, Y on b)  X link IPI  nearer  Y link IPI  nearer  close")
    agree = tot = 0
    for p in sorted(pairs, key=lambda p: (p["date"], p["t"])):
        out = []
        for (va, vb), who in zip(p["views"], (p["A"], p["B"])):
            if va["ipi"] is None or vb["ipi"] is None:
                out.append(("  n/a ", "-"))
                continue
            link = (va["ipi"] + vb["ipi"]) / 2
            other = p["B"] if who == p["A"] else p["A"]
            ok = abs(link - SIGNATURES[who]) < abs(link - SIGNATURES[other])
            agree, tot = agree + ok, tot + 1
            out.append((f"{link:6.3f}", "credited" if ok else "OTHER"))
        print(f"  {p['date']}  {p['rows'][0]}/{p['rows'][3]}  {out[0][0]}  {out[0][1]:8s}  {out[1][0]}  {out[1][1]:8s}  {p['close']}")
    print(f"codas nearer the credited wearer's signature: {agree}/{tot}")


if __name__ == "__main__":
    main()
