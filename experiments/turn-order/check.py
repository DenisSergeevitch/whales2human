"""First passage with a rate-limited tag offset over an entire wear segment."""
import numpy as np

N = 512
t = np.arange(61)
window = (t > 15) & (t <= 45)
absent = 61


def first(a):
    return np.where(window & (a <= 20), t, absent).min(axis=-1)


def bounds(obs, radius):
    return first(obs-radius), first(obs+radius)


def last_entry(obs, hi, h, b, rate):
    """Latest finite first entry. Only possible non-entries need a search."""
    late = hi.copy()
    for i, j in np.argwhere(hi == absent):
        row = obs[i, j]
        for u in np.flatnonzero(window)[::-1]:
            need = row[u] - 20
            # To enter at u, direction error is at least need - h[u].
            # Smaller direction error permits smaller prior total offsets.
            d = max(-b, need - h[u])
            if d > b:
                continue
            # Least admissible yaw at every second subject to entry at u.
            yaw = np.maximum(-h, need - d - rate * abs(t - u))
            verify_path(yaw, rate)
            if np.all(row[window & (t < u)] - d - yaw[window & (t < u)] > 20):
                assert row[u] - d - yaw[u] <= 20 + 1e-10
                late[i, j] = u
                break
    return late


def order(lo, hi):
    # A valid order requires guaranteed entry by both animals.
    ans = np.where(hi[:, 0] < lo[:, 1], 1,
                   np.where(hi[:, 1] < lo[:, 0], 2, 0))
    return np.where((hi < absent).all(axis=1), ans, 0)


def counts(decision, truth):
    return [int((decision == truth).sum()), int(((decision != 0) & (decision != truth)).sum()),
            int((decision == 0).sum())]


def verify_path(yaw, rate):
    assert abs(yaw[..., [0, -1]]).max() < 1e-8
    assert abs(yaw).max() <= 6+1e-8
    assert abs(np.diff(yaw, axis=-1)).max() <= rate+1e-8


def alternative(rate, direction, observed):
    # Independent two-pass reachability, including a zero-offset final anchor.
    lo = np.full(61, -6.)
    hi = np.full(61, 6.)
    lo[0] = hi[0] = lo[60] = hi[60] = 0.
    for seq, step in [(range(1, 61), 1), (range(59, -1, -1), -1)]:
        for i in seq:
            lo[i] = max(lo[i], lo[i-step]-rate)
            hi[i] = min(hi[i], hi[i-step]+rate)
    early = np.full((N, 2), absent)
    late = early.copy()
    for i in range(45, 15, -1):
        early[observed[:, :, i] - hi[i] - direction <= 20] = i
        late[observed[:, :, i] - lo[i] + direction <= 20] = i
    return early, late


def main():
    rng = np.random.default_rng(184)
    which = rng.integers(0, 2, size=N)
    start = rng.integers(21, 29, size=N)
    speed = rng.uniform(1, 3, (N, 2, 1))
    bearing = rng.uniform(-1, 1, (N, 2, 1))
    vel = np.repeat(rng.uniform(-1, 1, (N, 2, 6)), 10, axis=2)
    vel -= vel.mean(axis=2, keepdims=True)
    vel /= np.max(abs(vel), axis=2, keepdims=True)
    path = np.concatenate((np.zeros((N, 2, 1)), np.cumsum(vel, axis=2)), axis=2)
    print("lag B R | compass continuous pointwise omit-B (correct wrong unresolved) | reversible")
    example = False
    for lag in (1, 3, 6, 10):
        onsets = start[:, None] + lag*(which[:, None] != [0, 1])
        planted = np.clip(20+speed*(onsets[:, :, None]-.25-t), 10, 40)
        np.testing.assert_array_equal(first(planted), onsets)
        for b in (0, 1, 3):
            for r in (0., .05, .20):
                drift = r*path
                drift /= np.maximum(1, abs(drift).max(axis=2, keepdims=True)/6)
                verify_path(drift, r)
                obs = planted + drift + b*bearing
                h = np.minimum(6., r*np.minimum(t, 60-t))
                verify_path(h, r)
                lo, hi = bounds(obs, b+h)
                np.testing.assert_array_equal([lo, hi], alternative(r, b, obs))
                assert (lo <= onsets).all() and (onsets <= hi).all()
                # Both endpoint paths are globally feasible, even across missed samples.
                compass = order(first(obs), first(obs))
                robust = order(lo, hi)
                relaxed = order(*bounds(obs, b+6))
                optimistic = order(*bounds(obs, h))
                assert not np.any((robust != 0) & (robust != which+1))
                assert not np.any((relaxed != 0) & (robust != relaxed))
                # Reversibility requires two feasible orders, not guaranteed turns.
                late = last_entry(obs, hi, h, b, r)
                assert (late >= onsets).all() and (late < absent).all()
                rev = (lo[:, 0] < late[:, 1]) & (lo[:, 1] < late[:, 0])
                assert not np.any(rev & (robust != 0))
                results = [counts(d, which+1) for d in (compass, robust, relaxed, optimistic)]
                print(lag, b, r, *(v for group in results for v in group), int(rev.sum()))
                if lag == 3 and r == .2 and b == 0 and rev.any() and not example:
                    i = int(np.flatnonzero(rev)[0])
                    print("same observation lag 3 B 0 R .2 trial", i,
                          "A-early", lo[i, 0], hi[i, 1], "B-early", hi[i, 0], lo[i, 1])
                    for sign in (1, -1):
                        offsets = sign*np.stack((h, -h))
                        verify_path(offsets, r)
                        implied = obs[i]-offsets
                        np.testing.assert_allclose(implied+offsets, obs[i], atol=1e-10)
                        print("implied crossings", *first(implied))
                    example = True


if __name__ == "__main__":
    main()
