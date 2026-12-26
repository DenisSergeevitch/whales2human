"""The 274 appearances in company are not 274 whales. Appearances that may be one male count once here. Asked for in review, no vote.    python3 company_groups.py

Two appearances of one recorder are linked if their spacings differ by less than 0.1 ms and they lie less than the given time apart. Linked ones form a group,
also through others in between. A group is no known whale: two males with one spacing fall together, and one male that comes back later counts again."""
import numpy as np

import company as C


def groups(hours):
    out = {}
    for name in C.TEST:
        d = C.load(name)
        i, j, dt, one, kind = C.W.relate(d, hours)
        up = np.arange(len(d["t"]))

        def top(x):
            while up[x] != x:
                x = up[x]
            return x
        rows = {int(w.split()[-1]) for w in set(p["whale"]) if w.split()[0] == name}
        for a, b in zip(i[(kind == 1) & ~one], j[(kind == 1) & ~one]):                    # two of one recording are surely two
            if a in rows and b in rows:
                up[top(a)] = top(b)
        out.update({f"{name} {x}": f"{name} {top(x)}" for x in rows})
    return np.array([out[w] for w in p["whale"]])


p = C.pairs(C.TEST)
print(f"{len(set(p['whale']))} appearances in company, {len(p['pace'])} pairs. Every group counts once, whole weeks drawn, 95%")
for lab, hours in (("3 hours", 3), ("a day", 24), ("a week", 168)):
    g = groups(hours)
    n = np.unique(g, return_inverse=True)[1]
    for k in C.LIMIT:
        # an appearance counts once within its group, a group once in all
        inside = p["share"]
        w = inside / np.bincount(n, inside)[n]
        e, q = C.change(p[k], w, p["week"])
        say = f"{100 * (np.exp(e) - 1):+.1f}% ({100 * (np.exp(q[0]) - 1):+.1f} to {100 * (np.exp(q[1]) - 1):+.1f})" if k == "pace" else f"{e:+.1f} dB ({q[0]:+.1f} to {q[1]:+.1f})"
        print(f"  linked within {lab:8s} {n.max() + 1:4d} groups   {k:5s} {say}   {C.verdict(k, q, n.max() + 1, 99)}")
