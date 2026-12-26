"""Recounts the result from the tables here, without sound. python3 -I check.py   (Python only, about a second)"""
import collections, csv, gzip, math, os
H = os.path.dirname(os.path.abspath(__file__)); read = lambda n: csv.DictReader(gzip.open(os.path.join(H, n), "rt"))
G = collections.defaultdict(list)
for r in read("groups.csv.gz"): G[r["minute"], r["line"]].append(r)
slow = lambda q: [g for g in q if float(g["gap_s"]) >= .2]
def passes(q):
    ms = [float(g["head_ms"]) for g in slow(q) if float(g["head_score"]) > 3.5]
    return any(sum(abs(a - b) <= .2 + 1e-9 for b in ms) >= 2 for a in ms)
def upper(k, n):   # exact two-sided 95% range of k in n
    tail = lambda p, a, b: sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(a, b))
    def solve(f):
        a, b = 0., 1.
        for _ in range(60): m = (a + b) / 2; a, b = (m, b) if f(m) else (a, m)
        return a
    return (0. if k == 0 else solve(lambda p: tail(p, k, n + 1) < .025)), (1. if k == n else solve(lambda p: tail(p, 0, k + 1) > .025))
def show(name, L):
    c = [q for q in L if len(slow(q)) >= 2]; day = lambda q: q[0]["minute"][:13]; d, p = {day(q) for q in c}, {day(q) for q in c if passes(q)}; a = upper(len(p), len(d)) if d else (0, 1)
    print(f"{name:34s} lines {len(L):5d} | could pass {len(c):4d}, pass {sum(map(passes, c)):4d} | days that could {len(d):2d}, with a passing line {len(p)} ({a[0]:.3f} to {a[1]:.3f})")
whale = [q for q in G.values() if q[0]["seen"] == "Sperm whale"]; mixed = [q for q in G.values() if "Sperm whale" in q[0]["seen"] and q[0]["seen"] != "Sperm whale"]; other = [q for q in G.values() if "Sperm whale" not in q[0]["seen"]]
show("sperm whales, all", whale + mixed); show("  alone", whale); show("  with others", mixed); show("other animals", other); show("  days that did not set the rule", [q for q in other if q[0]["in_practice_day"] == "0"])
for n in ("Short-finned pilot whale", "Risso's dolphin", "False killer whale"): show("  " + n + " alone", [q for q in other if q[0]["seen"] == n])
print("passing sperm whale lines by day", dict(collections.Counter(q[0]["minute"][:13] for q in whale + mixed if passes(q)).most_common()))
med = lambda v: (lambda s: (s[len(s) // 2] + s[(len(s) - 1) // 2]) / 2)(sorted(v))
print("share of lines that pass, by level (could pass only)")
for a, b in ((0, 12), (12, 16), (16, 20), (20, 25), (25, 99)):
    print(f"  {a:2d} to {b:2d} dB:", *[f"{n} {sum(map(passes, z)) / max(1, len(z)):.3f} of {len(z)}" for n, L in (("sperm whales", whale + mixed), ("other animals", other)) for z in [[q for q in L if len(slow(q)) >= 2 and a <= med([float(g["level_dB"]) for g in q]) < b]]], sep="  ")
T = collections.defaultdict(list); [T[r["minute"], r["line"]].append(float(r["t_s"])) for r in read("whale_clicks.csv.gz")]
print("clicks in passing whale lines", sum(map(len, T.values())), "| without another of the line in the 90 ms before", sum(1 for t in map(sorted, T.values()) for i, x in enumerate(t) if i == 0 or x - t[i - 1] >= .09), "| lines", len(T), "| the same lines as above:", {k for k, q in G.items() if "Sperm whale" in q[0]["seen"] and passes(q)} == set(T))
ot = [g for q in other for g in slow(q)]; near = [g for g in ot if float(g["head_score"]) > 3.5]
print("other animals, slow groups over the size bar", len(near), "of", len(ot), dict(collections.Counter(g["minute"][:13] + " " + g["seen"] for g in near)))
# the locked test on the closed days, rule.md "Reading, once"
C = list(read("closed_groups.csv.gz")); W = ("whale", "whale, mixed"); L = collections.defaultdict(list); one = [r for r in C if r["mixed_directions"] == "0"]
for r in one: L[r["minute"], r["line"]].append(r)
wd = {k[0][:13] for k, q in L.items() if q[0]["kind"] in W}; got = {k[0][:13] for k, q in L.items() if q[0]["kind"] in W and passes(q)}
o = {k: q for k, q in L.items() if q[0]["kind"] not in W}; could = {k for k, q in o.items() if len(slow(q)) >= 2}; bad = [k for k, q in o.items() if passes(q)]
share = lambda v, c: sum(float(r[c]) > 3.5 for r in v) / len(v)
a = share([r for r in one if r["kind"] in W], "head_score"); m = share([r for r in C if r["mixed_directions"] == "1" and r["kind"] in W], "head_score"); n = share([r for r in one if r["kind"] in W], "window_score")
print("closed days: whale days with a passing line", len(got), "of", len(wd), "| whale lines passing", sum(passes(q) for q in L.values() if q[0]["kind"] in W), "of", sum(q[0]["kind"] in W for q in L.values()))
print("  other animals: passing", len(bad), "of", len(o), "lines on", len({k[0][:13] for k in o}), "days | could pass", len(could), "lines on", len({k[0][:13] for k in could}), "days", dict(collections.Counter(q[0]["kind"] for q in o.values())))
print(f"  groups over the bar: one direction {a:.3f}, mixed {m:.3f}, other window {n:.3f}")
v = dict(a=len(got) >= len(wd) / 2, b=not bad, c=a >= 1.3 * m, d=n <= a / 3); print("  verdict", "PASSES" if all(v.values()) else "FAILS", v)
