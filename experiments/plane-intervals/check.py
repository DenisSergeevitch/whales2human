"""Study 192. Intersect plane-offset intervals with time-dependent radii."""
from itertools import product
import numpy as np


def norm(x):
    return np.linalg.norm(x, axis=-1)


def plane(p, q, errors):
    """Return no, unknown, or yes with (unit normal, plane offset)."""
    p, q, errors = map(lambda x: np.asarray(x, dtype=float), (p, q, errors))
    if (p.ndim != 2 or p.shape != q.shape or p.shape[1] != 3 or
            len(p) == 0 or errors.shape != (len(p),) or np.any(errors < 0)
            or not all(np.isfinite(x).all() for x in (p, q, errors))):
        raise ValueError("need matching finite positions and nonnegative errors")
    d = p - q
    length = norm(d)
    k = np.argmax(length / np.maximum(errors, np.finfo(float).eps))
    b = errors + 1e-7
    if length[k] <= b[k]:
        return "unknown", None
    axis = d[k] / length[k]
    e = np.cross(axis, np.eye(3)[np.argmin(np.abs(axis))])
    e /= norm(e)
    frame = np.array([e, np.cross(axis, e)])
    anchor = p[k] + q[k]
    s = p + q - anchor
    rate = np.hypot(length, norm(s))
    h = np.tan(np.arcsin(b[k] / length[k]))
    centers = np.zeros((1, 2))
    offsets = np.array(list(product((-1, 1), repeat=2)))

    for level in range(23):
        if len(centers) > 32768:
            return "unknown", None
        normals = axis + centers @ frame
        normals /= norm(normals)[:, None]
        middle = normals @ s.T
        transverse = np.cross(d, normals[:, None, :])
        squared = np.sum(transverse ** 2, axis=-1)

        def intervals(radius):
            disc = radius ** 2 - squared
            width = np.sqrt(np.maximum(0, disc))
            lo = np.max(middle - width, axis=1)
            hi = np.min(middle + width, axis=1)
            return np.all(disc >= 0, axis=1) & (lo <= hi), (lo + hi) / 2

        ok, u = intervals(b)
        if ok.any():
            i = np.flatnonzero(ok)[0]
            n = normals[i]
            return "yes", (n, (u[i] + anchor @ n) / 2)
        keep, _ = intervals(b + rate * (np.sqrt(2) * h))
        if not keep.any():
            return "no", None
        if level == 22:
            return "unknown", None
        h /= 2
        centers = (centers[keep, None, :] + h * offsets).reshape(-1, 2)


def verify(p, q, errors, witness):
    """Independent distance calculation in the original frame."""
    n, c = witness
    if abs(np.dot(n, n) - 1) > 1e-12:
        raise AssertionError("normal")
    for x, y, b in zip(p, q, errors):
        mirror = x - 2 * (x @ n - c) * n
        if not np.linalg.norm(mirror - y) <= b + 1e-6:
            raise AssertionError("invalid reflection")


def quick(p, q, b):
    i, j = np.triu_indices(len(b), 1)
    d = p - q
    bound = b[i] + b[j] + 1e-7
    step = np.abs(norm(p[:, i] - p[:, j]) - norm(q[:, i] - q[:, j]))
    cross = np.abs(norm(p[:, i] - q[:, j]) - norm(p[:, j] - q[:, i]))
    angle = norm(np.cross(d[:, i], d[:, j]))
    tol = b[i] * norm(d[:, j]) + b[j] * norm(d[:, i]) + b[i] * b[j]
    return np.any((step > bound) | (cross > bound) | (angle > tol + 1e-7), axis=1)


def panels():
    hor = [-4, -2, -1, 0, 1, 2, 4]
    grid = product(hor, hor, [-1, -.5, 0, .5, 1])
    v = np.array([row for row in grid if any(row)])
    dt = np.arange(-10, 41, 10)[:, None]
    p = [500, 800, 350] + dt * v[:, None, :]
    noise = np.random.default_rng(4194).standard_normal((len(v), 2, 6, 3))
    noise /= norm(noise)[..., None]
    pairs = dict(side=p * [-1, 1, 1] + [-800, 0, 0],
                 surface=p * [1, 1, -1] + [0, 0, 1736],
                 parallel=p - [1800, 0, 0],
                 separate=[-1300, 800, 350] + dt * [1, 3, -1])
    primary = [5, 5, 50, 5, 5, 50]
    cases = dict(primary=primary, reversed=primary[::-1], equal=[25]*6,
                 unequal=[5, 50]*3, unsafe=primary)
    for case, radii in cases.items():
        r = np.array(radii, float)
        errors = r[1:-1] + (r[:-2] + r[2:]) / 2
        if case == "unsafe":
            errors[:] = 10
        x = p + r[:, None] * noise[:, 0]
        for kind, other in pairs.items():
            y = other + r[:, None] * noise[:, 1]
            a, b = x[:, 1:5].copy(), y[:, 1:5].copy()
            a[:, ::2] = (x[:, :4:2] + x[:, 2:6:2]) / 2
            b[:, 1::2] = (y[:, 1:5:2] + y[:, 3:6:2]) / 2
            yield case, kind, a, b, errors, v[:, 0] == 0


def main():
    print("case panel | quick no extra lost unknown witness false_no")
    passed = True
    verified = 0
    for case, kind, p, q, b, vx0 in panels():
        fast = quick(p, q, b)
        states = []
        for x, y in zip(p, q):
            state, witness = plane(x, y, b)
            if state == "yes":
                verify(x, y, b, witness)
                verified += 1
            states.append(state)
        states = np.array(states)
        no = states == "no"
        extra = (no & ~fast).sum()
        lost = (fast & ~no).sum()
        unknown = (states == "unknown").sum()
        known = (vx0 if kind == "parallel" else
                 np.full(len(p), kind in ("side", "surface")))
        wrong = (no & known).sum()
        print(case, kind, "|", fast.sum(), no.sum(), extra, lost,
              unknown, (states == "yes").sum(), wrong)
        if case != "unsafe":
            passed &= lost == 0 and wrong == 0
        if case == "primary":
            passed &= unknown == 0
            if kind == "separate":
                passed &= extra >= 10
        if case == "equal" and kind == "separate":
            print("review replicated", (fast.sum(), no.sum()) == (151, 174))
    print("witnesses verified", verified)
    print("primary passed", bool(passed))


if __name__ == "__main__":
    main()
