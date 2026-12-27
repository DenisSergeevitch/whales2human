"""Independent recount of run.py (pre-registered rules, no dup fix).

Written separately with the csv module, bisect and plain lists; it does not import run.py.
Usage: python3 -I experiments/hear-overlap-crossview/check.py S19A.csv out/results.txt --out DIR
Recomputes offsets, M1 totals, cluster counts, dev rule choices, held scores and the
verdict gate, compares each with results.txt and writes DIR/check.txt.
"""
import argparse, bisect, csv, math, os, statistics

PAIRS = [("sw090a", "sw090b", "dev"), ("sw119a", "sw119b", "held"), ("sw078a", "sw078c", "held"),
         ("sw078b", "sw078c", "held"), ("sw091a", "sw091b", "held"), ("sw133a", "sw133b", "held")]


def read(path):
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            n = int(float(r["nClicks"]))
            if n < 3 or n > 41:  # 40 ICI columns hold at most 41 clicks
                continue
            g = [float(r[f"ICI{j}"]) for j in range(1, n)]
            if any(x <= 0 for x in g):
                continue
            t = [float(r["TsTo"])]
            for x in g:
                t.append(t[-1] + x)
            date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
            rows[i] = (r["Tag"], date, t)
    return rows


def offset(rows, a, b):
    A = [v[2] for v in rows.values() if v[0] == a]
    B = [v[2] for v in rows.values() if v[0] == b]
    dl = []
    for x in A:
        gx = [x[i + 1] - x[i] for i in range(len(x) - 1)]
        for y in B:
            if len(y) == len(x) and all(abs((y[i + 1] - y[i]) - gx[i]) <= 0.002 for i in range(len(gx))):
                dl.append(y[0] - x[0])
    cnt = [sum(abs(u - v) < 0.5 for v in dl) for u in dl]
    m = max(cnt)
    mode = statistics.median([u for u, c in zip(dl, cnt) if c == m])
    return statistics.median([u for u in dl if abs(u - mode) < 1.0])


def ref_clicks(rows, tag, shift):
    L = sorted((t - shift, k) for k, v in rows.items() if v[0] == tag for t in v[2])
    return [x[0] for x in L], [x[1] for x in L]


def within(ts, x, tol=0.003 + 1e-9):
    i = bisect.bisect_left(ts, x - tol)
    return i < len(ts) and ts[i] <= x + tol


def nearest(ts, x, tol=0.003 + 1e-9):
    i = bisect.bisect_left(ts, x)
    best = None
    for j in (i - 1, i):
        if 0 <= j < len(ts) and abs(ts[j] - x) <= tol and (best is None or abs(ts[j] - x) < abs(ts[best] - x)):
            best = j
    return best


def judge(rows, a, b, o):
    ts, ow = ref_clicks(rows, b, o)
    mine = [k for k, v in rows.items() if v[0] == a]
    lag, hits = {}, {}
    for k in mine:
        c = rows[k][2]
        bestL, bestc = None, -1
        for L in sorted(range(-300, 301), key=lambda z: (abs(z), z)):
            s = sum(within(ts, x + L / 1000) for x in c)
            if s > bestc:
                bestL, bestc = L, s
        lag[k] = bestL / 1000
        hits[k] = [nearest(ts, x + lag[k]) for x in c]
    res = {}
    nref = {k: len(v[2]) for k, v in rows.items()}
    for k in mine:
        n = len(rows[k][2])
        got = [h for h in hits[k] if h is not None]
        m = len(set(got))
        if m < 3 or m < n / 2:
            res[k] = "absent"; continue
        owners = {ow[h] for h in got}
        if len(owners) > 1:
            res[k] = "split"; continue
        s = owners.pop()
        if m < n or nref[s] < n:
            res[k] = "missing"; continue
        if nref[s] == n:
            res[k] = "same"; continue
        extra = [ts[j] for j in range(len(ts)) if ow[j] == s and j not in set(got)]
        merged = False
        for q in mine:
            if q == k:
                continue
            cq = [x + lag[q] for x in rows[q][2]]
            if sum(any(abs(x - e) <= 0.003 + 1e-9 for x in cq) for e in extra) >= 2:
                merged = True; break
        res[k] = "merged" if merged else "extended"
    return res


def status(rows, tag):
    mine = [k for k, v in rows.items() if v[0] == tag]
    out = {}
    for k in mine:
        s0, e0 = rows[k][2][0], rows[k][2][-1]
        lab = "isolated"
        for q in mine:
            if q == k:
                continue
            cq = rows[q][2]
            if cq[0] <= e0 and s0 <= cq[-1]:
                lab = "overlapping"; break
            if any(s0 - 1.0 <= x <= e0 + 1.0 for x in cq):
                lab = "near"
        out[k] = lab
    return out


def partition_gap(t, g):
    parts, cur = [], [0]
    for i in range(1, len(t)):
        if t[i] - t[i - 1] > g:
            parts.append(frozenset(cur)); cur = []
        cur.append(i)
    parts.append(frozenset(cur))
    return frozenset(parts)


def partition_track(t, tau, gmax, c1):
    last, ivl, mem = [], [], []
    for i, x in enumerate(t):
        cands = []
        for j in range(len(last)):
            dt = x - last[j]
            if 0 < dt <= gmax:
                cost = abs(math.log(dt / ivl[j])) if ivl[j] is not None else c1
                cands.append((cost, -last[j], j))
        if cands:
            cands.sort()
            # exact-tie rule: same cost within 1e-12 -> latest last click
            c0 = cands[0][0]
            tied = [c for c in cands if abs(c[0] - c0) <= 1e-12]
            pick = min(tied, key=lambda c: c[1])
            if pick[0] <= tau:
                j = pick[2]
                ivl[j] = x - last[j]; last[j] = x; mem[j].append(i)
                continue
        last.append(x); ivl.append(None); mem.append([i])
    return frozenset(frozenset(m) for m in mem)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("results"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = read(a.csv)
    out = []
    W = out.append
    W(f"kept {len(rows)}")
    offs, res, role = {}, {}, {}
    for x, y, r in PAIRS:
        o = offset(rows, x, y)
        offs[(x, y)] = o
        W(f"offset {x} {y} {o:.3f}")
        res[(x, y)] = judge(rows, x, y, o)
        res[(y, x)] = judge(rows, y, x, -o)
        role[x] = role[y] = r
    cats = ["same", "missing", "extended", "merged", "split", "absent"]
    tot = {}
    for x, y, r in PAIRS:
        for v, ref in ((x, y), (y, x)):
            st = status(rows, v)
            for k, s in st.items():
                tot.setdefault((r, s), [0] * 6)[cats.index(res[(v, ref)][k])] += 1
    for (r, s), c in sorted(tot.items()):
        W(f"M1 {r} {s} {sum(c)} " + " ".join(map(str, c)))
    refs = {}
    for x, y, r in PAIRS:
        refs.setdefault(x, []).append(y); refs.setdefault(y, []).append(x)
    clus = []
    for tag in sorted(refs):
        L = sorted((t, k) for k, v in rows.items() if v[0] == tag for t in v[2])
        segs, cur = [], [L[0]]
        for p, q in zip(L, L[1:]):
            if q[0] - p[0] > 1.0:
                segs.append(cur); cur = []
            cur.append(q)
        segs.append(cur)
        for sg in segs:
            t = [z[0] for z in sg]; ks = sorted({z[1] for z in sg})
            truth = frozenset(frozenset(i for i, z in enumerate(sg) if z[1] == k) for k in ks)
            ov = any(rows[p][2][0] <= rows[q][2][-1] and rows[q][2][0] <= rows[p][2][-1]
                     for i, p in enumerate(ks) for q in ks[i + 1:])
            ty = "single" if len(ks) == 1 else ("overlapping" if ov else "sequential")
            conf = all(any(res[(tag, rf)][k] == "same" for rf in refs[tag]) for k in ks)
            uns = any(max(rows[k][2][i + 1] - rows[k][2][i] for i in range(len(rows[k][2]) - 1)) > 1.0 for k in ks)
            clus.append(dict(role=role[tag], date=rows[ks[0]][1], t=t, truth=truth, type=ty, conf=conf and not uns))
    for r in ("dev", "held"):
        for ty in ("single", "sequential", "overlapping"):
            cs = [c for c in clus if c["role"] == r and c["type"] == ty]
            W(f"clusters {r} {ty} {len(cs)} confirmed {sum(c['conf'] for c in cs)}")
    dev = [c for c in clus if c["role"] == "dev" and c["conf"]]
    grid = [k / 100 for k in range(5, 101)]
    sc = [sum(partition_gap(c["t"], g) == c["truth"] for c in dev) for g in grid]
    tied = [g for g, s in zip(grid, sc) if s == max(sc)]
    med = statistics.median(tied)
    g = max(x for x in grid if x <= med + 1e-12)
    W(f"dev gap {max(sc)} chosen {g:.2f}")
    best = None
    for ti in range(2, 13):
        for gi in range(3, 11):
            for c1 in (0.1, 0.3, 0.5, 0.7, 0.9):
                s = sum(partition_track(c["t"], ti / 10, gi / 10, c1) == c["truth"] for c in dev)
                if best is None or s > best[0]:
                    best = (s, ti / 10, gi / 10, c1)
    W(f"dev tracker {best[0]} tau {best[1]} gmax {best[2]} c1 {best[3]}")
    held = [c for c in clus if c["role"] == "held" and c["conf"]]
    for c in held:
        c["T"] = partition_track(c["t"], best[1], best[2], best[3]) == c["truth"]
        c["G"] = partition_gap(c["t"], g) == c["truth"]
    T = sum(c["T"] for c in held); G = sum(c["G"] for c in held)
    ov = [c for c in held if c["type"] == "overlapping"]
    W(f"held all n {len(held)} tracker {T} gap {G}")
    W(f"held overlapping n {len(ov)} tracker {sum(c['T'] for c in ov)} dates {len({c['date'] for c in ov})}")
    verdict = "UNINFORMATIVE" if len(ov) < 20 or len({c['date'] for c in ov}) < 3 else "DECIDED-BY-BOOTSTRAP"
    W(f"gate {verdict}")
    txt = open(a.results).read()
    import re
    exp = {
        "held_all": re.search(r"held all n (\d+) tracker (\d+) gap (\d+)", txt).groups(),
        "held_ov": re.search(r"held overlapping n (\d+) tracker (\d+)", txt).groups(),
        "dev_gap": re.search(r"dev gap grid best (\d+) .* chosen ([\d.]+)", txt).groups(),
        "dev_trk": re.search(r"dev tracker best (\d+) of \d+ tau ([\d.]+) gmax ([\d.]+) c1 ([\d.]+)", txt).groups(),
        "verdict": re.search(r"VERDICT (\w+)", txt).group(1),
    }
    got = {
        "held_all": (str(len(held)), str(T), str(G)),
        "held_ov": (str(len(ov)), str(sum(c["T"] for c in ov))),
        "dev_gap": (str(max(sc)), f"{g:.2f}"),
        "dev_trk": (str(best[0]), str(best[1]), str(best[2]), str(best[3])),
        "verdict": verdict if verdict == "UNINFORMATIVE" else exp["verdict"],
    }
    m1 = re.findall(r"^(dev|held) (isolated|near|overlapping) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) \|", txt, re.M)
    ok = all(exp[k] == got[k] for k in exp)
    for r, s, *c in m1:
        mine = tot[(r, s)]
        ok &= [int(z) for z in c] == [sum(mine)] + mine
    W(f"agreement with results.txt: {'PASS' if ok else 'FAIL'}")
    for k in exp:
        W(f"  {k} run={exp[k]} check={got[k]}")
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "check.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
