"""Do calls of like pace stand together in the Pacific, beyond a missed click? See plan.md.

Usage: python3 -I experiments/pace-company/score.py pacific_coda_data.csv --counts | --planted LEAN WORLDS | --score"""
import csv
import hashlib
import math
import pathlib
import re
import sys
from collections import Counter, defaultdict

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
BLOCK, LEAST_TYPE, LEAST_DAYS, LEAST_DAY, SEED = 20, 30, 5, 3, 20261228


def load(path):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected input file")
    out = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        n, m = int(r["nclicks"]), re.fullmatch(r"(.*?)(\d+)", r["coda_number"].strip())
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", r["date"]) or not m or not 3 <= n <= 10 or r["coda_type"] in ("", "#N/A", "NA"):
            continue
        g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        if min(g) > 0:
            out.append(dict(day=(r["date"], r["grpvar"], m[1]), k=int(m[2]), n=n, type=r["coda_type"], pace=math.log(sum(g) / (n - 1)), clan=r["clan_name"]))
    return out


def ordered(calls):
    """Days in the order of their numbers. Days sorted by number of clicks are left out (rule of T-1459)."""
    days, rng, gone = defaultdict(list), np.random.default_rng(SEED), 0
    for c in calls:
        days[c["day"]].append(c)
    keep = {}
    for d in sorted(days):
        v = sorted(days[d], key=lambda c: c["k"])
        if len(v) < BLOCK + 1:
            continue
        n = np.array([c["n"] for c in v])
        falls = np.mean([(np.diff(rng.permutation(n)) < 0).sum() for _ in range(100)])
        if (np.diff(n) < 0).sum() < falls / 2:
            gone += 1
            continue
        keep[d] = v
    return keep, gone


class Data:
    def __init__(self, days):
        n = Counter(c["type"] for v in days.values() for c in v)
        self.types = sorted(t for t, k in n.items() if k >= LEAST_TYPE)
        at = {t: i for i, t in enumerate(self.types)}
        rows = defaultdict(list)
        self.days = []
        for d in sorted(days):
            v = [(at[c["type"]], c["k"]) for c in days[d] if c["type"] in at]
            first = min((k for _, k in v), default=0)
            if v:
                self.days.append((d, np.array([t for t, _ in v]), np.array([(k - first) // BLOCK for _, k in v])))
        for v in days.values():
            for c in v:
                if c["type"] in at:
                    rows[at[c["type"]]].append((c["pace"], c["n"]))
        self.pace = np.array([np.median([p for p, _ in rows[i]]) for i in range(len(self.types))])
        self.clicks = np.array([np.median([k for _, k in rows[i]]) for i in range(len(self.types))])

    def tables(self, deal=None):
        """Calls of each type (columns) in each block (rows), day by day."""
        out = []
        for j, (_, t, b) in enumerate(self.days):
            t = t if deal is None else deal[j]
            _, b = np.unique(b, return_inverse=True)
            m = np.zeros((b.max() + 1, len(self.types)))
            np.add.at(m, (b, t), 1)
            out.append(m)
        return out

    def ks(self, tables):
        """K of each pair of types, days equal, and the number of days."""
        T = len(self.types)
        inside, outside, days = np.zeros((T, T)), np.zeros((T, T)), np.zeros((T, T), int)
        for m in tables:
            use = np.nonzero(m.sum(0) >= LEAST_DAY)[0]
            for x in range(len(use)):
                for y in range(x):
                    i, j = sorted((use[x], use[y]))
                    s = m[:, [i, j]]
                    s = s[s.sum(1) >= 2]
                    a, b = s.sum(0)
                    if len(s) < 2 or a < LEAST_DAY or b < LEAST_DAY:
                        continue
                    size = s.sum(1)
                    pin, pall = (size * (size - 1) / 2).sum(), size.sum() * (size.sum() - 1) / 2
                    uin = (s[:, 0] * s[:, 1]).sum()
                    if pall > pin:
                        inside[i, j] += uin / pin
                        outside[i, j] += (a * b - uin) / (pall - pin)
                        days[i, j] += 1
        i, j = np.nonzero(days >= LEAST_DAYS)
        return i, j, 1 - inside[i, j] / outside[i, j], days[i, j]


def rank(x):
    _, inv, n = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1) / 2)[inv]


def corr(a, b):
    a, b = a - a.mean(), b - b.mean()
    return (a @ b) / math.sqrt((a @ a) * (b @ b)) if a @ a and b @ b else 0.


def link(k, pace, clicks, i, j, partial):
    x, y = rank(k), rank(np.abs(pace[i] - pace[j]))
    r = corr(x, y)
    if not partial:
        return r
    z = rank(np.abs(clicks[i] - clicks[j]))
    a, b = corr(x, z), corr(y, z)
    return (r - a * b) / math.sqrt((1 - a * a) * (1 - b * b))


def test(D, i, j, k, rng, deals, partial=False):
    """Paces are dealt among types with the same number of clicks or one more or less, so the length of a type stays."""
    real, near = link(k, D.pace, D.clicks, i, j, partial), []
    order = np.argsort(D.clicks, kind="stable")
    for _ in range(deals):
        p = np.empty_like(D.pace)
        jitter = np.argsort(D.clicks + rng.uniform(-1, 1, len(order)), kind="stable")
        p[order] = D.pace[jitter]
        near.append(link(k, p, D.clicks, i, j, partial))
    near = np.array(near)
    return real, (1 + (near >= real - 1e-12).sum()) / (1 + deals), near


def main():
    days, gone = ordered(load(sys.argv[1]))
    D, mode = Data(days), sys.argv[2]
    tables = D.tables()
    if mode == "--planted":
        lean, worlds = float(sys.argv[3]), int(sys.argv[4])
        rng, hit, all_r = np.random.default_rng(SEED + int(100 * lean)), 0, []
        z = (D.pace - D.pace.mean()) / D.pace.std()
        for _ in range(worlds):
            # The calls of a day are dealt over its places. Quick calls go rather to blocks with a lean to quick ones.
            deal = []
            for _, t, b in D.days:
                tilt = rng.normal(size=b.max() + 1)[b]
                key = lean * tilt
                a = np.argsort(key + rng.gumbel(size=len(t)))
                c = np.argsort(lean * z[t] + rng.gumbel(size=len(t)))
                u = np.empty_like(t)
                u[a] = t[c]
                deal.append(u)
            i, j, k, _ = D.ks(D.tables(deal))
            far = np.abs(D.clicks[i] - D.clicks[j]) >= 2
            r, p, _ = test(D, i[far], j[far], k[far], rng, 200)
            all_r.append(r)
            hit += p < .05
        lo, mid, hi = np.quantile(all_r, [.025, .5, .975])
        print(f"lean {lean}: link {mid:+.2f} ({lo:+.2f} to {hi:+.2f}), holds in {hit / worlds:.2f} of {worlds} worlds")
        return
    i, j, k, n = D.ks(tables)
    far = np.abs(D.clicks[i] - D.clicks[j]) >= 2
    if mode == "--counts":
        print(f"{sum(len(v) for v in days.values())} calls on {len(days)} days in order, {gone} days left out as sorted by clicks")
        print(f"{len(D.types)} types with {LEAST_TYPE} calls or more, {sum(len(t) for _, t, _ in D.days)} calls, {sum(len(m) for m in tables)} blocks")
        print(f"pairs of types with {LEAST_DAYS} days or more: {len(i)}, two clicks apart or more {far.sum()}, of {len(set(i[far]) | set(j[far]))} types; days a pair {np.median(n[far]):.0f} in the middle, {n[far].max()} at most")
        print("rank correlation of the differences in pace and in clicks over the far pairs: " + f"{corr(rank(np.abs(D.pace[i] - D.pace[j])[far]), rank(np.abs(D.clicks[i] - D.clicks[j])[far])):+.2f}")
        return
    rng = np.random.default_rng(SEED)
    for name, s, partial in (("MAIN two clicks apart or more", far, False), ("the same, difference in clicks held fixed", far, True), ("all pairs", far | True, False), ("less than two clicks apart", ~far, False)):
        r, p, null = test(D, i[s], j[s], k[s], rng, 10000, partial)
        print(f"{name}: {s.sum()} pairs, middle K {np.median(k[s]):+.2f}, link {r:+.3f}, dealt {null.mean():+.3f} (95% up to {np.quantile(null, .95):+.3f}), one-sided p {p:.4f}")


if __name__ == "__main__":
    main()
