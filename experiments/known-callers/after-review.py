"""Chosen AFTER the review of T-2627: can answers plus calls credited to two animals look like the whales?

The review planted wrong labels only among whales without any link. Here the made-up whales also answer a
START quickly (not under 0.15 s), as in the plan's `quick` worlds, and then a share of calls is credited to two
animals by the review's own program (review-planted.py, imported unchanged). The same is done to the plan's `turn`
worlds, which answer an END and mostly wait. Standard library only.

python3 -I experiments/known-callers/after-review.py INPUTS
"""
import collections, multiprocessing as mp, os, random, statistics as st, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score as S
R = S.module("review_planted", os.path.join(HERE, "review-planted.py"))
WORDS = {"quick": "quick answers", "turn": "turn takers"}


def one(a):
    kind, p, how, q, k = a
    name = "after-review" + ("" if kind == "quick" else "-" + kind)
    w = S.made_up(random.Random(f"{name}-{p}-{k}"), *S.CTX["shape"], kind, p)
    rng = random.Random(f"{name}-{p}-{how}-{q}-{k}")
    return S.measure({t: R.spoil(c, how, q, rng) if q else c for t, c in w.items()}, seed=str(k))


if __name__ == "__main__":
    S.CTX["shape"] = S.shape(sys.argv[1])
    n = 30
    print("whales, published: join 2.54, near 2.40, before 1.34, after 1.39, pause 0.78")
    with mp.get_context("fork").Pool(2) as pool:
        for kind, p in (("quick", 0.1), ("quick", 0.2), ("turn", 0.2)):
            for how, q in [("clean", 0)] + [(h, q) for h in ("split", "twice") for q in (0.02, 0.04, 0.08)]:
                rs = pool.map(one, [(kind, p, how, q, k) for k in range(n)], chunksize=1)
                both = sum(r["join"][0] >= 2.54 and r["near"][0] >= 2.40 for r in rs)
                print(f"{WORDS[kind]} p {p}, {how} {q:.0%}: {dict(collections.Counter(r['label'] for r in rs))} | " +
                      ", ".join(f"{x} {st.median(r[x][0] for r in rs):.2f}" for x in ("join", "near", "before", "after", "pause"))
                      + f" | join and near both at least the whales': {both} of {n}", flush=True)
