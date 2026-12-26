"""T-2061 endpoint sensitivity. Run from the repository root as in plan.md."""
from collections import Counter, defaultdict
import hashlib
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np


# Keep the original tags, anchors, fits, interpolation and first-failure counts.
source = Path(__file__).resolve().parents[1] / "buzz-hunt-control/score.py"
if hashlib.sha256(source.read_bytes()).hexdigest() != "43008733b3b99befd4067833e0da8c1ed7281e329635d772ff7fcdc6dbb68bf7":
    raise ValueError("Expected buzz-hunt-control/score.py from 4716f7aa")
base = runpy.run_path(str(source))


def endpoints(a, b, pair):
    g = pair.g
    d = a.depth(g - 5) - b.depth(g)
    m = b.depth(g + 60) - b.depth(g)
    f = b.past(g) @ b.w
    distance = abs(d - f) - abs(d - m)
    closure = abs(d) - abs(d - m)
    fitted = np.maximum(0, np.sign(d) * f - abs(d))
    actual = np.maximum(0, np.sign(d) * m - abs(d))
    np.testing.assert_allclose(distance - pair.s, 2 * (fitted - actual), rtol=0, atol=1e-10)
    return np.column_stack((pair.s, distance, closure, fitted, actual))


def matched(scores, keys, at):
    """One reference per case, each eligible tick in its cell counted once."""
    groups = defaultdict(list)
    for i, key in enumerate(keys):
        groups[key].append(i)
    return np.array([scores[groups[keys[i]]].mean(axis=0) for i in at])


def describe(name, values):
    s, d, c, f, m = values.mean(axis=0)
    print(f"  {name:7} S={s:+.4f} D={d:+.4f} C={c:+.4f} O(f)={f:.4f} O(m)={m:.4f}")


def inspect_crossing(a, b, p, side, indices, scores, effects):
    """Post hoc arithmetic and sampling check for 253c -> a. See plan addendum."""
    j = p.at[28]
    tick = (np.arange(len(p.g)) == j).astype(float)
    case = tick[p.at].mean()
    within = matched(tick, side, p.at).mean()
    shifted = tick[indices].mean()
    change = scores[j, 1] - scores[j, 0]
    contribution = change * (case / 2 - within + shifted / 2)
    margins = (effects["side"] - effects["shift"] / 2).mean(axis=0)
    print(f"  post hoc #29 weights case/side/shift={case:.7f}/{within:.7f}/{shifted:.7f}")
    print(f"  margin S={margins[0]:+.4f} D={margins[1]:+.4f} "
          f"change from #29={contribution:+.4f} rest={margins[1]-margins[0]-contribution:+.4f}")

    def nearest(tag, t, label):
        i = np.searchsorted(tag.t, t)
        before, after = t - tag.t[i - 1], tag.t[i] - t
        print(f"  {label} seconds before/after={before:.5f}/{after:.5f}")
        return tag.z[i - 1 if before <= after else i]

    g = p.g[j]
    target = nearest(a, g - 5, "A(g-5)")
    first = nearest(b, g, "B(g)")
    last = nearest(b, g + 60, "B(g+60)")
    print(f"  nearest depths, B minus target start={first-target:+.4f} end={last-target:+.4f}")


def report(data, key, run):
    _, sender, recipient = key
    a, b, p = run
    g, at = p.g, p.at
    print(f"{sender} -> {recipient}  buzzes={len(a.buzz)} ticks={len(g)} "
          f"cases={len(at)} distinct={len(set(at))}")
    base["exclusions"](a, b, g[at])
    scores = endpoints(a, b, p)
    cases = scores[at]
    _, hunts, side = base["strata"](a, b, g)
    phase = [(*k, (t - k[1]) // 300) for k, t in zip(side, g)]
    starts = b.buzz[:, 0]
    recent = np.searchsorted(starts, g) > np.searchsorted(starts, g - 60)
    split = list(zip(phase, recent))

    # Exact shift expectation, including repeated buzz indices as separate cases.
    indices = (at[:, None] + np.arange(24, len(g) - 24)) % len(g)
    shift = scores[indices].mean(axis=1)
    ref = matched(scores, side, at)
    describe("cases", cases)
    describe("shift", shift)
    describe("side", ref)
    print("  contrasts (case minus reference)")
    effects = {}
    for name, controls in (("shift", shift), ("all", scores.mean(axis=0)),
                           ("hunts", matched(scores, hunts, at)), ("side", ref),
                           ("phase", matched(scores, phase, at)), ("split", matched(scores, split, at))):
        effects[name] = cases - controls
        s, d, c = effects[name].mean(axis=0)[:3]
        print(f"    {name:5} S={s:+.4f} D={d:+.4f} C={c:+.4f}")
    own = recent[at]
    local = effects["split"][:, 1]
    print(f"  recent B starts={own.sum()} D with={local[own].mean():+.4f} without={local[~own].mean():+.4f}")
    print("  singleton/no alternative >=60s", *(
        "%s=%d/%d" % (name, *base["support"](g, keys, at))
        for name, keys in (("side", side), ("phase", phase), ("split", split))))

    within = effects["side"][:, 1]
    ids = np.searchsorted(b.start, b.hunt(g[at])) + 1
    counts = Counter(ids)
    omit = {k: within[ids != k].mean() for k in sorted(counts)} if len(counts) > 1 else {}
    print("  B hunt:cases:omit D", *(f"{k}:{counts[k]}:{v:+.4f}" for k, v in omit.items()))
    signed, distance = effects["shift"].mean(axis=0)[:2]
    margin = within.mean() - distance / 2
    verdict = "retained" if omit else "unresolved"
    if distance <= 0 or margin <= 0 or any(v <= 0 for v in omit.values()):
        verdict = "fails"
    if (sender, recipient) not in {("sw03_253b", "sw03_253a"), ("sw03_253c", "sw03_253a"),
                                    ("sw18_140b", "sw18_140a")}:
        verdict = "(unselected)"
    print(f"  side D minus half shift D={margin:+.4f} {verdict}, "
          f"minus half shift S={within.mean()-signed/2:+.4f} (descriptive)")
    s, d, c, f, m = cases.T
    print(f"  overshoots fit/actual={(f > 0).sum()}/{(m > 0).sum()} "
          f"closer={(c > 0).sum()} D>0={(d > 0).sum()} D>0 and C<=0={((d > 0) & (c <= 0)).sum()}")
    j = within.argmin()
    print(f"  side D negative/zero={(within < 0).sum()}/{(within == 0).sum()} "
          f"worst case #{j+1} B hunt {ids[j]} D={d[j]:+.4f} contrast={within[j]:+.4f}")
    if m.max() > 0:
        j = m.argmax()
        print(f"  largest overshoot case #{j+1} B hunt {ids[j]} O(m)={m[j]:.4f} "
              f"O(f)={f[j]:.4f} S={s[j]:+.4f} D={d[j]:+.4f} C={c[j]:+.4f}")
    if (sender, recipient) == ("sw03_253c", "sw03_253a"):
        inspect_crossing(a, b, p, side, indices, scores, effects)
    for seconds in (-20, 20):
        x, y, q = base["build"](data, *key, seconds)
        groups = base["strata"](x, y, q.g)[2]
        z = endpoints(x, y, q)[:, 1]
        adjusted = z[q.at] - matched(z, groups, q.at)
        print(f"  A{seconds:+d}s cases={len(q.at)} side D={adjusted.mean():+.4f}")


def main(path):
    data = base["read"](path)  # verifies clall.txt before parsing
    for tag, (times, _) in data.items():
        print(tag, len(times), "marks")
    pairs = [(d, a, b) for d in base["DATES"] for a, b in permutations(base["parent"]["NEAR"][d], 2)]
    runs = [base["build"](data, *key) for key in pairs]
    counts = [len(p.at) for _, _, p in runs]
    if counts != base["EXPECTED"]:
        raise ValueError(f"Different case counts {counts}")
    for key, run in zip(pairs, runs, strict=True):
        report(data, key, run)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
