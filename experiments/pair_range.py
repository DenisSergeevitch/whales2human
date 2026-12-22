"""Pair distance from codas heard on two tags. Read pair-range-plan.md first.

Times are seconds on each tag's own clock (S01 TsTo). For one coda heard on
tags a and b, d = t_b - t_a = off + rho*t + s*r/c, s = +1 when the caller wears
tag a and -1 when it wears tag b. Within a bout, changes in d measure changes
in the distance r. Links in both directions separate the clock trend rho.

    python3 -I experiments/pair_range.py "$D"            # acoustic part only
    python3 -I experiments/pair_range.py "$D" --depth    # + S06 vertical rival
    python3 -I experiments/pair_range.py --selftest      # floor-index and fit tests
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, floor, sqrt
from pathlib import Path

C = 1500.0
TOL = 0.002
WINDOW = 1.5
BOUT_GAP = 120.0
MIN_STEP = 3.0
MAX_SPEED = 4.0
PAIRS = {}
HERE = Path(__file__).resolve().parent
HASHES = {name: sha for sha, name in (line.split() for line in
          (HERE / "pair-range.sha256").read_text().splitlines())}
S06 = {"078a": "sw15_078a", "078c": "sw15_078c", "090a": "sw15_090a",
       "090b": "sw15_090b", "091a": "sw15_091a", "091b": "sw15_091b",
       "119a": "sw14_119a", "119b": "sw14_119b"}
# Tag release cutoffs (s) used by W02 and T01; depth after these is not used.
STOP = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Unexpected version of {name}")
    return path


def read(root):
    rows = []
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, n))
            t0 = float(r["TsTo"])
            clicks, t = [t0], t0
            for g in gaps:
                t += g
                clicks.append(t)
            rows.append(dict(row=i, rec=r["REC"], tag=r["REC"][2:6], n=n,
                             gaps=gaps, t=t0, clicks=clicks,
                             wearer=r["Whale"] == "1"))
    return rows


def dates(root, rows):
    num = {}
    with checked(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
            newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            num[(r["REC"], round(float(r["TsTo"]), 3), int(r["nClicks"]))] = r["codaNUM2018"]
    date = {}
    with checked(root, "S01/DominicaCodas.csv").open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            date[r["codaNUM2018"]] = r["Date"].replace("/", "-")
    found = defaultdict(Counter)
    for r in rows:
        k = num.get((r["rec"], round(r["t"], 3), r["n"]))
        found[r["tag"]][date.get(k, "unmatched")] += 1
    return found


def link(rows):
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    marks = {tag: sorted(c for r in rs for c in r["clicks"]) for tag, rs in by_tag.items()}
    days = defaultdict(list)
    for tag in by_tag:
        days[tag[:3]].append(tag)
    pairs, report = {}, []
    for day in sorted(days):
        for a, b in combinations(sorted(days[day]), 2):
            cand = [(x, y) for x, y in product(by_tag[a], by_tag[b])
                    if x["n"] == y["n"] >= 3 and min(x["gaps"]) > 0 and min(y["gaps"]) > 0
                    and max(abs(p - q) for p, q in zip(x["gaps"], y["gaps"])) < TOL]
            bins = Counter(round(y["t"] - x["t"]) for x, y in cand)
            top = bins.most_common(2)
            if not top or top[0][1] < 5 or (len(top) > 1 and top[0][1] == top[1][1]):
                report.append((a, b, "no anchor", len(cand)))
                continue
            mode = top[0][0]
            kept = [(x, y) for x, y in cand if abs(y["t"] - x["t"] - mode) <= WINDOW]
            report.append((a, b, f"offset {mode} s", len(cand), len(kept)))
            pairs[(a, b)] = (mode, kept, len(cand) - len(kept))
    return pairs, report, marks


def competing(r, marks):
    own = set(r["clicks"])
    ms = marks[r["tag"]]
    for c in r["clicks"]:
        # nearby annotated clicks from any other row on the same tag
        lo, hi = 0, len(ms)
        while lo < hi:
            m = (lo + hi) // 2
            if ms[m] < c - TOL:
                lo = m + 1
            else:
                hi = m
        while lo < len(ms) and ms[lo] <= c + TOL:
            if ms[lo] not in own:
                return True
            lo += 1
    return False


def direct(pairs, marks):
    out, counts = {}, {}
    for key, (mode, kept, outside) in pairs.items():
        mult = Counter(r["row"] for xy in kept for r in xy)
        c, links = Counter(outside_window=outside), []
        for x, y in kept:
            if mult[x["row"]] > 1 or mult[y["row"]] > 1:
                c["multiple"] += 1
            elif x["wearer"] and y["wearer"]:
                c["role 1 on both"] += 1
            elif not x["wearer"] and not y["wearer"]:
                c["role 1 on neither"] += 1
            elif competing(x, marks) or competing(y, marks):
                c["competing click"] += 1
            else:
                c["directed"] += 1
                links.append(dict(ta=x["t"], tb=y["t"], d=y["t"] - x["t"],
                                  s=1 if x["wearer"] else -1, ra=x["row"], rb=y["row"]))
        links.sort(key=lambda l: l["ta"])
        out[key], counts[key] = links, c
    return out, counts


def solve(A, y):
    """Least squares by normal equations with Gauss-Jordan elimination."""
    k = len(A[0])
    M = [[sum(r[i] * r[j] for r in A) for j in range(k)] + [sum(r[i] * v for r, v in zip(A, y))]
         for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda j: abs(M[j][i]))
        if abs(M[p][i]) < 1e-15:
            return None, None
        M[i], M[p] = M[p], M[i]
        for j in range(k):
            if j != i:
                f = M[j][i] / M[i][i]
                M[j] = [u - f * w for u, w in zip(M[j], M[i])]
    beta = [M[i][k] / M[i][i] for i in range(k)]
    # covariance diagonal: invert normal matrix separately
    N = [[sum(r[i] * r[j] for r in A) for j in range(k)] + [1.0 if i == j else 0.0 for j in range(k)]
         for i in range(k)]
    for i in range(k):
        p = max(range(i, k), key=lambda j: abs(N[j][i]))
        N[i], N[p] = N[p], N[i]
        piv = N[i][i]
        N[i] = [u / piv for u in N[i]]
        for j in range(k):
            if j != i:
                f = N[j][i]
                N[j] = [u - f * w for u, w in zip(N[j], N[i])]
    res = [v - sum(b * a for b, a in zip(beta, r)) for r, v in zip(A, y)]
    dof = len(y) - k
    s2 = sum(e * e for e in res) / dof if dof > 0 else float("nan")
    se = [sqrt(max(s2 * N[i][k + i], 0)) if dof > 0 else float("nan") for i in range(k)]
    return beta, se


def bouts(links):
    out, cur = [], []
    for l in links:
        if cur and l["ta"] - cur[-1]["ta"] > BOUT_GAP:
            out.append(cur)
            cur = []
        cur.append(l)
    if cur:
        out.append(cur)
    return out


def score(bout):
    n_ab = sum(l["s"] == 1 for l in bout)
    n_ba = len(bout) - n_ab
    span = bout[-1]["ta"] - bout[0]["ta"]
    tbar = sum(l["ta"] for l in bout) / len(bout)
    if n_ab >= 2 and n_ba >= 2 and len(bout) >= 5:
        A = [[1.0, l["ta"] - tbar, l["s"] / C, l["s"] * (l["ta"] - tbar) / C] for l in bout]
        beta, se = solve(A, [l["d"] for l in bout])
        if beta is not None:
            return dict(kind="two-way", span=span, dr=beta[3] * span, se=se[3] * span,
                        v=beta[3], rho=beta[1], r0=beta[2], r0se=se[2], n_ab=n_ab, n_ba=n_ba)
    main = 1 if n_ab >= n_ba else -1
    use = [l for l in bout if l["s"] == main]
    span1 = use[-1]["ta"] - use[0]["ta"] if use else 0
    if len(use) < 3 or span1 < 20:
        return dict(kind="excluded", why="fewer than 3 one-way links" if len(use) < 3
                    else "one-way span under 20 s", span=span1, n_ab=n_ab, n_ba=n_ba)
    tb = sum(l["ta"] for l in use) / len(use)
    beta, se = solve([[1.0, l["ta"] - tb] for l in use], [l["d"] for l in use])
    return dict(kind="one-way", span=span1, dr=main * C * beta[1] * span1,
                se=C * se[1] * span1, v=main * C * beta[1], dir=main, n_ab=n_ab, n_ba=n_ba)


def classify(b):
    floor_m = max(MIN_STEP, 2 * b["se"]) if b["se"] == b["se"] else float("inf")
    if b["dr"] < -floor_m:
        return "closing"
    if b["dr"] > floor_m:
        return "opening"
    return "stable"


def depth_at(series, t):
    """Depth at tag time t: last sample at or before t (floor), never later."""
    i = floor(10 * t)
    if i < 0 or i >= len(series):
        return float("nan")
    return float(series[i])


def load_depth(root, tag):
    from scipy.io import loadmat
    m = loadmat(checked(root, f"S06/{S06[tag]}prh10.mat"), squeeze_me=True,
                variable_names=["fs", "p"])
    if m["fs"] != 10 or m["p"].ndim != 1:
        raise ValueError(f"Check sample rate on {tag}")
    p = m["p"].astype(float)
    if tag in STOP:
        p = p[:STOP[tag] * 10]
    return p


def sign_p(k, n):
    return sum(comb(n, j) for j in range(k, n + 1)) / 2 ** n


def selftest():
    s = [0.0, 1.0, 2.0, 3.0]          # samples at 0.0, 0.1, 0.2, 0.3 s
    assert depth_at(s, 0.1999) == 1.0  # sample at 0.2 s is after t, excluded
    assert depth_at(s, 0.2) == 2.0
    assert depth_at(s, 0.0999999) == 0.0
    assert depth_at(s, 0.35) == 3.0 and depth_at(s, 0.4) != depth_at(s, 0.4)
    # synthetic bout: closing at 1 m/s with a clock trend; two-way fit recovers both
    links = [dict(ta=t, s=s_, d=5 + 1e-4 * t + s_ * (200 - t) / C)
             for t, s_ in [(0, 1), (10, -1), (20, 1), (30, -1), (40, 1), (50, -1)]]
    b = score(links)
    assert b["kind"] == "two-way" and abs(b["v"] + 1) < 1e-6 and abs(b["rho"] - 1e-4) < 1e-9
    # Post hoc (added after review, not in the frozen plan): one real caller on
    # tag a, credits alternating a/b, true 6 m approach over 120 s, zero clock
    # drift. The two-way fit cannot tell this from fixed range plus clock drift:
    # it returns no range change, q = 0 and -33.3 ppm of "drift".
    one = [dict(ta=float(t), s=1 if i % 2 == 0 else -1, d=5 + (50 - 0.05 * t) / C)
           for i, t in enumerate(range(0, 121, 10))]
    b = score(one)
    assert b["kind"] == "two-way" and classify(b) == "stable"
    assert abs(b["dr"]) < 1e-6 and abs(b["r0"]) < 1e-6 and abs(b["rho"] * 1e6 + 100 / 3) < 1e-6
    print("selftest passed")


def main():
    global C
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", type=Path)
    ap.add_argument("--depth", action="store_true")
    ap.add_argument("--speed", type=float, default=1500.0)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    C = a.speed
    rows = read(a.root)
    print(f"S01 rows {len(rows)}, tags {len({r['tag'] for r in rows})}, c = {C:g} m/s")
    found = dates(a.root, rows)
    pairs, report, marks = link(rows)
    print("\n## Tag pairs (same deployment day)")
    for line in report:
        print(" ", *line)
    links, counts = direct(pairs, marks)
    PAIRS.update(pairs)
    print("\n## Link dispositions per pair (candidate links reconciled)")
    total = Counter()
    for key in sorted(counts):
        mode, kept, outside = pairs[key]
        c = counts[key]
        total.update(c)
        print(f"  {key[0]}-{key[1]} candidates {len(kept) + outside} = " +
              " + ".join(f"{v} {k}" for k, v in sorted(c.items())))
    print("  all pairs", sum(total.values()), "=", dict(sorted(total.items())))
    both = sum(c["role 1 on both"] for c in counts.values())
    print(f"\n## Cross-view rule: {total['directed'] + 2 * both} role-1 rows match a row on another tag "
          f"the same day ({total['directed']} in directed links, {2 * both} in {both} links with role 1 "
          f"on both sides, excluded). Flagging both sides of every directed link marks "
          f"{2 * total['directed']} rows; the generic block would remove all {total['directed']} "
          "directed links, which are the measurement here. Each link is counted once.")
    print("\n## Dates from S01 DominicaCodas via S19A codaNUM2018")
    for tag in sorted({t for k in pairs for t in k}):
        print(f"  {tag}", dict(found[tag]))
    depth = {}
    if a.depth:
        for tag in sorted({t for k in pairs for t in k if t in S06}):
            depth[tag] = load_depth(a.root, tag)
    print("\n## Bouts")
    results = []
    excl = Counter()
    for key in sorted(links):
        both = found[key[0]] + found[key[1]]
        both.pop("unmatched", None)
        tagdate = max(both.items(), key=lambda kv: kv[1])[0] if both else "unmatched"
        for b in bouts(links[key]):
            sc = score(b)
            sc.update(pair=f"{key[0]}-{key[1]}", date=tagdate, start=b[0]["ta"],
                      end=b[-1]["ta"], n=len(b), rows=(b[0]["ra"], b[-1]["ra"]))
            if sc["kind"] == "excluded":
                excl[sc["why"]] += 1
                print(f"  {sc['pair']} {sc['date']} t {sc['start']:.1f}-{sc['end']:.1f} "
                      f"n {sc['n']} ({sc['n_ab']}/{sc['n_ba']}) excluded: {sc['why']}")
                continue
            sc["cls"] = classify(sc)
            if sc["kind"] == "two-way":
                sc["drift_bound"] = 0.0
            if depth and key[0] in depth and key[1] in depth:
                use = b if sc["kind"] == "two-way" else [l for l in b if l["s"] == sc["dir"]]
                f, l_ = use[0], use[-1]
                dz = [abs(depth_at(depth[key[0]], x["ta"]) - depth_at(depth[key[1]], x["tb"]))
                      for x in (f, l_)]
                sc["dz"] = dz
                sc["ddz"] = dz[1] - dz[0]
            results.append(sc)
    rho = defaultdict(float)
    for s in results:
        if s["kind"] == "two-way":
            rho[s["pair"]] = max(rho[s["pair"]], abs(s["rho"]))
    for s in results:
        if s["kind"] == "one-way":
            s["drift_bound"] = C * rho[s["pair"]] * s["span"] if s["pair"] in rho else None
        db = s["drift_bound"]
        extra = ""
        if s["kind"] == "two-way":
            extra = f" q {s['r0']:.2f} m se {s['r0se']:.2f} rho {s['rho'] * 1e6:+.1f} ppm"
        if "ddz" in s:
            extra += f" |dz| {s['dz'][0]:.1f}->{s['dz'][1]:.1f} m"
            if s["kind"] == "two-way" and all(s["r0"] >= z for z in s["dz"]):
                # horizontal at ends using r0 -/+ half change
                r1, r2 = s["r0"] - s["dr"] / 2, s["r0"] + s["dr"] / 2
                if r1 >= s["dz"][0] and r2 >= s["dz"][1]:
                    h = (sqrt(r1 ** 2 - s["dz"][0] ** 2), sqrt(r2 ** 2 - s["dz"][1] ** 2))
                    extra += f" horiz {h[0]:.0f}->{h[1]:.0f} m"
        flag = " SPEED FLAG" if abs(s["v"]) > MAX_SPEED else ""
        print(f"  {s['pair']} {s['date']} rows {s['rows'][0]}-{s['rows'][1]} t {s['start']:.1f}"
              f"-{s['end']:.1f} {s['kind']} n {s['n']} ({s['n_ab']}/{s['n_ba']}) span {s['span']:.0f} s "
              f"dr {s['dr']:+.1f} m se {s['se']:.1f} v {s['v']:+.2f} m/s -> {s['cls']}"
              + (f" drift<= {db:.1f} m" if db else " drift unknown" if db is None else "")
              + extra + flag)
    print("  excluded bouts", dict(excl), f"; bouts total {len(results) + sum(excl.values())} = "
          f"{len(results)} qualifying + {sum(excl.values())} excluded; directed links "
          f"{sum(map(len, links.values()))}")
    summarize(results, depth)
    exploratory(links)


def exploratory(links):
    """Post hoc (not in the frozen plan): two-way path difference per pair.

    q = c * (d for codas credited to tag a - d for codas credited to tag b) / 2
    after removing a linear clock trend fitted jointly. If each credited
    caller is right, q is the extra path to the other tag. If both groups
    came from one source, q is near zero whatever the distance, and any real
    range trend of that source is absorbed into the fitted clock trend.
    """
    print("\n## Exploratory, after scoring: two-way path difference q per tag pair")
    for key in sorted(links):
        ls = links[key]
        n_ab = sum(l["s"] == 1 for l in ls)
        if n_ab < 2 or len(ls) - n_ab < 2:
            print(f"  {key[0]}-{key[1]}: {n_ab}/{len(ls) - n_ab} links by direction, q not estimable")
            continue
        tbar = sum(l["ta"] for l in ls) / len(ls)
        for deg in (1, 2):
            A = [[1.0] + [((l["ta"] - tbar) / 3600) ** k for k in range(1, deg + 1)] + [l["s"] / C]
                 for l in ls]
            beta, se = solve(A, [l["d"] for l in ls])
            res = [l["d"] - sum(b * a for b, a in zip(beta, r)) for l, r in zip(ls, A)]
            rms = sqrt(sum(e * e for e in res) / len(res)) * 1000
            print(f"  {key[0]}-{key[1]} clock degree {deg}: links {n_ab}/{len(ls) - n_ab}, "
                  f"span {(ls[-1]['ta'] - ls[0]['ta']) / 3600:.2f} h, q = {beta[-1]:+.2f} m "
                  f"(se {se[-1]:.2f}), residual rms {rms:.2f} ms")
        # Codas credited to neither wearer, inside the directed span (+-10 min),
        # against the degree-2 clock line. For any source |d - off| <= L/c,
        # where L is the distance between the two tags.
        off = lambda t: beta[0] + sum(beta[k] * ((t - tbar) / 3600) ** k for k in (1, 2))
        mode, kept, _ = PAIRS[key]
        mult = Counter(r["row"] for xy in kept for r in xy)
        third = [1000 * (y["t"] - x["t"] - off(x["t"])) for x, y in kept
                 if not x["wearer"] and not y["wearer"] and mult[x["row"]] == 1
                 and mult[y["row"]] == 1 and ls[0]["ta"] - 600 <= x["t"] <= ls[-1]["ta"] + 600]
        if third:
            big = max(abs(v) for v in third)
            print(f"    third-voice links {len(third)}: residual {min(third):+.1f} to {max(third):+.1f} ms, "
                  f"so the tags were at least {C * big / 1000:.1f} m apart if these are travel times")


def summarize(results, depth):
    def tally(rs):
        c = Counter(s["cls"] for s in rs)
        k, n = c["closing"], c["closing"] + c["opening"]
        return c, k, n

    print("\n## Score")
    c, k, n = tally(results)
    print(f"  all qualifying bouts {len(results)}: closing {c['closing']}, opening {c['opening']}, "
          f"stable {c['stable']}; closing share {k}/{n}" +
          (f" = {k / n:.3f}, one-sided sign p = {sign_p(k, n):.4f}" if n else ""))
    by_date = defaultdict(list)
    for s in results:
        by_date[s["date"]].append(s)
    for d in sorted(by_date):
        cc, kk, nn = tally(by_date[d])
        print(f"  {d}: bouts {len(by_date[d])} closing {cc['closing']} opening {cc['opening']} "
              f"stable {cc['stable']}")
    big = max(by_date, key=lambda d: len(by_date[d]))
    cc, kk, nn = tally([s for s in results if s["date"] != big])
    print(f"  without {big}: closing {kk}/{nn}" + (f" = {kk / nn:.3f}" if nn else ""))
    tw = [s for s in results if s["kind"] == "two-way"]
    cc, kk, nn = tally(tw)
    print(f"  two-way (drift-free only if credits are right) bouts {len(tw)}: closing {cc['closing']} opening {cc['opening']} "
          f"stable {cc['stable']}")
    ow = [s for s in results if s["kind"] == "one-way"]
    robust = [s for s in ow if s["drift_bound"] is not None and abs(s["dr"]) > s["drift_bound"] + MIN_STEP]
    print(f"  one-way bouts {len(ow)}; with known drift bound {sum(s['drift_bound'] is not None for s in ow)}; "
          f"change exceeding drift bound + 3 m {len(robust)} "
          f"(closing {sum(s['cls'] == 'closing' for s in robust)}, opening {sum(s['cls'] == 'opening' for s in robust)})")
    print(f"  speed flags (|v| > {MAX_SPEED} m/s): {sum(abs(s['v']) > MAX_SPEED for s in results)}")
    if depth:
        cl = [s for s in results if s["cls"] == "closing"]
        withz = [s for s in cl if "ddz" in s]
        vert = [s for s in withz if s["ddz"] < 0 and abs(s["ddz"]) >= .8 * abs(s["dr"])]
        print(f"  vertical rival: closing bouts with depth on both tags {len(withz)}/{len(cl)}, "
              f"vertical-compatible {len(vert)}")
        op = [s for s in results if s["cls"] == "opening" and "ddz" in s]
        vo = [s for s in op if s["ddz"] > 0 and s["ddz"] >= .8 * s["dr"]]
        print(f"  (descriptive) opening bouts with depth {len(op)}, vertical-compatible {len(vo)}")
    if n < 6:
        verdict = "inconclusive (fewer than 6 non-stable bouts)"
    elif k / n <= .5:
        verdict = "refuted"
    else:
        dates_ok = sum(1 for d in by_date if len(by_date[d]) >= 2 and
                       tally(by_date[d])[0]["closing"] > tally(by_date[d])[0]["opening"])
        cc, kk2, nn2 = tally([s for s in results if s["date"] != big])
        ok = (k / n >= 2 / 3 and sign_p(k, n) <= .05 and dates_ok >= 2 and nn2 and kk2 / nn2 >= 2 / 3)
        ccw, kw, nw = tally(tw)
        if ok and nw and kw / nw <= .5:
            ok = False
        verdict = "supported" if ok else "inconclusive"
    print(f"\n## Verdict by the frozen rule: {verdict}")


if __name__ == "__main__":
    sys.exit(main())
