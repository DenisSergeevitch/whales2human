"""T-411. Forecast detected arrivals, keeping all times in 20 microsecond ticks."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

RATE = 50_000
MS = RATE // 1000
DEVELOP = ("2023-12-19--22-00-00.flac", "2023-12-21--22-00-00.flac")
CHECK = "2023-12-19--22-10-00.flac"
CLIP = "2023-12-19--22-10-13--fully_annotated_clip.wav"
MARKS = ("annotated_no_orca_clicks.csv", "annotated_with_orca_clicks.csv")


def transfer():
    for i in range(41):
        day = (date(2023, 12, 1) + timedelta(days=i)).isoformat()
        if not ("2023-12-16" <= day <= "2023-12-22"
                or day in ("2023-12-29", "2024-01-02", "2024-01-04")):
            yield day + "--22-00-00.flac"


def survey():
    """Full ten-minute files in the survey intervals listed in plan.md."""
    for day, h, m, n in [
        ("2023-12-18", 10, 20, 3), ("2023-12-22", 10, 20, 2),
        ("2023-12-29", 17, 20, 10), ("2024-01-02", 18, 20, 6),
        ("2024-01-04", 17, 40, 6), ("2024-01-04", 19, 30, 3),
        ("2024-01-04", 21, 0, 5), ("2024-01-11", 8, 10, 26),
    ]:
        for i in range(n):
            hh, mm = divmod(60*h+m+10*i, 60)
            yield f"{day}--{hh:02}-{mm:02}-00.flac"


def verify(path, hashes):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[path.name]:
            raise ValueError(f"Check release of {path.name}")


def pressure(path):
    """Causal filter. The buoy clip uses B, C, D in that order, as in #87."""
    buoy = path.name == CLIP
    with sf.SoundFile(path) as f:
        fs = f.samplerate
        if buoy:
            assert (fs, f.channels) == (100_000, 4)
        else:
            assert (fs, f.channels, len(f)) == (200_000, 7, 600*fs)
        sos = signal.butter(4, (4000, 20000), "bandpass", fs=fs, output="sos")
        state = np.zeros((len(sos), 3, 2))
        out = np.empty((3, len(f)//(fs//RATE)), dtype=np.float32)
        pos = 0
        for block in f.blocks(blocksize=fs, dtype="float32"):
            y, state = signal.sosfilt(sos, (block[:, 1:] if buoy else block[:, :3]).T, zi=state)
            step = fs//RATE
            samples = y[:, :len(block)//step*step:step]
            out[:, pos:pos+samples.shape[1]] = samples
            pos += samples.shape[1]
    return out


def maxima(x, radius=20, ratio=3.0):
    """Peak of a half-ms RMS relative to the preceding complete second."""
    rms = ndimage.uniform_filter1d(np.square(x, dtype=float), 25)
    np.sqrt(np.maximum(rms, 0, out=rms), out=rms)
    noise = np.median(rms[:len(x)//RATE*RATE].reshape(-1, RATE), axis=1)
    width = radius * MS
    peaks = np.flatnonzero(rms == ndimage.maximum_filter1d(rms, 2*width+1))
    peaks = peaks[(peaks >= RATE+width) & (peaks < len(x)-width)]
    floor = noise[(peaks-13)//RATE-1]
    peaks = peaks[(floor > 0) & (rms[peaks] >= ratio*floor)]
    return peaks[np.r_[True, np.diff(peaks) > width]].tolist() if len(peaks) else []


def screened(x, peaks):
    t = np.asarray(peaks, dtype=int)
    samples = x[t[:, None]+np.arange(-80, 176)]
    psd = np.abs(np.fft.rfft(samples, axis=1))**2
    return t[psd[:, 20:50].sum(1) > 10**.2*psd[:, 50:100].sum(1)].tolist()


# Entries in a path are triples of absolute arrival ticks, in recorder order.
BOTTOM = (221, 200, 207)
BUOY = (202, 133, 148)
TOL = 2*MS
LAG = 250*MS


def window(seq, left, right):
    return seq[bisect_left(seq, left):bisect_right(seq, right)]


def triples(channels, limits):
    ref, second, third = channels
    u, v, w = [n*MS for n in limits]
    for t in ref:
        for x in window(second, t-u, t+u):
            for y in window(third, max(t-v, x-w), min(t+v, x+w)):
                yield t, x, y


def offset(p):
    return p[1]-p[0], p[2]-p[0]


def distance(p, q):
    a, b = offset(p)
    c, d = offset(q)
    return max(abs(a-c), abs(b-d))


def paths(channels, limits, count, tol=TOL):
    """Match by delay only. Index the previous two seconds in delay bins."""
    bins = defaultdict(list)
    first, prev, origin = {}, {}, {}
    ends, claims, disputed = {}, {}, {}
    for p in triples(channels, limits):
        count["triples"] += 1
        a, b = (x//tol for x in offset(p))
        last = None
        for i in (a-1, a, a+1):
            for j in (b-1, b, b+1):
                for q in reversed(bins.get((i, j), ())):
                    if p[0]-q[0] > 2*RATE:
                        break
                    if 0 < p[0]-q[0] and distance(p, q) <= tol:
                        first.setdefault(q, p)
                        if last is None or q[0] > last[0]:
                            last = q
        bins[a, b].append(p)
        if last is None or first[last] != p:
            origin[p] = p
            continue
        prev[p] = last
        origin[p] = origin[last]
        if last not in prev or prev[last] not in prev:
            continue
        history = (prev[prev[last]], prev[last], last, p)
        ends[p] = history
        # A competing four-mark path vetoes a peak only once it is known.
        for q in history:
            for k, t in enumerate(q):
                key = k, t
                if claims.setdefault(key, q) != q:
                    disputed.setdefault(key, p[0])
    count["four"] = len(ends)
    return ends, first, origin, disputed


def unclear(history, disputed, now):
    return any(disputed.get((k, t), now+1) <= now for p in history for k, t in enumerate(p))


def gaps(history):
    return [q[0]-p[0] for p, q in pairwise(history)]


def steady(history):
    g = gaps(history)
    m = median(g)
    return min(g) >= 350*MS and max(g) <= 1500*MS and max(abs(x-m) for x in g)*20 <= 3*m


def overlaps(a, b):
    return any(set(i) & set(j) for i, j in zip(zip(*a), zip(*b)))


def copy(a, b):
    # Three repeated lags could reflect the same train on another path.
    lags = sorted(p[0]-q[0] for p in a for q in b)
    return any(v-u <= 8*MS for u, v in zip(lags, lags[2:]))


def shape(x, p, q):
    """Median absolute normalized waveform match over the three sensors."""
    scores = []
    for y, t, u in zip(x, p, q):
        ref = y[t-30:t+30].astype(float)
        test = y[u-50:u+50].astype(float)
        ref -= ref.mean()
        windows = np.lib.stride_tricks.sliding_window_view(test, 60)
        norms = np.linalg.norm(windows-windows.mean(1, keepdims=True), axis=1)
        scores.append(max(abs(windows@ref)/np.maximum(norms*np.linalg.norm(ref), 1e-30)))
    return median(scores)


@dataclass
class Call:
    file: str
    a: tuple
    b: tuple
    roots: tuple
    result: str
    target: tuple | None
    clean: bool = False
    hidden: tuple = ()

    @property
    def day(self):
        return self.file[:10]

    @property
    def issue(self):
        return self.a[-1][0]+LAG

    def forecasts(self):
        a, b = gaps(self.a), gaps(self.b)
        floor = self.issue-self.b[-1][0]
        shared = (median(b)+median(a[:-1]))/2
        return [max(floor, t) for t in (b[-1], a[-1], median(b), shared, a[-2])]

    def links(self):
        a, b = self.a, self.b
        seq = [b[-2], a[-2], b[-1], a[-1]]
        if self.target:
            seq.append(self.target)
        return [[v-u for u, v in zip(p, q)] for p, q in pairwise(seq)]

    def split(self):
        # If one subsonic source made both clicks, all direct gaps for
        # emission gap T lie in (1 +/- v/c)T. Allow 10 ms error per gap.
        return any((max(g)-10*MS)*1385 > (min(g)+10*MS)*1415
                   for g in self.links()[:3])

    def stable(self, delta=10*MS):
        """Winner unchanged under independent timing errors, fixing the assignment."""
        winners = set()
        for u, v, b, a, r in zip(self.b[-2], self.a[-2], self.b[-1], self.a[-1], self.target):
            own, wait = 2*b-u, a+b-v
            if (min(v-u, b-v, a-b, r-a) <= 2*delta or b+2*RATE-r < 2*delta
                    or min(r-a, b-v) <= LAG+2*delta or own-a <= LAG+4*delta
                    or abs(wait-own) <= 4*delta or abs(2*r-wait-own) <= 8*delta):
                return False
            winners.add(abs(own-r) < abs(wait-r))
        return len(winners) == 1

    def observed(self):
        return self.target[0]-self.b[-1][0]


def prefixes(ends, disputed, length, count, allow_copy=False):
    """Each B anchor gets at most one issue. Never inspect a successor here."""
    usable = []
    for p, h in ends.items():
        if unclear(h, disputed, p[0]):
            count["conflict"] += 1
        elif not steady(h):
            count["irregular"] += 1
        else:
            usable.append(h)
    count["regular"] = len(usable)
    starts = [h[-1][0] for h in usable]
    for b in usable:
        t = b[-1][0]
        if t+2*RATE+LAG >= length:
            count["edge"] += 1
            continue
        reason = "no alternating A"
        for a in usable[bisect_right(starts, t):bisect_right(starts, t+1500*MS)]:
            now = a[-1][0]
            if not (b[-2][0] < a[-2][0] < t):
                continue
            if (unclear(b, disputed, now) or overlaps(a, b)
                    or min(distance(p, q) for p in a for q in b) < 20*MS):
                reason = "source"
                continue
            if not allow_copy and copy(a, b):
                reason = "copy"
                continue
            if now+LAG >= t+min(gaps(b)[-1], gaps(a)[-1]):
                reason = "due"
                continue
            count["prefix"] += 1
            yield a, b
            break
        else:
            count[reason] += 1


def follow(file, index, length, count, allow_copy=False):
    ends, first, origin, disputed = index
    calls = []
    for a, b in prefixes(ends, disputed, length, count, allow_copy):
        q = first.get(b[-1])
        if q is None:
            result = "missing"
        elif q[0] <= a[-1][0]+LAG:
            result = "early"
        elif (q not in ends or ends[q][-2] != b[-1] or overlaps(a, [q])
              or unclear(b+(q,), disputed, q[0])):
            result = "disputed"
        else:
            result = "scored"
        count[result] += 1
        calls.append(Call(file, a, b, (origin[a[-1]], origin[b[-1]]), result, q))
    return calls


def hidden(x, peaks, call, shift):
    """Competing intermediate peak. Shift the expected second arrival for decoys."""
    p = call.b[-1]
    dx, dy = offset(p)
    for t in window(peaks[0], p[0]+50*MS, call.target[0]-50*MS):
        for u in window(peaks[1], t+dx+shift-MS, t+dx+shift+MS):
            for v in window(peaks[2], t+dy-MS, t+dy+MS):
                if shape(x, p, (t, u, v)) >= .70:
                    return t
    return 0


def challenge(x, calls):
    if not calls:
        return
    peaks = [maxima(y, 3, 2.3) for y in x]
    for c in calls:
        c.clean = (all(sum(shape(x, p, q) >= .70 for p, q in pairwise(h)) >= 2
                       for h in (c.a, c.b)) and shape(x, c.b[-1], c.target) >= .70)
        c.hidden = tuple(hidden(x, peaks, c, k*MS) for k in (0, -20, 20))


def table(calls):
    f = np.array([c.forecasts() for c in calls], float)
    y = np.array([c.observed() for c in calls], float)
    return f, y, abs(f-y[:, None])/MS


def summary(label, calls):
    if not calls:
        print(label, "n=0")
        return
    f, y, err = table(calls)
    gain = err[:, 0]-err[:, 1]
    groups = sorted({c.day for c in calls})
    days = [[i for i, c in enumerate(calls) if c.day == d] for d in groups]
    avg = np.mean([err[ix].mean(0) for ix in days], axis=0)
    print(label, len(calls), "dates", len(days), "W/T/L", sum(gain > 0),
          sum(gain == 0), sum(gain < 0), "MAE", *(f"{v:.4f}" for v in avg),
          "saving", f"{avg[0]-avg[1]:.4f}")


def uncertainty(calls):
    """Equal dates. Preserve the full order of each minute up to rotation."""
    if not calls:
        return
    f, y, err = table(calls)
    rand = np.random.default_rng(411)
    change = err[:, 0]-err[:, 1]
    days = []
    null = np.zeros(999)
    mixed = 0
    for d in sorted({c.day for c in calls}):
        day = [i for i, c in enumerate(calls) if c.day == d]
        idx = defaultdict(list)
        for i in sorted(day, key=lambda j: (calls[j].file, calls[j].issue)):
            idx[calls[i].file, calls[i].a[-1][0]//(60*RATE)].append(i)
        days.append(change[day].mean())
        for rows in idx.values():
            lag = f[rows, 1]
            mixed += int(np.ptp(lag) > 0)
            offsets = rand.integers(len(rows), size=(999, 1))
            pred = lag[(np.arange(len(rows))-offsets) % len(rows)]
            floor = [calls[i].issue-calls[i].b[-1][0] for i in rows]
            errors = abs(np.maximum(pred, floor)-y[rows])/MS
            null += (err[rows, 0]-errors).sum(1)/len(day)
    m = np.mean(days)
    null /= len(days)
    print("rotation mixed minutes, mean saving, tail /1000", mixed,
          round(null.mean(), 4), 1+sum(null >= m-1e-10))
    if len(days) > 1:
        boot = np.random.default_rng(411).choice(days, (10000, len(days))).mean(1)
        leave = (sum(days)-np.array(days))/(len(days)-1)
        print("bootstrap, leave one date", np.round(np.percentile(boot, [2.5, 97.5]), 4),
              np.round([min(leave), max(leave)], 4))
    # Convex error is piecewise linear. Check both ends and all its kinks.
    slopes = f[:, 1]-f[:, 0]
    ratios = (y-f[:, 0])[slopes != 0]/slopes[slopes != 0]
    counts = Counter(c.day for c in calls)
    weights = np.array([1/counts[c.day] for c in calls])/len(days)
    m_from_own = err[:, 0]@weights

    def saving(w):
        return m_from_own - (abs(y-f[:, 0]-w*slopes)@weights)/MS

    best = max([0., 1., *ratios[(ratios > 0) & (ratios < 1)]], key=saving)
    print("best hindsight weight and saving", round(best, 6), round(saving(best), 6))
    # Removing a single path can remove its date. Renormalize both levels.
    impacts = []
    for key in {(c.file, root) for c in calls for root in c.roots}:
        retained = defaultdict(list)
        for c, g in zip(calls, change):
            if key[0] != c.file or key[1] not in c.roots:
                retained[c.day].append(g)
        if retained:
            impacts.append(np.mean([np.mean(row) for row in retained.values()]))
    if impacts:
        print("leave one path", round(min(impacts), 4), round(max(impacts), 4))


def report(label, calls):
    summary(label, calls)
    if not calls:
        return
    uncertainty(calls)
    print("distinct paths, pairs", len({(c.file, r) for c in calls for r in c.roots}),
          len({(c.file, frozenset(c.roots)) for c in calls}))
    print("hidden, -20, +20", [sum(bool(c.hidden[j]) for c in calls) for j in range(3)])
    print("links, reversed, near, ordered")
    for k in range(4):
        gaps_min = [min(c.links()[k]) for c in calls]
        print(k, sum(t < -10*MS for t in gaps_min), sum(abs(t) <= 10*MS for t in gaps_min),
              sum(t > 10*MS for t in gaps_min))
    end = defaultdict(int)
    disjoint = []
    for c in calls:
        if min(c.a[0][0], c.b[0][0]) > end[c.file]:
            disjoint.append(c)
            end[c.file] = c.target[0]
    summary("disjoint", disjoint)
    summary("stable within 10 ms", [c for c in calls if c.stable()])
    pairs = {}
    for c in sorted(calls, key=lambda v: (v.file, v.issue)):
        pairs.setdefault((c.file, frozenset(c.roots)), c)
    summary("first per pair", list(pairs.values()))

    def supported(c):
        return (c.clean and not c.hidden[0] and min(map(min, c.links())) > 10*MS
                and min(c.target) > c.issue)

    for name, check in [
        ("ordered", lambda c: min(map(min, c.links())) > 10*MS),
        ("both waits in order", lambda c: min(map(min, c.links()[1::2])) > 10*MS),
        ("all ahead", lambda c: min(c.target) > c.issue),
        ("similar clocks", lambda c: 10*abs(gaps(c.a)[-1]-gaps(c.b)[-1]) <= median(gaps(c.b))),
        ("clean", lambda c: c.clean),
        ("no hidden", lambda c: not c.hidden[0]),
        ("not doubled", lambda c: abs(5*c.observed()-10*median(gaps(c.b))) > median(gaps(c.b))),
        ("clean ordered", supported),
    ]:
        summary(name, [c for c in calls if check(c)])
    if calls[0].file != CLIP:
        summary("one-source speed excluded", [c for c in calls if c.split()])
        summary("clean ordered split", [c for c in calls if supported(c) and c.split()])


def details(c):
    # First-sensor histories plus the other two arrival times at each turn.
    def values(seq):
        return ",".join(map(str, seq))
    tail = c.target if c.target else ()
    print("case", c.file, c.result, values(c.roots[0]), values(c.roots[1]),
          *(values(p) for p in c.a+c.b), values(tail) or "-", int(c.clean),
          values(c.hidden) or "-", sep="\t")


def species(root, hashes, history, calls):
    for name in MARKS:
        verify(root/name, hashes)
        with (root/name).open(encoding="utf-8-sig") as src:
            boxes = [(float(r["onset"])*RATE-2*MS, float(r["offset"])*RATE+2*MS)
                     for r in csv.DictReader(src) if r["species"] == "sperm whale"]
        def hit(t):
            return any(a <= t <= b for a, b in boxes)
        print(name, "boxes, end hits, ends, full histories", len(boxes),
              sum(hit(h[-1][0]) for h in history), len(history),
              sum(all(hit(p[0]) for p in h) for h in history))
        marked = [c for c in calls if all(hit(p[0]) for p in c.a+c.b+(c.target,))]
        summary("all nine marked", marked)
        summary("marked and stable", [c for c in marked if c.stable()])


def study(root, hashes, file, verbose):
    verify(root/file, hashes)
    x = pressure(root/file)
    channels = [screened(y, maxima(y)) for y in x]
    n = x.shape[1]
    limits = BUOY if file == CLIP else BOTTOM
    count, decoy = Counter(), Counter()
    index = paths(channels, limits, count)
    calls = follow(file, index, n, count)
    copies = follow(file, index, n, Counter(), allow_copy=True)
    scored = [c for c in calls if c.result == "scored"]
    challenge(x, scored)
    print(file, "peaks", *(len(z) for z in channels), dict(count))
    if verbose:
        for c in calls:
            details(c)
    if file == CLIP:
        ends, _, _, disputed = index
        usable = [h for p, h in ends.items() if not unclear(h, disputed, p[0]) and steady(h)]
        species(root, hashes, usable, scored)
    del index, x
    shifted = channels[:2]+[[k+3719*MS for k in channels[2] if k+3719*MS < n]]
    follow(file, paths(shifted, limits, decoy), n, decoy)
    print("displaced regular, prefix, scored", *(decoy[k] for k in ("regular", "prefix", "scored")))
    summary("file", scored)
    return calls, [c for c in copies if c.result == "scored"]


def run(root, files, hashes, label, verbose):
    cases, loose = [], []
    for file in files:
        a, b = study(root, hashes, file, verbose)
        cases.extend(a)
        loose.extend(b)
    scored = [c for c in cases if c.result == "scored"]
    by_day = Counter(c.day for c in scored)
    for d in sorted({c.day for c in cases}):
        summary(d, [c for c in scored if c.day == d])
    print("days with >=10 scores", sum(n >= 10 for n in by_day.values()))
    report(label, scored)
    summary("allow copies", loose)
    # Reverse triangle inequality, without treating missing recordings as silence.
    bounds = defaultdict(list)
    for c in cases:
        own, wait = c.forecasts()[:2]
        if c.result == "scored":
            gain = abs(c.observed()-own)-abs(c.observed()-wait)
            bounds[c.day].append([gain, gain])
        elif c.result != "early":
            bounds[c.day].append([-abs(own-wait), abs(own-wait)])
    if bounds:
        ends = np.mean([np.mean(v, axis=0) for v in bounds.values()], axis=0)/MS
        print("all unresolved, dates, gain bounds", len(bounds), np.round(ends, 4))


def screen(root, hashes):
    """Recount the settings tried on development histories without scoring."""
    for name in (*DEVELOP, CHECK, CLIP):
        verify(root/name, hashes)
        x = pressure(root/name)
        limits = BUOY if name == CLIP else BOTTOM
        print(name, "radius / gate / tolerance (ms) / regular / prefixes / end hits")
        boxes = []
        if name == CLIP:
            verify(root/MARKS[0], hashes)
            with (root/MARKS[0]).open(encoding="utf-8-sig") as src:
                boxes = [(float(r["onset"])*RATE-100, float(r["offset"])*RATE+100)
                         for r in csv.DictReader(src) if r["species"] == "sperm whale"]
        for radius in (10, 20):
            wide = [maxima(y, radius) for y in x]
            narrow = [screened(y, p) for y, p in zip(x, wide)]
            for gate, channels in enumerate((wide, narrow)):
                for tol in (2, 1):
                    count = Counter()
                    ends, _, _, banned = paths(channels, limits, count, tol*MS)
                    # Original pilot did not reserve a follow-up margin at the end.
                    n = sum(1 for _ in prefixes(ends, banned, x.shape[1]+3*RATE, count))
                    tagged = sum(any(a <= p[0] <= b for a, b in boxes)
                                 for p, h in ends.items()
                                 if steady(h) and not unclear(h, banned, p[0]))
                    print(radius, gate, tol, count["regular"], n, tagged if boxes else "-")
        del x


def self_test():
    # A ends at 4.55 s. B was last seen at 4.11. Its last gap was 800 ms.
    for t, expected in [(4970, "scored"), (4910, "scored"), (4730, "early"), (None, "missing")]:
        a, b = (2000, 2840, 3690, 4550), [1700, 2510, 3310, 4110]
        if t:
            b.append(t)
        peaks = [sorted([(x+u)*MS for x in a]+[(z+v)*MS for z in b])
                 for u, v in [(0, 0), (-110, 135), (-95, 150)]]
        count = Counter()
        c, *reverse = follow("toy", paths(peaks, BOTTOM, count), 10*RATE, count)
        assert [r.result for r in reverse] == (["missing"] if expected == "scored" else [])
        assert c.result == expected and c.issue == 4800*MS
        assert c.forecasts()[:2] == [800*MS, 860*MS]
        assert c.split()
        if t:
            assert c.observed() == (t-4110)*MS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    choices = ("development", "transfer", "survey", "screen", "all")
    parser.add_argument("--phase", choices=choices, default="all")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    self_test()
    hashes = {name: h for h, name in (line.split() for line in
              Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
    if args.phase == "screen":
        return screen(args.root, hashes)
    print("MAE in ms, B last / repeated wait / B median / shared / A previous")
    if args.phase in ("all", "development"):
        run(args.root, DEVELOP, hashes, "development", args.details)
        run(args.root, [CHECK], hashes, "bottom check", args.details)
        run(args.root, [CLIP], hashes, "buoy check", args.details)
    if args.phase in ("all", "transfer"):
        run(args.root, transfer(), hashes, "transfer", args.details)
    if args.phase in ("all", "survey"):
        run(args.root, survey(), hashes, "survey", args.details)


if __name__ == "__main__":
    main()
