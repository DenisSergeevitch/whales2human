"""Do the types of calls of one clan lie farther apart than chance? See plan.md.

Usage: python3 -I experiments/contrast/score.py S02.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path, rhythm=False):
    """For each number of clicks: clans, table of use (clans by types) and distances between types."""
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected version of S02")
    a = pd.read_csv(path, low_memory=False)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()]
    clans, total, out = sorted(a.clan_name.unique()), a.clan_name.value_counts(), {}
    for n, g in a.groupby("nclicks"):
        q = g.groupby(["clan_name", "coda_type"]).agg(calls=("date", "size"), dates=("date", "nunique")).reset_index()
        q = q[(q.calls >= 10) & (q.dates >= 3) & (q.calls >= .005 * q.clan_name.map(total))]
        types = sorted(q.coda_type.unique())
        if len(types) < 3:
            continue
        gaps = g[[f"ICI{i}" for i in range(1, int(n))]].astype(float)
        if rhythm:
            gaps = gaps.div(gaps.sum(axis=1), axis=0)
        x = np.log(np.array([gaps[g.coda_type == t].median().values for t in types]))
        use = np.array([[((q.clan_name == c) & (q.coda_type == t)).any() for t in types] for c in clans])
        out[int(n)] = (use, np.sqrt(((x[:, None] - x) ** 2).mean(2)))
    return clans, out


def rivals(use, far):
    """Sum of ln distance to the nearest rival and number of types with one, for each clan."""
    d = np.log(far + np.where(np.eye(len(far), dtype=bool), np.inf, 0))
    s, k = np.zeros(len(use)), np.zeros(len(use))
    for c, row in enumerate(use):
        i = np.flatnonzero(row)
        if len(i) > 1:
            s[c], k[c] = d[np.ix_(i, i)].min(1).sum(), len(i)
    return s, k


def swap(use, rng, k):
    """Shuffled table with the same row and column sums."""
    use = use.copy()
    for _ in range(k):
        a, b = rng.choice(len(use), 2, replace=False)
        only_a, only_b = np.flatnonzero(use[a] & ~use[b]), np.flatnonzero(use[b] & ~use[a])
        both = rng.permutation(np.r_[only_a, only_b])
        use[a, both], use[b, both] = False, False
        use[a, both[:len(only_a)]], use[b, both[len(only_a):]] = True, True
    return use


def draws(table, rng, k):
    """Sums and counts by clan for k shuffled tables, kept apart by number of clicks."""
    out = {}
    for n, (use, far) in table.items():
        now, v = swap(use, rng, 60), []
        for _ in range(k):
            now = swap(now, rng, 7)
            v.append(rivals(now, far))
        out[n] = np.array(v)  # draws, (sum, count), clans
    return out


def mean(parts):
    s = sum(p[..., 0, :] for p in parts)
    k = sum(p[..., 1, :] for p in parts)
    return s.sum(-1) / k.sum(-1)


def main():
    rng = np.random.default_rng(1)
    clans, table = read(sys.argv[1])
    if "--planted" in sys.argv:
        null = mean(list(draws(table, rng, 2000).values()))
        limit = np.quantile(np.abs(null - null.mean()), .95)
        many = draws(table, rng, 4000)
        for word, sign in (("spread out", 1), ("crowded", -1)):
            line = []
            for best in (1, 2, 5, 20):
                hits = 0
                for _ in range(500):
                    parts = []
                    for v in many.values():
                        some = v[rng.integers(len(v), size=best)]
                        parts.append(some[np.argmax(sign * some[:, 0].sum(1) / some[:, 1].sum(1).clip(1))])
                    hits += sign * (mean(parts) - null.mean()) > limit
                line.append(f"best of {best} found {hits / 500:.2f}")
            print(f"{word}:", ", ".join(line), flush=True)
        return
    for label, t in (("rhythm and speed", table), ("rhythm alone", read(sys.argv[1], True)[1])):
        real, null = {n: np.array(rivals(*v)) for n, v in t.items()}, draws(t, rng, 5000)
        for name, keep in (("all", range(3, 11)), ("3 to 5 clicks", (3, 4, 5)), ("6 to 10 clicks", range(6, 11))):
            r, z = mean([real[n] for n in t if n in keep]), mean([null[n] for n in t if n in keep])
            half = np.quantile(np.abs(z - z.mean()), .95)
            d = r - z.mean()
            pairs = int(sum(real[n][1].sum() for n in t if n in keep))
            print(f"{label}, {name:14} pairs {pairs:3}  distance to the nearest rival x{np.exp(d):.2f} of chance (shuffle band {np.exp(d - half):.2f} to {np.exp(d + half):.2f}, no confidence interval)  p {(1 + np.sum(np.abs(z - z.mean()) >= abs(d))) / (1 + len(z)):.4f}")
        s, k = sum(real.values())
        zs = sum(v[:, 0].mean(0) for v in null.values()) / sum(v[:, 1].mean(0) for v in null.values())
        print("   by clan:", ", ".join(f"{c} x{np.exp(a / b - m):.2f}" for c, a, b, m in zip(clans, s, k, zs) if b))


if __name__ == "__main__":
    main()
