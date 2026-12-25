"""After the score: is it pace, or are some short calls pieces of longer ones? Uses score.py.

Usage: python3 -I experiments/pace-company/pieces.py pacific_coda_data.csv [--planted LEAN WORLDS]"""
import importlib.util
import pathlib
import sys
from collections import defaultdict

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)          # score.py refuses a file with another SHA-256


def medians(path, types):
    gaps = defaultdict(list)
    for r in F.csv.DictReader(pathlib.Path(path).read_text(encoding="utf-8-sig").splitlines()):
        if r["coda_type"] in types:
            gaps[r["coda_type"]].append([float(r[f"ICI{x}"]) for x in range(1, int(r["nclicks"]))])
    out = {}
    for t, v in gaps.items():
        size = max(sorted({len(g) for g in v}), key=lambda q: sum(len(g) == q for g in v))
        out[t] = np.median([g for g in v if len(g) == size], axis=0)
    return out


def misfit(D, med, i, j):
    """Largest misfit, in log, of the gaps of the shorter type on the best stretch of the longer one."""
    out = []
    for a, b in zip(i, j):
        x, y = sorted((med[D.types[a]], med[D.types[b]]), key=len)
        out.append(min(np.abs(np.log(x / y[s:s + len(x)])).max() for s in range(len(y) - len(x) + 1)))
    return np.array(out)


def main():
    days, _ = F.ordered(F.load(sys.argv[1]))
    D = F.Data(days)
    med = medians(sys.argv[1], set(D.types))
    if "--planted" in sys.argv:
        lean, worlds = float(sys.argv[3]), int(sys.argv[4])
        rng, got = np.random.default_rng(F.SEED + 7 + int(100 * lean)), []
        z = (D.pace - D.pace.mean()) / D.pace.std()
        for _ in range(worlds):
            deal = []
            for _, t, b in D.days:
                a = np.argsort(lean * rng.normal(size=b.max() + 1)[b] + rng.gumbel(size=len(t)))
                u = np.empty_like(t)
                u[a] = t[np.argsort(lean * z[t] + rng.gumbel(size=len(t)))]
                deal.append(u)
            i, j, k, _ = D.ks(D.tables(deal))
            f = np.abs(D.clicks[i] - D.clicks[j]) >= 2
            i, j, k = i[f], j[f], k[f]
            s = misfit(D, med, i, j) >= .25
            r, p, _ = F.test(D, i[s], j[s], k[s], rng, 200)
            got.append((F.link(k, D.pace, D.clicks, i, j, False), r, p < .05))
        g = np.array(got)
        print(f"pace alone, lean {lean}: link of all main pairs {np.median(g[:, 0]):+.2f}, without pieces {np.median(g[:, 1]):+.2f} ({np.quantile(g[:, 1], .025):+.2f} to {np.quantile(g[:, 1], .975):+.2f}), p < .05 without pieces in {g[:, 2].mean():.2f} of {worlds} worlds")
        return
    i, j, k, n = D.ks(D.tables())
    f = np.abs(D.clicks[i] - D.clicks[j]) >= 2
    i, j, k, n = i[f], j[f], k[f], n[f]
    m, y = misfit(D, med, i, j), np.abs(D.pace[i] - D.pace[j])
    piece = m < .25
    for word, s in (("pieces", piece), ("others", ~piece)):
        for lo, hi in ((0, .15), (.15, .3), (.3, .6), (.6, 9)):
            q = s & (y >= lo) & (y < hi)
            if q.sum():
                print(f"{word}, difference in pace {np.exp(lo):.2f} to {np.exp(hi) if hi < 9 else 99:.2f} times: {q.sum()} pairs, middle K {np.median(k[q]):+.2f}")
    q = y < .3
    a, b = k[q & piece], k[q & ~piece]
    print(f"alike in pace (under 1.35 times): pieces {len(a)} pairs, mean K {a.mean():+.3f}, others {len(b)}, mean K {b.mean():+.3f}")
    # Partial rank correlations over all main pairs
    R = F.rank
    def part(a, b, c):
        ab, ac, bc = F.corr(a, b), F.corr(a, c), F.corr(b, c)
        return (ab - ac * bc) / np.sqrt((1 - ac ** 2) * (1 - bc ** 2))
    print(f"K with pace {F.corr(R(k), R(y)):+.3f}, K with misfit {F.corr(R(k), R(m)):+.3f}, pace with misfit {F.corr(R(y), R(m)):+.3f}")
    print(f"K with pace, misfit held fixed {part(R(k), R(y), R(m)):+.3f}; K with misfit, pace held fixed {part(R(k), R(m), R(y)):+.3f}")
    even = np.array([np.ptp(np.log(med[t])) < .25 for t in D.types])
    rng = np.random.default_rng(F.SEED)
    for word, s in (("both types uneven", ~even[i] & ~even[j]), ("at least one type even", even[i] | even[j])):
        for w, q in (("all", s), ("without pieces", s & ~piece)):
            r, p, _ = F.test(D, i[q], j[q], k[q], rng, 2000)
            print(f"{word}, {w}: {q.sum()} pairs, link {r:+.3f}, p {p:.4f}")


if __name__ == "__main__":
    main()
