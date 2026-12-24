"""Is the likeness of neighbors explained by short gaps being noisier? See why-plan-2.md.

Usage: python3 -I experiments/inner-clock/noise.py S02.csv S782M.csv S01.csv S19A.csv
"""
import collections
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("why", pathlib.Path(__file__).with_name("why.py"))
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
s = w.s


def matrices(name, p, g):
    """As in why.py, with an error that grows as (mean gap)^g instead of in proportion to it."""
    noise = g.mean ** (2 * p[0] - 2)
    base = np.diag(noise / noise.mean())
    if name != "Noise":
        base = base + w.extra(name, p[1:], g)
    base = base / np.mean(np.diag(base))
    v = (1 - w.SHARE)[:, None, None] * base + w.SHARE[:, None, None]
    sd = np.sqrt(np.einsum("kii->ki", v))
    return v / sd[:, :, None] / sd[:, None, :]


def difference(groups):
    top, size = collections.Counter(), collections.Counter()
    for g in groups:
        top[g.key] += g.n * (np.diag(g.c, 1).mean() - np.diag(g.c, 2).mean())
        size[g.key] += g.n
    return np.mean([top[k] / size[k] for k in top])


def main():
    rng = np.random.default_rng(9)
    every = []
    for k, x in s.read(sys.argv[1:5]):
        g = w.Group(k, x)
        g.mean = x.mean(0) / x.mean()
        every.append(g)
    plain = w.matrices
    w.START.update(Noise=[.5], **{n + "+": [.5, *w.START[n]] for n in ("Drift", "Tilt", "Sections")})
    w.matrices = lambda name, p, g: (matrices(name.rstrip("+"), p, g) if name == "Noise" or name.endswith("+") else plain(name, p, g))
    for even in (True, False):
        use = [g for g in every if g.even == even]
        names = ["Tempo", "Noise", "Drift+", "Tilt+"] + ([] if even else ["Sections+"])
        train = [g for g in use if g.train]
        params = {n: w.learn(n, train) for n in names}
        print("EVEN" if even else "UNEVEN", {n: np.round(p, 2).tolist() for n, p in params.items()})
        for sea, part in (("Pacific held out", [g for g in use if g.key[0] == "Pacific" and not g.train]),
                          ("Pacific all", [g for g in use if g.key[0] == "Pacific"]),
                          ("Dominica", [g for g in use if g.key[0] == "Dominica"]), ("Mediterranean", [g for g in use if g.key[0] == "Mediterranean"])):
            if len({g.key for g in part}) < 5:
                continue
            if sea != "Pacific all":
                v = w.scores(params, part)
                print(f"  {sea}: Noise over Tempo {(v['Noise'] - v['Tempo']).mean():+.4f} (p {s.flip(v['Noise'] - v['Tempo'], rng):.4f}); over Noise",
                      {n: f"{(v[n] - v['Noise']).mean():+.4f} (p {s.flip(v[n] - v['Noise'], rng):.4f})" for n in names[2:]})
            fake = {n: [difference(w.simulate(rng, n, params[n], part)) for _ in range(400)] for n in ("Tempo", "Noise")}
            print(f"  {sea}: observed D {difference(part):+.4f}", {n: "{:+.4f} ({:+.4f} to {:+.4f})".format(np.mean(f), *np.quantile(f, [.025, .975])) for n, f in fake.items()}, flush=True)


if __name__ == "__main__":
    main()
