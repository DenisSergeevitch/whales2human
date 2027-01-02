"""One forecast for a set of possible relative tag clocks, in milliseconds."""
from dataclasses import replace
from pathlib import Path
import hashlib
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for entry in (HERE/"repo.sha256").read_text().splitlines():
    digest, name = entry.split()
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(HERE.parent/"buzz-window"))
import forecast as f
from inputs import load, regular_summary, PAIR, M

NARROW = (-101000, -34000)
WIDE = (-134000, 69000)
PING = {"245a": -2400, "255c": 12300}


def point(tags, k, ping=False, rotate=True):
    return f.build(tags, shifts={"259b": k, **(PING if ping else {})}, rotate=rotate)


def fixed(tags, bounds, ping=False, through=False, rotate=True):
    lo, hi = bounds
    assert lo <= hi
    # Native rows including their rotations need only one direction's
    # lower endpoint. Opposite directions have opposite offsets.
    first, last = (point(tags, k, ping, rotate) for k in bounds)
    rows, y = [], {}
    for panel, reverse in ((first, False), (last, True)):
        for r in panel.rows:
            if (r.b == "259a") != reverse:
                continue
            t = tags[r.b].start(r.i)
            low = r.u + round(1000*r.lag)-t
            high = low+(hi-lo if r.pair == "259" else 0)
            if r.pair == "259":
                assert (low, high) == ((-hi, -lo) if reverse else (lo, hi))
            assert r.u <= t+low-30000 < r.u+M
            end = t if through else r.u-M-high
            assert end <= t
            rc = regular_summary(tags[r.b].rc, end)
            assert r.key not in y
            rows.append(replace(r, rc=rc))
            y[r.key] = panel.y[r.key]
    return f.Panel(rows, y, {}, set())


def describe(name, p):
    s = f.summarize(f.evaluate(p), True)
    e, z, gates = s["equal"], s["pooled"], s["gates"]
    passed = all(v for k, v in gates.items() if k != "stricter")
    print(name, "scored positive repeat, C F G D pct, pass", z["n"], z["positive"], z["repeat"],
          *(f"{e[k]:.9f}" for k in ("C", "F", "G", "D", "pct")), int(passed))
    print("gates", *(f"{k}={int(v)}" for k, v in gates.items()))
    print("pair n starts repeats C F G D omit_G omit_D")
    for pair, row in s["folds"].items():
        print(pair, row["n"], row["positive"], row["repeat"],
              *(f"{row[k]:+.8f}" for k in ("C", "F", "G", "D")),
              *(f'{s["omit"][pair][k]:+.8f}' for k in ("G", "D")))
    return e["pct"], passed


def run(tags):
    nominal = point(tags, 0)
    zero, _ = describe("published", nominal)
    assert abs(zero-1.859336254) < 1e-8 and len(nominal.y) == 392
    for k in (0, *NARROW):
        p, q = fixed(tags, (k, k)), point(tags, k)
        assert p.y == q.y and {r.key: r for r in p.rows} == {r.key: r for r in q.rows}
    decisions, refits = [], []
    for name, bounds in (("primary", NARROW), ("wide", WIDE)):
        p = fixed(tags, bounds)
        for tag in ("259a", "259b"):
            rows = [r for r in p.rows if r.a == tag]
            low, = {r.lag for r in rows}
            print(name, tag, "as source n, min and max age s", len(rows), low, low+(bounds[1]-bounds[0])/1000)
        decisions.append(describe(name, p)[1])
        refits.append(f.evaluate(p, exclude=("259",), rotation=False))
    assert refits[0] == refits[1] == f.evaluate(nominal, exclude=("259",), rotation=False)
    print("remove 259 and refit pct", f'{f.summarize(refits[0])["equal"]["pct"]:.9f}')
    for name, bounds in (("primary", NARROW), ("wide", WIDE)):
        describe(name+" through B boundary", fixed(tags, bounds, through=True))
        describe(name+" with ping shifts", fixed(tags, bounds, ping=True))
    print("decision", "retain" if all(decisions) else "retire")


if __name__ == "__main__":
    run(load(Path(sys.argv[1]), ROOT))
