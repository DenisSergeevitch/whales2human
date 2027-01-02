"""Post hoc. Which part of the retrospective position filter changes the result?"""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import angles as g
import context


def seconds(tags, vec):
    out = {}
    for key, tag in tags.items():
        first = tag.on+30
        end = len(tag.p)//10
        z = tag.p[first*10:end*10].reshape(-1, 10).mean(1)
        acc = vec[key][first*10:end*10, 1].reshape(-1, 10, 3).mean(1)
        out[key] = (first, z, acc)
    return out


def earlier(data, t):
    first, z, acc = data
    # Until floor(t), exclusive. No second of the current deep excursion.
    depth = z[:int(t)-first]
    edge = np.flatnonzero(depth <= 5)
    if not len(edge):
        return 'unknown'
    end = edge[-1]+1
    deep = np.flatnonzero(depth[:end] >= 200)
    lo = deep[-1]+1 if len(deep) else 0
    picks = np.flatnonzero(depth[lo:end] < 1.5)[-60:]+lo
    if len(picks) < 60 or not np.isfinite(acc[picks]).all():
        return 'unknown'
    return 'level' if g.unit(np.median(acc[picks], axis=0))[2] >= np.cos(np.radians(15)) else 'tilted'


def stability(data, t):
    first, z, acc = data
    depth = z[:int(t)-first]
    edge = np.flatnonzero(depth <= 5)
    if not len(edge):
        return 'unknown'
    end = edge[-1]+1
    vectors = []
    for _ in range(2):
        deep = np.flatnonzero(depth[:end] >= 200)
        lo = deep[-1]+1 if len(deep) else 0
        picks = np.flatnonzero(depth[lo:end] < 1.5)[-60:]+lo
        if len(picks) < 60 or not np.isfinite(acc[picks]).all():
            return 'unknown'
        vectors.append(g.unit(np.median(acc[picks], axis=0)))
        earlier_edge = edge[edge < lo]
        if len(vectors) == 1:
            if not len(earlier_edge):
                return 'unknown'
            end = earlier_edge[-1]+1
    return 'stable' if vectors[0]@vectors[1] >= np.cos(np.radians(15)) else 'changed'


def run(tags, vec):
    rows, _ = g.collect(tags, vec)
    bouts = context.positions()
    data = seconds(tags, vec)
    pairs = {}
    print("B issue retrospective earlier_A earlier_B stability_A stability_B")
    for r in rows:
        a, b = (context.position(bouts, key, t) for key, t in [(r.a_name, r.u), (r.b_name, r.v)])
        p, q = earlier(data[r.a_name], r.u), earlier(data[r.b_name], r.v)
        h, k = stability(data[r.a_name], r.u), stability(data[r.b_name], r.v)
        pairs[r.key] = (a == b == 'ok', p == q == 'level', h == k == 'stable')
        if r.gap:
            print(*r.key, int(pairs[r.key][0]), p, q, h, k)
    print("primary and all exclusions use the same gap update")
    for i, label in enumerate(['retrospective', 'earlier', 'stability']):
        print(label)
        for select_w, select_c in [(False, False), (True, False), (False, True), (True, True)]:
            active = [r for r in rows if pairs[r.key][i] or not (select_w if r.gap else select_c)]
            print("filter warnings controls", int(select_w), int(select_c),
                  "counts", sum(r.gap for r in active), sum(not r.gap for r in active))
            g.summary('subset', active)
        for day in sorted({r.day for r in active}):
            g.summary('omit '+day, [r for r in active if r.day != day])


if __name__ == '__main__':
    run(*g.read(Path(sys.argv[1])))
