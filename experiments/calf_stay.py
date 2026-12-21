"""Recount paired stays and test pitch known before the opening."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

S = 10**9
MS = S // 1000
CORRECTION = 7_446_335_500_000
FLAGS = dict(zip("106a 106b 119a 119b 078a 090b".split(),
                 [30655, 32175, 33470, 31620, 35600, 32485]))


def ns(x):
    return round(Decimal(x) * S)


class Call(NamedTuple):
    row: int
    tag: str
    wearer: bool
    clicks: tuple

    @property
    def gaps(self):
        return tuple(v-u for u, v in zip(self.clicks, self.clicks[1:]))


def calls(path, tags, correction):
    with path.open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t = r["REC"][2:6]
            if t not in tags:
                continue
            start = ns(r["TsTo"]) - (correction if t == "133a" else 0)
            gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            yield Call(i, t, int(r["Whale"]) == 1, tuple(accumulate(gaps, initial=start)))


def matches(x, y):
    return len(x.clicks) == len(y.clicks) and all(
        abs(a-b) <= 2*MS for a, b in zip(x.gaps, y.gaps))


def prefix(x, y):
    return min(len(x.clicks), len(y.clicks)) >= 5 and all(
        abs(a-b) < 2*MS for a, b in zip(x.gaps[:4], y.gaps[:4]))


def align(tags, rows, correction):
    blocked, offsets = set(), {}
    for a, b in combinations(tags, 2):
        bins = defaultdict(list)
        full = []
        for x, y in product(rows[a], rows[b]):
            if matches(x, y):
                if x.wearer and y.wearer:
                    blocked.update([x.row, y.row])
                if len(x.clicks) >= 4:
                    full.append((x, y))
            if len(x.clicks) == len(y.clicks) and prefix(x, y):
                dt = y.clicks[0] - x.clicks[0]
                bins[round(dt/S)].append(dt)
        groups = sorted(bins.values(), key=len, reverse=True)
        peak = len(groups[0]) if groups else 0
        ok = peak >= 5 and (len(groups) == 1 or len(groups[1]) < peak)
        shift = round(median(groups[0])) if ok else None
        print("peaks", a, b, peak, shift)
        if a == "133a":
            seen = Counter(c.row for pair in full for c in pair)
            dt = [y.clicks[0] - x.clicks[0] for x, y in full if
                  x.wearer and not y.wearer and seen[x.row] == seen[y.row] == 1]
            assert len(dt) == 9
            shift = round(median(dt))
            print("mutual", len(dt), min(dt), shift, max(dt), "correction", correction)
        if shift is not None:
            offsets[a, b], offsets[b, a] = shift, -shift
    return offsets, blocked


class Track:
    def __init__(self, path, tag):
        m = loadmat(path, variable_names=["fs", "p", "pitch"], squeeze_me=True)
        self.step = round(S / float(m["fs"]))
        assert self.step == (80 if tag == "133b" else 100)*MS
        p = m["p"].astype(float)
        p[0] = p[1]
        assert np.isfinite(p).all()
        self.depth = np.r_[np.full(4, np.nan),
                           np.median(np.lib.stride_tricks.sliding_window_view(p, 5), axis=1)]
        self.pitch = np.degrees(m["pitch"]) if "pitch" in m else None
        changes = np.diff(np.r_[False, self.depth <= 10, False].astype(int))
        starts, ends = np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)
        self.end = int(starts[-1]) if len(ends) and ends[-1] == len(p) else len(p)
        if tag in FLAGS:
            self.end = min(self.end, (FLAGS[tag]-30)*S//self.step)
        valid = (ends-starts)*self.step >= 5*S
        self.starts, self.ends = starts[valid], ends[valid]

    def status(self, start, fifth):
        i = fifth//self.step
        if start-6*S < 4*self.step or i*self.step + 1205*S > self.end*self.step:
            return "coverage"
        if self.depth[i] <= 10:
            return "shallow"
        return None

    def excursion(self, fifth):
        return int(self.ends[self.ends <= fifth//self.step].max(initial=0))*self.step

    def speed(self, start):
        i, j = (start-6*S)//self.step, (start-S)//self.step
        return float(self.depth[j]-self.depth[i])/5

    def posture(self, start):
        if self.pitch is None:
            return None
        win = self.pitch[(start-2*S)//self.step+1:(start-S)//self.step+1]
        return float(np.median(win)) if np.isfinite(win).all() else None

    def first_visit(self, fifth):
        i = fifth//self.step
        j = self.starts.searchsorted(i)
        if j == len(self.starts):
            return float("inf")
        return (int(self.starts[j])-i)*self.step/S


def callers(rows, tracks, blocked, early, count):
    for a, series in rows.items():
        marks = [(c.row, t) for c in series for t in c.clicks]
        used = set()
        for c in sorted(series, key=lambda x: x.clicks[0]):
            if not c.wearer or len(c.clicks) < 5:
                continue
            first, fifth = c.clicks[0], c.clicks[4]
            visible = c.clicks[:5] if early else c.clicks
            bad = any(r != c.row and abs(u-t) < 2*MS for r, u in marks
                      if not early or u <= fifth for t in visible)
            why = tracks[a].status(first, fifth)
            if min(np.diff(visible)) <= 0 or bad:
                count["conflict"] += 1
            elif why:
                count[why] += 1
            else:
                lo = tracks[a].excursion(fifth)
                if lo in used:
                    count["later"] += 1
                    continue
                used.add(lo)
                if any(x.row in blocked and lo <= x.clicks[0] <= fifth for x in series):
                    count["duplicate"] += 1
                    continue
                count["selected"] += 1
                yield c, lo


class Case(NamedTuple):
    row: int
    a: str
    b: str
    fast: bool
    v_a: float
    v_b: float
    pitch: float | None
    visit: float
    onset: int
    fifth: int
    echo_rows: tuple


def decisions(tags, rows, tracks, offsets, blocked, early, stress, a_count, b_count):
    for c, lo in callers(rows, tracks, blocked, early, a_count):
        a = c.tag
        first, fifth = c.clicks[0], c.clicks[4]
        for b in tags:
            if b == a:
                continue
            if (a, b) not in offsets:
                b_count["clock"] += 1
                continue
            dt = offsets[a, b] + stress*S
            u, v = first+dt, fifth+dt
            why = tracks[b].status(u, v)
            if a.startswith("133") and not early and not stress:
                t = tracks[b]
                print("2016", c.row, a, b, "duration", (fifth-first)/S,
                      "time", v/S, "usable through", t.end*t.step/S,
                      "depth", t.depth[v//t.step] if 0 <= v < t.end*t.step else None, why)
            if any(x.row in blocked and lo+dt <= x.clicks[0] <= v for x in rows[b]):
                b_count["duplicate"] += 1
            elif why:
                b_count[why] += 1
            else:
                b_count["scored"] += 1
                copies = tuple((x.row, x.clicks[4]-v) for x in rows[b]
                               if not x.wearer and abs(x.clicks[0]-u) <= 200*MS and prefix(c, x))
                yield Case(c.row, a, b, fifth-first < S//2, tracks[a].speed(first),
                           tracks[b].speed(u), tracks[b].posture(u),
                           tracks[b].first_visit(v), u, v, copies)


def score(cases):
    n = len(cases)
    sound = own = either = complete = sound_known = won = lost = 0
    hits = Counter()
    for c in cases:
        stays = c.visit >= 1200
        correct = c.fast == stays
        sound += correct
        own += (c.v_b >= .9) == stays
        either += (max(c.v_a, c.v_b) >= .9) == stays
        if c.pitch is None:
            continue
        complete += 1
        sound_known += correct
        for angle in (30, 45, 60):
            right = (c.v_b >= .9 or c.pitch <= -angle) == stays
            hits[angle] += right
            if angle == 45:
                won += correct and not right
                lost += right and not correct
    return (n, sound, own, either, complete, sound_known, hits[45], won, lost, hits[30], hits[60])


def run(root):
    paths = []
    for line in Path(__file__).with_name("calf-stay.sha256").read_text().splitlines():
        digest, name = line.split()
        path = root / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        paths.append(path)
    s01, s19, *mats = paths
    tracks = {p.name[5:9]: Track(p, p.name[5:9]) for p in mats}
    recent = ["133a", "133b"]
    corrected = list(calls(s01, recent, CORRECTION))
    other = list(calls(s19, recent, 0))
    for t in recent:
        def times(seq):
            return sorted(x.clicks[0] for x in seq if x.tag == t and len(x.clicks) > 1)
        d = [abs(x-y) for x, y in zip(times(corrected), times(other), strict=True)]
        print("S19A check", t, len(d), max(d))
        assert max(d) < MS
    print("Scores: total sound speed either known sound_known posture wins losses 30 60")
    for dates, correction in [(["106", "119", "078", "090", "091", "100"], 0),
                              (["133"], CORRECTION), (["133"], 0)]:
        results = defaultdict(list)
        counts = defaultdict(Counter)
        for day in dates:
            tags = sorted(t for t in tracks if t.startswith(day))
            rows = {t: list(calls(s01, [t], correction)) for t in tags}
            offsets, blocked = align(tags, rows, correction)
            print("input", day, sum(map(len, rows.values())), "blocked", len(blocked))
            for variant, early, stress in (("primary", False, 0), ("prefix", True, 0),
                                           ("minus", False, -1), ("plus", False, 1)):
                ac, bc = Counter(), Counter()
                part = list(decisions(tags, rows, tracks, offsets, blocked, early, stress, ac, bc))
                results[variant].extend(part)
                counts[variant, "caller"].update(ac)
                counts[variant, "recipient"].update(bc)
                if variant == "primary":
                    print("day", day, dict(ac), dict(bc), score(part))
                    for c in part:
                        print("case", c.row, c.a, c.b, int(c.fast), c.v_a, c.v_b, c.pitch,
                              c.visit, c.onset, c.fifth, c.echo_rows)
        base = results["primary"]
        for v, group in results.items():
            print(v, score(group), "caller", dict(counts[v, "caller"]),
                  "recipient", dict(counts[v, "recipient"]))
            if group != base:
                print(v, [(c.row, c.b, c.pitch, c.visit) for c in group])
        if len(dates) > 1:
            for d in dates:
                print("omit", d, score([c for c in base if not c.a.startswith(d)]))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
