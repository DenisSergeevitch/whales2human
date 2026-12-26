"""Exploratory bounds for a consistent whale-minute and a common speed."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location("frozen_score", Path(__file__).with_name("score.py"))
frozen = module_from_spec(spec)
spec.loader.exec_module(frozen)
np = frozen.np


def matrix(values, left, right, donors, pool_keys):
    """Four columns: real A and B, then donor means for A and B."""
    pool = {key: values[donors[key]].mean() for key in pool_keys}
    return np.column_stack((values[left], values[right],
                            [pool[i] for i in left], [pool[j] for j in right]))


def contrast(terms):
    return np.sum(terms[:, 0] * terms[:, 1] - terms[:, 2] * terms[:, 3])


def signed_speed_minimum(minutes, center, radius, gradient, ambiguous):
    """Lower bound linear contributions with one speed per recording-minute."""
    keys = [(row["recording"], row["minute"]) for row in minutes.rows]
    group_ids = {key: i for i, key in enumerate(sorted(set(keys)))}
    groups = np.array([group_ids[key] for key in keys])
    valid = ~ambiguous
    group_min = np.full(len(group_ids), np.inf)
    depth = np.clip(minutes.depth, 0, minutes.floor)
    path, max_path = minutes.path(depth), minutes.path(minutes.floor)

    def signed_value(speed):
        half = np.minimum(path * speed / 1500, max_path) / 2
        denominator = (minutes.floor - half) * (minutes.floor + half)
        ratio = np.divide(minutes.far ** 2, denominator,
                          out=np.zeros_like(half), where=minutes.far != 0)
        perturbed = np.clip(half * np.sqrt(1 + ratio), 0, minutes.floor)
        return gradient * ((perturbed - minutes.mean) / minutes.sd - center)

    previous = signed_value(1470)
    for speed in range(1471, 1531):
        current = signed_value(speed)
        by_minute = np.bincount(groups[valid], np.minimum(previous, current)[valid],
                                minlength=len(group_ids))
        group_min = np.minimum(group_min, by_minute)
        previous = current
    return group_min.sum() - np.sum(np.abs(gradient[ambiguous]) * radius[ambiguous])


def season_bounds(season, keep):
    _, minutes, donors, opportunities = season
    left = np.array([i for *_, i, j in opportunities if keep(minutes.day[i])])
    right = np.array([j for *_, i, j in opportunities if keep(minutes.day[i])])
    pool_keys = sorted(set(left) | set(right))
    low, high, ambiguous = minutes.endpoint_z(30)
    center, radius = (low + high) / 2, (high - low) / 2
    mid = matrix(center, left, right, donors, pool_keys)
    rad = matrix(radius, left, right, donors, pool_keys)
    gradient = np.zeros(len(center))
    np.add.at(gradient, left, mid[:, 1])
    np.add.at(gradient, right, mid[:, 0])
    mean_gradient = np.zeros(len(center))
    np.add.at(mean_gradient, left, -mid[:, 3])
    np.add.at(mean_gradient, right, -mid[:, 2])
    for i in pool_keys:
        gradient[donors[i]] += mean_gradient[i] / len(donors[i])

    midpoint = contrast(mid)
    linear = np.dot(np.abs(gradient), radius)
    remainder = np.sum(rad[:, 0] * rad[:, 1] + rad[:, 2] * rad[:, 3])
    candidate = center - np.sign(gradient) * radius
    witness = contrast(matrix(candidate, left, right, donors, pool_keys))
    shared = signed_speed_minimum(minutes, center, radius, gradient, ambiguous)
    return np.array((len(left), midpoint, linear, remainder, witness, shared))


def main():
    seasons = [frozen.prepare(*spec, [])[1] for spec in frozen.SEASONS]
    date_group, _ = frozen.group_dates(r for _, table, _, _ in seasons for r in table.rows)
    old = [row for season in seasons for row in frozen.evaluate(season, 30, date_group)]
    omit = {date_group(day) for day in frozen.HEAVY}
    for label, exclusion in (("Pooled", set()), ("Without both heavy dates", omit)):
        selected = [row for row in old if row[2] not in exclusion]
        count, mid, linear, rem, witness, shared = np.sum(
            [season_bounds(season, lambda d: date_group(d[3:]) not in exclusion)
             for season in seasons], axis=0,
        )
        if count != len(selected):
            raise ValueError("Cohort changed")
        old_low = np.mean([r[3][3] for r in selected])
        old_high = np.mean([r[3][4] for r in selected])
        # Move bounds outward slightly for floating-point rounding.
        lower = (mid - linear - rem) / count - 1e-10
        upper = (mid + linear + rem) / count + 1e-10
        shared_lower = (mid + shared - rem) / count - 1e-10
        print(f"{label}: {int(count)} pair-minutes\n"
              f"  midpoint {mid/count:+.9f}; row linear radius {linear/count:.9f}; "
              f"remainder radius {rem/count:.9f}\n"
              f"  original [{old_low:+.9f}, {old_high:+.9f}]; row interval "
              f"[{max(old_low, lower):+.9f}, {min(old_high, upper):+.9f}]\n"
              f"  row-consistent assignment {witness/count:+.9f}; "
              f"shared-minute lower bound {max(old_low, lower, shared_lower):+.9f}")


if __name__ == "__main__":
    main()
