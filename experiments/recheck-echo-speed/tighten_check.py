"""Independent endpoint and product-expansion check of the exploratory bounds."""
from collections import defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("frozen_score", Path(__file__).with_name("score.py"))
frozen = module_from_spec(spec)
spec.loader.exec_module(frozen)
np = frozen.np


def endpoint_grid(table):
    """Direct path-length differences and vectorized bisection on [surface, floor]."""
    ambiguous = (table.depth < 0) | (table.depth > table.floor)

    def direct_difference(depth):
        return np.hypot(table.far, table.floor + depth) - np.hypot(table.far, table.floor - depth)

    excess = direct_difference(np.clip(table.depth, 0, table.floor))
    velocities = np.arange(1470, 1531)[:, None]
    targets = velocities * (excess / 1500)
    lower = np.zeros_like(targets)
    upper = np.broadcast_to(table.floor, targets.shape).astype(float).copy()
    for _ in range(42):
        middle = (lower + upper) / 2
        below = direct_difference(middle) < targets
        lower = np.where(below, middle, lower)
        upper = np.where(below, upper, middle)
    depth = (lower + upper) / 2
    depth[0, ambiguous] = 0
    depth[-1, ambiguous] = table.floor[ambiguous]
    return (depth - table.mean) / table.sd, ambiguous


def verify_season(season, date_group, omit):
    _, table, donors, opportunities = season
    pairs = [(i, j) for *_, i, j in opportunities if date_group(table.day[i][3:]) not in omit]
    endpoints, ambiguous = endpoint_grid(table)
    center = np.mean(endpoints[[0, -1]], axis=0)
    radii = (endpoints[-1] - endpoints[0]) / 2

    # Add a virtual node for each used donor mean, with a signed edge for each product.
    used = sorted({i for pair in pairs for i in pair})
    donor_nodes = {i: len(center) + k for k, i in enumerate(used)}
    real_edges = [(a, b, 1.) for a, b in pairs]
    control_edges = [(donor_nodes[a], donor_nodes[b], -1.) for a, b in pairs]
    left, right, signs = np.asarray(real_edges + control_edges).T
    left, right = left.astype(int), right.astype(int)

    def node_values(x):
        return np.r_[x, [x[donors[i]].mean() for i in used]]

    def score(nodes):
        return np.dot(signs, nodes[left] * nodes[right])

    values = node_values(center)
    radius_values = node_values(radii)
    ambiguity_allowance = np.dot(radius_values[left], radius_values[right])
    node_delta = defaultdict(list)
    for idx, (a, b) in enumerate(zip(left, right)):
        node_delta[a].append(idx)
        if a != b:
            node_delta[b].append(idx)

    # The central difference of a quadratic with unit step is its derivative.
    influence = np.zeros(len(values))
    for i, indices in node_delta.items():
        a, b, s = left[indices], right[indices], signs[indices]
        a_plus, b_plus = values[a] + (a == i), values[b] + (b == i)
        a_minus, b_minus = values[a] - (a == i), values[b] - (b == i)
        influence[i] = np.dot(s, a_plus * b_plus - a_minus * b_minus) / 2
    gradient = influence[:len(center)].copy()
    donor_rows = np.concatenate([donors[i] for i in used])
    steps = np.concatenate([np.repeat(influence[donor_nodes[i]] / len(donors[i]), len(donors[i]))
                            for i in used])
    gradient += np.bincount(donor_rows, weights=steps, minlength=len(center))

    valid_by_minute = defaultdict(list)
    for i in np.flatnonzero((gradient != 0) & ~ambiguous):
        row = table.rows[i]
        valid_by_minute[(row["recording"], row["minute"])].append(i)
    signed = (endpoints - center) * gradient
    cell_min = np.minimum(signed[:-1], signed[1:])
    shared = sum(cell_min[:, indices].sum(axis=1).min() for indices in valid_by_minute.values())
    shared -= np.dot(np.abs(gradient[ambiguous]), radii[ambiguous])
    assignment = center - np.sign(gradient) * radii
    return np.array([len(pairs), score(values), np.dot(np.abs(gradient), radii),
                     ambiguity_allowance, score(node_values(assignment)), shared])


def main():
    seasons = [frozen.prepare(*spec, [])[1] for spec in frozen.SEASONS]
    date_group, _ = frozen.group_dates(r for _, table, _, _ in seasons for r in table.rows)
    expected = [(2360, .003465900, .022660940, .012207316),
                (1637, -.051412361, -.042300810, -.042515208)]
    for excluded, target in zip((set(), {date_group(d) for d in frozen.HEAVY}), expected):
        count, mid, linear, rem, witness, shared = sum(
            verify_season(season, date_group, excluded) for season in seasons
        )
        results = int(count), (mid-linear-rem)/count, witness/count, (mid+shared-rem)/count
        if not np.allclose(results, target, rtol=0, atol=1e-8):
            raise ValueError(f"Independent comparison differs: {results} vs {target}")
        print(f"{int(count)} pair-minutes: row lower {results[1]:+.9f}, "
              f"row assignment {results[2]:+.9f}, shared-minute lower {results[3]:+.9f}")


if __name__ == "__main__":
    main()
