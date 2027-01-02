#!/usr/bin/env python3
"""Third part of plan.md: fresh calls on dates scored before and on other dates; narrower windows of clock and season (asked by @cheack).   python3 dates.py DATA A.csv B.csv"""
import pathlib
exec(open(pathlib.Path(__file__).parent / "attack.py").read().split('sets("as counted")')[0])
X = REPO / "experiments"; SPENT = {date(float(r["clock"])) for n in ("group-turns/known/encounters.csv", "group-turns/new/encounters.csv", "group-turns/nolook/encounters.csv", "gulf-eye-check/tables/encounters.csv") for r in csv.DictReader(open(X / n))}
old = np.isin(P["date"], list(SPENT)); UP = [q for q in OLD if q["up"]]; print(f"dates scored before: {len(SPENT)}; of {len(NEW)} fresh calls {sum(q['date'] in SPENT for q in NEW)} lie on one, of {len(set(P['date'][ok]))} dates of the pool {len(set(P['date'][ok]) & SPENT)}")
go("fresh, all", NEW); go("fresh, dates scored before", [q for q in NEW if q["date"] in SPENT]); free = [q for q in NEW if q["date"] not in SPENT]; go("fresh, other dates", free); k = ok & ~old; go("fresh, other dates, like moments and forecast from other dates only", free, ok=k, F=fit(P, k))
def heavy(name, Q): Q = [q for q in give(Q, P, ok, S) if len(q["with"]) >= FEWEST]; d = np.array([q["y"] - P["y"][q["with"]].mean() for q in Q]); k = np.argsort(-np.abs(d))[:10]; compare(name, [q for j, q in enumerate(Q) if j not in k], P, F)
heavy("fresh, without the ten that weigh most", NEW); heavy("first count, without the ten that weigh most", UP)
print("\n-- narrower windows. Fewer cases are left, so these are also scored with the window of the plan, and as many are drawn at random from all")
g = np.random.default_rng(11)
def run(h, d, Q): Z.HOURS, Z.DAYS = h, d; give(Q, P, ok, S); Z.HOURS, Z.DAYS = 4., 60.; return [q["with"] for q in Q]
def single(Q, W): a = F(np.array([q["x"] for q in Q]), [q["place"] for q in Q]); f = F(P["x"], P["place"]); return np.array([q["y"] - np.mean(P["y"][w] + b - f[w]) for q, w, b in zip(Q, W, a)])
for name, Q in (("first count", UP), ("fresh", NEW)):
    wide = run(4., 60., Q); k = [i for i in range(len(Q)) if len(wide[i]) >= FEWEST]; e = single([Q[i] for i in k], [wide[i] for i in k])
    for h, d in ((3, 60), (2, 60), (1.5, 60), (4, 45), (2, 45), (2, 30)):
        near_ = run(h, d, Q); j = [i for i in k if len(near_[i]) >= FEWEST]
        if compare(f"{name}, within {h} h and {d} days", [dict(Q[i], **{"with": near_[i]}) for i in j], P, F) is None: continue
        B = [Q[i] for i in j]; n, w = single(B, [near_[i] for i in j]), single(B, [wide[i] for i in j]); m = np.array([e[g.permutation(len(e))[:len(j)]].mean() for _ in range(20000)]); print(f"   the same {len(j)} with the window of the plan {w.mean():+.3f}, narrow less wide {(n - w).mean():+.3f} (+- {1.96 * (n - w).std() / len(j) ** .5:.3f}); as many at random give no more than these do with the window of the plan in {np.mean(m <= w.mean() + 1e-12):.0%}")
