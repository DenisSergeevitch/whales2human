"""Review of T-2627: can wrong labels alone earn the name `together` in the shape of the whale data?

Made-up whales WITHOUT any link (the author's own `none` worlds and measures, imported unchanged) get a
share q of calls that one animal made but two are credited with. Standard library only.
  split: the call is cut at a random point, the rest goes to another animal
  twice: the call is also listed for another animal, 0 to 0.3 s late

python3 -I experiments/known-callers/review-planted.py INPUTS
"""
import collections, multiprocessing as mp, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S


def spoil(calls, how, q, rng):
    ids, out = sorted({c[0] for c in calls}), []
    for v, a, b in calls:
        if len(ids) < 2 or rng.random() >= q:
            out.append((v, a, b))
            continue
        u = rng.choice([i for i in ids if i != v] if v == 0 else [0])     # always a pair with the wearer
        c, d = rng.uniform(a, b), rng.uniform(0, 0.3)
        out += [(v, a, c), (u, c, b)] if how == "split" else [(v, a, b), (u, a + d, b + d)]
    keep, end = [], {}
    for v, a, b in sorted(out, key=lambda c: (c[1], c[0])):   # nobody overlaps itself
        if a > end.get(v, -1e18):
            keep.append((v, a, b))
            end[v] = b
    return keep


def one(a):
    how, q, k = a
    rng = random.Random(f"review-{how}-{q}-{k}")
    w = S.made_up(random.Random(f"review-none-{k}"), *S.CTX["shape"], "none", 0.0)
    r = S.measure({t: spoil(c, how, q, rng) for t, c in w.items()}, seed=str(k))
    r["excess"] = r["near counts"][0] - r["near counts"][1]
    return r


if __name__ == "__main__":
    S.CTX["shape"] = S.shape(sys.argv[1])
    n = 30
    print("whales, published: join 2.54, near 2.40 (68 more pairs than chance), before 1.34, after 1.39, pause 0.78")
    with mp.get_context("fork").Pool(2) as pool:
        for how in ("split", "twice"):
            for q in (0.02, 0.04, 0.08):
                rs = pool.map(one, [(how, q, k) for k in range(n)], chunksize=1)
                print(f"{how}, {q:.0%} of calls: {dict(collections.Counter(r['label'] for r in rs))} | " + ", ".join(
                    f"{x} {st.median(r[x][0] for r in rs):.2f}" for x in ("join", "near", "before", "after", "pause")) +
                    f" | near pairs above chance {st.median(r['excess'] for r in rs):.0f}", flush=True)
