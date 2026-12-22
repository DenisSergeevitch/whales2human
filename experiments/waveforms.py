"""Q17–20. Fixed-rule S07 recording audit. No downloads or per-clip fitting."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256, blake2b
from pathlib import Path
import wave

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt

DIGEST = "de394d8e50f0e8d006387ed01a199932bff9f4c4e6337b57e891d2c211eac71d"


def read(path):
    with wave.open(str(path)) as f:
        assert f.getsampwidth() == 2 and f.getnchannels() in (1, 2)
        x = np.frombuffer(f.readframes(f.getnframes()), "<i2")
        return f.getframerate(), x.reshape(-1, f.getnchannels())


def inventory(folder):
    files = {i: folder / f"{i}.wav" for i in range(1, 1502)}
    digest = sha256()
    for path in files.values():
        digest.update(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n".encode())
    if digest.hexdigest() != DIGEST:
        raise ValueError("S07 WAV set differs from the pinned release")
    return files


def anchors(x, r):
    """Strict local absolute maxima on channel 1 over +/-r samples."""
    a = np.abs(x[:, 0].astype(np.int32))

    def left(z):
        return maximum_filter1d(z, r, origin=(r-1)//2)

    return np.flatnonzero((a[1:-1] > left(a)[0:-2]) &
                          (a[1:-1] > left(a[::-1])[0:-2][::-1])) + 1


def common(x, y, i, j, width):
    """Return maximal exact multichannel run surrounding an anchor."""
    n = min(i, j)
    m = min(len(x)-i, len(y)-j)
    neq = np.any(x[i-n:i+m] != y[j-n:j+m], axis=1)
    pre = np.flatnonzero(neq[:n])
    post = np.flatnonzero(neq[n:])
    left = n-1-pre[-1] if pre.size else n
    right = post[0] if post.size else m
    if left + right >= width and len(np.unique(x[i-left:i+right, 0])) >= 16:
        return int(i-left), int(j-left), int(left+right)


def overlap(files, details, groups_only=False):
    """Digest keys propose offsets. Byte-equivalent samples decide each link."""
    seen = defaultdict(list)
    links, reversed_links = {}, {}
    for k, path in files.items():
        rate, x = read(path)
        radius = int(np.ceil(rate / 1000))
        pending = []
        for i in anchors(x, radius):
            if i < radius or i+radius >= len(x):
                continue
            raw = x[i-radius:i+radius+1]
            for flip, results in ((False, links), (True, reversed_links)):
                key = blake2b((raw[::-1] if flip else raw).tobytes(),
                              digest_size=16).digest()
                if not flip:
                    pending.append((key, (k, int(i))))
                for other, j in seen.get(key, ()):
                    pair = (other, k)
                    if pair in results:
                        continue
                    sr, y = read(files[other])
                    if sr != rate or x.shape[1] != y.shape[1]:
                        continue
                    if flip:
                        run = common(y, x[::-1], j, len(x)-1-i, rate//20)
                    else:
                        run = common(y, x, j, i, rate//20)
                    if run is not None:
                        results[pair] = (rate, *run)
        for key, value in pending:
            seen[key].append(value)
    groups = {i: i for i in files}
    for a, b in links:
        old, new = max(groups[a], groups[b]), min(groups[a], groups[b])
        groups = {i: new if g == old else g for i, g in groups.items()}
    if groups_only:
        print("filename,component_min_id")
        for i, group in groups.items():
            print(f"{i}.wav,{group}")
        return
    sizes = [n for n in Counter(groups.values()).values() if n > 1]
    kept = [i for i in files if i == groups[i] and groups[i] != groups[1301]]
    print("Q17", len(files), "links", len(links), "reversed", len(reversed_links),
          "files linked", sum(sizes), "components", sorted(Counter(sizes).items()),
          "expected split components", sum(1-2.**(1-n) for n in sizes),
          "retained", len(kept), flush=True)
    for label, pairs in (("direct", links), ("reverse", reversed_links)):
        for pair, data in list(pairs.items())[:None if details else 3]:
            print(label, pair, "Hz frame1 frame2 length", *data)
    describe_links(files, links)
    return kept


def describe_links(files, links):
    """Post hoc: do overlaps span detected peaks or just common backgrounds?"""
    degree = Counter(i for pair in links for i in pair)
    intervals, formats, pulse_times, shared = [], Counter(), {}, Counter()
    files_with_events = set()
    edge = 0
    for (i, j), (rate, a, b, n) in links.items():
        for k in (i, j):
            if k not in pulse_times:
                _, x = read(files[k])
                sos = butter(3, [2000, 18000], fs=rate, btype="bandpass", output="sos")
                times = {t for t, _, _ in detect(sosfilt(sos, x[:, 0]), rate)}
                pulse_times[k] = len(x), x.shape[1], times
        len1, ch, t1 = pulse_times[i]
        len2, _, t2 = pulse_times[j]
        intervals.append(n/rate)
        formats[(rate, ch)] += 1
        edge += int(min(a, b) == 0 and (a+n == len1 or b+n == len2))
        # Identical peak sample, with 70 ms for noise history and 10 ms follow-up.
        hits = sum(t-a+b in t2 and a+.070*rate <= t < a+n-.010*rate for t in t1)
        shared[min(hits, 3)] += 1
        if hits >= 3:
            files_with_events.update((i, j))
    if intervals:
        print("link seconds min/median/max", show(np.quantile(intervals, [0, .5, 1])),
              "at edges", edge, "formats", sorted(formats.items()))
        print("shared peaks 0/1/2/3+", sorted(shared.items()), "files with 3+", len(files_with_events))
    for p in (.5, .8):
        print("train probability", p, "held-out file overlaps training",
              round(sum(1-(1-p)**d for d in degree.values())/len(files), 6))


@dataclass(frozen=True)
class Pulse:
    frame: int
    level: float
    noise: float
    lag: int | None


def detect(x, rate):
    """Frames aligned to start of file, refractory measured from peak."""
    cuts = np.arange(len(x)*1000//rate + 1) * rate // 1000
    peaks = np.maximum.reduceat(np.abs(x[:cuts[-1]]), cuts[:-1])
    noise = np.median(np.lib.stride_tricks.sliding_window_view(peaks, 60), axis=1)
    triggers = np.flatnonzero((peaks[60:-2] >= 4*noise[:-3]) & (noise[:-3] > 0)) + 60
    last = -rate
    for t in triggers:
        i = int(cuts[t] + np.argmax(np.abs(x[cuts[t]:cuts[t+3]])))
        if (i-last)*1000 >= 20*rate:
            yield i, float(abs(x[i])), float(noise[t-60])
            last = i


def scores(a, b, i, j, half, search):
    """Cosine similarity of pulse with every offset in the search interval."""
    if min(i-half, j-half-search) < 0 or max(i+half, j+half+search) > len(b):
        return None
    u, v = a[i-half:i+half], b[j-half-search:j+half+search]
    energy = np.r_[0., np.cumsum(v*v)]
    norm = np.sqrt((u@u)*(energy[len(u):] - energy[:-len(u)]))
    if np.min(norm) <= 0:
        return None
    return np.abs(np.correlate(v, u))/norm


def delay(high, i, rate, shift=0):
    limit = round(.0015*rate)
    rho = scores(high[:, 0], high[:, 1], i, i+shift, round(.002*rate), limit)
    if rho is None:
        return None
    j = int(np.argmax(rho))
    alt = np.abs(np.arange(len(rho))-j) * 10000 >= rate
    if j in (0, len(rho)-1) or rho[j] < .45 or rho[j] - max(rho[alt]) < .05:
        return None
    return j-limit


def measure(x, rate, counters=None):
    def band(a, b):
        return sosfilt(butter(3, [a, b], fs=rate, btype="bandpass", output="sos"),
                       x, axis=0)

    stereo = x.shape[1] == 2
    broad = band(2000, 18000)
    high = band(9000, 17000) if stereo else None
    low = band(3000, 8000)[:, 0] if stereo else None
    events = []
    for i, level, noise in detect(broad[:, 0], rate):
        lag = delay(high, i, rate) if stereo else None
        events.append(Pulse(i, level, noise, lag))
        if stereo and counters is not None and i + .014*rate <= len(x):
            counters["stereo trials"] += 1
            counters["resolved"] += lag is not None
            counters["offset resolved"] += delay(high, i, rate, round(.010*rate)) is not None
    return events, low


def compatible(a, b, rate):
    return abs(a.lag-b.lag)*100000 <= 6*rate


def distinct(a, b, rate):
    return abs(a.lag-b.lag)*5000 >= rate


def q18(resolved, low, rate):
    """Retrospective source-proxy choice, never a behavioral forecast."""
    if len(resolved) < 3:
        return "under three", None
    a, b, c = resolved[:3]
    if (c.frame-a.frame)*5 > 4*rate:
        return "too late", None
    agree = [compatible(a, t, rate) for t in (b, c)]
    if sum(agree) != 1 or not distinct(a, (b, c)[agree.index(False)], rate):
        return "no contrast", None
    pos, neg = (b, c) if agree[0] else (c, b)

    def compare(t, shift):
        d = scores(low, low, a.frame-shift, t.frame-shift,
                   round(.002*rate), round(.00025*rate))
        return None if d is None else max(d)

    def win(p, n):
        return .5 if p == n else float(p > n)

    shape = [compare(t, shift) for shift in (0, round(.010*rate)) for t in (pos, neg)]
    if None in shape:
        return "missing window", None
    levels = [-abs(np.log(t.level/a.level)) for t in (pos, neg)]
    wins = [win(*shape[:2]), float(agree[0]), win(*levels), win(*shape[2:])]
    return "scored", (wins, [a.frame, pos.frame, neg.frame], [a.lag, pos.lag, neg.lag], shape)


def regular(a, b, c, rate, lo, hi):
    x, y = b.frame-a.frame, c.frame-b.frame
    return (lo*rate <= 1000*min(x, y) and 1000*max(x, y) <= hi*rate
            and 2*max(x, y) <= 3*min(x, y))


def q19(events, rate, length):
    if len(events) < 3:
        return "under three", None
    a, b, c = events[:3]
    if not regular(a, b, c, rate, 40, 300):
        return "pace", None
    if 1000*(length-c.frame) < 360*rate:
        return "coverage", None
    y = any(20*rate <= 1000*(t.frame-c.frame) <= 350*rate for t in events[3:])
    match = [b.frame-a.frame, c.frame-b.frame, c.level/c.noise]
    trend = [c.level/np.sqrt(a.level*b.level), b.level/a.level]
    return "eligible", (match, trend, int(y), c.frame)


def q20(events, resolved, rate, length, counts):
    for i in range(2, len(resolved)):
        a, b, c = resolved[i-2:i+1]
        if regular(a, b, c, rate, 60, 350) and all(
                compatible(u, v, rate) for u, v in [(a, b), (a, c), (b, c)]):
            break
    else:
        return "no stable triple", None
    period = (c.frame-a.frame)/2
    future = [t for t in events if t.frame > c.frame]
    early = [t for t in future if t.frame-c.frame < .8*period]
    first = next((t for t in early if t.lag is not None), None)
    if first is None and early:
        return "unresolved entry", None
    if first and not all(distinct(first, prev, rate) for prev in (a, b, c)):
        return "other entry", None
    decision = first.frame+.010*rate if first else c.frame+.010*rate
    if first and decision >= c.frame+period:
        return "late decision", None
    # The placebo stratum is selected retrospectively through .8 P.
    # Only the exposed case is a live decision on the intervening pulse.
    kind = "off-path" if first else "placebo"
    if length-c.frame < 2*period+.010*rate:
        return kind+" coverage", None
    counts[kind+" unresolved pre-entry"] += int(bool(first and early[0] != first))
    target = next((t for t in future if t.frame > decision and t.lag is not None
                   and t.frame-c.frame <= 2*period
                   and all(compatible(t, prev, rate) for prev in (a, b, c))), None)
    if not target:
        return kind+" no return", None
    y = target.frame-c.frame
    errors = [abs(y-p)*1000/rate for p in (period, c.frame-b.frame, 1.1*period)]
    return kind, (errors, [a.frame, b.frame, c.frame, first.frame if first else 0, target.frame],
                  y > .8*period+.010*rate, first.frame if first else c.frame)


def paired(rows, index):
    """Return matched fades (or earlier drops) and controls, with replacement."""
    fades = [i for i, (_, tr, _, _, _) in rows.items() if tr[index] <= .50]
    stable = [i for i, (_, tr, _, _, _) in rows.items() if .8 <= tr[index] <= 1.25]
    pairs = []
    for i in fades:
        choices = []
        for j in stable:
            if rows[i][4] != rows[j][4]:
                continue
            a, b, snr = np.log(np.divide(rows[i][0], rows[j][0]))
            if max(abs(a), abs(b)) <= np.log(1.25) and abs(snr)*20 <= 3*np.log(10):
                choices.append((a*a+b*b+snr*snr, j))
        if choices:
            pairs.append((i, min(choices)[1]))
    return pairs, fades, stable


def show(v):
    return np.round(v, 5).tolist()


def mean(y):
    return np.mean(y, axis=0) if len(y) else float("nan")


def summarize(rows, details):
    scores, eligible, returns = rows
    hits = [v[0] for v in scores.values()]
    print("Q18 shape/early/level/shift", len(hits), show(mean(hits)))
    if details:
        for i, (wins, frames, lags, corr) in scores.items():
            print("choice", i, wins, frames, lags, show(corr))
    stats = {}
    if hits:
        stats["choice"] = mean(hits)[0] - max(mean(hits)[1:])
    for index, name in enumerate(("fade", "earlier drop")):
        pairs, fades, stable = paired(eligible, index)
        y = {i: v[2] for i, v in eligible.items()}
        n = len(pairs)
        print("Q19", name, "all", len(fades), len(stable), "raw rates",
              show([mean([y[i] for i in ids]) for ids in [fades, stable]]),
              "paired", n, "controls", len(set(j for i, j in pairs)),
              "outcomes", sorted(Counter((y[i], y[j]) for i, j in pairs).items()))
        if n:
            yf, yc = np.array([[y[i], y[j]] for i, j in pairs]).T
            print("continuation rates", show([mean(yf), mean(yc)]),
                  "Brier base, fade", show([mean((yf-.75)**2), .25]))
            stats[name] = mean(yc-yf)
        if details:
            for i, j in pairs:
                print("pair", name, i, j, y[i], y[j], eligible[i][3], eligible[j][3])
    for kind in ("off-path", "placebo"):
        cases = [(i, v) for i, (q, v) in returns.items() if q == kind]
        errs = [v[0] for i, v in cases]
        common_start = [v[0] for i, v in cases if v[2]]
        print("Q20 period/last/delay", kind, len(errs), show(mean(errs)),
              "common start", len(common_start), show(mean(common_start)))
        if errs:
            stats[kind] = mean(errs)[0] - mean(errs)[2]
        if details:
            for i, v in cases:
                print("return", kind, i, v[1], show(v[0]), v[2])
    return stats


def perturb(rows, formats):
    # Recompute matching after dropping a group, including both event and control IDs.
    for kind, blocks in (("format", formats), ("100-ID block", {i: (i-1)//100 for i in formats})):
        bounds = defaultdict(list)
        for g in sorted(set(blocks.values())):
            rest = [{i: v for i, v in data.items() if blocks[i] != g} for data in rows]
            scores, eligible, returns = rest
            acc = [v[0] for v in scores.values()]
            if acc:
                bounds["choice"].append(mean(acc)[0] - max(mean(acc)[1:]))
            for index, name in enumerate(("fade", "earlier drop")):
                pairs, _, _ = paired(eligible, index)
                if pairs:
                    bounds[name].append(mean([eligible[j][2]-eligible[i][2] for i, j in pairs]))
            for q in ("off-path", "placebo"):
                errs = [v[0] for label, v in returns.values() if label == q]
                if errs:
                    bounds[q].append(mean(errs)[0]-mean(errs)[2])
        for q, vals in bounds.items():
            print("omit", kind, q, len(vals), show([min(vals), max(vals)]))


def sham(rows):
    """Descriptive sign disruptions. Control reuse gets a single sign."""
    scores, eligible, returns = rows
    rng = np.random.default_rng(17020)
    for label, diffs in (
        ("shape minus early", [v[0][0]-v[0][1] for v in scores.values()]),
        ("off-path delay advantage", [v[0][0]-v[0][2] for q, v in returns.values()
                                      if q == "off-path"]),
        ("matched drop", None),
        ("shape minus level", [v[0][0]-v[0][2] for v in scores.values()])
    ):
        if diffs is None:
            grouped = Counter()
            for i, j in paired(eligible, 0)[0]:
                grouped[j] += eligible[j][2] - eligible[i][2]
            diffs = list(grouped.values())
        if diffs:
            signs = rng.choice([-1, 1], size=(399, len(diffs)))
            ties_or_better = np.sum(signs @ diffs >= sum(diffs)-1e-10)
            print("sign diagnostic", label, len(diffs), "groups", ties_or_better,
                  "of 399", (ties_or_better+1)/400)


def main(files, kept, reverse, details):
    formats = {}
    scores, eligible, returns = {}, {}, {}
    counts = Counter()
    for i in kept:
        rate, x = read(files[i])
        if reverse and x.shape[1] != 2:
            continue
        if reverse:
            x = x[:, ::-1]
        fmt = formats[i] = (rate, x.shape[1])
        stereo = fmt[1] == 2
        if stereo and np.array_equal(x[:, 0], x[:, 1]):
            counts["identical channels"] += 1
        events, low = measure(x, rate, counts)
        counts["detections"] += len(events)
        resolved = [t for t in events if t.lag is not None]
        checks = []
        if stereo:
            status, row = q18(resolved, low, rate)
            counts["Q18 "+status] += 1
            if row is not None:
                scores[i] = row
            status, row = q20(events, resolved, rate, len(x), counts)
            counts["Q20 "+status] += 1
            if details:
                print("path eligibility", i, status)
            if row is not None:
                returns[i] = status, row
                checks.append(row[-1])
        status, row = q19(events, rate, len(x))
        counts["Q19 "+status] += 1
        if row is not None:
            eligible[i] = (*row, fmt)
            checks.append(row[-1])
        if details:
            print("pulse frames", i, fmt, [t.frame for t in events], [t.lag for t in events])
        if details and i in eligible:
            match, trend, y, _, _ = eligible[i]
            print("pace trial", i, show(match), show(trend), y)
        for frame in set(checks):
            short, _ = measure(x[:frame+int(.010*rate)], rate)
            assert [t for t in short if t.frame <= frame] == [t for t in events if t.frame <= frame]
            counts["prefix replay"] += 1
    print("reverse channels" if reverse else "original channels", len(formats), sorted(counts.items()))
    rows = (scores, eligible, returns)
    print("all formats")
    if scores:
        print("shape vs level", sorted(Counter((v[0][0], v[0][2])
                                                for v in scores.values()).items()))
    summarize(rows, details)
    if not reverse:
        for fmt, n in sorted(Counter(formats.values()).items()):
            print("format", fmt, n)
            summarize([{i: v for i, v in data.items() if formats[i] == fmt} for data in rows],
                      False)
        sham(rows)
        perturb(rows, formats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_dir", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--details", action="store_true", help="show all links and pulse decisions")
    mode.add_argument("--groups", action="store_true", help="print filename-to-component CSV only")
    args = p.parse_args()
    files = inventory(args.input_dir/"S07")
    keep = overlap(files, args.details, args.groups)
    if not args.groups:
        main(files, keep, False, args.details)
        main(files, keep, True, args.details)
