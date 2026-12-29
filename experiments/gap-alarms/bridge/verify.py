"""Separate path enumeration and positive-bit flow checks for bridge.py."""
from pathlib import Path
from itertools import product, permutations
from fractions import Fraction as F
import sys
import json
from math import prod

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import bridge as u
from models import make
from replay import swapped

bits = (0, 1)
masks = range(8)


def bitlaw(rates, y):
    return prod(x if y & (1 << k) else 1-x for k, x in enumerate(rates))


def flow(model):
    # Initialize the three alarms before visiting the first hidden step.
    # Each missed step switches on more bits. Process these in subset order.
    f, a, sens, alarm = model
    p = u.add(f, u.add(*a))
    pi = (p[2]/(p[1]+p[2]), p[1]/(p[1]+p[2]))
    initial = {(b, i): sum(pi[k]*a[b][2*k+i] for k in bits)
               for b, i in product(bits, repeat=2)}
    mass = sum(initial.values())
    out = {(x, y, z): [F(0)]*4 for x, y, z in product(bits, bits, masks)}
    for (x, i), start in initial.items():
        incoming = [[F(0), F(0)] for _ in masks]
        for y in masks:
            incoming[y][i] = start*bitlaw(alarm, y)/mass
        for y in masks:
            edges = [[F(0)]*4 for _ in masks]
            for b in masks:
                for r in range(4):
                    edges[y | b][r] += f[r]*bitlaw([s[r] for s in sens], b)
            e, g, h, k = edges[y]
            c, d = incoming[y]
            # Total visits satisfy v = incoming + v * same-mask transitions.
            one = (d+c*g/(1-e))/(1-k-h*g/(1-e))
            zero = (c+one*h)/(1-e)
            start_here = start*bitlaw(alarm, y)/mass
            for t, visits in enumerate([zero, one]):
                for z in range(y+1, 8):
                    for q in bits:
                        incoming[z][q] += visits*edges[z][2*t+q]
                for b, j in product(bits, repeat=2):
                    r = a[b][2*t+j]
                    direct = start_here if i == t else 0
                    out[x, b, y][int(i == j)] += direct*r
                    out[x, b, y][2+int(i == j)] += (visits-direct)*r
    return {k: tuple(v) for k, v in out.items()}


def enumerate_words(pi, ops, n):
    total = F(0)
    mass = F(0)
    for seq in product(bits, repeat=n):
        x, y = pi
        for b in seq:
            a, c, d, e = ops[b]
            x, y = x*a+y*d, x*c+y*e
        count = sum(a != b for a, b in zip(seq[:-1], seq[1:]))
        value = count-F(2*seq.count(0)*seq.count(1), n)
        total += (x+y)*value
        mass += x+y
    assert mass == 1
    return total


def monitor(model, g):
    f, a, _, _ = model
    p = u.add(f, u.add(*a))
    ops = [u.mm(u.inv(u.sub(u.I, f)), b) for b in a]
    q = u.add(*ops)
    def split(m):
        return (m[0], 0, m[2], 0), (0, m[1], 0, m[3])
    for n in range(2, 7):
        checks = (enumerate_words(u.stationary(p), split(p), n),
                  enumerate_words(u.stationary(q), split(q), n),
                  enumerate_words(u.stationary(q), ops, n))
        assert checks == u.contrasts(model, n)
        if n > 2:
            sign = lambda x: (x > 0)-(x < 0)
            assert list(map(sign, checks)) == [-sign(u.det(m)) for m in [p, q, g]]


def pack(tables):
    _, triples, no = tables
    return dict(kind="exact_population", no=no, triples=triples)


def run(write=False):
    ntest = 0
    for name, noise in product(["primary", "double"], [True, False]):
        model = make(name, noise)
        tables = u.observe(model)
        monitor(model, tables[0])
        for perm in permutations(range(3)):
            f, a, s, l = model
            source = (f, a, tuple(s[i] for i in perm), tuple(l[i] for i in perm))
            raw = pack(u.observe(source))
            result = u.analyze(raw)
            assert raw == pack(u.observe(swapped(source), flux=True))
            assert result["decision"] == "model conditional"
            assert result["ledger"] == flow(source) == flow(swapped(source))
            assert result["excess"] == u.contrasts(source, 12)
            assert u.breakdown(source, raw["no"]) == result["ledger"]
            ntest += 1
        if noise:
            raw = pack(tables)
            if write:
                (here/(name+".txt")).write_text(json.dumps(raw, default=str, indent=2)+"\n",
                                                encoding="utf8")
            result = u.analyze(raw)
            print(name, "n=12")
            u.show(result)
    print("exact models and permutations", ntest)
    f, a, s, l = make()
    bad = []
    # Common alarm, constant sensitivity, invalid triples with correct pair margins.
    bad.append(pack(u.observe((f, a, s, (F(1,10),)*3), common=True)))
    bad.append(pack(u.observe((f, a, ((F(1,2),)*4,)*3, l))))
    corrupt = pack(u.observe(make()))
    corrupt["triples"][0] = u.add(corrupt["triples"][0], (F(1,100), -F(1,100), -F(1,100), F(1,100)))
    bad.append(corrupt)
    singular = pack(u.observe(make()))
    singular["no"][1] = (F(1,8),)*4
    bad.append(singular)
    bad.append(dict(pack(u.observe(make())), kind="sample"))
    for raw in bad:
        result = u.analyze(raw)
        assert result["decision"] == "abstain"
        u.show(result)
    print("all checks passed")


if __name__ == "__main__":
    run("--write" in sys.argv)
