import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


mod = module(
    "primary/followup/check",
    "294a9b384214923bb9b9cb57c176fed65fac37609646c431c10ae72c33f7bf3c",
)


def make(t, receiver, mirror=None, independent=False):
    xyz = np.column_stack((450 + 0.6 * t, 900 - 0.3 * t, 450 + 0.25 * t))
    img = xyz.copy()
    if mirror:
        j, a = mirror
        img[:, j] = 2 * a - xyz[:, j]
    u = img - receiver
    distance = np.linalg.norm(u, axis=1)
    if mirror and not independent:
        ratio = (a - receiver[j]) / u[:, j]
        assert np.all((ratio >= 0) & (ratio <= 1))
        hit = receiver + u * ratio[:, None]
        assert np.allclose(hit[:, j], a)
        assert np.allclose(
            np.linalg.norm(hit - receiver, axis=1) + np.linalg.norm(hit - xyz, axis=1),
            distance,
            rtol=0,
            atol=1e-8,
        )
    ticks = np.rint(1e6 * (t + distance / 1500)).astype(int)
    assert min(ticks) >= 0 and max(ticks) < mod.MIN
    return {
        int(k): (float(b), float(h))
        for k, b, h in zip(
            ticks,
            np.degrees(np.arctan2(u[:, 1], u[:, 0])),
            np.degrees(np.arcsin(-u[:, 2] / distance)),
        )
    }


def test(a, b, L):
    q = mod.quartets(a, b, False)
    if not q:
        return [0, 0]
    k = min(q)
    e = mod.quartets(a, b, True)
    u, v = map(mod.split_bins, q[k])
    success = (
        k in e
        and mod.late(k, e[k], a, b)
        and mod.contrast(u, v)
        and mod.cones(k, u, v, a, b)["cone10"]
        and abs(mod.features(u, v, b, k[1], k[3])["d_ms"]) <= 2 * L / 1.5 + 10
    )
    return [1, int(bool(success))]


def stream(seed):
    rng = np.random.default_rng(seed)
    a, b = [np.cumsum(rng.uniform(0.35, 0.85, 180)) for _ in range(2)]
    a, b = a[a < 56], b[b < 56]
    mask = np.sin(2 * np.pi * a / 5) + rng.random(len(a)) - 0.5 > 0
    return a, b, mask


def run(L, mode, mirror, seed):
    t, two, mask = stream(seed)
    u, v = {"both": (t, t), "loss": (t[mask], t[~mask]), "two": (t, two)}[mode]

    def tracks(x):
        r = np.array([x, 0, 867.0])
        return {0: make(u, r), 1: make(v, r, mirror, mode == "two")}

    a = mod.active(tracks(0), 0)
    raw = tracks(L)
    shift = {
        k: {(i + 20000000) % mod.MIN: p for i, p in h.items()} for k, h in raw.items()
    }
    return test(a, mod.active(raw, 0), L) + [test(a, mod.active(shift, 0), L)[1]]


print("metres plane observed seeds full strict rotated_strict first_strict_seed")
for L in (89.037, 250, 280):
    for plane, mirror in [
        ("surface", (2, 0)),
        ("bottom", (2, 868)),
        ("lateral", (0, -550)),
    ]:
        for mode in ["both", "loss", "two"] if plane == "lateral" else ["both", "loss"]:
            scores = np.array([run(L, mode, mirror, i) for i in range(100)])
            print(
                L,
                plane,
                mode,
                len(scores),
                *scores.sum(0),
                next(iter(np.flatnonzero(scores[:, 1])), "-"),
                flush=True,
            )
