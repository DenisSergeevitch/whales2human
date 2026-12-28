"""All fixed-assignment controls for T-3373. Standard Python 3.12."""
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
import math
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import U, WIDTHS, cases, stored, check

REPS = 4096
FINITE = tuple(w*U for w in WIDTHS if w is not None)
JITTER = 4*U//10


def score(a, b, ar, br, c, truth=()):
    """Return R, minimum and maximum truth overlap, any multirow triple by W."""
    if not a or not b:
        return [[0, 0, 0, False] for _ in WIDTHS]
    # Build the undirected graph once, storing only edges to larger indices.
    # Even when injected times cross, the index still identifies a mark.
    vertices = sorted((y-x-c, i, j, x+y) for i, x in enumerate(a)
                      for j, y in enumerate(b))
    edges = [0]*len(vertices)
    radius = 2*U + 3*((max(a)-min(a))+(max(b)-min(b)))//1000
    for u, (d, i, j, t) in enumerate(vertices):
        for v in range(u+1, len(vertices)):
            e, p, q, s = vertices[v]
            if e-d > radius:
                break
            if p != i and q != j and 1000*(e-d) <= 2000*U+3*abs(t-s):
                edges[u] |= 1 << v

    result = [[0, 0, 0, False] for w in WIDTHS]

    def visit(pool, depth=0, level=0, overlap=0, rows_a=0, rows_b=0):
        allowed = pool
        while pool:
            u = pool.bit_length()-1
            pool ^= 1 << u
            d, i, j, _ = vertices[u]
            r = depth+1
            k = max(level, bisect_left(FINITE, abs(d)))
            found = overlap+int((i, j) in truth)
            # Source rows are labels on the real or perturbed background.
            ra = rows_a | (1 << ar[i])
            rb = rows_b | (1 << br[j])
            if not truth and r == 3 and ra.bit_count() >= 2 and rb.bit_count() >= 2:
                result[k][3] = True
            if r > result[k][0]:
                result[k][:3] = [r, found, found]
            elif r == result[k][0]:
                result[k][1] = min(result[k][1], found)
                result[k][2] = max(result[k][2], found)
            if edges[u]:
                # Every successor has a higher index. Intersect with the original
                # allowed vertices, not just the ones left after a descending scan.
                visit(allowed & edges[u], r, k, found, ra, rb)

    visit((1 << len(vertices))-1)
    for prev, cur in zip(result, result[1:]):
        if prev[0] > cur[0]:
            cur[:3] = prev[:3]
        elif prev[0] == cur[0]:
            cur[1], cur[2] = min(prev[1], cur[1]), max(prev[2], cur[2])
        cur[3] |= prev[3]
    return result


def generator(case, source, model, r):
    key = f'extension-v1|{case}|{source}|{model}|{r}'
    return random.Random(int.from_bytes(sha256(key.encode()).digest(), 'big'))


def runs(side, indices):
    """Yield the start in the residual list, left anchor and labeled gaps."""
    lo = 0
    while lo < len(indices):
        hi = lo+1
        while hi < len(indices) and indices[hi] == indices[hi-1]+1:
            hi += 1
        i, j = indices[lo], indices[hi-1]
        if i > 0 and j+1 < len(side):
            yield lo, side[i-1], tuple(side[k]-side[k-1] for k in range(i, j+2))
        lo = hi


def draw(obs, brackets, rng=None, arrangement=None, translate=False):
    out = [list(x) for x in obs]
    for idx, (side, start, left, gaps) in enumerate(brackets):
        if arrangement is not None:
            order = arrangement[idx]
        elif translate:
            g = gaps[0]+gaps[-1]
            first = rng.randrange(g+1)
            order = (first, *gaps[1:-1], g-first)
        else:
            order = list(gaps)
            rng.shuffle(order)
        t = left
        for k, gap in enumerate(order[:-1], start):
            t += gap
            out[side][k] = t
        assert t+order[-1] == left+sum(gaps)
    return tuple(map(tuple, out))


def inject(background, sides, anchor, c, rng):
    """Paired two- and three-pair plants on a single translated background."""
    target = 1-anchor
    if min(map(len, background)) < 3:
        return 'too_few_marks', []
    lower, upper = sides[target][0]+JITTER, sides[target][-1]-JITTER
    ref = background[anchor]
    choices = []
    for tri in combinations(range(len(ref)), 3):
        low, high = -20*U, 20*U
        for i in tri:
            if anchor == 0:
                low = max(low, lower-ref[i]-c)
                high = min(high, upper-ref[i]-c)
            else:
                low = max(low, ref[i]-c-upper)
                high = min(high, ref[i]-c-lower)
        if low <= high:
            choices.append((tri, low, high))
    if not choices:
        return 'no_placement', []
    tri, low, high = rng.choice(choices)
    origin = list(tri)
    rng.shuffle(origin)
    dest = rng.sample(range(len(background[target])), 3)
    delta = rng.randint(low, high)
    edited = [list(x) for x in background]
    truth, out = [], []
    for i, j in zip(origin, dest):
        lag = c+delta+rng.randint(-JITTER, JITTER)
        edited[target][j] = ref[i] + (lag if anchor == 0 else -lag)
        assert lower-JITTER <= edited[target][j] <= upper+JITTER
        truth.append((i, j) if anchor == 0 else (j, i))
        if len(truth) >= 2:
            a, b = edited
            check(a, b, [truth], 1, len(truth))
            assert all(abs(b[q]-a[p]-c) <= 25*U for p, q in truth)
            out.append((tuple(map(tuple, edited)), tuple(truth)))
    return 'ok', out


def rate(s, n, exact):
    if not n:
        return '-'
    p = s/n
    if exact:
        return f'{s}:{p:.6f}'
    z = 1.959963984540054
    center = p+z*z/(2*n)
    err = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    den = 1+z*z/n
    return f'{s}:{p:.6f}[{max(0,(center-err)/den):.6f},{min(1,(center+err)/den):.6f}]'


def hist(values):
    return ','.join(f'{key}:{n}' for key, n in sorted(Counter(values).items())) or '-'


def report(name, source, model, obj, observed, exact=False, plants=False):
    for k, w in enumerate(WIDTHS):
        row = [v[k] for v in obj]
        count = [x[0] for x in row]
        n = len(row)
        ge = [rate(sum(x >= cutoff for x in count), n, exact)
              for cutoff in (observed[k][0], 2, 3)]
        triple = '-' if plants else rate(sum(v[3] for v in row), n, exact)
        ties = hist(f'{x[1]}/{x[2]}' for x in row) if plants else '-'
        robust = rate(sum(x[1] >= 2 for x in row), n, exact) if plants else '-'
        print(name, source, model, w or 'inf', n, observed[k][0], int(observed[k][3]),
              hist(count), *ge, triple, ties, robust, sep='\t')
    print('# joint_500/inf', name, source, model,
          hist(f'{v[3][0]}/{v[4][0]}' for v in obj), sep='\t')


def simulate(name, source, sides, rows, c, omitted):
    obs = tuple(tuple(x[i] for i in indices) for x, indices in zip(sides, omitted))
    labels = tuple(tuple(r[i] for i in indices) for r, indices in zip(rows, omitted))
    labels = tuple(tuple(sorted(set(r)).index(x) for x in r) for r in labels)
    brackets = [(k, *run) for k in range(2) for run in runs(sides[k], omitted[k])]
    observed = score(*obs, *labels, c)
    product_size = math.prod(math.factorial(len(g)) for *_, g in brackets)
    print('# residual_A_B', name, source, *(len(x) for x in obs), 'orders', product_size,
          sep='\t')
    for model in ('permute', 'translate', 'background'):
        exhaustive = model == 'permute' and product_size <= REPS
        if exhaustive:
            orders = product(*(permutations(g) for *_, g in brackets))
        else:
            orders = [None]*REPS
        draws = []
        for r, order in enumerate(orders):
            rng = generator(name, source, model, r)
            draws.append(draw(obs, brackets, rng, order, model != 'permute'))
        movable = [sum(len(g)-1 for s, _, _, g in brackets
                       if s == k and (len(set(g)) > 1 if model == 'permute'
                                     else g[0]+g[-1] > 0)) for k in range(2)]
        print('# generator', name, source, model, 'exact' if exhaustive else 'sample',
              'movable_A_B', *movable, 'unique', len(set(draws)), 'identical',
              rate(draws.count(obs), len(draws), exhaustive),
              'degenerate' if not sum(movable) else 'variable', sep='\t')
        if model != 'background':
            cache = {}
            obj = []
            for x in draws:
                if x not in cache:
                    cache[x] = score(*x, *labels, c)
                obj.append(cache[x])
            report(name, source, model, obj, observed, exact=exhaustive)
            continue
        for anchor, direction in enumerate('AB'):
            by_length = {0: [], 2: [], 3: []}
            status = []
            for r in range(anchor, REPS, 2):
                bg = draws[r]
                by_length[0].append(score(*bg, *labels, c))
                reason, placements = inject(bg, sides, anchor, c,
                                            generator(name, source, 'plant', r))
                status.append(reason)
                for x, truth in placements:
                    s = score(*x, *labels, c, truth)
                    assert all(row[0] >= len(truth) for row in s[1:])
                    by_length[len(truth)].append(s)
            print('# placement', name, source, direction, hist(status), sep='\t')
            for length, obj in by_length.items():
                report(name, source, f'{direction}{length}', obj, observed, plants=length > 0)


if __name__ == '__main__':
    print('case witness model W n R_obs multirow_obs R_hist ge_obs ge2 ge3 multirow '
          'min/max_hits all_maxima_ge2'.replace(' ', '\t'))
    for name, a, b, ar, br, c in cases(sys.argv[1]):
        for source, groups, key in stored(sys.argv[2], name, a, b, c):
            simulate(name, source, (a, b), (ar, br), c, key)
