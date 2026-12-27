"""T-1362, timing on other encounters and a movement comparison without B click selection."""

import hashlib
import sys
from collections import Counter, defaultdict
from datetime import UTC, datetime
from itertools import combinations, pairwise, permutations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import rdata
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
sys.path.insert(0, str(HERE.parent / "companion-stop"))
import s06
from companion_stop import shared

CLOCKS = {
    "D-new": {
        "sw14_106": {"a": 0, "b": 12898},
        "sw14_114": {"a": 0, "b": 4286},
        "sw15_100": {"a": 0, "b": 2751},
    },
    "N-new": {"sw19_255": {"b": 25901, "c": 28993}, "sw19_259": {"a": 33921, "b": 37725}},
    "D-old": {
        "sw14_119": {"a": 0, "b": 1870.17},
        "sw15_061": {"b": 0, "c": 3833.84},
        "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84},
        "sw15_090": {"a": 0, "b": 1449.72},
        "sw15_091": {"a": 0, "b": 2011.47},
    },
    "N-old": {"sw19_241": {"a": 30765.4, "b": 34995.4}},
}
RDATA = "Supplementary_data.Rdata"
LEVELS = [5, 10, 25]


def inputs(root):
    files = {RDATA: "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"}
    for line in (HERE.parent / "three-more-pairs/inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        files[name] = digest
    for name, digest in files.items():
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Wrong version of {name}")
    tags = {day + k: {} for set_ in CLOCKS.values() for day, clocks in set_.items() for k in clocks}
    keys = {f'"{k}"'.encode(): k for k in tags}
    with (root / "clall.txt").open("rb") as f:
        next(f)
        for row in f:
            _, t, tag, z = row.split()
            if tag in keys:
                tags[keys[tag]].setdefault(float(t), float(z) if z != b"NA" else np.nan)
    return tags, rdata.read_rda(root / RDATA)["mtab"]


class Start(NamedTuple):
    t: float
    key: str
    tenth: float
    depth: float
    copy: bool
    fast: bool

    @property
    def flagged(self):
        return self.copy or self.fast


class Track:
    def __init__(self, tag, offset, root, table, marks):
        if tag.startswith("sw19"):
            frame = table.loc[table.ind == tag].sort_values("datetime")
            midnight = datetime(2019, 1, 1, tzinfo=UTC).timestamp()
            self.t = np.asarray(frame.datetime, float) - midnight - (int(tag[5:8]) - 1) * 86400
            self.z = np.asarray(frame.depth_first, float)
            self.step = 60.0
        else:
            m = loadmat(root / "S06" / (tag + "prh10.mat"), variable_names=["p", "fs"])
            fs = float(m["fs"].item())
            self.step = 1 / fs
            p = m["p"].ravel().astype(float)
            t = np.arange(len(p)) / fs
            keep = t < s06.END.get(tag, np.inf)
            if tag == "sw15_078c":
                keep &= t <= 16316
            for lo, hi in s06.FAULTS.get(tag, []):
                p[(t >= lo - 1) & (t <= hi + 1)] = np.nan
            if tag == "sw15_091a":
                t[t >= 6432] += 11.23
            self.t, self.z = t[keep] + offset, p[keep]
        if not np.all(np.diff(self.t) > 0):
            raise ValueError(tag)
        self.breaks = np.r_[False, abs(np.diff(self.t) - self.step) > 1e-6]
        stamps = [s for s in sorted(marks) if self.t[0] <= s + offset <= self.t[-1]]
        self.clicks = np.array(stamps) + offset
        self.depths = np.array([marks[s] for s in stamps])
        self.key = tag[-1]
        self.cut = len(marks) - len(stamps)

    def trains(self, peers):
        ts = self.clicks
        copies = np.concatenate([shared(ts, p.clicks) for p in peers if p is not self])
        fresh = np.flatnonzero(np.diff(ts, prepend=-np.inf) > 300)
        trains = []
        for i in fresh:
            window = ts[i : i + 10]
            if len(window) < 10 or window[-1] - window[0] >= 60:
                continue
            copy = bool(np.any(abs(copies - window[0]) < 60))
            fast = bool(np.any(np.diff(window) <= 0.25))
            trains.append(Start(window[0], self.key, window[9], self.depths[i], copy, fast))
        return trains

    def prior(self, t):
        i = self.t.searchsorted(t, "right") - 1
        return i if i >= 0 and t - self.t[i] < self.step and np.isfinite(self.z[i]) else None

    def shallow(self, t):
        i = self.prior(t)
        return "?" if i is None else str(int(self.z[i] < 10))

    def crossing(self, t, h=10):
        i = self.prior(t)
        if i is None or self.z[i] < h:
            return None
        up = np.flatnonzero(self.z[:i] < h)
        if not len(up):
            return None
        j = up[-1]
        if self.breaks[j + 1 : i + 1].any() or not np.isfinite(self.z[j : i + 1]).all():
            return None
        return self.t[j], self.t[j + 1]

    def outcome(self, t):
        i = self.t.searchsorted(t - 60, "right") - 1
        j = self.t.searchsorted(t, "right")
        end = self.t.searchsorted(t + 150)
        if (
            i < 0
            or end >= len(self.t)
            or self.breaks[i + 1 : end + 1].any()
            or not np.isfinite(self.z[i : end + 1]).all()
        ):
            return "coverage"
        if np.any(self.z[i:j] >= 10):
            return "prior"
        stop = self.t.searchsorted(t + 120, "right")
        down = np.flatnonzero(self.z[j:stop] >= 10)
        if not len(down):
            return 0
        first = j + down[0]
        last = self.t.searchsorted(self.t[first] + 30 - 1e-7)
        return int((self.z[first : last + 1] >= 10).all())


def links(tracks, starts, excluded):
    for x, y in combinations(tracks, 2):
        used = set()
        edge = max(tracks[k].clicks[0] for k in (x, y))
        for a, b in pairwise(sorted(starts[x] + starts[y])):
            ts = tracks[b.key].clicks
            if a.key == b.key:
                excluded["same"] += 1
            elif b.t - a.t > 600:
                excluded["far"] += 1
            elif a in used or b in used:
                excluded["claimed"] += 1
            elif a.t - 300 < edge:
                excluded["edge"] += 1
            elif ts.searchsorted(a.t - 300) != ts.searchsorted(a.t - 3):
                excluded["prior"] += 1
            else:
                used.update([a, b])
                yield a, b


def order(cross, t, band=0):
    if cross is None:
        return "missing"
    if cross[0] > t + band:
        return "after"
    if cross[1] < t - band:
        return "before"
    return "overlap"


def audit(day, tracks, starts):
    excluded, counts = Counter(), Counter()
    pairs = list(links(tracks, starts, excluded))
    chosen = {}
    for a, b in sorted(pairs):
        if np.isfinite(b.depth) and b.t - a.t >= b.depth / 2:
            chosen.setdefault(b, a)
    print(
        day,
        "trains",
        [len(v) for v in starts.values()],
        "clipped",
        [p.cut for p in tracks.values()],
        "exclusions",
        dict(excluded),
    )
    for a, b in sorted(pairs):
        speed = (
            "missing"
            if not np.isfinite(b.depth)
            else ("early" if b.t - a.t < b.depth / 2 else "keep" if chosen[b] == a else "extra")
        )
        A, B = tracks[a.key], tracks[b.key]
        bounds = [B.crossing(b.t, h) for h in LEVELS]
        main = bounds[1]
        earlier = A.crossing(a.t)
        direction = order(main, a.t)
        stable = all(order(x, a.t, 30) == direction for x in bounds) and direction in ("before", "after")
        shallow = B.shallow(a.t)
        movement = B.shallow(earlier[1]) if earlier else "?"
        hit = direction == "after" and shallow == "1"
        counts["links"] += 1
        counts[direction] += 1
        if speed == "keep":
            counts["possible"] += 1
            counts["later"] += int(direction == "after")
            counts["shallow_later"] += int(hit)
            counts["stable_later"] += int(stable and direction == "after")
            counts["shallow_on_A_dive"] += int(movement == "1")
            if not (a.flagged or b.flagged):
                counts["clean"] += 1
                counts["clean_hit"] += int(hit)
        gap = "-" if not main else f"{main[0] - a.t:+.1f}..{main[1] - a.t:+.1f}"
        flags = ("copy" if a.copy or b.copy else "") + ("fast" if a.fast or b.fast else "")
        pre = "pre" if day == "sw19_241" and max(a.tenth, b.tenth) < 60180 else "-"
        print(
            "pair",
            a.key + ">" + b.key,
            speed,
            direction,
            gap,
            "stable" if stable else "-",
            "at10th",
            order(main, a.tenth),
            "shallow(click,dive)",
            shallow,
            movement,
            flags or "-",
            pre,
        )
    print("timing", dict(counts))
    return counts


def candidates(track, starts):
    dives = {}
    for a in starts:
        cross = track.crossing(a.t)
        if cross and 0 < a.t - cross[0] <= 600:
            dives.setdefault(cross[0], a)
    return dives


def contrast(tracks, starts, clean):
    pool = {k: candidates(p, starts[k]) for k, p in tracks.items()}
    exclusions, results = Counter(), []
    for x, y in permutations(tracks, 2):
        B = tracks[y]
        exclusions["no_unique_dive"] += len(starts[x]) - len(pool[x])
        for last, a in pool[x].items():
            if clean and a.flagged:
                exclusions["flag"] += 1
                continue
            actual = B.outcome(a.t)
            if isinstance(actual, str):
                exclusions[actual] += 1
                continue
            other = [
                B.outcome(last + (d.t - origin))
                for origin, d in pool[x].items()
                if origin != last and not (clean and d.flagged)
            ]
            supported = [v for v in other if isinstance(v, int)]
            if not supported:
                exclusions["no_alternative"] += 1
                continue
            results.append((actual, mean(supported)))
            print(" opportunity", x + ">" + y, actual, "vs", sum(supported), "/", len(supported))
    print(
        "screened" if clean else "all",
        "exclusions",
        dict(exclusions),
        "n",
        len(results),
        "hits",
        sum(a for a, b in results),
        "expected",
        round(sum(b for a, b in results), 4),
    )
    if results:
        return mean(a - b for a, b in results)


def main(root):
    marks, table = inputs(root)
    for name, days in CLOCKS.items():
        summary, differences = Counter(), defaultdict(dict)
        for day, offsets in days.items():
            tracks = {k: Track(day + k, offset, root, table, marks[day + k]) for k, offset in offsets.items()}
            starts = {k: p.trains(tracks.values()) for k, p in tracks.items()}
            summary.update(audit(day, tracks, starts))
            for clean in (False, True):
                d = contrast(tracks, starts, clean)
                if d is not None:
                    differences[clean][day] = d
        print(name, "total", dict(summary))
        for clean in (False, True):
            effects = differences[clean]
            omit = [
                round(mean(z for k, z in effects.items() if k != day), 5)
                for day in effects
                if len(effects) > 1
            ]
            print(
                name,
                "screened" if clean else "all",
                "differences",
                {k: round(v, 5) for k, v in effects.items()},
                "mean",
                round(mean(effects.values()), 5) if effects else "-",
                "omit",
                omit,
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
