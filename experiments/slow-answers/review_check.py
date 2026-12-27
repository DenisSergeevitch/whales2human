"""Second reader's recount of T-2619, written from the text of plan.md, not from answers.py. Standard library only.

    python3 -I review_check.py

Chance is counted exactly over all pairs of callers (by sampling only for recordings with three callers)."""
import bisect
import csv
import datetime
import itertools
import math
import pathlib
import random
import re

HERE = pathlib.Path(__file__).resolve().parent
T = HERE.parent / "slow-listeners"


def load(apart=15):
    recs = {}
    for y in ("2022", "2023", "2024"):
        for r in csv.DictReader(open(T / f"{y}-recordings.csv")):
            t = datetime.datetime.strptime(re.search(r"\d{8}T\d{4}", r["recording"]).group(), "%Y%m%dT%H%M")
            recs[r["recording"]] = dict(name=r["recording"], t=t, long=float(r["seconds"]) > 400, L=float(r["seconds"]), callers=[], year=y)
        rows = [r for r in csv.DictReader(open(T / f"{y}-bouts.csv"))]
        for r in sorted(rows, key=lambda r: float(r["begin"])):
            c = recs[r["recording"]]["callers"]
            b = float(r["bearing"])
            if not any(abs((b - o["bearing"] + 180) % 360 - 180) <= apart for o in c):
                c.append(dict(bearing=b, begin=float(r["begin"]), end=float(r["end"]), gap=float(r["gap"])))
    return recs


def one_sound(a, b):
    return abs(a["begin"] - b["begin"]) < 8 and abs(a["end"] - b["end"]) < 8 and abs(a["gap"] / b["gap"] - 1) < 0.02


def hit(c, s=60):
    return any(abs(a["begin"] - b["begin"]) <= s and not one_sound(a, b) for a, b in itertools.combinations(c, 2))


def dist(q):
    p = [1.0]
    for v in q:
        p = [(p[i] * (1 - v) if i < len(p) else 0) + (p[i - 1] * v if i else 0) for i in range(len(p) + 1)]
    return p


def kept(q, f, k):
    q = f + (1 - f) * q
    return q * k / (1 - q + q * k)


def run(cases, pool, s=60):
    rng, q = random.Random(1), []
    memo = {}
    for r in cases:
        key = r["long"], len(r["callers"]), r["t"].date()
        if key not in memo:
            p = [c for d, c in pool[r["long"]] if d != r["t"].date()]
            if key[1] == 2:
                b = sorted(c["begin"] for c in p)
                n = sum(bisect.bisect_right(b, v + s) - i - 1 for i, v in enumerate(b))
                n -= sum(one_sound(x, y) for x, y in itertools.combinations(sorted(p, key=lambda c: c["begin"]), 2) if y["begin"] - x["begin"] < 8)
                memo[key] = n / math.comb(len(b), 2)
            else:
                memo[key] = sum(hit(rng.sample(p, key[1]), s) for _ in range(40000)) / 40000
        q.append(memo[key])
    return q


def week(r):
    return (r["t"] - datetime.datetime(2022, 1, 3)).days // 7


def tests(h, q, w, k_yes=1.0, k_no=0.75):
    ex = {}
    for a, b, c in zip(h, q, w):
        ex[c] = ex.get(c, 0) + a - b
    hi, lo = max(ex, key=ex.get), min(ex, key=ex.get)
    yes = lambda drop: sum(dist([kept(b, 0, k_yes) for b, c in zip(q, w) if c != drop])[sum(a for a, c in zip(h, w) if c != drop):])
    no = lambda drop, f=1 / 3: sum(dist([kept(b, f, k_no) for b, c in zip(q, w) if c != drop])[:sum(a for a, c in zip(h, w) if c != drop) + 1])
    top = lambda drop: max(f / 200 for f in range(201) if no(drop, f / 200) > 0.05)
    return yes(None), yes(hi), no(None), no(lo), top(None), top(lo)


def main():
    R = load()
    two = [r for r in R.values() if len(r["callers"]) > 1]
    C = [r for r in two if min(c["begin"] for c in r["callers"]) >= 10]
    pool = {k: [(r["t"].date(), c) for r in R.values() if r["long"] == k and r["callers"] and r["callers"][0]["begin"] >= 10 for c in r["callers"]] for k in (True, False)}
    print(f"two callers or more: {len(two)} recordings, {len({r['t'].date() for r in two})} days; cases: {len(C)}, {len({r['t'].date() for r in C})} days, "
          f"{len({week(r) for r in C})} weeks, {sum(len(r['callers']) > 2 for r in C)} with three; callers to draw from {sum(map(len, pool.values()))}")
    w = [week(r) for r in C]
    h = [hit(r["callers"]) for r in C]
    q = run(C, pool)
    for k_yes, k_no in ((1, 0.75), (1, 0.86), (1, 1)):
        a = tests(h, q, w, k_yes, k_no)
        print(f"{sum(h)} of {len(h)}, {sum(q):.1f} by chance; no-answer test with {k_no:.0%} of close pairs listed: as many by chance p {a[0]:.3f} ({a[1]:.3f} without best week); "
              f"as few if a third answered {a[2]:.3f} ({a[3]:.3f}); at most {a[4]:.0%} ({a[5]:.0%} without the week that helps most)")
    print("The same loss put into BOTH tests (chance pairs are lost too):")
    for k in (1, 0.86, 0.75):
        a = tests(h, q, w, k, k)
        print(f"  listed {k:.0%} as often: {sum(kept(b, 0, k) for b in q):.1f} by chance, as many by chance p {a[0]:.3f} ({a[1]:.3f} without best week)")
    for k in (0.79, 0.80, 0.81):
        a = tests(h, q, w, 1, k)
        print(f"  no-answer test at {k:.0%}: {a[2]:.3f} ({a[3]:.3f} without the week that helps most, .05 allowed)")
    n = [abs(a["begin"] - b["begin"]) <= 60 for r in C for a, b in itertools.combinations(r["callers"], 2)]
    print(f"pairs of callers in the {len(C)} recordings: {len(n)}, of which {sum(n)} begin at most 60 s apart")
    R4 = load(40)
    C4 = [r for r in R4.values() if len(r["callers"]) > 1 and min(c["begin"] for c in r["callers"]) >= 10]
    pool4 = {k: [(r["t"].date(), c) for r in R4.values() if r["long"] == k and r["callers"] and r["callers"][0]["begin"] >= 10 for c in r["callers"]] for k in (True, False)}
    h4, q4 = [hit(r["callers"]) for r in C4], run(C4, pool4)
    for k in (1, 0.86, 0.75):
        a = tests(h4, q4, [week(r) for r in C4], k, k)
        print(f"more than 40 degrees apart, close pairs listed {k:.0%}: {sum(h4)} of {len(h4)}, {sum(kept(b, 0, k) for b in q4):.1f} by chance, p {a[0]:.4f} ({a[1]:.4f} without best week)")
    B = [r for r in R.values() if r["callers"]]
    for lo, hi, name in ((15, 45, "15 to 45 minutes"), (4320, 14400, "3 to 10 days")):
        z = [any(abs((v["bearing"] - c["bearing"] + 180) % 360 - 180) > 15 for v in y["callers"]) for r in B for c in r["callers"] for y in R.values() if lo <= abs((y["t"] - r["t"]).total_seconds()) / 60 <= hi]
        print(f"another slow clicker in recordings {name} away: {sum(z) / len(z):.3f}")
    for s in (30, 120):
        h2, q2 = [hit(r["callers"], s) for r in C], run(C, pool, s)
        print(f"{s} s: {sum(h2)} of {len(h2)}, {sum(q2):.1f} by chance, p {tests(h2, q2, w)[0]:.3f}")
    days = {}
    for r, a, b in zip(C, h, q):
        d = days.setdefault(r["t"].date(), [0, 0, 0])
        d[0] += a; d[1] += 1; d[2] += b
    print("one case a day, the first:", end=" ")
    seen, k = set(), []
    for i in sorted(range(len(C)), key=lambda i: C[i]["t"]):
        if C[i]["t"].date() not in seen:
            seen.add(C[i]["t"].date()); k.append(i)
    print(f"{sum(h[i] for i in k)} of {len(k)}, {sum(q[i] for i in k):.1f} by chance, p {sum(dist([q[i] for i in k])[sum(h[i] for i in k):]):.3f}")
    # the detector table
    O = [r for r in csv.DictReader(open(HERE / "overlap.csv")) if r["kind"] in ("near", "apart")]
    ok = lambda r: int(r["first_found"]) * int(r["second_found"])
    def ratio(rows, near, far):
        a, b = [ok(r) for r in rows if near(r)], [ok(r) for r in rows if far(r)]
        return sum(a) / len(a) / (sum(b) / len(b)) if a and sum(b) else None
    P = {}
    for r in O:
        P.setdefault((r["first"], r["second"]), []).append(r)
    sec = lambda r: float(r["seconds_after"])
    sets = {"as in the plan: near against not overlapping": (lambda r: r["kind"] == "near", lambda r: r["kind"] == "apart"),
            "as the rule counts: begins at most 60 s apart against more": (lambda r: abs(sec(r)) <= 60, lambda r: abs(sec(r)) > 60)}
    print(f"detector table, {len(P)} pairs; 'apart' rows that begin at most 60 s from the first caller: {sum(r['kind'] == 'apart' and abs(sec(r)) <= 60 for r in O)} of {sum(r['kind'] == 'apart' for r in O)}")
    rng = random.Random(3)
    for name, (n, f) in sets.items():
        for label, use in (("all pairs", P), ("pairs that have both kinds", {k: v for k, v in P.items() if any(map(n, v)) and any(map(f, v))})):
            keys, z = list(use), []
            for _ in range(4000):
                v = ratio([r for k in rng.choices(keys, k=len(keys)) for r in use[k]], n, f)
                if v is not None:
                    z.append(v)
            z.sort()
            every = [r for v in use.values() for r in v]
            A, B = [ok(r) for r in every if n(r)], [ok(r) for r in every if f(r)]
            m = [(sum(a) / len(a), sum(b) / len(b)) for v in use.values() for a, b in [([ok(r) for r in v if n(r)], [ok(r) for r in v if f(r)])] if a and b]
            print(f"  mean of pairs {sum(a for a, _ in m) / sum(b for _, b in m):.2f};", end="")
            print(f"  {name}, {label} ({len(use)}): {sum(A)} of {len(A)}, {sum(B)} of {len(B)}, ratio {ratio(every, n, f):.2f} (95% {z[100]:.2f} to {z[-101]:.2f})")


if __name__ == "__main__":
    main()
