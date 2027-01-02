#!/usr/bin/env python3
"""The second round (plan-whole.md): joins the calls of both rounds, draws votes by lot, keeps the blind look and counts.

    python3 collect.py OUT KEEP all.csv          every call that whole.py found or took over
    python3 second.py new OUT all.csv            keeps the calls of the new stretches: whole.csv
    python3 direction.py whole.csv whole-ways.csv
    python3 second.py draw KEEP FOLDER           pictures of the calls that still need a look, in orders drawn by lot
    python3 second.py join FOLDER words.txt      writes the words into whole-looks.csv. Then draw again, until nothing is left
    python3 second.py leave                      whales that leave the surface around the new votes: whole-leaving.csv
    python3 second.py                            the count

Encounters are made anew by the rule of plan.md (calls less than 6 h apart), so two of the first round may become one.
A call that had its blind look in the first round (looks.csv, deep.csv) keeps its words.
"""
import csv, hashlib, json, pathlib, sys, warnings
from collections import Counter
import numpy as np
from scipy.stats import beta, fisher_exact
from score import BAR, HERE, PLACES, encounters, heard, key, leaves, load, notice, readable

warnings.simplefilter("ignore")
KINDS, KNOWN, TRIES = ("fast", "slower"), ("down", "level", "up"), 5
rows = lambda name: list(csv.DictReader(open(HERE / name))) if (HERE / name).exists() else []
lot = lambda r: hashlib.sha256(key(r).encode()).hexdigest()


def new(out, table):
    """Of all calls those that start in a stretch which the first round had not read."""
    import whale as w
    N = {(d["deployment"], w.stamp(n), k) for d in (json.loads(p.read_text()) for p in pathlib.Path(out).glob("*.calls.json")) for n, k in d["new"]}
    A = list(csv.DictReader(open(table))); B = [r for r in A if (r["deployment"], r["file"], int(float(r["start"]) // 240)) in N]
    with open(HERE / "whole.csv", "w", newline="") as f: W = csv.DictWriter(f, list(A[0]), lineterminator="\n"); W.writeheader(); W.writerows(B)
    print(len(A), "calls,", len(B), "of them in", len(N), "new stretches")


def calls():
    old, fresh = load(HERE / "calls.csv"), load(HERE / "whole.csv"); mine = {key(r) for r in fresh}; assert not mine & {key(r) for r in old}; way = {r["call"]: r["way"] for r in rows("ways.csv") + rows("whole-ways.csv")}
    R = encounters(sorted(old + fresh, key=lambda r: (r["deployment"], r["clock"])))
    for r in R: r["new"] = key(r) in mine; r["way"] = way.get(key(r), "cannot tell") if readable(r) and heard(r) else "no echo"
    return R


def words():
    """What the eye said: is it a call, and does it have an echo?"""
    L = rows("deep.csv") + rows("looks.csv") + rows("whole-looks.csv"); return {r["call"]: r["eye"] for r in L if r["eye"]}, {r["call"]: r["echo"] for r in L if r.get("echo")}


# first question: which way do deep callers go?
def deep(R): return [r for r in R if r["new"] and readable(r) and r["way"] in KNOWN]


def beside(R): D = deep(R); return sorted((r for r in R if r["new"] and readable(r) and r["way"] == "no echo"), key=lot)[:int(np.ceil(len(D) / 4))]


def shares(C, draws=10000):
    """Counts of each kind, limits of the share of fast ones that goes down and of its difference from the slower ones, from drawing whole encounters."""
    E = sorted({r["encounter"] for r in C}); T = np.zeros((max(1, len(E)), 4)); N = {q: Counter(r["way"] for r in C if r["kind"] == q) for q in KINDS}
    for r in C: i, k = E.index(r["encounter"]), 2 * KINDS.index(r["kind"]); T[i, k] += r["way"] == "down"; T[i, k + 1] += 1
    D = T[np.random.default_rng(1).integers(0, len(T), (draws, len(T)))].sum(1)
    with np.errstate(all="ignore"): a, b = D[:, 0] / D[:, 1], D[:, 2] / D[:, 3]
    return N, [np.nanpercentile(x, (2.5, 5, 95, 97.5)) for x in (a, b, a - b)], [sum(T[:, k] > 0) for k in (1, 3)]


def first(C, name):
    N, (a, b, d), n = shares(C); print(name)
    for q, x, e in zip(KINDS, (a, b), n): m = sum(N[q].values()); print(f"   {q}: {N[q]['down']} of {m} go down ({N[q]['down'] / max(1, m):.0%}, {x[0]:.0%} to {x[3]:.0%}), {N[q]['level']} level, {N[q]['up']} up, in {e} encounters")
    share = N["fast"]["down"] / max(1, sum(N["fast"].values())); print(f"   difference, fast less slower: {share - N['slower']['down'] / max(1, sum(N['slower'].values())):+.0%} (90% limits {d[1]:+.0%} to {d[2]:+.0%})")
    return "a tie" if share >= BAR and d[1] > 0 else "no tie" if n[0] >= 10 and a[3] < BAR and not d[1] > 0 else "open"


# second question: how many fast callers go down when every call has the same chance?
def ballots(R):
    B = {}
    for r in R:
        if readable(r): B.setdefault((r["encounter"], r["kind"]), []).append(r)
    return {k: sorted(v, key=lot)[:TRIES] for k, v in B.items()}


def votes(R, eye): return {k: next(r for r in C if eye.get(key(r)) == "call") for k, C in ballots(R).items() if any(eye.get(key(r)) == "call" for r in C)}


def second(V, way, seen, name):
    N = {q: Counter(way(r) for (e, k), r in V.items() if k == q) for q in KINDS}; a, b = (N[q]["down"] for q in KINDS); n, m = (sum(N[q].values()) for q in KINDS); c = a + N["fast"]["cannot tell"]; told = sum(N["fast"][w] for w in KNOWN)
    S = np.mean([seen(r) for (e, k), r in V.items() if k == "fast"]); most = min(1., beta.ppf(.9875, c + 1, n - c) / S) if c < n else 1.; p = fisher_exact([[a, n - a], [b, m - b]], "greater")[1]
    print(name); [print(f"   {q}: " + ", ".join(f"{w} {N[q][w]}" for w in (*KNOWN, "cannot tell", "no echo")) + f" of {sum(N[q].values())}") for q in KINDS]
    print(f"   p = {p:.2g} that fast is not higher; this test notices {S:.0%} of the dives, so {.91 * S * n:.1f} fast callers would be seen going down if 91% did, as off Dominica; at most {most:.0%} of fast callers go down (bar {BAR:.0%})")
    return "carries over" if p <= .025 and told and a >= BAR * told else "does not carry over" if most < BAR else "undecided"


def draw(keep, folder):
    """Call cards for the deep callers, for those beside them and for the votes, echo cards for the votes: two sets, each in an order of its own."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; import cards
    R = calls(); eye, saw = words(); due = {key(r): r for C in ballots(R).values() for r in C[:next((i for i, r in enumerate(C) if eye.get(key(r), "call") == "call"), -1) + 1][-1:]}
    A = {key(r): r for r in [*deep(R), *beside(R), *due.values()] if key(r) not in eye}; B = {k: r for k, r in due.items() if k not in saw}; g = np.random.default_rng(len(A) + len(B)); folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); K = []
    for what, D in (("call", A), ("echo", B)):
        D = [D[k] for k in sorted(D)]; D = [D[i] for i in g.permutation(len(D))]; K += [(what, i + 1, key(r)) for i, r in enumerate(D)]; size = cards.CALLS if what == "call" else cards.ECHOES
        for a in range(0, len(D), size):
            many = min(size, len(D) - a); fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75) if what == "call" else plt.subplots(10, 4, figsize=(21, 14), dpi=75, gridspec_kw=dict(height_ratios=[1, 1.3] * 5))
            for q in ax.ravel(): q.set_visible(False)
            for k in range(many):
                q = [ax[k % 8, k // 8]] if what == "call" else list(ax[2 * (k % 5):2 * (k % 5) + 2, k // 5]); [x.set_visible(True) for x in q]; cards.call(q[0], D[a + k], keep, a + k + 1) if what == "call" else cards.echo(q, D[a + k], keep, a + k + 1)
            fig.tight_layout(pad=.3); fig.savefig(folder / f"{what}{a // size + 1:02d}.png"); plt.close(fig)
    with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["card", "number", "call"]); W.writerows(K)
    print(len(A), "calls to look at,", len(B), "of them or others for an echo")


def join(folder, said):
    """Lines like "call 17 call", "call 18 not", "echo 5 echo", "echo 6 none", "echo 7 cannot tell"."""
    W = {tuple(l.split(None, 2)[:2]): l.split(None, 2)[2].strip() for l in open(said) if l.strip()}; T = {r["call"]: r for r in rows("whole-looks.csv")}
    for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv")): T.setdefault(r["call"], dict(call=r["call"], eye="", echo=""))["eye" if r["card"] == "call" else "echo"] = W[r["card"], r["number"]]
    with open(HERE / "whole-looks.csv", "w", newline="") as f: w = csv.DictWriter(f, ["call", "eye", "echo"], lineterminator="\n"); w.writeheader(); w.writerows(T.values())


def leave():
    from multiprocessing import Pool; from leaving import vote; V = sorted(votes(calls(), words()[0]).items())
    with Pool(8) as p: D = [d for d, _ in p.imap(vote, [(e, r) for (e, _), r in V], chunksize=1)]
    with open(HERE / "whole-leaving.csv", "w", newline="") as f: w = csv.DictWriter(f, list(D[0]), lineterminator="\n"); w.writeheader(); w.writerows(D)


def count():
    R = calls(); eye, saw = words(); D = deep(R); N = beside(R); print(f"{len(R)} calls, {sum(r['new'] for r in R)} of them in new stretches, {sum(map(readable, R))} readable, in {len({r['encounter'] for r in R})} encounters\nstruck out by the eye: {sum(eye[key(r)] != 'call' for r in D)} of {len(D)} deep callers and {sum(eye[key(r)] != 'call' for r in N)} of {len(N)} without an echo\n\nFIRST QUESTION")
    good = [r for r in D if eye[key(r)] == "call"]; one = first(good, "deep callers in new sound, taken for a call by the eye"); print("  ", one, "\n\nSECOND QUESTION"); V = votes(R, eye); seen = notice(HERE / "hearing.csv")
    two = second(V, lambda r: r["way"], seen, "votes by lot, by the program"); print("  ", two); three = second(V, lambda r: "no echo" if saw[key(r)] != "echo" else "cannot tell" if r["way"] == "no echo" else r["way"], seen, "the same votes, echoes by the eye"); print("  ", three)
    print("\nBOTH ROUNDS TOGETHER:", "does not carry over" if one == "no tie" and two == three == "does not carry over" else "carries over" if one == "a tie" and two == three == "carries over" else "undecided", "\n\nWithout a vote")
    first(D, "deep callers in new sound, before the look"); every = [r for r in R if readable(r) and r["way"] in KNOWN and eye.get(key(r), "call") == "call"]; first(every, "deep callers of both rounds"); five = lambda r: r["kind"] == "slower" or (r["clicks"] == 5 and max(g := [float(x) for x in r["gaps"].split()]) <= 2.5 * min(g)); first([r for r in every if five(r)], "deep callers of both rounds, of the fast ones only quick even fives (T-2597)")
    v = {r["call"]: float(r["speed"]) for r in rows("ways.csv") + rows("whole-ways.csv")}; drift = lambda C: [dict(r, way="down" if v[key(r)] > 0 else "up" if v[key(r)] < 0 else "level") for r in C]  # added after the count
    if good: big = Counter(r["encounter"] for r in good).most_common(1)[0][0]; first([r for r in good if r["encounter"] != big], f"added after a review: deep callers in new sound without encounter {big + 1}, which has the most of them")
    first(drift(good), "added after the count: deep callers in new sound, when any drift towards a later echo counts as going down"); first(drift(every), "added after the count: the same for both rounds")
    for name, f in (("place", lambda r: PLACES[r["deployment"]]["place"]), ("season", lambda r: r["deployment"][:5])):
        for x in sorted({f(r) for r in good}): N, _, n = shares([r for r in good if f(r) == x]); print(f"   {name} {x}: " + ", ".join(f"{q} {N[q]['down']} of {sum(N[q].values())} down, {N[q]['level']} level, {N[q]['up']} up ({e} encounters)" for q, e in zip(KINDS, n)))
    for w in (*KNOWN, "cannot tell", "no echo"): C = [r for r in R if readable(r) and r["way"] == w and eye.get(key(r), "call") == "call"]; print(f"   all readable calls, {w}: {sum(r['kind'] == 'fast' for r in C)} of {len(C)} start fast, in {len({r['encounter'] for r in C})} encounters")
    L = {r["call"]: r["at"] for r in rows("whole-leaving.csv")}
    if L: print("   a whale leaves the surface around the vote: " + ", ".join(f"{q} {sum(leaves(L[key(r)]) for (e, k), r in V.items() if k == q)} of {sum(k == q for e, k in V)}" for q in KINDS))


if __name__ == "__main__": {"new": new, "draw": draw, "join": join, "leave": leave}.get(sys.argv[1] if sys.argv[1:] else "", lambda *a: count())(*sys.argv[2:])
