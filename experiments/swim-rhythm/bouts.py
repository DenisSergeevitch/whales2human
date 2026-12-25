"""Post hoc: does the preferred phase carry over from one bout of calls to the next?

Usage: python3 -I experiments/swim-rhythm/bouts.py S19A.csv S06_DIR
Two steady rhythms stay aligned for a while by chance. Each bout is therefore turned
by its own random angle, which keeps everything inside a bout and removes only the
agreement between bouts. Written after the planned result.
"""
import collections
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
TURNS = 4000


def bouts(wave, starts, gap):
    """Summed unit phase vector of each bout, and its number of calls."""
    z = np.round(starts * s.HZ).astype(int)
    bout = np.concatenate([[0], np.cumsum(np.diff(starts) > gap)])
    keep = (z >= 0) & (z < len(wave))
    z, bout = z[keep], bout[keep]
    keep = np.abs(wave[z]) > s.AMPLITUDE
    z, bout = z[keep], bout[keep]
    if len(z) < s.LEAST or len(np.unique(bout)) < 2:
        return None
    unit = wave[z] / np.abs(wave[z])
    return np.array([unit[bout == b].sum() for b in np.unique(bout)]), len(z)


def planted(rng, table, waves):
    """How often the 30 s test finds a phase shared by all bouts of a tag."""
    for q in (0, .1, .2, 1 / 3, .5):
        found = []
        for _ in range(200):
            real, null = collections.Counter(), collections.defaultdict(lambda: np.zeros(400))
            for key, (_, own) in table.items():
                if not len(own):
                    continue
                got = bouts(waves[key][1], s.plant(rng, waves[key][1], waves[key][0], own, q), 30)
                if got:
                    v, m = got
                    real[key[0]] += abs(v.sum()) ** 2 / m
                    null[key[0]] += np.abs(np.exp(2j * np.pi * rng.random((400, len(v)))) @ v) ** 2 / m
            u = np.mean([np.mean(null[d] < real[d]) for d in real])
            found.append(np.mean(rng.random((4000, len(real))).mean(1) >= u) < .05)
        print(f"planted share {q:.2f}  found in {np.mean(found):.3f} of sets")


def main():
    rng = np.random.default_rng(5)
    table = s.codas(sys.argv[1])
    waves = {k: s.strokes(sys.argv[2], k[1]) for k in table}
    for gap in (15, 30, 60):
        for voice, which in (("own", 1), ("other", 0)):
            for name, i in (("around", 1), ("before", 2)):
                real, null, n, runs = collections.Counter(), collections.defaultdict(lambda: np.zeros(TURNS)), 0, 0
                for key, starts in table.items():
                    got = bouts(waves[key][i], starts[which], gap) if len(starts[which]) else None
                    if got:
                        v, m = got
                        real[key[0]] += abs(v.sum()) ** 2 / m
                        null[key[0]] += np.abs(np.exp(2j * np.pi * rng.random((TURNS, len(v)))) @ v) ** 2 / m
                        n, runs = n + m, runs + len(v)
                u = {d: np.mean(null[d] < real[d]) for d in real}
                draws = rng.random((100000, len(u))).mean(1)
                print(f"gap {gap:2} s  {voice:5} {name}: mean u {np.mean(list(u.values())):.3f}  "
                      f"p {np.mean(draws >= np.mean(list(u.values()))):.3f}  dates {len(u)}  calls {n}  bouts {runs}")
    planted(rng, table, waves)
    # Is swimming steadier when calls are made? Phase drift against the tag's own rate over 20 s.
    print("coherence of strokes over 20 s, at own calls and 30 to 600 s away")
    more = []
    for key, (_, own) in table.items():
        main_rate, wave, _ = waves[key]
        turn = wave / np.maximum(np.abs(wave), 1e-9) * np.exp(-2j * np.pi * main_rate * np.arange(len(wave)) / s.HZ)
        total = np.concatenate([[0], np.cumsum(turn)])

        def steady(z):
            z = z[(z >= 100) & (z < len(wave) - 100)]
            z = z[np.abs(wave[z]) > s.AMPLITUDE]
            return np.abs(total[z + 100] - total[z - 100]) / 200
        z = np.round(own * s.HZ).astype(int)
        here = steady(z)
        if len(here) >= s.LEAST:
            away = np.concatenate([steady(z + int(o * s.HZ)) for o in rng.uniform(30, 600, 200) * rng.choice([-1, 1], 200)])
            more.append(here.mean() - away.mean())
            print(f"  {key[1]} {here.mean():.3f} {away.mean():.3f}")
    print(f"  steadier at calls on {sum(m > 0 for m in more)} of {len(more)} tags, mean difference {np.mean(more):+.3f}")


main()
