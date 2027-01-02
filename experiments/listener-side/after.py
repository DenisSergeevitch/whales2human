"""Looks made after the score, to see where the gain comes from. None can change the verdict.

    python -I experiments/listener-side/after.py DATA"""
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402

data = Path(sys.argv[1])
tags = {t: s.Tag(data, t) for t in s.CLOCK}
cs = s.previous(s.cases(data, tags, collections.Counter()))


def share(name, g):
    for f in (1, 0):
        q = [c for c in g if c["fast"] == f]
        print(f"  {name}, {'fast' if f else 'slower'}: gone {sum(c['gone'] for c in q)}/{len(q)} cases, "
              f"{len({(c['caller'], c['block']) for c in q})} blocks, dates {' '.join(sorted({c['date'] for c in q}))}")


print("1. Where the caller was when it called")
share("caller at 10 m or less", [c for c in cs if c["caller_depth"] <= 10])
share("caller deeper", [c for c in cs if c["caller_depth"] > 10])
share("caller sinking at 0.5 m/s", [c for c in cs if c["caller_speed"] >= .5])
share("caller not sinking", [c for c in cs if c["caller_speed"] < .5])

print("2. Companion not sinking, fast opening: was the caller sinking already?")
still = [c for c in cs if c["speed"] < .5]
for d in sorted({c["date"] for c in still}):
    q = [c for c in still if c["fast"] and c["date"] == d]
    print(f"  {d}: {len(q)} fast, caller sinking {sum(c['caller_speed'] >= .5 for c in q)}, gone {sum(c['gone'] for c in q)}, "
          f"gone among sinking {sum(c['gone'] for c in q if c['caller_speed'] >= .5)}, different codas gone {len({c['line'] for c in q if c['gone']})}")

print("3. Do caller and companion share a phase? Both sinking, one of them, none (codas x companions)")
print(" ", dict(collections.Counter((int(c["caller_speed"] >= .5), int(c["speed"] >= .5)) for c in cs)))

print("4. The date that goes the other way, 100")
for k, n in sorted(collections.Counter((c["caller"], c["block"], c["fast"], c["gone"], c["type"]) for c in cs if c["date"] == "100").items()):
    print(" ", *k, "cases", n)

print("5. How many seconds after a call from 10 m or less did the caller's next stay below 10 m for 20 min begin?")
wait = []
for c in {c["line"]: c for c in cs if c["caller_depth"] <= 10}.values():
    T = tags[c["caller"]]
    i = T.i(c["t"])
    ends = [b for a, b in T.visits if b > i]
    nexts = [a for a, b in T.visits]
    wait.append(next(((b - i) / s.FS for b in ends if b < T.n and min([a for a in nexts if a >= b] + [T.n]) - b >= 12000), np.inf))
w = np.array(wait)
print(f"  {len(w)} codas; within 60 s {int((w <= 60).sum())}, within 120 s {int((w <= 120).sum())}, within 300 s {int((w <= 300).sum())}, soonest {w.min():.0f} s")

print("6. Any date left out of the whole test")
for d in sorted({c["date"] for c in cs}):
    g, _ = s.gain([c for c in cs if c["date"] != d])
    v = np.array(list(g.values()))
    print(f"  without {d}: mean gain {v.mean():+.3f}, dates above zero {(v > 0).sum()} of {len(v)}, p {s.flips(v):.3f}")

print("7. The opening against the caller's coda before it: forecasts that know the state and ...")
base = s.bits(s.forecast(cs, s.matrix(cs, s.STATE), np.array([c["gone"] for c in cs], float)), np.array([c["gone"] for c in cs], float))
for name, extra in (("this opening", ["fast"]), ("the coda before", ["before", "before_fast"]), ("both", ["before", "before_fast", "fast"])):
    y = np.array([c["gone"] for c in cs], float)
    g = s.by_date(cs, base - s.bits(s.forecast(cs, s.matrix(cs, s.STATE + extra), y), y))
    print(f"  {name}: {np.mean(list(g.values())):+.3f} bits,", " ".join(f"{d} {x:+.2f}" for d, x in g.items()))

print("8. Is the companion's state a fair rival? Log loss in bits, each date foretold from the others, dates alike")
y = np.array([c["gone"] for c in cs], float)
for c in cs:
    c["none"], c["answer"], c["caller_sinks"] = 0, c["gone"], int(c["caller_speed"] >= .5)
for name, names in (("one constant", ["none"]), ("companion sinking or not", ["sink"]), ("companion's whole state", s.STATE), ("the opening alone", ["fast"]),
                    ("state and opening", s.STATE + ["fast"]), ("state and the answer itself", s.STATE + ["answer"]),
                    ("the caller sinking or not (no listener has it)", ["caller_sinks"]), ("the same and the opening", ["caller_sinks", "fast"])):
    for c in cs:
        c["sink"] = int(c["speed"] >= .5)
    v = s.by_date(cs, s.bits(s.forecast(cs, s.matrix(cs, names), y), y))
    print(f"  {name}: {np.mean(list(v.values())):.3f} |", " ".join(f"{d} {x:.2f}" for d, x in v.items()))

print("9. Dives of the caller behind the cases in which it was gone after a fast opening and the companion was not sinking")
dives = collections.defaultdict(set)
for c in still:
    if c["fast"] and c["gone"]:
        T = tags[c["caller"]]
        dives[c["caller"], max((b for a, b in T.visits if b <= T.i(c["t"])), default=0) // s.FS].add((c["line"], c["listener"], round(float(c["depth"])), round(float(c["speed"]), 1) + 0.0))
for (a, start), v in sorted(dives.items()):
    print(f"  {a}, dive from {start} s: {len({q[0] for q in v})} codas, {len(v)} cases, companion (tag, depth m, sinking m/s): {sorted({q[1:] for q in v})[:4]}")

print("10. Found in review. 078c to the end of its wear, 36,143 s, with the seconds it skips at 16,346 s set to 0, 9, 13 or 17")
there, back = s.to_date, s.from_date


def line(name, g):
    v = np.array(list(s.gain(g)[0].values()))
    print(f"  {name}: {len(g)} cases, mean gain {v.mean():+.3f}, dates above zero {(v > 0).sum()} of {len(v)}, p {s.flips(v):.4f}, without the best date {np.sort(v)[:-1].mean():+.3f}")


s.STOP_078C = 36143.0
whole = dict(tags, **{"078c": s.Tag(data, "078c")})
for skip in (0, 9, 13, 17):
    s.to_date = lambda tag, t, skip=skip: there(tag, t) + (skip if tag == "078c" and t > 16346 else 0)
    s.from_date = lambda tag, t, skip=skip: back(tag, t) - (skip if tag == "078c" and back(tag, t) > 16346 + skip else 0)
    g = s.cases(data, whole, collections.Counter())
    line(f"skip {skip} s", g)
    q = [c for c in g if c["speed"] < .5]
    line(f"skip {skip} s, companion not sinking, fast gone {sum(c['gone'] for c in q if c['fast'])}/{sum(c['fast'] for c in q)}, "
         f"slower {sum(c['gone'] for c in q if not c['fast'])}/{sum(not c['fast'] for c in q)}", q)
s.to_date, s.from_date = there, back

print("11. Found in review. Other parts that weigh on the verdict")
line("without the calls of 100b in the first ten minutes of its record", [c for c in cs if not (c["caller"] == "100b" and c["block"] == 0)])
double = {176, 293, 396, 860, 1238, 1340}
line("without six rows that hold two or three codas", [c for c in cs if c["line"] not in double])
known = s.previous(cs)
for name, state in (("caller's coda before known", s.STATE + ["before", "before_fast"]), ("caller's depth and speed known", s.STATE + ["own_depth", "caller_speed"])):
    g, _ = s.gain([dict(c, own_depth=np.log1p(max(0, c["caller_depth"]))) for c in known], state=state)
    print(f"  {name}:", " ".join(f"{d} {x:+.3f}" for d, x in g.items()))

print("12. Could the outcome have seen an early warning? A caller at 10 m or less counts as gone only if it leaves within 60 s")
up = list({c["line"]: c for c in cs if c["caller_depth"] <= 10}.values())
for f in (1, 0):
    rows = []
    for c in (c for c in up if c["fast"] == f):
        T = tags[c["caller"]]
        i, v = T.i(c["t"]), T.visits
        rows.append((min(((e - i) / s.FS for k, (_, e) in enumerate(v) if e > i and (v[k + 1][0] if k + 1 < len(v) else T.n) - e >= 12000), default=np.inf), c))
    text = []
    for limit in (60, 300, 600, 1200):
        q = [c for w, c in rows if w <= limit]
        text.append(f"within {limit} s {len(q)} in {len({(c['caller'], c['block']) for c in q})} blocks on {len({c['date'] for c in q})} dates")
    print(f"  {'fast' if f else 'slower'}, {len(rows)} calls: the next dive of 20 min or more began " + ", ".join(text))
for s.DELAY in (300.0, 600.0):
    line(f"gone from {s.DELAY:.0f} s for 20 min", s.cases(data, tags, collections.Counter()))
s.DELAY = 60.0

print("13. Codas that the companion's tag lists too, by date, and the companion not sinking")
for d in sorted({c["date"] for c in cs}):
    print(f"  {d}: {sum(c['listed'] for c in cs if c['date'] == d)} of {sum(c['date'] == d for c in cs)} cases")
q = [c for c in cs if c["speed"] < .5 and c["listed"]]
print(f"  not sinking: {len(q)} listed, {sum(c['fast'] for c in q)} of them fast, {sum(c['gone'] for c in q)} gone")

print("14. A plainer state of the companion: at 10 m or less, and its speed over 60 s from 0.9 m/s down or up")
for c in cs:
    c["down"], c["rise"] = int(c["change60"] >= .9), int(c["change60"] <= -.9)
plain = ["shallow", "down", "rise"]
g, base = s.gain(cs, state=plain)
v = np.array(list(g.values()))
print(f"  state {np.mean(list(s.by_date(cs, base).values())):.3f} bits, saved by the opening {v.mean():+.3f}, dates above zero {(v > 0).sum()} of {len(v)}, p {s.flips(v):.4f}")

print("15. Ten slower calls of 100a, 10 April 2015, all followed by an absence")
k = [i for i, c in enumerate(cs) if c["caller"] == "100a" and c["block"] == 17]
for name, names in (("state", s.STATE), ("state and opening", s.STATE + ["fast"])):
    print(f"  {name}: mean forecast that the caller is gone {s.forecast(cs, s.matrix(cs, names), y)[k].mean():.3f} over {len(k)} calls")
