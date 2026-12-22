"""T02. Compare an avoidance rule to each path's last interval at two phones."""
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .hawaii_pace import detect, history, pairs, same, separate

DEV = "20171028"
ADJACENT = {"20170905", "20171029", "20171106"}
N = 999


def errors(gap, baseline, sign):
    return abs(gap-baseline-1000*sign)/100  # 10 us ticks to ms


def measure(a, b, target, receiver=1):
    def tick(p):
        return p[0]+(p[3] if receiver == 4 else 0)

    expected = 2*tick(a[-1])-tick(a[-2])-tick(b[-1])
    last = tick(b[-1])-tick(b[-2])
    return expected, last, tick(target)-tick(b[-1])


def audit_rejections(clicks, counts):
    # pairs() can hit the one-second limit without incrementing "no A".
    rejected = len(clicks) - sum(counts[k] for k in (
        "edge", "no B history", "possible copy", "already started", "missing", "scored"))
    if not rejected:
        return
    reasons = Counter()
    for i, x in enumerate(clicks):
        if x[0] > 5797000 or not (h := history(clicks[:i], x)):
            continue
        have = "no pulse"
        for j in range(i-1, -1, -1):
            y = clicks[j]
            if x[0]-y[0] > 100000:
                break
            if have == "no pulse":
                have = "no separation"
            if not separate([y], h[0]):
                continue
            have = "no eligible sequence"
            if any(same(y, z) for z in clicks[j+1:i]):
                continue
            a = history(clicks[:j], y)
            if a and separate(a[0], h[0]):
                have = None
                break
        if have:
            reasons[have] += 1
    assert reasons.total() == rejected
    print("no eligible A including timeouts", rejected, dict(reasons))


def minute(path, rng):
    counts = Counter()
    clicks = detect(path)
    rows = []
    for a, b, target, _, mean in pairs(clicks, counts):
        expected, last, gap = measure(a, b, target)
        distance = last-expected
        if expected <= 3000:
            counts["expired"] += 1
            continue
        if 20000 <= abs(distance) <= 40000:
            band = "far"
        elif 1000 <= abs(distance) <= 10000:
            band = "near"
        else:
            counts["outside"] += 1
            continue
        counts[band] += 1
        direction = 1 if distance > 0 else -1
        score = [errors(gap, last, k) for k in (0, direction, -direction)]
        score.append(errors(gap, mean, 0))
        if band == "far":
            rows.append(("far", score))
            continue
        stamps = [p[0] for p in (*a, *b, target)]
        x = b[-1][0]
        clash = any(same(a[-1], z) and min(abs(z[0]-x-g) for g in (gap, last)) <= 2500
                    for z in clicks)
        ea, lb, obs = measure(a, b, target, 4)
        move = int(lb > ea)-int(lb < ea)
        phone4 = [errors(obs, lb, d) for d in (0, move)]
        print("case", path.stem, *stamps, direction, *score,
              int(clash), ea, lb, obs, *phone4)
        rows.append(("near", [*score, direction, x-a[-1][0], gap <= 1.5*mean,
                              not clash, gap-last, *phone4, move == direction]))
    audit_rejections(clicks, counts)
    for k in ("near", "far"):
        if counts[k]:
            print("minute", path.stem, k, counts[k],
                  np.mean([r[:4] for label, r in rows if k == label], axis=0))
    print("counts", path.stem, dict(counts))
    near = np.array([r for label, r in rows if label == "near"])
    far = [r for label, r in rows if label == "far"]
    if len(near) < 2:
        shifts = np.full(N, near[:, 1].sum() if len(near) else 0.)
    else:
        losses = [errors(near[:, 8], 0, np.roll(near[:, 4], step)).sum()
                  for step in range(1, len(near))]
        shifts = rng.choice(losses, size=N)
    return near, far, shifts


def report(day, minutes):
    blocks = [v for v in minutes if len(v[0])]
    print("date", day, "minutes", len(minutes), "near minutes", len(blocks))
    far = [r for _, rows, _ in minutes for r in rows]
    if far:
        print("distant", len(far), np.mean(far, axis=0))
    if not blocks:
        return
    q = np.vstack([v[0] for v in blocks])
    savings = q[:, 0]-q[:, 1]
    rotated = sum(v[2] for v in blocks)/len(q)
    print("near", len(q), q[:, :4].mean(axis=0), "gain", savings.mean(),
          "wins ties losses", *(np.sum(cond) for cond in
                                [savings > 0, savings == 0, savings < 0]))
    print("rotated", rotated.mean(), "tail", (1+np.sum(rotated <= q[:, 1].mean()+1e-8))/(N+1),
          "fixed singletons", sum(len(v[0]) == 1 for v in blocks))
    for label, use in [("early", q[:, 4] < 0), ("late", q[:, 4] > 0),
                       ("lead", q[:, 5] > 20000), ("short", q[:, 6] > 0), ("clear", q[:, 7] > 0)]:
        print(label, use.sum(), savings[use].mean() if use.any() else "NA")
    print("phone4", q[:, 9:11].mean(axis=0), "same sign", int(q[:, 11].sum()))
    for i, (rows, _, _) in enumerate(blocks):
        if len(q) > len(rows):
            print("omit near block", i+1, (savings.sum()-(rows[:, 0]-rows[:, 1]).sum())/
                  (len(q)-len(rows)))
    return savings.mean()


def main(folder, split):
    days = defaultdict(list)
    manifest = Path(__file__).with_name("hawaii-phase.sha256")
    for line in manifest.read_text().splitlines():
        sha, name = line.split()
        day = name.split("_")[1]
        group = "development" if day == DEV else "adjacent" if day in ADJACENT else "reserved"
        if split and split != group:
            continue
        path = folder / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(name)
        days[group, day].append(path)
    averages = defaultdict(list)
    for (group, day), paths in days.items():
        rng = np.random.default_rng(55)
        gain = report(day, [minute(path, rng) for path in paths])
        if gain is not None:
            averages[group].append(gain)
    for key, values in averages.items():
        print(key, len(values), "nonempty date mean", np.mean(values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--split", choices=["development", "adjacent", "reserved"])
    args = parser.parse_args()
    main(args.audio, args.split)
