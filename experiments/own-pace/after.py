"""Checks chosen after the score: what would undo the NO? See theories/failed/own-pace.md.

python3 -I after.py IPI_dataset.xlsx PHOTOGRAPHS.xlsx S19A.csv clall.txt
"""
import importlib.util, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("own_pace", here / "own_pace.py")
o = sys.modules["own_pace"] = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
RUNS = 8000


def study(W, opening=False):
    """opening: tags are read over the first 90 s of each dive, as the boat is, with the spreads and weights of the boat."""
    s = o.Study(W)
    if opening:
        s.b = np.full(len(W), o.BETWEEN["boat"]); s.n = o.WITHIN["boat"] / np.array([r[4] for r in W]) ** .5; r = s.b ** 2 / (s.b ** 2 + s.n ** 2); s.v = (r[s.i] * r[s.j]) ** .5
    return s


def tail(a):
    """Share of made-up studies with own share h that score as low as the real one."""
    W, h, wrong, like, seed, only, tie, opening = a; s, rng, hit = study(W, opening), np.random.default_rng([seed, int(100 * h)]), 0
    use = True if only is None else (s.src[s.i] == only) & (s.src[s.j] == only)
    x = s.score(s.z(s.pace), s.whale, use); boat, k, n = s.src == "boat", s.whale.max() + 1, np.array([r[4] for r in W])
    if like:                                     # another likeness of two dives of one whale-day: boat, tag
        r = np.where(boat, like[0], like[1]); s.b, s.n = r ** .5, ((1 - r) / n) ** .5
    for _ in range(RUNS):
        own = rng.normal(size=k)[s.whale]
        if tie < 1:                              # the whale's own part is tied by this much between boat and tag
            own = np.where(boat, own, tie * own + (1 - tie ** 2) ** .5 * rng.normal(size=k)[s.whale])
        if wrong:                                # this share of the boat whale-days is the sound of another whale
            own = np.where(boat & (rng.random(len(own)) < wrong), rng.normal(size=len(own)), own)
        p = s.b * (h ** .5 * own + (1 - h) ** .5 * rng.normal(size=len(own))) + s.n * rng.normal(size=len(own))
        hit += s.score(s.z(p), s.whale, use) <= x
    return hit / RUNS


def many(a):
    """YES in how many made-up studies whose pace is wholly the whale's own? As the power of the plan, with other seeds."""
    W, seed, runs = a; s, rng = o.Study(W), np.random.default_rng([7, seed]); return sum(s.p(s.made(1, rng), s.whale, rng, 199)[1] <= .05 for _ in range(runs))


def main():
    W = o.whale_days(sys.argv[1:5]); whole = o.dives; o.dives = lambda t: [d[d - d[0] < 90] for d in whole(t)]; F = o.whale_days(sys.argv[1:5])
    P = dict(wrong=0, like=None, only=None, tie=1, W=W, opening=False)
    L = [("as planned", {})] + [(f"{100 * w:.0f}% of boat whale-days are the sound of another whale", dict(wrong=w)) for w in (.25, .4)]
    L += [(f"the whale's own part is tied by {t} between boat (start of clicking) and tag (whole dive)", dict(tie=t)) for t in (.6, .4, 0)]
    L += [("25% another whale, and tied by 0.6", dict(wrong=.25, tie=.6)), ("two dives of a whale-day alike by 0.07 boat, 0.28 tag (low ends)", dict(like=(.07, .28))), ("by 0.41 boat, 0.64 tag (high ends)", dict(like=(.41, .64)))]
    L += [("boat with boat only", dict(only="boat")), ("tag with tag only", dict(only="tag")), ("tags read over the first 90 s, like the boat", dict(W=F, opening=True))]
    s = o.Study(W); same = s.whale[s.i] == s.whale[s.j]; two = sorted({W[k][1] for k in np.r_[s.i[same], s.j[same]]}); H = (.5, .75, 1)
    L += [("", dict(W=[r for r in W if r[1] != w])) for w in two]
    J = [(q["W"], h, q["wrong"], q["like"], 5, q["only"], q["tie"], q["opening"]) for q in ({**P, **d} for _, d in L) for h in H]
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(tail, J, chunksize=2))
    print(f"share of {RUNS} made-up studies that score as low as the real one. 2.5% or less excludes that own share\nown share      " + "  ".join(f"{h:5.2f}" for h in H))
    for q, (label, _) in enumerate(L[:-len(two)]):
        print("               " + "  ".join(f"{100 * v:4.1f}%" for v in R[3 * q:3 * q + 3]) + "  " + label)
    left = np.array(R[-3 * len(two):]).reshape(-1, 3); print(f"one of the {len(two)} whales with two dates left out: own share 0.75 in {100 * left[:, 1].min():.1f} to {100 * left[:, 1].max():.1f}%, above 2.5% for {(left[:, 1] > .025).sum()}; own share 1 in at most {100 * left[:, 2].max():.1f}%")
    rng = np.random.default_rng(6); z = s.z(s.pace); f = study(F, True); x, p = f.p(f.z(f.pace), f.whale, rng, 9999); tag = s.src == "tag"
    print(f"tags read over the first 90 s: score {x:+.3f}, p {p:.3f}; whole dive against first 90 s over {tag.sum()} tag whale-days: r {np.corrcoef(s.pace[tag], f.pace[f.src == 'tag'])[0, 1]:.2f}")
    d = np.abs(s.pace[s.i] - s.pace[s.j]); tt = tag[s.i] & tag[s.j]
    print(f"tags: middle difference of pace, one whale on two dates {100 * np.expm1(np.median(d[tt & same])):.1f}% ({(tt & same).sum()} pairs), two whales on two dates {100 * np.expm1(np.median(d[tt & ~same])):.1f}% ({(tt & ~same).sum()} pairs)")
    gap = np.abs(s.day[s.i] - s.day[s.j]) <= 7; x, p = s.p(z, s.whale, rng, 9999, gap); print(f"dates at most 7 days apart: score {x:+.3f}, p {p:.3f}, {(gap & same).sum()} pairs of one whale")
    n = Counter(r[1] for r in W if r[3] == "tag"); print(f"whales that wore tags on two dates or more: {sum(v > 1 for v in n.values())} of {len(n)}")
    o.dives, o.ALIAS = whole, {}; A = o.Study(o.whale_days(sys.argv[1:5])); x, p = A.p(A.z(A.pace), A.whale, np.random.default_rng(1), 9999); print(f"13 May 2016 read from the full list of the tag in place of the clean one: score {x:+.3f}, p {p:.3f}")
    with ProcessPoolExecutor(6) as ex:
        print(f"own share 1.00: YES in {sum(ex.map(many, [(W, k, 600) for k in range(6)])) / 36:.0f}% of 3600 made-up studies (600 in the plan gave 80%)")


if __name__ == "__main__":
    main()
