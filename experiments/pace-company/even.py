"""After the review of #2767: where can a piece be told from like pace at all? Uses score.py and pieces.py.

Two evenly spaced types of like pace always fit each other, so for them the rule of pieces.py is a rule about pace.
Usage: python3 -I experiments/pace-company/even.py pacific_coda_data.csv [--planted LEAN WORLDS]"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("pieces", pathlib.Path(__file__).with_name("pieces.py"))
Q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Q)
F = Q.F                             # score.py refuses a file with another SHA-256


def main():
    days, _ = F.ordered(F.load(sys.argv[1]))
    D = F.Data(days)
    med = Q.medians(sys.argv[1], set(D.types))
    even = np.array([np.ptp(np.log(med[t])) < .25 for t in D.types])

    def pairs(tables):
        i, j, k, _ = D.ks(tables)
        f = np.abs(D.clicks[i] - D.clicks[j]) >= 2
        i, j, k = i[f], j[f], k[f]
        return i, j, k, Q.misfit(D, med, i, j) < .25, even[i] & even[j], ~even[i] & ~even[j]

    def sets(piece, ee, uu):
        return (("all main pairs", piece | ~piece), ("without pieces of two even types", ~(piece & ee)), ("without the other pieces", ~(piece & ~ee)), ("without any pieces", ~piece),
                ("two uneven types", uu), ("two uneven types, without pieces", uu & ~piece))

    if "--planted" in sys.argv:
        lean, worlds = float(sys.argv[3]), int(sys.argv[4])
        rng, got = np.random.default_rng(F.SEED + 11 + int(100 * lean)), {}
        z = (D.pace - D.pace.mean()) / D.pace.std()
        for _ in range(worlds):
            deal = []
            for _, t, b in D.days:
                a = np.argsort(lean * rng.normal(size=b.max() + 1)[b] + rng.gumbel(size=len(t)))
                u = np.empty_like(t)
                u[a] = t[np.argsort(lean * z[t] + rng.gumbel(size=len(t)))]
                deal.append(u)
            i, j, k, piece, ee, uu = pairs(D.tables(deal))
            for name, s in sets(piece, ee, uu):
                r, p, _ = F.test(D, i[s], j[s], k[s], rng, 100)
                got.setdefault(name, []).append((r, p < .05))
        for name, g in got.items():
            print(f"pace alone, lean {lean}, {name}: link {np.median([r for r, _ in g]):+.2f}, p < .05 in {np.mean([h for _, h in g]):.2f} of {worlds} worlds")
        return
    i, j, k, piece, ee, uu = pairs(D.tables())
    y, rng = np.abs(D.pace[i] - D.pace[j]), np.random.default_rng(F.SEED)
    print(f"{piece.sum()} pieces: {(piece & ee).sum()} of two even types, {(piece & uu).sum()} of two uneven ones, {(piece & ~ee & ~uu).sum()} of one of each")
    print(f"pairs of two even types within .25 in log of pace: {(ee & (y < .25)).sum()}, of them pieces {(ee & (y < .25) & piece).sum()}")
    for name, s in sets(piece, ee, uu):
        r, p, _ = F.test(D, i[s], j[s], k[s], rng, 10000)
        print(f"{name}: {s.sum()} pairs, link {r:+.3f}, p {p:.4f}")
    low = np.argsort(k, kind="stable")[:len(k) // 4 + 1]
    print(f"the {len(low)} pairs that mix most freely: {piece[low].sum()} pieces, {(~piece[low]).sum()} others")
    for name, s in (("two even types", ee), ("two uneven types", uu), ("one of each", ~ee & ~uu)):
        for word, q in (("pieces", piece), ("others", ~piece)):
            a = s & q & (y < .3)
            print(f"alike in pace (under 1.35 times), {name}, {word}: {a.sum()} pairs" + (f", mean K {k[a].mean():+.2f}" if a.any() else ""))


if __name__ == "__main__":
    main()
