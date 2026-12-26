"""The planned test: six males off Andenes, 2005 and 2010 (S300Z Figure V.2 slow clicks, S148M minute tables).

The rival is fitted on the 28 development tags only (S300F pages, S148M, S160W) and frozen.
python3 -I score.py blind|score PAGES Manuscript_mtab_etab.Rd 2019.Rdata p106.svg"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import rest  # noqa: E402
from dev import load  # noqa: E402

BUZZ, DUR = 2, 0   # columns of rest.nextdive()


def test_tables(svg, depths, fit=True):
    spec = importlib.util.spec_from_file_location("t2258_test", os.path.join(HERE, "..", "slow-click-hunt-over", "test.py"))
    m = importlib.util.module_from_spec(spec)
    argv = sys.argv[:]
    sys.argv[:] = [spec.origin, os.path.join(HERE, "..", "slow-click-hunt-over")]   # test.py puts argv[1] on the import path
    try:
        spec.loader.exec_module(m)
    finally:
        sys.argv[:] = argv
    return m.tables(svg, depths, fit)[0]


def build(tables):
    R, Y, skips = {}, {}, {}
    for w, T in tables.items():
        r, s = rest.rests(T)
        for k, v in s.items():
            skips[k] = skips.get(k, 0) + v
        if len(r):
            R[w], Y[w] = r, rest.nextdive(T, r)
    return R, Y, skips


def run(name, Rdev, Rtest, draws=20000, beta=None):
    beta = rest.fit(Rdev) if beta is None else beta
    pw = rest.per_whale(Rtest, beta)
    d = [v[2] for v in pw.values()]
    if not d:
        print(f"{name:<52} no whale with both kinds")
        return None
    loo = min(np.mean(d[:k] + d[k + 1:]) for k in range(len(d))) if len(d) > 1 else np.nan
    res = dict(whales=len(pw), marked=sum(v[0] for v in pw.values()), unmarked=sum(v[1] for v in pw.values()), mean=float(np.mean(d)),
               up=sum(x > 0 for x in d), down=sum(x < 0 for x in d), signs=rest.signflip(d, 1), roll=rest.shifted(Rtest, beta, 1, draws), loo=float(loo), each=pw)
    print(f"{name:<52}{res['whales']:>4}{res['marked']:>5}{res['unmarked']:>6}{res['mean']:>+8.3f}{res['up']:>4} to {res['down']:<3}"
          f"{res['signs']:>8.4f}{res['roll']:>8.4f}{res['loo']:>+8.3f}")
    return res


def verdict(r):
    if r is None or r["whales"] < 5 or r["marked"] < 10:
        return "NO DECISION"
    return "HELD" if r["mean"] > 0 and r["signs"] < .05 and r["roll"] < .05 and r["loo"] > 0 else "NOT HELD"


if __name__ == "__main__":
    mode, pages, a, b, svg = sys.argv[1:6]
    Rd, Yd, _ = build(load(pages, a, b))
    test = test_tables(svg, a)
    Rt, Yt, skips = build(test)
    print(f"test whales read {len(test)}: " + ", ".join(test))
    print("test deep dives left out:", skips)
    for w in Rt:
        nb = (~np.isnan(Yt[w][:, BUZZ])).sum()
        print(f"  {w}: case dives {len(Rt[w])}, with a slow click on the climb {Rt[w][:, 3].sum():.0f}, next dive fully heard {nb}, "
              f"of them marked {Rt[w][~np.isnan(Yt[w][:, BUZZ]), 3].sum():.0f}")
    if mode != "score":
        sys.exit()
    print(f"\n{'':<52}{'whl':>4}{'mark':>5}{'unmrk':>6}{'mean':>8}{'whales':>11}{'signs':>8}{'roll':>8}{'w/o 1':>8}")
    main = run("THE RULE: next dive log(1+buzzes)", rest.outcome(Rd, Yd, BUZZ), rest.outcome(Rt, Yt, BUZZ))
    for w, v in main["each"].items():
        print(f"    {w} marked {v[0]} unmarked {v[1]} difference {v[2]:+.3f}")
    print("\nSecondary, do not decide:")
    run("next dive log minutes", rest.outcome(Rd, Yd, DUR), rest.outcome(Rt, Yt, DUR))
    run("rival + hours since the tag went on", rest.outcome(Rd, Yd, BUZZ, [3]), rest.outcome(Rt, Yt, BUZZ, [3]))
    nos = lambda R, Y: {w: x[Y[w][~np.isnan(Y[w][:, BUZZ]), 4] == 0] for w, x in rest.outcome(R, Y, BUZZ).items()}
    run("only dives outside sound sessions", nos(Rd, Yd), nos(Rt, Yt))
    run("without sw05_196a", rest.outcome(Rd, Yd, BUZZ), {w: x for w, x in rest.outcome(Rt, Yt, BUZZ).items() if w != "sw05_196a"})
    run("no rival (raw difference within whale)", None, rest.outcome(Rt, Yt, BUZZ), beta=np.zeros(len(rest.RIVAL)))
    Rc, Yc, _ = build(test_tables(svg, a, fit=False))
    run("circles placed by the clock alone", rest.outcome(Rd, Yd, BUZZ), rest.outcome(Rc, Yc, BUZZ))
    print("\n" + verdict(main))
