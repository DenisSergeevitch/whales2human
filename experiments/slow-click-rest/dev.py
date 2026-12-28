"""Development only: the 29 tags of 2016, 2017 and 2019 (S300F pages, S148M and S160W tables). Exploratory.

python3 -I dev.py PAGES Manuscript_mtab_etab.Rd 2019.Rdata"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import rest  # noqa: E402

# development.py puts sys.argv[1] on the import path; point it at the trusted T-2258 folder while importing.
_argv = sys.argv[:]
sys.argv[1:2] = [os.path.join(HERE, "..", "slow-click-hunt-over")] if len(sys.argv) > 1 else []
from development import NEW, OLD, tag  # noqa: E402
sys.argv[:] = _argv
from plots import read  # noqa: E402
from tables import s148m, s160w  # noqa: E402


def load(pages, a, b):
    A, B, out = s148m(a), s160w(b), {}
    for w, n in (OLD | NEW).items():
        off, T = tag(read(f"{pages}/{n}.svg"), (A if w in A else B)[w])
        if off <= 10:
            out[w] = T
    return out


if __name__ == "__main__":
    tables = load(*sys.argv[1:4])
    R, skips = {}, {}
    for w, T in tables.items():
        R[w], s = rest.rests(T)
        for k, v in s.items():
            skips[k] = skips.get(k, 0) + v
    R = {w: r for w, r in R.items() if len(r)}
    n = sum(len(r) for r in R.values())
    m = sum(r[:, 3].sum() for r in R.values())
    print(f"dev tags read {len(tables)}, with a case dive {len(R)}; deep dives used {n}, with a slow click on the climb {m:.0f}")
    print("left out:", skips)
    allr = np.vstack(list(R.values()))
    for s in (1, 0):
        x = np.exp(allr[allr[:, 3] == s, 2])
        print(f"  slow={s}: dives {len(x)}, median rest {np.median(x):.1f} min, mean log {np.log(x).mean():.3f}")
    beta = rest.fit(R)
    print("rival coefficients (dev):", dict(zip(rest.RIVAL, np.round(beta, 3))))
    pw = rest.per_whale(R, beta)
    d = [v[2] for v in pw.values()]
    print(f"whales with both kinds {len(pw)}; mean marked-minus-unmarked residual {np.mean(d):+.3f} (log min); positive {sum(x > 0 for x in d)}, negative {sum(x < 0 for x in d)}")
    for w, v in pw.items():
        print(f"  {w} marked {v[0]} unmarked {v[1]} diff {v[2]:+.3f}")
    print(f"sign flips p (longer) {rest.signflip(d, 1):.4f}, (shorter) {rest.signflip(d, -1):.4f}")
    print(f"roll p (longer) {rest.shifted(R, beta, 1, 5000):.4f}, (shorter) {rest.shifted(R, beta, -1, 5000):.4f}")
    # raw difference without any rival
    pw0 = rest.per_whale(R, np.zeros(len(rest.RIVAL)))
    print(f"no rival: mean diff {np.mean([v[2] for v in pw0.values()]):+.3f}")
    # power: draw 6 whales with both kinds, 2000 times
    rng = np.random.default_rng(1)
    ws = list(pw)
    for sgn in (1, -1):
        hits = 0
        for i in range(2000):
            pick = rng.choice(ws, 6, replace=False)
            dd = [pw[w][2] for w in pick]
            hits += rest.signflip(dd, sgn) < .05 and sgn * np.mean(dd) > 0
        print(f"six dev whales drawn: whale sign test passes in {hits / 2000:.0%} (direction {sgn:+d})")
