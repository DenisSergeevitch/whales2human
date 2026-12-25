"""T03. Look for same-train clicks after the annotated end of WhAM codas.

Implements blind-endings-plan.md. Reads the 1,501 S07 WAVs under DATA/S07.
No network requests and no exported audio.
"""
import argparse
import importlib.util
from collections import defaultdict
from math import ceil
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt


def sibling(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


closing = sibling("closing")
window_check = sibling("window_check")

ANCHOR = 0.002
WINDOW = (0.030, 0.400)
THRESHOLDS = (0.60, 0.70, 0.80)


class Clip:
    def __init__(self, number, fmt, x, rate):
        self.number, self.fmt, self.rate = number, fmt, rate
        sos = butter(4, [2000, 20000], btype="band", fs=rate, output="sos")
        self.y = sosfiltfilt(sos, x.astype(float), axis=0)
        mag = np.abs(self.y[:, 0])
        sigma = 1.4826 * np.median(mag)
        idx = find_peaks(mag, height=8 * sigma, distance=ceil(0.015 * rate))[0] if sigma > 0 else np.array([], int)
        self.peaks, self.amps = idx, mag[idx]
        self.duration = len(x) / rate
        self.half = round(0.001 * rate)
        self.coda = self.anchor()

    def times(self, idx):
        return idx / self.rate

    def anchor(self):
        t = self.times(self.peaks)
        found = []
        for target in (0.5, self.duration - 0.5):
            near = np.flatnonzero(np.abs(t - target) <= ANCHOR + 1e-12)
            if not len(near):
                return None
            found.append(near[np.argmax(self.amps[near])])
        first, last = found
        if last <= first:
            return None
        floor = 0.25 * min(self.amps[first], self.amps[last])
        inside = np.arange(first, last + 1)
        return inside[self.amps[inside] >= floor]

    def snippet(self, i, channel=0):
        c = self.peaks[i]
        if c - self.half < 0 or c + self.half >= len(self.y):
            return None
        s = self.y[c - self.half : c + self.half + 1, channel]
        n = np.linalg.norm(s)
        return s / n if n > 0 else None

    def candidates(self, end, templates, reference, before=False):
        """Peaks 30-400 ms beyond `end` (or before it) resembling the templates."""
        t, t0 = self.times(self.peaks), self.times(self.peaks[end])
        if before:
            window = np.flatnonzero((t >= t0 - WINDOW[1]) & (t < t0 - WINDOW[0]))
        else:
            window = np.flatnonzero((t > t0 + WINDOW[0]) & (t <= t0 + WINDOW[1]))
        floor = 0.25 * median(self.amps[reference])
        shapes = [s for s in (self.snippet(i) for i in templates) if s is not None]
        out = []
        for i in window:
            s = self.snippet(i)
            if self.amps[i] < floor or s is None:
                continue
            scores = sorted((abs(float(s @ q)) for q in shapes), reverse=True)
            out.append((i, scores[1] if len(scores) > 1 else 0.0))
        return out

    def lag(self, i):
        c, w = self.peaks[i], 2 * self.half
        if c - 2 * w < 0 or c + 2 * w >= len(self.y):
            return None
        a = self.y[c - w : c + w + 1, 0]
        b = self.y[c - 2 * w : c + 2 * w + 1, 1]
        r = np.correlate(b, a, mode="valid")
        return (int(np.argmax(np.abs(r))) - w) / self.rate


def outcome(clip, end, threshold, need=1, stereo=False):
    """Continuation after coda click index `end` (position within clip.coda)."""
    coda = clip.coda
    found = clip.candidates(coda[end], coda[max(0, end - 4) : end + 1], coda[max(0, end - 2) : end + 1])
    kept = [i for i, score in found if score >= threshold - 1e-12]
    if stereo:
        lags = [clip.lag(i) for i in coda[max(0, end - 2) : end + 1]]
        lags = [v for v in lags if v is not None]
        if not lags:
            return None
        centre = median(lags)
        kept = [i for i in kept if (v := clip.lag(i)) is not None and abs(v - centre) <= 0.0001 + 1e-12]
    return len(kept) >= need


def decoy(clip, threshold):
    coda = clip.coda
    found = clip.candidates(coda[0], coda[:5], coda[:3], before=True)
    return any(score >= threshold - 1e-12 for _, score in found)


def w01(clips):
    """Forecasts and up to three peers within each native format, as in closing.score."""
    pairs = []
    by_format = defaultdict(list)
    for c in clips:
        gaps = list(np.diff(c.times(c.peaks[c.coda])))
        pace = closing.opening(gaps) if len(gaps) >= 8 else None
        if pace is not None:
            by_format[c.fmt].append((c, gaps, pace))
    eligible = sum(map(len, by_format.values()))
    issued = []
    for fmt, group in sorted(by_format.items()):
        for c, g, pace in group:
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= 0.100), None)
            if k is None:
                continue
            elapsed, peers = sum(g[:k]), []
            for d, h, other in group:
                if len(h) < k or max(h[7:k]) >= 0.100:
                    continue
                dt, dp = abs(sum(h[:k]) - elapsed), abs(other - pace)
                if dt <= 0.100 and dp <= 0.010:
                    peers.append((dt + 4 * dp, d))
            near = [d for _, d in sorted(peers, key=lambda p: p[0])[:3]]
            issued.append((c, len(g) - k))
            if near:
                pairs.append((c, near))
    return eligible, issued, pairs


def score(pairs, rule, label, draws=2000):
    rows = []
    for c, peers in pairs:
        own = rule(c)
        theirs = [v for v in (rule(d) for d in peers) if v is not None]
        if own is None or not theirs:
            continue
        rows.append((own, mean(theirs)))
    if not rows:
        print(f"  {label}: no scorable forecasts")
        return None
    diff = np.array([o - e for o, e in rows], float)
    boot = np.random.default_rng(107).choice(diff, size=(draws, len(diff))).mean(axis=1)
    low, high = np.percentile(boot, [2.5, 97.5])
    obs, exp = sum(o for o, _ in rows), sum(e for _, e in rows)
    print(f"  {label}: {obs}/{len(rows)} continue vs {exp:.2f} expected, "
          f"O-E {obs - exp:+.2f}, per forecast {diff.mean():+.3f} [{low:+.3f}, {high:+.3f}]")
    return len(rows), diff.mean(), low, high


def main(args):
    formats = window_check.inventory(args.data)
    groups_all, clips = {}, []
    for fmt, entries in sorted(formats.items()):
        rate = fmt[0]
        records = {i: window_check.pcm(p) for i, p in entries}
        groups, _ = window_check.components(records, rate)
        groups_all.update(groups)
        for i, x in sorted(records.items()):
            if groups[i] == i:
                clips.append(Clip(i, fmt, x, rate))
    ignore = groups_all[1301]
    clips = [c for c in clips if c.number != ignore]
    print(f"{len(clips)} representatives after dropping the 1301 group")
    qualified = [c for c in clips if c.coda is not None and len(c.coda) >= 2]
    for fmt in sorted(formats):
        n = sum(c.fmt == fmt for c in clips)
        q = sum(c.fmt == fmt for c in qualified)
        print(f"  {fmt[0]} Hz x{fmt[1]}: {q}/{n} anchored")

    print("Controls at .70")
    five = [c for c in qualified if len(c.coda) >= 5]
    recovered = sum(bool(outcome(c, len(c.coda) - 3, 0.70)) for c in five)
    decoys = sum(decoy(c, 0.70) for c in qualified)
    rec_ok = five and recovered / len(five) >= 0.80
    dec_ok = qualified and decoys / len(qualified) < 0.30
    print(f"  recovery {recovered}/{len(five)} ({recovered / max(1, len(five)):.1%}), needs >= 80%")
    print(f"  decoy {decoys}/{len(qualified)} ({decoys / max(1, len(qualified)):.1%}), needs < 30%")

    eligible, issued, pairs = w01(qualified)
    within = sum(left <= 2 for _, left in issued)
    print(f"W01 on detected clicks: {eligible} eligible, {len(issued)} forecasts, "
          f"{within} within two before the annotated end, {len(pairs)} with peers")
    for c, left in issued:
        print(f"  clip {c.number} {c.fmt[0]}x{c.fmt[1]} clicks {len(c.coda)} after trigger {left}")

    print("Primary")
    main_result = score(pairs, lambda c: outcome(c, len(c.coda) - 1, 0.70), "threshold .70")
    print("Sensitivity")
    for t in (0.60, 0.80):
        score(pairs, lambda c, t=t: outcome(c, len(c.coda) - 1, t), f"threshold {t:.2f}")
    score(pairs, lambda c: outcome(c, len(c.coda) - 1, 0.70, need=2), "two peaks")
    for fmt in sorted(formats):
        kept = [(c, [d for d in p if d.fmt != fmt]) for c, p in pairs if c.fmt != fmt]
        score([(c, p) for c, p in kept if p], lambda c: outcome(c, len(c.coda) - 1, 0.70),
              f"without {fmt[0]}x{fmt[1]}")
    stereo = [(c, [d for d in p if d.fmt[1] == 2]) for c, p in pairs if c.fmt[1] == 2]
    score([(c, p) for c, p in stereo if p], lambda c: outcome(c, len(c.coda) - 1, 0.70, stereo=True),
          "stereo, same lag")

    if len(pairs) < 20 or main_result is None or main_result[0] < 20:
        verdict = "no verdict: fewer than 20 matched forecasts"
    elif not (rec_ok and dec_ok):
        verdict = "no verdict: a control failed"
    elif main_result[1] >= 0.10 and main_result[2] > 0:
        verdict = "the cut explains W01"
    elif main_result[1] <= 0.05 and main_result[3] < 0.10:
        verdict = "annotation cut disfavoured"
    else:
        verdict = "inconclusive"
    print("Verdict:", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    main(parser.parse_args())
