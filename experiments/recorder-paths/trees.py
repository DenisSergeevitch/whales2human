"""One-caller components in a given candidate family forest."""
from itertools import combinations
import numpy as np


def roots(p):
    r = np.where(p < 0, np.arange(len(p)), p)
    while True:
        nxt = r[r]
        if np.array_equal(nxt, r):
            return r
        r = nxt


def allowed(panel):
    """Constant-time lookup for families that need no cut."""
    K = len(panel)
    bits = (1 << np.arange(K)) @ panel.astype(int)
    labels = np.arange(1 << K)[:,None]
    return ((labels & bits) == labels).any(1)


def costs(nodes, p, m, panel):
    """Tree DP. A node can share an anchor with its parent or pay to separate."""
    n = len(nodes)
    loss = {}
    for i in nodes[::-1]:
        total = np.where(panel[m[i]], 0, n + 1)
        if i in loss:
            total += loss.pop(i)
        j = p[i]
        if j < 0:
            assert not loss
            return int(total.min())
        if m[j] != m[i]:
            total = np.minimum(total, total.min() + 1)
        loss[j] = total + loss.get(j, 0)
    raise ValueError("empty family")


def brute(p, m, panel):
    edges = np.flatnonzero((p >= 0) & (m != m[p]))
    for k in range(len(edges) + 1):
        for drop in combinations(edges, k):
            q = p.copy()
            q[list(drop)] = -1
            common = np.ones((len(p),panel.shape[1]), dtype=bool)
            np.logical_and.at(common, roots(q), panel[m])
            if common.any(1).all():
                return k
    raise AssertionError("no admissible partition")


def controls(panels):
    rng = np.random.default_rng(3511)
    for _ in range(300):
        n = rng.integers(2,11)
        p = np.array([-1] + [rng.integers(i) for i in range(1,n)])
        m = rng.integers(len(panels[0]), size=n)
        for panel in panels:
            assert brute(p,m,panel) == costs(np.arange(n),p,m,panel)
    print("300 trees, both anchor tests equal exhaustive cuts")


def components(root, m):
    """Families, and all pairs of calls in families using more than one receiver."""
    mask = np.zeros(len(root), int)
    np.bitwise_or.at(mask, root, 1 << m)
    many = np.flatnonzero((mask & (mask - 1)) != 0)
    order = np.argsort(root, kind="stable")
    lengths = np.bincount(root, minlength=len(root))
    end = np.cumsum(lengths)
    start = end - lengths
    ix = order[np.repeat((mask & (mask-1)) != 0, lengths)]
    # For every selected node, enumerate all earlier nodes in its family.
    count = np.arange(len(ix)) - np.repeat(np.cumsum(lengths[many])-lengths[many], lengths[many])
    right = np.repeat(ix, count)
    offset = np.arange(len(right)) - np.repeat(np.cumsum(count)-count,count)
    left = order[start[root[right]] + offset]
    return mask, many, order, start, end, left, right


def evaluate(t, m, p, panels, lookup, limits, details=None):
    root = roots(p)
    mask, many, order, start, end, left, right = components(root,m)
    result = [int(np.sum((p>=0)&(m!=m[p])))]
    by_family = []
    for panel, feasible in zip(panels,lookup):
        cuts = np.zeros(len(m), int)
        for i in many[~feasible[mask[many]]]:
            cuts[i] = costs(order[start[i]:end[i]],p,m,panel)
        result.append(cuts.sum())
        by_family.append(cuts)
    time = t[right]-t[left]
    for bad in limits[:,m[left],m[right]] > time:
        a,b = left[bad],right[bad]
        count = np.bincount(root[a],minlength=len(m))
        degree = np.bincount(np.r_[a,b],minlength=len(m))
        high = np.zeros(len(m), int)
        np.maximum.at(high,root,degree)
        result.extend([np.sum(count>0),np.sum(count>high)])
        by_family.extend([count>0,count>high])
    if details is not None:
        for r in many:
            link_count = sum(m[i] != m[p[i]] for i in order[start[r]+1:end[r]])
            details.append((r,link_count,*(int(x[r]) for x in by_family)))
    return result


def summary(name,t,m,parents,panels,limits,details=None):
    lookup = tuple(map(allowed,panels))
    first = [] if details else None
    scores = np.array([evaluate(t,m,p,panels,lookup,limits,first if j==0 else None)
                       for j,p in enumerate(parents)])
    if details:
        np.savetxt(details / (name + "-scores.csv"), scores, fmt="%d",delimiter=",")
        np.savetxt(details / (name + "-first.csv"), np.array(first), fmt="%d",delimiter=",")
    titles = ["links","anchor","two labels"]
    for panel in ("motion","emission","relaxed","inside"):
        titles += [panel,panel+" ignore one"]
    n = len(scores)
    print(name,"mean, p05, p95, MCSE, % mean links")
    for title,row in zip(titles,scores.T):
        print(f"{title:20s} {row.mean():8.3f} {np.quantile(row,.05):6.1f} "
              f"{np.quantile(row,.95):6.1f} {row.std(ddof=1)/np.sqrt(n):7.4f} "
              f"{100*row.sum()/scores[:,0].sum():7.3f}")
    test = scores[:,[1,3]] - .10*scores[:,[0]]
    lo,hi = test.mean(0),2*test.std(axis=0,ddof=1)/np.sqrt(n)
    print("upper mean + 2 SE",round(lo[0]+hi[0],4),"lower mean - 2 SE",round(lo[1]-hi[1],4))
    assert np.all(scores[:,3]<=scores[:,1]) and np.all(scores[:,1]<=scores[:,2])
    return scores
