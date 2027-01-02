"""Do the two whales of 12 May 2016 turn together? The fixed measures of T-2421, on a pair whose second compass could not be read before.

score.py S06 --plan   moments and power, with whales of different dates side by side. The two whales are not compared
score.py S06          the score

Rules: plan.md. The frozen weights and the news are those of experiments/course-again."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "tools"), str(HERE.parent / "course-again")]
import s06  # noqa: E402
import course_again  # noqa: E402

STEP, MINUTE = 300, 60
REPAIR = ("faults", "end", "compass", "posture", "offsets")
LONG, SHORT = "sw16_133a", "sw16_133b"
CLOCK, ON, LONG_END = 109.24, 2343, 22222
SOUND = ("sw14_106a", "sw14_114a", "sw14_119a", "sw15_061b", "sw15_078a", "sw15_085a", "sw15_090a", "sw15_090b", "sw15_091a", "sw15_091b",
         "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a")


def course(folder, tag, start=0, first=0, last=np.inf, repair=REPAIR):
    """(first second on the clock of the date, running sum of the horizontal direction), once a second, as in T-2421"""
    m = s06.loadmat(next(Path(folder).glob(f"{tag}prh*.mat")), repair=repair)
    fs, pitch, head = float(np.ravel(m["fs"])[0]), np.ravel(m["pitch"]).astype(float), np.ravel(m["head"]).astype(float)
    i = np.round(np.arange(first, int(min(last, (len(head) - 1) / fs))) * fs).astype(int)
    v = np.cos(pitch[i])[:, None] * np.c_[np.cos(head[i]), np.sin(head[i])]
    good = np.isfinite(v).all(1)
    kept = np.maximum.accumulate(np.where(good, np.arange(len(v)), 0))
    return round(start + first), np.r_[[[0, 0]], np.cumsum(np.where(np.isfinite(v[kept]), v[kept], 0), 0)]


def turns(record, w):
    """{time: signed turn from the last w seconds to the next, at most a quarter turn counted}"""
    t0, C = record
    z = C[:, 0] + 1j * C[:, 1]
    return {t: np.array([np.clip(np.angle((z[t - t0 + w] - z[t - t0]) * np.conj(z[t - t0] - z[t - t0 - w])), -np.pi / 2, np.pi / 2)])
            for t in range(int(np.ceil((t0 + w) / STEP)) * STEP, t0 + len(C) - 1 - w, STEP)}


def news(record, w):
    return course_again.news({"x": (*record, None)}, w)["x"]


def compare(short, long, w):
    """Agreement at the true time, and with the longer record moved round itself by half an hour or more, at least two windows. Each move counts once."""
    times = sorted(long)
    at = [t for t in sorted(short) if t in long]
    x, whole = np.array([short[t] for t in at]), np.array([long[t] for t in times])
    far = int(np.ceil(max(1800, 2 * w) / STEP))
    moves = np.r_[0, np.arange(far, len(whole) - far + 1)]
    y = whole[(np.searchsorted(times, at)[None] + moves[:, None]) % len(whole)]
    r = (x[None] * y).sum((1, 2)) / np.sqrt((x * x).sum() * (y * y).sum((1, 2)))
    return r[0], r[1:], (r >= r[0] - 1e-12).mean(), len(at)


MEASURES = {"turn, 30 and 30 min": (turns, 30), "turn, 20 and 20 min": (turns, 20), "turn, 10 and 10 min": (turns, 10), "news, 10 min (T-2421's planned score)": (news, 10)}


def plan(folder):
    rng = np.random.default_rng(20270102)
    length = {"short": (s06.END[SHORT] - ON), "long": LONG_END}
    records = {tag: {k: course(folder, tag, last=n, repair=("faults", "end", "compass", "posture")) for k, n in length.items()} for tag in SOUND}
    for name, (measure, minutes) in MEASURES.items():
        w = minutes * MINUTE
        series = {tag: {k: measure(r, w) for k, r in both.items()} for tag, both in records.items()}
        found = {}
        for share in (0, .2, .4, .6):
            hits, count = [], 0
            for _ in range(600):
                a, b = rng.choice(len(SOUND), 2, replace=False)
                if SOUND[a][:8] == SOUND[b][:8]:
                    continue
                x, y = series[SOUND[a]]["short"], series[SOUND[b]]["long"]
                x = {t + 2400: v for t, v in x.items()}
                size = [np.sqrt(np.mean([v ** 2 for v in s.values()])) for s in (x, y)]
                common = rng.normal(size=(140, len(next(iter(x.values())))))
                k = max(1, w // STEP)
                common = np.array([common[i:i + k].sum(0) for i in range(len(common) - k)]) / np.sqrt(k)
                mix = lambda s, c: {t: np.sqrt(1 - share) * v + np.sqrt(share) * c * common[t // STEP] for t, v in s.items()}
                _, null, p, count = compare(mix(x, size[0]), mix(y, size[1]), w)
                hits.append(p <= .05)
            found[share] = np.mean(hits)
        print(f"{name}: {count} moments, {len(null)} other alignments, smallest possible p {1 / (len(null) + 1):.3f}; found if the whales share "
              + ", ".join(f"{s:.0%} in {f:.0%}" for s, f in found.items()))


def score(folder):
    long = course(folder, LONG, last=LONG_END)
    for label, repair in (("repaired", REPAIR), ("as stored", REPAIR[:-1])):
        short = course(folder, SHORT, CLOCK, ON, repair=repair)
        print(label)
        for name, (measure, minutes) in MEASURES.items():
            r, null, p, n = compare(measure(short, minutes * MINUTE), measure(long, minutes * MINUTE), minutes * MINUTE)
            print(f"  {name}: {r:+.2f}, other alignments {null.mean():+.2f} (95% up to {np.percentile(null, 95):+.2f}), p {p:.3f}, {n} moments, {len(null)} alignments")


if __name__ == "__main__":
    (plan if "--plan" in sys.argv else score)(sys.argv[1])
