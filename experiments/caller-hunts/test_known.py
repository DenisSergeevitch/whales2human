"""Whether a call comes out of silence must not depend on anything that is heard later than 3 s after it, nor may its mirror image depend on anything earlier than 3 s before it.

python3 test_known.py            four examples and made-up recordings. Needs NumPy, no data, less than half a minute
python3 test_known.py FOLDER     the same with the clicks of recordings in which nobody has found a call, FOLDER as for callers.py

Every recording holds hunting whales, copies of clicks, lone clicks and rows. A call is moved to every second of it, as in the test. Then for some of the places everything after the 3 s is exchanged:
nothing follows, or other clicks do, some of them at once, and other rows, some of them begun before. The answer for that place must stay. With the two versions before this one it must not."""
import pathlib, sys
if "--help" in sys.argv: print(__doc__); raise SystemExit
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import steady as rule
from steady import APART, beside, moved, steady, taken, unit

LONG, RECORDINGS, PLACES = 200, 40, 12
EXAMPLES = [               # clicks in seconds from the end of a call, then two things that may follow or turn out: later clicks, and which clicks are a row. Is the call out of silence?
    ("a click after 2.90 s, by @DenisSergeevitch", [2.9], ([], []), ([3.15], []), False),
    ("the same click, and it is the first of a row", [2.9], ([], []), ([3.05, 3.2, 3.35, 3.5], [(2.9, 3.5)]), False),
    ("five regular intervals before, a sixth after 3.2 s", [-3.7, -3.1, -2.5, -1.9, -1.3, -.7], ([], []), ([3.2, 3.8], []), True),
    ("six up to a click that is the first of a row", [-2.6, -2.1, -1.6, -1.1, -.6, -.1, .4, .55, .7, .85, 1.], ([], []), ([], [(.4, 1.)]), False)]


def near(u, degrees, n, rng): v = u + np.radians(degrees) * rng.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1)[:, None]


def row(a, rng):
    gap = rng.choice([.1, .15, .2, .3, .35]); return round(a, 3), round(a + gap * rng.integers(4, 9), 3), gap


def whale(u, a, z, rng):
    """Steady clicks from a to z, some of them lost, some with a copy."""
    t = a + np.cumsum(rng.uniform(.5, 1.4) * rng.normal(1, .08, int((z - a) / .5) + 1)); t = t[(t < z) & (rng.random(len(t)) < rng.choice([.7, 1]))]; t = np.r_[t, t[rng.random(len(t)) < .3] + rng.uniform(.01, .119)]
    return t, near(u, .5, len(t), rng)


def sound(u, a, z, rng):
    """Clicks from second a to second z: whales from the direction and beside it, quick others at all the critical distances, lone clicks, and rows, of which some are known."""
    T, V, rows = [], [], []
    for _ in range(rng.integers(1, 4)):
        x = rng.uniform(a - 20, z); t, v = whale(near(u, rng.choice([1, 5, 9]), 1, rng)[0], x, x + rng.uniform(5, 60), rng); T.append(t); V.append(v)
    t = rng.uniform(a, z, rng.integers(2, 12)); t = np.r_[t, t + rng.choice([.05, .119, .13, .25, .399, .41], len(t))]; T.append(t); V.append(near(u, rng.choice([1, 4, 7]), len(t), rng))
    for x in rng.uniform(a - 2, z, rng.integers(2, 9)): f, l, gap = row(x, rng); t = np.arange(f, l + gap / 2, gap); w = near(u, rng.choice([0, 3, 8]), 1, rng)[0]; T.append(t); V.append(near(w, .3, len(t), rng)); rows += [(f, l, w)] if rng.random() < .8 else []
    t, v = np.concatenate(T).round(4), np.concatenate(V); k = (t >= max(a, 0)) & (t < z); return t[k], v[k], rows


def answers(t, v, rows, u, a, long, places=True):
    o = np.argsort(t, kind="stable"); t, v = t[o], v[o]; f = steady(t, v, u, LONG, *taken(t, v, rows)); return (moved(f, a, long, LONG) if places else beside(f, a, long))[:, [1, 3]]


def failures(recordings, seed=2152):
    """For the version now and the two before it: places at which the forecast, or the mirror image, changed with what nobody can know there."""
    bad, n, silent = np.zeros((3, 2), int), 0, np.zeros(2, int)
    for k, (t, v, rows, u) in enumerate(recordings):
        rng = np.random.default_rng([seed, k]); a, z, _ = row(rng.uniform(50, LONG - 60), rng); long = round(z - a, 3); true = []
        for rule.EARLIER in (0, 1, 2): true.append(answers(t, v, rows, u, a, long))
        at = np.r_[a, (a + np.arange(1, LONG)) % LONG].round(3); room = np.flatnonzero((at >= rule.SILENT) & (at + long + rule.SILENT <= LONG)); some = rng.choice(room, min(PLACES, len(room)), replace=False)
        for i in some:
            for back in (0, 1):
                x = at[i] if back else round(at[i] + long, 3); now = x - APART if back else x + APART; keep = t >= now if back else t < now; known = [r for r in rows if (r[0] >= x if back else r[1] <= x)]
                for world in range(3):
                    t2, v2, rows2 = (np.zeros(0), np.zeros((0, 3)), []) if world == 0 else sound(u, *((max(now - 30, 0), now) if back else (now, min(now + 30, LONG))), rng)
                    if world == 2: rows2 += [((x - d, now + 1.5, u) if back else (now - 1.5, x + d, u)) for d in rng.uniform(.01, 3, 1)]          # a row that has begun and is not over
                    rows2 = [r for r in rows2 if (r[0] < x if back else r[1] > x)]; new = np.concatenate([t[keep], t2]), np.concatenate([v[keep], v2]), known + rows2; n += 1
                    for rule.EARLIER in (0, 1, 2): bad[rule.EARLIER, back] += answers(*new, u, at[i], long, False)[0, back] != true[rule.EARLIER][i, back]
            silent += true[0][i]
    rule.EARLIER = 0; return bad, n // 2, silent, len(recordings) * PLACES


def examples():
    """Every example as it is and with time running backwards, in both worlds."""
    u, wrong = unit(0., 0.), 0
    for words, clicks, *worlds, silent in EXAMPLES:
        said = []
        for rule.EARLIER in (0, 2):
            for later, rows in worlds:
                t = np.array(clicks + later) + 100.05; rows = [(a + 100.05, z + 100.05, u) for a, z in rows]; w = np.tile(u, (len(t), 1))
                said += [bool(answers(t, w, rows, u, 99.05, 1., False)[0, 0]), bool(answers(LONG - t, w, [(LONG - z, LONG - a, u) for a, z, _ in rows], u, LONG - 100.05, 1., False)[0, 1])]
        rule.EARLIER = 0; wrong += said[:4] != [silent] * 4; print(f"  {words:52s} {'yes' if silent else 'no':>3s} | now {' '.join('yes' if x else 'no' for x in said[:4])} | version of 28 December, 02:53 UTC: {' '.join('yes' if x else 'no' for x in said[4:])}")
    return wrong


def made_up():
    out = []
    for k in range(RECORDINGS): rng = np.random.default_rng([1, k]); u = near(np.array([1., 0, 0]), 40, 1, rng)[0]; out.append((*sound(u, 0, LONG, rng), u))
    return out


def real(folder):
    """200 s of recordings without a call, near the direction of a whale in them, with made-up rows."""
    import callers
    F = callers.free(); out = []
    for name in F:
        rng = np.random.default_rng([2, len(out)]); some = [str(x) for x in rng.choice(sorted(F[name]), RECORDINGS // 2, replace=False)]
        for t, v, w in callers.clicks(folder, name, some).values():
            if not (w >= 0).any(): continue
            c = rng.choice(np.flatnonzero(w >= 0)); s = np.clip(t[c] - rng.uniform(50, 150), 0, None); k = (t >= s) & (t < s + LONG); u = near(v[c], rng.choice([1, 5, 9]), 1, rng)[0]; extra = sound(u, 0, LONG, rng); rows = [r for r in extra[2] if rng.random() < .7]
            t2 = [np.linspace(a, z, 6) for a, z, _ in rows]; out.append((np.concatenate([t[k] - s, *t2]), np.concatenate([v[k], *[np.tile(r[2], (6, 1)) for r in rows]]), rows, u))
    return out


if __name__ == "__main__":
    print("Is a call out of silence? The rule, then the answer in two worlds that differ only in what nobody can know 3 s after it, each also with time running backwards"); wrong = examples()
    bad, n, silent, places = failures(real(pathlib.Path(sys.argv[1])) if len(sys.argv) > 1 else made_up())
    print(f"{places} places, out of silence at {silent[0]}, in the mirror image at {silent[1]}. {n} times the future was exchanged, and {n} times the past for the mirror image. The answer changed:")
    for words, k in (("now", 0), ("version of 28 December, 02:53 UTC", 2), ("version of 28 December, 00:12 UTC", 1)): print(f"  {words}: {bad[k, 0]} and {bad[k, 1]} times")
    if wrong or bad[0].any(): raise SystemExit("FAILED: what comes later plays a part, or an example has the wrong answer")
    if not bad[1:].all(): raise SystemExit("FAILED: this test does not notice a look ahead")
    print("PASSED")
