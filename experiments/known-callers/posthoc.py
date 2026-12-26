"""Checks chosen AFTER the score (see the result page).

python3 -I experiments/known-callers/posthoc.py INPUTS
"""
import collections, multiprocessing as mp, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S

SETS = [k for k in S.readers.KINDS if k != "tree frogs"]
N = 20


def change(sets, what, rng):
    out = {}
    for g, calls in sets.items():
        if what.startswith("miss"):          # the other animals' calls are overlooked
            q = float(what.split()[1])
            c = [x for x in calls if x[0] == 0 or rng.random() >= q]
        elif what.startswith("swap"):        # a call is put down to another animal of the group
            q, ids = float(what.split()[1]), sorted({x[0] for x in calls})
            c = [(rng.choice([i for i in ids if i != x[0]]), x[1], x[2]) if rng.random() < q else x for x in calls]
        else:
            c = calls
        out[g] = c
    if what == "whale size":                 # 14 groups at most, whales' numbers of starts per date
        sizes = [23, 73, 60, 184, 59, 21, 13, 67, 40, 6, 18, 15, 378, 2]
        rng.shuffle(sizes)
        names = rng.sample(sorted(out), min(14, len(out)))
        out = {g: first(out[g], n) for g, n in zip(names, sizes)}
    return {g: sorted(c, key=lambda x: (x[1], x[0])) for g, c in out.items()}


def first(calls, n):
    k = 0
    for i, c in enumerate(calls):
        k += c[0] == 0
        if k >= n:
            return calls[:i + 1]
    return calls


def one(a):
    name, what, k = a
    groups, scale = S.CTX["groups"][name]
    rng = random.Random(f"posthoc-{name}-{what}-{k}")
    if what == "strangers":
        order = groups[:]
        rng.shuffle(order)
        sets = {g["name"]: S.group_calls(g, scale, order[(i + 1) % len(order)], rng) for i, g in enumerate(order)}
    elif what == "second":                   # the animal with the second most calls is tested
        sets = {}
        for g in groups:
            v = g["voices"]
            f = sorted(v, key=lambda q: -len(v[q]))[1]
            sets[g["name"]] = S.cut([(0 if q == f else i + 1, s * scale, e * scale)
                                     for i, q in enumerate(v) for s, e in v[q]])
    else:
        sets = change(S.sets_of(groups, scale), what, rng)
    r = S.measure(sets, seed=str(k))
    return a, {x: r[x] for x in ("join", "near", "before", "pause", "label", "starts")}


def main(root):
    S.load_all(root)
    base = {}
    todo = [(k, "main", 0) for k in SETS] + [(k, "second", 0) for k in SETS]
    todo += [(k, w, i) for w in ("strangers", "miss 0.3", "miss 0.6", "swap 0.1", "swap 0.25", "whale size")
             for k in SETS for i in range(100 if w == "strangers" and k in ("marmosets in one cage", "people laughing")
                                          else N)]
    res = collections.defaultdict(list)
    with mp.get_context("fork").Pool(2) as pool:
        for (k, w, _), r in pool.imap(one, todo, chunksize=1):
            res[w, k].append(r)
    for (w, k), v in res.items():
        m = lambda x: "%.2f" % st.median(r[x][0] for r in v)
        line = f"{w} | {k} | {len(v)} runs | {dict(collections.Counter(r['label'] for r in v))} | " + \
            ", ".join(f"{x} {m(x)}" for x in ("join", "near", "before", "pause"))
        if w == "main":
            base[k] = v[0]
        if w == "strangers":
            line += " | " + ", ".join(
                f"{x}: real {base[k][x][0]:.2f}, strangers {min(r[x][0] for r in v):.2f} to {max(r[x][0] for r in v):.2f}"
                for x in ("join", "near", "before", "pause"))
        print(line, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
