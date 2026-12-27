"""Made after the score, when we found that T-1284 had asked nearly the same: how much of our test is a repeat of it, and whose are the starts that two tags list,
by the rule of T-1338? python3 -I repeat.py clall.txt DIVES.csv DEPLOYMENTS.csv        uses experiments/sonar-on and experiments/click-maker of this repository
"""
import contextlib, importlib.util, io, itertools, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / folder / f"{name}.py"); m = importlib.util.module_from_spec(spec); sys.modules[name] = m
    with contextlib.redirect_stdout(io.StringIO()):                          # sonar_on.py scores as it loads. It reads the same first argument
        spec.loader.exec_module(m)
    return m


s, on, maker = load("start-clicking", "start_clicking"), load("sonar-on", "sonar_on"), load("click-maker", "click_maker"); missed = load("click-maker", "missed")


def show(T, y, rng):
    e, p, lo, hi = T.run(y, T.x, rng, 1999); return "{:+.0f}% ({:+.0f} to {:+.0f}), p {:.2f}".format(*[100 * np.expm1(v) for v in (e, lo, hi)], p)


def main():
    C, D, W = s.read(*sys.argv[1:4]); rows = s.cases(C, D, W); rng = np.random.default_rng(2); off = {t: o for g in s.DAYS for t, o in g.items()}
    clocked = {t for g in on.MEASURED.values() for t in g}; data = on.read(sys.argv[1]); old = [t for t in off if t in clocked and t in data]
    begin = {t: np.array([x for x, _ in on.openings(*data[t])]) for t in old}
    same = np.array([r[0] in begin and len(begin[r[0]]) > 0 and np.abs(begin[r[0]] - (r[6] - off[r[0]] + r[2][0])).min() <= 60 for r in rows])
    print(f"starts of clicking that T-1284 also has: {same.sum()} of {len(rows)}, on {len({r[0] for r, k in zip(rows, same) if k})} tags. New: {(~same).sum()}, companion clicking {sum(r[3] for r, k in zip(rows, same) if not k)}, on " + " ".join(sorted({r[0][2:] for r, k in zip(rows, same) if not k})))
    for name, k in (("starts that T-1284 also has", same), ("new starts", ~same)):
        T = s.Test([r for r, v in zip(rows, k) if v]); print(f"  {name}: " + " | ".join(show(T, y, rng) for y in T.y))
    pairs = [("sw14_119a", "sw14_119b"), ("sw15_061b", "sw15_061c"), ("sw15_090a", "sw15_090b"), ("sw15_091a", "sw15_091b")]; T = s.Test(rows); diff = [i for i, r in enumerate(rows) if abs(r[2][1] - r[2][0]) > 1]
    for label, (breaks, rule) in missed.RULES.items():
        maker.breaks = breaks; who = {}
        for a, b in pairs:
            ta, tb = C[a], C[b] + off[b] - off[a]; found = [(x, rule(ta, tb, x)) for x in maker.bouts(ta, tb)]
            for i in diff:
                if rows[i][0] in (a, b):
                    at = rows[i][6] - off[a] + rows[i][2][0]; near = {m for x, m in found if (np.abs(x[:, 0] - at) < 60).any()}; m = near.pop() if len(near) == 1 else None; who[i] = None if m is None else "own" if (m == "a") == (rows[i][0] == a) else "other"
        n = {k: sum(v == k for v in who.values()) for k in ("own", "other", None)}; y = T.y[0].copy()
        for i, v in who.items():
            if v == "other": y[i] = T.y[1][i]
        free = [i for i, v in who.items() if v is None]; e = []
        for pick in itertools.product((0, 1), repeat=len(free)):
            z = y.copy()
            for i, k in zip(free, pick): z[i] = T.y[k][i]
            e.append((s.Test.effect(T, z, T.x)[0], z))
        e.sort(key=lambda v: v[0]); keep = [r for i, r in enumerate(rows) if i not in who or who[i] == "own"]; K = s.Test(keep)
        print(f"rule of T-1338, {label}: of {len(diff)} doubtful starts own {n['own']}, the other whale's {n['other']}, not told {n[None]}")
        print(f"  own starts kept, the other whale's replaced by the first clicks of its own, not told both ways: from {show(T, e[0][1], rng)} to {show(T, e[-1][1], rng)}")
        print(f"  own starts kept, all other doubtful ones dropped, {len(keep)} dives: {show(K, K.y[0], rng)}")


if __name__ == "__main__":
    main()
