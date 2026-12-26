"""Checks chosen after the score, most of them asked for by the second program. python3 -I after.py clall.txt DIVES.csv DEPLOYMENTS.csv"""
import importlib.util, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

spec = importlib.util.spec_from_file_location("start_clicking", Path(__file__).resolve().parent / "start_clicking.py")
m = importlib.util.module_from_spec(spec); sys.modules["start_clicking"] = m; spec.loader.exec_module(m)
pc = lambda v: f"{100 * np.expm1(v):+.0f}%"


def study(j):
    """Made-up studies as in the plan, but shared clicks shorten the silent dives begun together in one list or lengthen them in the other, as seen."""
    rows, b, seed, n = j; T = m.Test(rows); rng = np.random.default_rng(seed); base, out = T.y.mean(0), []; keep, joint = T.x, np.array([r[4] for r in rows if r[3] >= 0]); split = (T.y[1] - T.y[0]) / 2
    for _ in range(n):
        T.x = keep; y = base.copy()
        for k in T.who:
            y[k] = rng.permutation(base[k])                                  # each whale's own delays, dealt again; states stay with their dives
        out.append(m.verdict([T.run(y + b * T.x + s * split, T.x, rng, 299) for s in (-1, 1)]))
    return out


def main():
    C, D, W = m.read(*sys.argv[1:4]); rows = m.cases(C, D, W); T = m.Test(rows); rng = np.random.default_rng(1); diff = [r for r in rows if abs(r[2][1] - r[2][0]) > 1]
    print(f"dives whose start differs between the lists: {len(diff)}, silent {sum(r[3] == 0 for r in diff)}, begun together with the companion {sum(r[4] for r in diff)}")
    ev = []
    for r in sorted((r for r in rows if r[4]), key=lambda r: (r[1], r[6])):
        if ev and ev[-1][-1][1] == r[1] and r[6] - ev[-1][-1][6] <= 120: ev[-1].append(r)
        else: ev.append([r])
    print(f"dives begun together: {sum(map(len, ev))}, all silent: {all(r[3] == 0 for e in ev for r in e)}, in {len(ev)} departures; so the silent dives are {sum(r[3] == 0 for r in rows) - sum(map(len, ev)) + len(ev)} departures")
    print("departures together in which the lists differ, with the tags whose start changes. The times are withheld: the click table has no licence")
    for e in ev:
        if any(abs(r[2][1] - r[2][0]) > 1 for r in e):
            print("  " + " and ".join(r[0][2:] for r in e) + ": " + ", ".join(r[0][2:] for r in e if abs(r[2][1] - r[2][0]) > 1))
    off = {t: o for g in m.DAYS for t, o in g.items()}; first = 0
    for r in rows:
        if r[3] == 0:
            g = m.DAYS[r[1]]; a = r[6]; q = [m.steady((C[u] + off[u])[(C[u] + off[u] >= a) & (C[u] + off[u] <= a + 1200)]) - a for u in g if u != r[0]]; first += any(v < r[2][0] - 5 for v in q if np.isfinite(v))
    print(f"silent dives in which a companion begins steady clicking more than 5 s before this whale: {first} of {sum(r[3] == 0 for r in rows)}")
    print("whole days as the unit: each day left out by turns, by the list as it is and without shared clicks: " + "; ".join(f"{pc(min(v))} to {pc(max(v))}" for v in zip(*[[Q.effect(y, Q.x)[0] for y in Q.y] for Q in [m.Test([r for r in rows if r[1] != d]) for d in range(len(m.DAYS))]])))
    hour = np.array([r[6] for r in rows]) / 3600; print("change of the delay by the hour of the day, inside a whale: " + ", ".join(pc(sum((hour[k] - hour[k].mean()) @ (y[k] - y[k].mean()) for k in T.who) / sum(((hour[k] - hour[k].mean()) ** 2).sum() for k in T.who)) for y in T.y))
    print("made-up studies with the split between the lists that we saw")
    with ProcessPoolExecutor(6) as ex:
        for b in (0, -.2, -.3, -.4):
            v = sum(ex.map(study, [(rows, b, 100 + k, 50) for k in range(6)]), []); print(f"  planted {pc(b)}: YES {np.mean([q[:3] == 'YES' for q in v]):.0%}, NO {np.mean([q == 'NO' for q in v]):.0%}, OPEN {np.mean([q == 'OPEN' for q in v]):.0%}", flush=True)


if __name__ == "__main__":
    main()
