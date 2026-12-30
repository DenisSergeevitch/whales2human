"""Fewest labels in a verified subsequence proving positive excess."""
from itertools import product
from math import lcm
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from panel import TAGS, read, blocks, switches
from bounds import score, add_bits, allocate


def worst(msg, n, count, unit):
    # End padding is now allowed. Fill as close to balance as possible.
    a = msg.count("1")
    free = n-len(msg)
    if count is None:
        count = max(a, min(a+free, n//2))
    ones, zeros = count-a, free-count+a
    assert min(ones, zeros) >= 0
    if "0" in msg and "1" in msg:
        out = add_bits(msg, ones, zeros)
    else:
        out = "0"*(n-count) + "1"*count
    return score(out, unit), out


def messages(word, totals, unit):
    states = {(0, 0, ""): (0, "")}
    for x in word:
        new = states.copy()
        for (k, a, last), (s, u) in states.items():
            key = k+1, a+int(x), x
            changes = s + int(bool(last and last != x))
            if key not in new or changes > new[key][0]:
                new[key] = changes, u+x
        states = new
    best = [None]*(len(word)+1)
    for (k, _, _), (_, msg) in states.items():
        v, out = worst(msg, len(word), word.count("1") if totals else None, unit)
        if best[k] is None or v > best[k][0]:
            best[k] = v, msg, out
    assert all(a[0] <= b[0] for a,b in zip(best,best[1:]))
    return best


def subsequence(msg, w):
    it = iter(w)
    return all(x in it for x in msg)


def by_runs(words, unit):
    initial = sum(score("0"*w.count("0")+"1"*w.count("1"),unit) for w in words)
    needed = first = 1 + (-initial)//unit
    for i, extra in enumerate(sorted((switches(w)-1 for w in words), reverse=True)):
        if needed <= extra:
            return first+2*(i+1)
        needed -= extra
    return None


def verify_small():
    checked = 0
    for n in range(1, 7):
        unit = lcm(*range(1, n+1))
        words = ["".join(x) for x in product("01", repeat=n)]
        def subs(w):
            return {''.join(x for j,x in enumerate(w) if (mask>>j)&1)
                    for mask in range(1<<n)}
        for t in [False,True]:
            min_v = {}
            for candidate in words:
                count = candidate.count("1") if t else None
                for sub in subs(candidate):
                    key = sub, count
                    val = score(candidate, unit)
                    min_v[key] = min(min_v.get(key, val), val)
            for w in words:
                answers = messages(w, t, unit)
                count = w.count("1") if t else None
                for k, (v, msg, completion) in enumerate(answers):
                    optimum = max(min_v[u,count] for u in subs(w) if len(u) == k)
                    assert v == optimum == score(completion, unit)
                    assert subsequence(msg,w) and subsequence(msg,completion)
                    checked += 1
    print(checked, "exhaustive certificate optima passed")


def report(groups):
    unit = lcm(*range(1, max(len(w) for g in groups.values() for w in g)+1))
    for t in [False,True]:
        labels = "totals" if t else "length"
        curves, evidence = {}, {}
        for d,words in groups.items():
            checks = [messages(w,t,unit) for w in words]
            # Minimize negative lower bounds to find the strongest certificate.
            curves[d] = allocate([[-v for v,m,o in row] for row in checks],
                                 sum(map(len, words)))
            evidence[d] = checks
        print(labels, "omitted N labels fraction before after")
        for omit in [None]+(list(groups) if len(groups)>1 else []):
            keys = [d for d in groups if d != omit]
            words = [w for d in keys for w in groups[d]]
            n = sum(map(len,words))
            limit = allocate([[v for v,_ in curves[d]] for d in keys], n)
            cost = next((k for k,(v,_) in enumerate(limit) if v<0), None)
            if t:
                assert cost == by_runs(words, unit)
            if cost is None:
                print(labels, omit, "cannot certify")
                continue
            tot = 0
            for d,b in zip(keys,limit[cost][1]):
                for w,row,k in zip(groups[d],evidence[d],curves[d][b][1]):
                    v, msg, out = row[k]
                    assert subsequence(msg,w) and subsequence(msg,out)
                    assert not t or out.count("1") == w.count("1")
                    assert len(out) == len(w) and len(msg) == k
                    tot += score(out,unit)
            assert tot == -limit[cost][0]
            print(labels, omit or "-", n, cost, f"{cost/n:.6f}",
                  f"{-limit[cost-1][0]/unit:.8f}", f"{tot/unit:.8f}", flush=True)


if __name__ == "__main__":
    verify_small()
    data, _ = read(sys.argv[1])
    report({tag[2:5]:[w for w,_ in blocks(data[tag])[0]] for tag in TAGS})
    print("Independent clocks")
    report({"toy":["01"*10]})
