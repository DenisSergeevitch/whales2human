"""Do two more tagged whales off Dominica swim the same way as their companions of the day? See plan.md.

    python3 third.py size DATA      minutes together, chance and power, from whales of different dates only
    python3 third.py score DATA     the test
DATA holds the prh files of S06 version 2. Score and windows are those of ../course.py, the records are cut and mended by tools/s06.py."""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "tools")]
import course as C  # noqa: E402
import s06  # noqa: E402

# new whale: companions with the second of its record at which theirs begins. From photographs, #2858 by @vectorvp, about 5 s
NEW = {"sw15_061a": {"sw15_061b": 4986, "sw15_061c": 8818}, "sw15_090c": {"sw15_090a": -4789, "sw15_090b": -3340}}
MORE = {"sw15_061a": "5719", "sw15_061b": "5586", "sw15_061c": "5712", "sw15_090c": "6058", "sw15_085a": "085a", "sw15_097a": "097a",
        "sw16_103a": "103a", "sw16_115a": "115a", "sw16_133a": "133a"}
KNOWN = 0.48                                     # the score of the earlier pairs with sound compasses, #2659


def whales(folder):
    C.TAGS = {k: v for k, v in {**C.TAGS, **MORE}.items() if k not in s06.MIRROR}
    C.table = lambda _: (dict.fromkeys(C.TAGS, 0), {})
    C.scipy = SimpleNamespace(io=SimpleNamespace(loadmat=lambda f, variable_names=None, **o: s06.loadmat(str(f), repair=("faults", "end"), variable_names=variable_names, **o)))
    return C.motion(folder)


def with_all(W, whale, companions, late):
    """mean score of one record with the companions of a day, `late` minutes later than the clock says. nan if a pair has less than 30 minutes"""
    r = []
    for c, s in companions.items():
        a, b = dict(W[whale], start=0), dict(W[c], start=s - 60 * late)
        r.append(C.score(*C.aligned(a, b))[0])
    return np.mean(r)


def chance(W):
    """for each date: another whale of another date in the place of the new one, at every shift in minutes"""
    out = []
    for new, companions in NEW.items():
        names, pool = {W[c]["name"] for c in companions}, []
        for k, w in W.items():
            if w["date"] != W[new]["date"] and w["name"] not in names:
                v = np.array([with_all(W, k, companions, m) for m in range(-700, 701)])
                if np.isfinite(v).any():
                    pool.append(v[np.isfinite(v)])
        out.append(pool)
    return out


def draw(pools, rng, n=20000):
    one = lambda p: (lambda r: r[rng.integers(len(r))])(p[rng.integers(len(p))])
    return np.array([np.mean([one(p) for p in pools]) for _ in range(n)])


def turned(W, k, companions, late, kappa, rng, block=50):
    """a stranger is given the slow course of the first companion plus an offset that is new every 50 minutes"""
    lead, s = next(iter(companions.items()))
    x, y = C.windows(W[lead]), C.windows(W[k])
    at = np.clip(np.arange(len(y)) - round(s / 60 - late), 0, len(x) - 1)
    off = np.repeat(rng.vonmises(0, kappa, len(y) // block + 1), block)[:len(y)]
    t = C.slow(x)[at] + off - C.slow(y)
    turn = np.repeat(t, 60)
    v = W[k]["v"].copy()
    n = min(len(v), len(turn))
    c, z = np.cos(turn[:n]), np.sin(turn[:n])
    v[:n] = np.c_[c * v[:n, 0] - z * v[:n, 1], z * v[:n, 0] + c * v[:n, 1]]
    return dict(W, **{k: dict(W[k], v=v)})


def limits(pools, rng):
    null = draw(pools, rng)
    return null, max(np.quantile(null, 0.95), null.mean() + 0.15)


def size(folder):
    W, rng = whales(folder), np.random.default_rng(1)
    for new, companions in NEW.items():
        for c, s in companions.items():
            print(f"{new} with {c}: {C.score(*C.aligned(dict(W[new], start=0), dict(W[c], start=s)))[1]} minutes with both below 100 m")
    pools = chance(W)
    null, need = limits(pools, rng)
    print(f"{len(W)} whales. Strangers in the place of the new whale: {[len(p) for p in pools]}. Chance {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, needed {need:+.3f}")
    for kappa in (0.6, 1.0, 1.4, 1.8, 2.4, 3.5):
        got = []
        while len(got) < 300:
            r = []
            for new, companions in NEW.items():
                names, v = {W[c]["name"] for c in companions}, np.nan
                while not np.isfinite(v):
                    k = list(W)[rng.integers(len(W))]
                    if W[k]["date"] != W[new]["date"] and W[k]["name"] not in names:
                        m = rng.integers(-300, 301)
                        v = with_all(turned(W, k, companions, m, kappa, rng), k, companions, m)
                r.append(v)
            got.append(np.mean(r))
        print(f"   planted {np.mean(got):+.2f} on average: held in {np.mean(np.array(got) > need):.0%} of 300 studies", flush=True)


def score(folder):
    W, rng = whales(folder), np.random.default_rng(1)
    null, need = limits(chance(W), rng)
    day = []
    for new, companions in NEW.items():
        for c in companions:
            print(f"{new} with {c}: {with_all(W, new, {c: companions[c]}, 0):+.3f}")
        day.append(with_all(W, new, companions, 0))
    real = np.mean(day)
    print(f"dates {np.round(day, 3)}, average {real:+.3f}. Chance {null.mean():+.3f}, needed {need:+.3f}, p {np.mean(null >= real):.4f}")
    print("->", "HELD" if real > need else "NOT SEEN")
    print("Without a vote")
    moves = [m for m in range(-180, 181, 5) if abs(m) >= 30]
    M = np.array([[with_all(W, new, companions, m) for m in moves] for new, companions in NEW.items()])
    for new, r in zip(NEW, M):
        print(f"   {new}, its clock moved by 30 to 180 minutes: {np.nanmean(r):+.3f} on average, {np.isfinite(r).sum()} moves")
    print(f"   both: {np.mean([np.nanmean(r) for r in M]):+.3f}. Together less moved {real - np.mean([np.nanmean(r) for r in M]):+.3f}")
    for m in (-5, -2, 2, 5):
        print(f"   clock wrong by {m:+d} minutes: {np.mean([with_all(W, n, c, m) for n, c in NEW.items()]):+.3f}")
    flat = lambda w: dict(w, v=np.repeat(C.centred(C.windows(w)), 60, 0)[:len(w["v"])], depth=w["depth"][:len(w["depth"]) // 60 * 60])
    F = {k: flat(w) for k, w in W.items()}
    print(f"   without the mean course of each dive: {np.mean([with_all(F, n, c, 0) for n, c in NEW.items()]):+.3f}")


if __name__ == "__main__":
    {"size": size, "score": score}[sys.argv[1]](sys.argv[2])
