"""Check the bounds by direct interval intersection and path counts."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata


def read(root):
    p = root / 'S160W/Supplementary_data.Rdata'
    if sha256(p.read_bytes()).hexdigest() != 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8':
        raise ValueError('Input version')
    d = rdata.read_rda(p)['mtab']
    out = {}
    for tag in ('248a', '248b', '250a', '250b'):
        subset = d.ind.eq('sw19_' + tag)
        t = np.rint(d.datetime[subset].to_numpy(float) * 1000).astype('int64')
        if not (np.diff(np.sort(t)) == 60000).all():
            raise ValueError('Clock')
        y = d.BUZZ_pres[subset].to_numpy(float, na_value=np.nan)
        r = np.where(subset)[0] + 1
        out[tag] = (t, r, y)
    return out


def check(data, name, delta):
    at, ar, ay = data[name+'a']
    bt, br, by = data[name+'b']
    bt = bt + delta
    overlap = np.maximum(0, 60000 - np.abs(at[:, None] - bt))
    graph, open_end, stamp = {}, set(), {}
    for side, t, r, y, s, z, width in [
            ('a', at, ar, ay, br, by, overlap),
            ('b', bt, br, by, ar, ay, overlap.T)]:
        for i in np.where(y == 1)[0]:
            v = int(r[i])
            stamp[v] = (t[i], side)
            graph[v] = set(map(int, s[(width[i] > 0) & (z == 1)]))
            if width[i, np.isfinite(z)].sum() < 60000:
                open_end.add(v)

    def label(v):
        return stamp[v][1] + str(v)

    def counts(nodes):
        nodes = list(nodes)
        return [sum(stamp[v][1] == k for v in nodes) for k in 'ab']

    unseen = set(graph)
    groups, omitted, conflicts = [], [], []
    while unseen:
        frontier, part = {unseen.pop()}, set()
        while frontier:
            v = frontier.pop()
            part.add(v)
            frontier.update(graph[v]-part)
        unseen.difference_update(part)
        if part & open_end:
            omitted.extend(part)
        elif len(part) == 1:
            conflicts.extend(part)
        else:
            # A path with n vertices needs ceil(n/2) distinct edges
            # to cover all vertices. A vertex must get two iff both
            # its neighbors require its edge as their only option.
            assert sorted(len(graph[v]) for v in part) == [1, 1] + [2]*(len(part)-2)
            mandatory = [v for v in part if sum(len(graph[u]) == 1 for u in graph[v]) == 2]
            groups.append((sorted(part, key=stamp.get), (len(part)+1)//2, mandatory))

    print('grid', name, delta//100, 'omitted', *counts(omitted), 'conflicts', *counts(conflicts))
    if conflicts:
        print('impossible', label(min(conflicts, key=stamp.get)))
        return
    groups.sort(key=lambda g: stamp[g[0][0]])
    for key, subset in [('all', groups), ('trim', groups[1:-1])]:
        a, b = counts(v for g in subset for v in g[0])
        n = sum(g[1] for g in subset)
        print(key, len(subset), a, b, n, n-a, n-b, *counts([v for g in subset for v in g[2]]))
    if '--details' in sys.argv:
        for i, (rows, n, forced) in enumerate(groups):
            print('component', i+1, ','.join(map(label, rows)), n, ','.join(map(label, forced)) or '-')


if __name__ == '__main__':
    tracks = read(Path(sys.argv[1]))
    for number in ('250', '248'):
        for ms in ([0, -1000, 1000, 24800] if number == '250' else [0, -1000, 1000]):
            check(tracks, number, ms)
