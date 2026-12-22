"""Score the preregistered conditional choice of one of two tagged peers."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from math import log
from pathlib import Path

import numpy as np
import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
TAGS = ("sw05_199a", "sw05_199b", "sw05_199c")
MINUTE = 600  # Timestamp units are 0.1 seconds.
HOUR = 60 * MINUTE


@dataclass
class Track:
    time: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    marked: np.ndarray
    valid: np.ndarray

    def before(self, t):
        return int(np.searchsorted(self.time, t, side="right")) - 1

    def at_or_after(self, t):
        return int(np.searchsorted(self.time, t))


@dataclass
class Case:
    view: str
    t: int
    sender: str
    near: str
    cue: int
    geometry: tuple
    source_row: int
    target: tuple
    outcome: tuple
    features: list
    p: float | None = None
    updated: float | None = None

    @property
    def unilateral(self):
        return sum(self.outcome) == 1


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S148M digest differs")
    mtab = rdata.read_rda(path)["mtab"]
    tracks = {}
    for tag in TAGS:
        rows = mtab[mtab.Tag_ID == tag].sort_values("Start_UTC")
        utc, elapsed, depth, count = rows[
            ["Start_UTC", "sfromtot", "depth_first", "nBUZZ"]
        ].to_numpy(float, na_value=np.nan).T
        time = np.rint(10 * utc).astype(np.int64)
        if np.max(abs(10 * utc - time)) > 0.001 or np.any(np.diff(time) != MINUTE):
            raise ValueError(f"Irregular clock for {tag}")
        origin = utc - elapsed
        if np.ptp(origin) > 0.2:
            raise ValueError(f"Inconsistent elapsed clock for {tag}")
        print("clock", tag, float(np.median(origin)))
        tracks[tag[-1]] = Track(
            time, rows.index.to_numpy(int), depth, count > 0,
            (rows.Session == "Baseline").to_numpy(bool, na_value=False)
            & np.isfinite(depth) & np.isfinite(count),
        )
    return tracks


def case_at(tracks, sender, i, view):
    a = tracks[sender]
    t = int(a.time[i])
    cue = int(a.marked[i]) if a.valid[i] else -1
    if cue < 0:
        return cue, "cue invalid", None
    # Pre-cue comparator uses the same cue flag but earlier features and labels.
    anchor = t if view == "post" else t - 3 * MINUTE
    peers = sorted(set(tracks) - {sender})
    all_tags = [sender, *peers]
    geom = [tracks[tag].before(anchor) for tag in all_tags]
    targets = [
        tracks[tag].at_or_after(t + 2 * MINUTE)
        if view == "post" else tracks[tag].before(t - MINUTE)
        for tag in peers
    ]
    # Require all three histories and recording coverage through the later
    # target end. For the lead comparator, keep coverage through the cue too.
    if min(geom) < 0 or min(targets) < 0:
        return cue, "before recording", None
    if any(j >= len(tracks[tag].time) for tag, j in zip(peers, targets)):
        return cue, "after recording", None
    target_end = max(int(tracks[tag].time[j]) + MINUTE
                     for tag, j in zip(peers, targets))
    cover_end = max(target_end, t + MINUTE)
    hist = [tracks[tag].before(anchor - MINUTE) for tag in all_tags]
    for tag, g, h in zip(all_tags, geom, hist):
        track = tracks[tag]
        end = track.at_or_after(cover_end) - 1
        if h < 2 or g < 1 or track.time[-1] + MINUTE < cover_end:
            return cue, "recording edge", None
        if not np.all(track.valid[h - 2:end + 1]):
            return cue, "masked or missing", None

    za, zb, zc = [tracks[tag].depth[j] for tag, j in zip(all_tags, geom)]
    if min(za, zb, zc) < 50:
        return cue, "shallow", None
    if abs(abs(zb - za) - abs(zc - za)) < 20:
        return cue, "depth gap advantage below 20 m", None
    order = (1, 2) if abs(zb - za) < abs(zc - za) else (2, 1)
    near, far = [all_tags[k] for k in order]
    features = [float(sender == role) for role in "abc"]
    features.extend(float(near == role) for role in "abc")
    for k in (0, *order):
        track = tracks[all_tags[k]]
        g, h = geom[k], hist[k]
        z = track.depth[g]
        if k:
            features.append(abs(z - za))
        features.extend((z, z - track.depth[g - 1], *track.marked[h - 2:h + 1]))
    return cue, "eligible", Case(
        view, t, sender, near, cue,
        tuple(int(tracks[all_tags[k]].row[geom[k]]) for k in (0, *order)),
        int(a.row[i]),
        tuple(int(tracks[all_tags[k]].row[targets[k - 1]]) for k in order),
        tuple(int(tracks[all_tags[k]].marked[targets[k - 1]]) for k in order),
        features,
    )


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -45, 45)))


def fit(train, predict):
    features = np.array([r.features for r in train], dtype=float)
    test = np.array([r.features for r in predict], dtype=float)
    y = np.array([r.outcome[0] for r in train], dtype=float)
    center, scale = features.mean(axis=0), features.std(axis=0)
    # The first six features are fixed wearer indicators.
    center[:6], scale[:6] = 0, 1
    scale[scale == 0] = 1
    x = np.column_stack((np.ones(len(y)), (features - center) / scale))
    v = np.column_stack((np.ones(len(test)), (test - center) / scale))
    beta = np.zeros(x.shape[1])
    penalty = np.diag([0, *([0.02] * (len(beta) - 1))])
    for _ in range(100):
        p = sigmoid(x @ beta)
        curvature = p * (1 - p)
        gradient = x.T @ (p - y) / len(y) + penalty @ beta
        hessian = x.T @ (curvature[:, None] * x) / len(y) + penalty
        step = np.linalg.solve(hessian, gradient)
        beta -= step
        if np.max(abs(step)) < 1e-10:
            break
    else:
        raise ValueError("Logistic fit did not converge")
    return v @ beta


def forecasts(rows, origin):
    cases = [r for r in rows if r.unilateral]
    blocks = defaultdict(list)
    for row in cases:
        blocks[(row.t - origin) // HOUR].append(row)
    for block, test in sorted(blocks.items()):
        start = origin + block * HOUR
        end = start + HOUR
        train = [r for r in cases if r.t < start - 5 * MINUTE
                 or r.t >= end + 5 * MINUTE]
        if len({r.outcome[0] for r in train}) < 2:
            print("unscorable fit", test[0].view, block, len(train), len(test))
            continue
        for row, logit in zip(test, fit(train, test)):
            row.p = float(sigmoid(logit))
            row.updated = float(sigmoid(logit + row.cue * log(1.5)))


def measures(rows):
    scored = [r for r in rows if r.p is not None]
    if not scored:
        return "0 scored"
    brier = np.mean([(r.p - r.outcome[0]) ** 2 for r in scored])
    updated = np.mean([(r.updated - r.outcome[0]) ** 2 for r in scored])
    return (f"{len(scored)} scored, {sum(r.cue for r in scored)} positive cues, "
            f"{sum(r.outcome[0] for r in scored)} near, "
            f"{brier:.9f} -> {updated:.9f}, gain {brier - updated:+.9f}")


def summarize(rows, origin):
    for cue in (0, 1):
        subset = [r for r in rows if r.cue == cue]
        print("outcomes", cue, sorted(Counter(r.outcome for r in subset).items()))
        print("cue score", cue, measures(subset))
    print("overall", measures(rows))
    for sender, near in sorted({(r.sender, r.near) for r in rows}):
        print("direction", sender, near,
              measures([r for r in rows if (r.sender, r.near) == (sender, near)]))
    block = lambda row: (row.t - origin) // HOUR
    for hour in sorted({block(r) for r in rows}):
        print("hour", hour, measures([r for r in rows if block(r) == hour]),
              "omit", measures([r for r in rows if block(r) != hour]))
    for offset in range(4):
        print("thinned", offset,
              measures([r for r in rows if (r.t // MINUTE) % 4 == offset]))
    for s1, s2 in combinations("abc", 2):
        targets1 = {key for r in rows if r.sender == s1 for key in r.target}
        targets2 = {key for r in rows if r.sender == s2 for key in r.target}
        print("shared target bins", s1, s2, len(targets1 & targets2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    tracks = read(args.source)
    origin = min(int(track.time[0]) for track in tracks.values())
    rows = []
    for view in ("post", "lead"):
        selected, counts = [], Counter()
        for tag, track in tracks.items():
            for i in range(len(track.time)):
                cue, reason, case = case_at(tracks, tag, i, view)
                counts[tag, cue, reason] += 1
                if case is not None:
                    selected.append(case)
        print("view", view)
        for key, n in sorted(counts.items()):
            print("selection", *key, n)
        forecasts(selected, origin)
        summarize(selected, origin)
        rows.extend(selected)
    if args.rows:
        with args.rows.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(("view", "hour", "sender", "near", "cue", "a_depth",
                             "near_depth", "far_depth", "cue_row", "near_target",
                             "far_target", "near_buzz", "far_buzz", "baseline",
                             "updated"))
            for r in rows:
                writer.writerow((r.view, (r.t - origin) // HOUR, r.sender, r.near,
                                 r.cue, *r.geometry, r.source_row, *r.target,
                                 *r.outcome, r.p, r.updated))


if __name__ == "__main__":
    main()
