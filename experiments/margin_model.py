"""First-entry predictions from four pinned T02 helpers and a common-margin repair."""
from hashlib import sha256
from math import fsum, log
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
import sys

# PR 980 at 8aac4ec8ac681ffe61acfdf40b372e8777364b6d.
PINS = {
    "input": "ba71325567450f234395c462424132570afdb16a3ee589e012d054f5cccb44bf",
    "roles": "814ad4b944eb758e248c97ad0e487d2c9d21938b672e2c0f6264c34376989da3",
    "fit": "e4164f8bf6c55033b5ea4c322a343b3b90cd1b8c9c5a20f0747801194d95442e",
    "credit": "aadf7de5945a89798d20aff2fe4f4c56d5c457040dd519dec6f3ef92b8d17f53",
}
O, W, MIX = 1, 2, 3
EPS = 1e-11


def helpers(folder):
    """Use only the four verified byte strings in an isolated directory."""
    with TemporaryDirectory() as temp:
        for key, digest in PINS.items():
            name = f"track_{key}.py"
            raw = (folder / name).read_bytes()
            if sha256(raw).hexdigest() != digest:
                raise ValueError(f"Expected the pinned version of {name}")
            (Path(temp) / name).write_bytes(raw)
        return runpy.run_path(str(Path(temp) / "track_credit.py"))


def roster(api, root, screened):
    original = api["src"]["sections"](root, keyed=True)
    bad = api["screen"](root) if screened else set()
    return {k: api["restrict"](panel, bad) for k, panel in original.items()}


def train(api, items, step, shift):
    episodes = api["src"]["episodes"]
    rows = [(day, ep) for day, seq, choices in items["dev"]
            for ep in episodes(seq, choices[0], step, shift)]
    return api["roles"]["model"]["train"](rows, step), rows


def forecasts(api, fits, seq, step):
    """Expand the band hazards to single ticks. Advance only after yielding."""
    roles = api["roles"]
    model = roles["model"]
    sigmoid = model["sigmoid"]
    prefix, errors = [], []
    for t, role in seq:
        if prefix:
            u, prev = prefix[-1]
            errors.append(model["transition"](prev, role, initial[model["age"](t-u)]))
        prefix.append((t, role))
        state = model["history"](prefix)
        grid, single, initial, base, wide = [], [], [], [], []
        survival = 1.
        for j, _, _, size in model["groups"](step):
            def logit(key):
                row = model["features"](prefix, errors, key, j, state)
                return model["logit"](fits[key], row)
            h = sigmoid(logit("hazard"))
            mixed = sigmoid(logit("mixed"))
            after = survival * (1-h)**size
            single.append((survival-after) * (1-mixed))
            grid.append((j, survival, h, mixed, size))
            survival = after
            initial.append(sigmoid(logit("initial")))
            base.append(sigmoid(logit("enhanced")))
            wide.append(logit("coarse"))
        target = fsum(x*y for x, y in zip(single, base))
        coarse = roles["center"](wide, single, target)
        c, ties, p, r = [], [], [], []
        for j, risk, h, mixed, size in grid:
            for _ in range(size):
                arrival = risk*h
                c.append(arrival*(1-mixed))
                ties.append(arrival*mixed)
                p.append(c[-1]*(1-base[j]))
                r.append(c[-1]*(1-coarse[j]))
                risk *= 1-h
        assert abs(fsum(c)+fsum(ties)+survival-1) < EPS
        assert abs(fsum(p)-fsum(r)) < EPS
        yield c, ties, p, r


def limits(c, p, d):
    """Scale limits for sharing O and W respectively, with no later lag cap."""
    other = wearer = plus = minus = 0.
    a = b = 1.
    for total, x, v in zip(c, p, d, strict=True):
        if abs(v)+plus:
            a = min(a, wearer/(abs(v)+plus))
        if abs(v)+minus:
            b = min(b, other/(abs(v)+minus))
        plus += max(0., v)
        minus += max(0., -v)
        wearer += total-x
        other += x
    return a, b


def repair(api, c, p, r, lock=1):
    values = [log(x/(v-x)) for v, x in zip(c[lock:], r[lock:])]
    q = api["roles"]["center"](values, c[lock:], fsum(p[lock:]))
    d = [0.]*lock + [u*t-z for u, t, z in zip(q, c[lock:], p[lock:])]
    assert abs(fsum(d)) < EPS
    return d, *limits(c, p, d)


def witness(c, ties, p, delta):
    """Construct two joint laws with minimum probability of both roles."""
    n = len(c)
    alt = [x+v for x, v in zip(p, delta)]
    opposite = lambda law: [v-x for v, x in zip(c, law)]
    target_o = [max(x, y) for x, y in zip(p, alt)]
    target_w = [max(x, y) for x, y in zip(opposite(p), opposite(alt))]
    tables = []
    for law in (p, alt):
        table = {(i, i): m for i, m in enumerate(ties)}
        table[n, n] = 1-fsum(c)-fsum(ties)
        for side, target, won in [(O, target_o, law), (W, target_w, opposite(law))]:
            stock = opposite(won)
            i = 0
            for j, x in enumerate(won):
                need = target[j]-x
                while need > 0 and i < j:
                    take = min(need, stock[i])
                    table[(j, i) if side == O else (i, j)] = take
                    need -= take
                    stock[i] -= take
                    if stock[i] == 0:
                        i += 1
                assert abs(need) < EPS
            for i, x in enumerate(stock):
                table[(n, i) if side == O else (i, n)] = x
        assert min(table.values()) >= -EPS and abs(fsum(table.values())-1) < EPS
        margins = [[0.]*(n+1) for _ in range(2)]
        first = [[0.]*n for _ in range(2)]
        for (i, j), x in table.items():
            margins[0][i] += x
            margins[1][j] += x
            if i != j:
                first[int(i > j)][min(i, j)] += x
        for obs, want in zip(first, (law, opposite(law))):
            assert max(abs(x-y) for x, y in zip(obs, want)) < EPS
        if tables:
            for a, b in zip(previous, margins):
                assert max(abs(x-y) for x, y in zip(a, b)) < EPS
        previous = margins
        tables.append(table)
    return tables


def test():
    p, w, d = [2, 8, 20], [1, 30, 4], [0, 8, -8]
    c = [x+y for x, y in zip(p, w)]
    assert min(limits(c, p, d)) == 1/8
    assert min(limits(c, p, [1, 0, -1])) == 0
    assert min(limits(c, p, [0, 1+1e-12, -1-1e-12])) < 1
    assert min(limits(c, p, [0, 1-1e-12, -1+1e-12])) == 1
    for table in witness([v/100 for v in c], [.01, .01, 0],
                         [v/100 for v in p], [0., .01, -.01]):
        assert abs(fsum(v for k, v in table.items() if max(k) < 3)-.04) < EPS
    print("First tick, scale boundary and joint tables passed")


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] != ["--test"]:
        raise SystemExit("Require assertions and --test")
    test()
