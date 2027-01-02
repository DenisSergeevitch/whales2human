"""Fit the steady error in the compass of sw16_133b and try to break the repair. fit.py S06

S06 holds the prh files of Jacobs et al. v2. The fit asks only that the field keeps one strength. It is never told the angle between
the field and gravity, which must be the same however a whale lies, so that angle checks it."""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06  # noqa: E402

TAG, ON, CUT, SHA = "sw16_133b", 2343, 8400, "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"
BROKEN = (TAG, "sw16_115b", *s06.MIRROR)
WORN_FROM = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_090c": 1806, "sw15_091b": 5373, TAG: ON}
DEEPEST = 290


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def means(path, tag, seconds=2):
    """time, gravity, field and depth, averaged over two seconds while the tag was on the whale"""
    m = s06.loadmat(path, repair=("faults", "end"))
    fs, n = float(np.ravel(m["fs"])[0]), round(seconds * float(np.ravel(m["fs"])[0]))
    a, b, p = (np.asarray(m[k], float).reshape(len(m["A"]), -1) for k in ("A", "M", "p"))
    for first, last in s06.FAULTS.get(tag, []):
        b[max(0, round((first - 1) * fs)):round((last + 1) * fs) + 1] = np.nan
    start = round(WORN_FROM.get(tag, 60) * fs)
    block = lambda x: x[start:][:(len(x) - start) // n * n].reshape(-1, n, x.shape[1]).mean(1)
    t, a, b, p = (start + np.arange((len(a) - start) // n) * n) / fs, block(a), block(b), block(p)[:, 0]
    ok = np.isfinite(a).all(1) & np.isfinite(b).all(1) & np.isfinite(p)
    return t[ok], a[ok], b[ok], p[ok]


def fit(b, depth, slopes=True, full=False):
    """Offset, gain and slope with depth of each axis that keep the strength of the field at 1. Returns the repair and its numbers."""
    b, x = b / 50, depth / 100
    near = b[x < .1] if (x < .1).sum() > 500 else b
    low, high = np.percentile(near, [1, 99], axis=0)
    gain = 2 / (high - low)
    begin = np.r_[(low + high) / 2, np.diag(gain).ravel() if full else gain, np.zeros(3 * slopes)]
    size = 9 if full else 3

    def apply(q, b, x):
        c = b - q[:3] - (np.outer(x, q[3 + size:]) if slopes else 0)
        return c @ q[3:12].reshape(3, 3).T if full else c * q[3:6]
    q = least_squares(lambda q: np.linalg.norm(apply(q, b, x), axis=1) - 1, begin, loss="soft_l1", f_scale=.05).x
    return lambda b, depth: apply(q, b / 50, depth / 100), (q[:3] * 50, q[3:3 + size] / 50, q[3 + size:] / 2)


def quality(a, b):
    """dip, width of its middle half, and how much the strength varies"""
    dip, size = np.degrees(np.arcsin(-(unit(a) * unit(b)).sum(1))), np.linalg.norm(b, axis=1)
    low, mid, high = np.percentile(dip, [25, 50, 75])
    return f"dip {mid:+5.1f}, middle half {high - low:4.1f} degrees, strength varies by {100 * size.std() / size.mean():4.1f}%"


def apart(a, b, c):
    """angle between two headings: the turn about gravity between two fields. It needs no frame of the whale."""
    up = unit(a)
    flat = lambda x: unit(x - (x * up).sum(1, keepdims=True) * up)
    b, c = flat(b), flat(c)
    return np.abs(np.degrees(np.arctan2((np.cross(b, c) * up).sum(1), (b * c).sum(1))))


def middle(x):
    return f"{np.median(x):.1f} degrees in the middle, {np.percentile(x, 95):.1f} at the 95% point"


def main(folder):
    path = Path(folder) / f"{TAG}prh13.mat"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA, path
    t, a, b, p = means(path, TAG)
    repair, (offset, gain, slope) = fit(b, p)
    print("offset", offset.round(3), "gain", gain.round(5), "slope per m", slope.round(5))
    print("  the numbers in tools/s06.py give headings", middle(apart(a, repair(b, p), s06.rezero(b, p))), "away\n")
    print("On the whale\n  as stored ", quality(a, b), "\n  repaired  ", quality(a, repair(b, p)))
    print("  the stored heading is off by", middle(apart(a, b, repair(b, p))), "\n")

    early, deep = t < CUT, p > 50
    print("Fitted on one half of the record, scored on the other")
    halves = {}
    for name, train in (("first half", early), ("second half", ~early)):
        for law, slopes in (("offsets that stay", False), ("offsets that move with depth", True)):
            halves[name, slopes], _ = f, _ = fit(b[train], p[train], slopes)
            print(f"  on the {name}, {law}\n    all    ", quality(a[~train], f(b[~train], p[~train])), "\n    >50 m  ", quality(a[~train & deep], f(b[~train & deep], p[~train & deep])))
    one, two = (halves[k, True](b, p) for k in ("first half", "second half"))
    print("  the two headings differ by", middle(apart(a, one, two)))
    print("  a full matrix in place of three gains moves it by", middle(apart(a, repair(b, p), fit(b, p, full=True)[0](b, p))), "\n")

    print("The wrong depth, below 50 m. Depth moved round the record by")
    for minutes in (0, 20, 60, 100):
        moved = np.roll(p, minutes * 30)
        print(f"  {minutes:3d} min ", quality(a[deep], fit(b, moved)[0](b, moved)[deep]))

    print("\nSound tags, their compass spoiled by the reverse of the repair, cut to as many minutes above 290 m, and repaired blind")
    steep, errors = [], []
    for f in sorted(Path(folder).glob("*prh*.mat")):
        tag = s06.tag_of(f)
        if tag in BROKEN:
            continue
        _, a2, b2, p2 = means(f, tag)
        keep = np.flatnonzero(p2 < DEEPEST)[:len(t)]
        a2, b2, p2 = a2[keep], b2[keep] / np.median(np.linalg.norm(b2[keep], axis=1)), np.clip(p2[keep], 0, None)
        _, (_, own, move) = fit(b2 * 50, p2)
        steep.append(np.abs(move * own * 100).max() * 100)
        bad = b2 / gain + offset + np.outer(p2, slope)
        x = apart(a2, b2, fit(bad, p2)[0](bad, p2))
        errors.append((np.median(x), np.percentile(x, 95)))
        print(f"  {tag}: spoiled {np.median(apart(a2, b2, bad)):3.0f} degrees off, repaired {errors[-1][0]:.1f} (95% point {errors[-1][1]:.1f}); own slope {steep[-1]:.1f}% of the field in 100 m")
    print(f"  {len(errors)} tags: repaired {np.median(errors, 0)[0]:.1f} (95% point {np.median(errors, 0)[1]:.1f}), the worst {np.max(errors, 0)[0]:.1f} ({np.max(errors, 0)[1]:.1f})")
    print(f"  slopes of 133b: {', '.join(f'{x:.1f}' for x in np.abs(slope * gain) * 1e4)}% of the field in 100 m, of the sound tags at most {max(steep):.1f}%")


if __name__ == "__main__":
    main(sys.argv[1])
