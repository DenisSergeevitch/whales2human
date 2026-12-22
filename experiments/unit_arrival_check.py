"""Second implementation for T-1093 (unit_arrival.py), written separately and not importing it.

Recounts eligibility, cue, outcome and baseline features per date, refits all three logistic models
by plain gradient ascent instead of Newton steps, and recomputes the reserved gain G.

  python3 -I experiments/unit_arrival_check.py --presence P.csv --codas C.csv
"""
import argparse, csv, datetime as dt, math


def day(s):
    s = s.replace("-", "/")
    d, m, y = (int(v) for v in s.split("/"))
    return dt.date(y, m, d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--presence", required=True)
    ap.add_argument("--codas", required=True)
    a = ap.parse_args()

    # presence: date -> identified units (F&U -> F, U; Male/UNK/NoUnit dropped)
    log = {}
    with open(a.presence, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        for r in rd:
            u = set()
            for k, v in r.items():
                if k in ("", "Date", "Male", "UNK", "NoUnit") or v != "1":
                    continue
                u.update(("F", "U") if k == "F&U" else (k,))
            log[dt.date.fromisoformat(r["Date"])] = u
    days = sorted(log)
    pos = {d: i for i, d in enumerate(days)}

    # codas: per date and unit, classified count and 1+1+3 count; clans
    cnt, clans = {}, {}
    with open(a.codas, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d, u = day(r["Date"]), r["Unit"]
            clans.setdefault(u, set()).add(r["Clan"])
            c = cnt.setdefault(d, {}).setdefault(u, [0, 0])
            if not r["CodaType"].endswith("-NOISE"):
                c[0] += 1
                c[1] += r["CodaType"] == "1+1+3"
    assert all(len(v) == 1 for v in clans.values())
    clan = {u: v.pop() for u, v in clans.items()}

    def dev(d, u):
        n, k = cnt[d][u]
        earlier = [cnt[e][u] for e in cnt if e < d and u in cnt[e]]
        en, ek = sum(x[0] for x in earlier), sum(x[1] for x in earlier)
        if clan[u] != "EC1" or n < 10 or en < 10:
            return None
        return k / n - ek / en

    def feat(d, C, s):
        if d not in pos:
            return None
        j = pos[d] + s
        if not 0 <= j < len(days) or abs((days[j] - d).days) > 2:
            return None
        nb = days[j]
        rng = [t for t in days if 1 <= (d - t).days * s <= 7]
        other = set().union(*[log[t] for t in rng]) - C if rng else set()
        run, cur = 0, d
        while run < 5:
            k = pos[cur] - s
            if not 0 <= k < len(days) or abs((cur - days[k]).days) > 2 or not log[days[k]] & C:
                break
            run, cur = run + 1, days[k]
        x = [1, int(bool(log[d] - C)), len(other), int(abs((nb - d).days) == 2),
             int(d.month == 3), int(4 <= d.month <= 10), run / 5]
        return x, int(bool(log[nb] - C)), [d, nb] + rng + [days[pos[d] - s * i] for i in range(1, run + 1)]

    def ascend(X, y, off, ridge, steps=20000, lr=1.0):
        w = [0.0] * len(X[0])
        n = len(y)
        for _ in range(steps):
            g = [-ridge[i] * w[i] for i in range(len(w))]
            for x, t, o in zip(X, y, off):
                z = o + sum(p * q for p, q in zip(w, x))
                p = 1 / (1 + math.exp(-z))
                for i in range(len(w)):
                    g[i] += (t - p) * x[i]
            w = [wi + lr * gi / n for wi, gi in zip(w, g)]
        return w

    end = dt.date(2009, 12, 31)
    for s, name in ((1, "forward"), (-1, "reverse")):
        X, Y = [], []
        for t in days:
            if t > end:
                continue
            for u in sorted(log[t]):
                r = feat(t, {u}, s)
                if r and max(r[2]) <= end:
                    X.append(r[0]); Y.append(r[1])
        sc = [1, 1, 8, 1, 1, 1, 1]  # rescale the count feature for plain gradient steps
        Xs = [[v / k for v, k in zip(x, sc)] for x in X]
        w = ascend(Xs, Y, [0] * len(Y), [0] + [0.01 * k * k for k in sc[1:]])
        w = [v / k for v, k in zip(w, sc)]
        print(f"{name}: baseline rows {len(Y)} (+{sum(Y)}); weights", " ".join(f"{v:+.3f}" for v in w))

        def rows(lo, hi):
            out = []
            for d in sorted(cnt):
                if not lo <= d <= hi or any(clan[u] != "EC1" for u in cnt[d]):
                    continue
                q = [(cnt[d][u][0], dev(d, u)) for u in cnt[d] if dev(d, u) is not None]
                if not q:
                    continue
                r = feat(d, set(cnt[d]), s)
                if not r:
                    continue
                cue = sum(n * v for n, v in q) / sum(n for n, _ in q)
                out.append((d, cue, r[1], sum(p * q_ for p, q_ in zip(w, r[0]))))
            return out

        tr = rows(dt.date(2000, 1, 1), end)
        te = rows(dt.date(2010, 1, 1), dt.date(2015, 3, 31))
        a0 = ascend([[1]] * len(tr), [r[2] for r in tr], [r[3] for r in tr], [0])[0]
        a1, b1 = ascend([[1, r[1]] for r in tr], [r[2] for r in tr], [r[3] for r in tr], [0, 0])
        L = lambda p, y: -math.log(p if y else 1 - p)
        sg = lambda z: 1 / (1 + math.exp(-z))
        G = sum(L(sg(z + a0), y) - L(sg(z + a1 + b1 * c), y) for _, c, y, z in te) / len(te)
        print(f"  training dates {len(tr)} (+{sum(r[2] for r in tr)}), a0={a0:+.3f} a={a1:+.3f} "
              f"b={b1:+.3f}; reserved dates {len(te)} (+{sum(r[2] for r in te)}) gain={G:+.4f}")
        if s == 1:
            print("  reserved date cue y:", " ".join(f"{d.isoformat()}:{c:+.3f}:{y}" for d, c, y, _ in te))


if __name__ == "__main__":
    main()
