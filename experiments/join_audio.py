"""T-1000. Retrospective audio checks on #914 openings and early wearer returns."""
import argparse
import hashlib
import math
import sys
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from join_pulse import MS, S, checked, read

FS = 120000
HASHES = {
    1225: "12e9a042ef3e9090b5b2f6b6dd71f2e61e9d3eef046fe4961163050faef740f4",
    1253: "e53f5686d1ee7b2743b24a1ec2eadbcaa17a4714987a917c780973dcb3787469",
    1339: "a8e0956ca9e71eb7eb386a5eb7e13f0aaa59a15c2c689dc1a7dd1dee8a519d96",
    1351: "519bfc8f8f720d06f81fefd16dbe492587fc8ab10450e3b8c4bcffb33e3fda0c",
}


def get_clip(root, number, row, digests=HASHES):
    path = root / "S07" / f"{number}.wav"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[number]:
        raise ValueError(f"Check WAV {number}")
    with wave.open(str(path)) as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (FS, 2, 2):
            raise ValueError("Expected stereo 120 kHz 16-bit PCM")
        n = f.getnframes()
        if abs(n - (float(row["Duration"]) + 1)*FS) > 2:
            raise ValueError("Unexpected crop length")
        return np.frombuffer(f.readframes(n), "<i2").reshape(-1, 2)


def clicks(row):
    gaps = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
    return float(row["TsTo"]) + np.cumsum([0] + gaps)


def snippet(audio, offset):
    i = round(FS*(.5 + offset))
    peak = i - 60 + np.abs(audio[i-60:i+61]).sum(axis=1).argmax()
    return audio[peak-60:peak+60], peak-i


def lag(x):
    """Channel 2 relative to channel 1 in microseconds, parabolic refinement."""
    c = np.correlate(x[:, 1], x[:, 0], "full")
    i = c.argmax()
    left, top, right = c[i-1:i+2]
    return (i - len(x) + 1 + .5*(right-left)/(2*top-left-right))*1e6/FS


def similarity(x, y):
    corr = sum(np.correlate(u, v, "full") for u, v in zip(x.T, y.T))
    return corr[len(x)-25:len(x)+24].max() / (np.linalg.norm(x)*np.linalg.norm(y))


def match(x, bank):
    return max(similarity(x, y) for y in bank)


def masking(z, aa, bb):
    """Post hoc. Does the usual channel relation leave energy unexplained?"""
    def fft(x):
        return np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)

    def transfer(bank):
        x, y = np.stack([fft(v) for v in bank]).transpose(2, 0, 1)
        power = (abs(x)**2).sum(axis=0)
        return (x.conj()*y).sum(axis=0) / (power + .001*power.max())

    def rms(v, h):
        x, y = fft(v).T
        return np.sqrt(np.mean(np.fft.irfft(y - h*x)**2))

    held = [transfer(aa[:i]+aa[i+1:]) for i in range(len(aa))]
    pure = [rms(u, h) for u, h in zip(aa, held)]
    print("B1 residual RMS, A min/max (PCM units)",
          np.round([rms(z, transfer(aa)), min(pure), max(pure)], 3))
    for scale in (1, .5):
        errors = [rms(u + scale*np.pad(v, ((24, 24), (0, 0)))[i:i+120], h)
                  for u, h in zip(aa, held) for v in bb for i in (0, 24, 48)]
        print("Scale", scale, "above A range", sum(x > max(pure) for x in errors),
              "/", len(errors))


def inspect(root, rows, mapping, i, j):
    a, b = (rows[n-2] for n in (i, j))
    ta, tb = clicks(a), clicks(b)
    xa, xb = (get_clip(root, mapping[n], rows[n-2]) for n in (i, j))
    shift = round((tb[0] - ta[0])*FS)
    starts = [k for k in range(shift-120, shift+121) if
              np.array_equal(xa[k:k+1000], xb[:1000])]
    if len(starts) != 1:
        raise ValueError("Cannot place crop uniquely")
    k, = starts
    shared = min(len(xa)-k, len(xb))
    if not np.array_equal(xa[k:k+shared], xb[:shared]):
        raise ValueError("Disagreement in shared samples")
    print(i, j, "clips", mapping[i], mapping[j], "offset, shared frames", k, shared)
    filt = butter(4, (2000, 45000), "bandpass", fs=FS, output="sos")
    x, y = (sosfiltfilt(filt, z, axis=0) for z in (xa, xb))
    anchor = np.abs(ta-tb[0]).argmin()
    offset = tb[0] - ta[anchor]
    print("A click", anchor+1, "offset ms", round(offset*1000, 5),
          "B1/B2 from A1 ms", ((tb[:2]-ta[0])*1000).round(5))
    # Other late pulses of A and subsequent B marks. No use of the suspect
    # B1 snippet in either bank or in the calibration mixtures.
    aa = [snippet(x, t+offset-ta[0])[0] for idx, t in enumerate(ta)
          if idx != anchor and abs(tb-t-offset).min() > .002]
    bb = [snippet(y, t-tb[0])[0] for t in tb[1:] if abs(ta-t).min() > .002]
    if min(len(aa), len(bb)) < 2:
        print("Insufficient exemplars")
        return
    z, delta = snippet(y, 0)
    ca, cb = match(z, aa), match(z, bb)
    la, lb = (np.median(list(map(lag, bank))) for bank in (aa, bb))
    print("B1 peak shift in samples", delta, "A/B correlation", round(ca, 5), round(cb, 5),
          "B1/A/B delay us", np.round([lag(z), la, lb], 3))
    pure, mixed = [], []
    for p, u in enumerate(aa):
        other_a = aa[:p] + aa[p+1:]
        pure.append(match(u, other_a) >= match(u, bb))
        for q, v in enumerate(bb):
            mixed.append(match(u+v, other_a) < match(u+v, bb[:q]+bb[q+1:]))
    print("Correct A, A+B", sum(pure), "/", len(pure), sum(mixed), "/", len(mixed))
    winner, rival = (la, lb) if ca >= cb else (lb, la)
    if (abs(lag(z)-winner) <= 2 and abs(lag(z)-rival) > 4
            and min(np.mean(pure), np.mean(mixed)) >= .8):
        print("Template choice", "A" if ca >= cb else "B")
    else:
        print("Unresolved")
    masking(z, aa, bb)


def scan(steps, cue, clips, rows, filt):
    """Post hoc. Search for the prior wearer's waveform even away from marks."""
    from scipy import ndimage, signal

    def filtered(r):
        return signal.sosfiltfilt(filt, clips[r].astype(float), axis=0)

    def bank(r):
        wave = filtered(r)
        return [snippet(wave, (t-r.start)/1e9)[0] for t in r.clicks[:2]]

    def response(wave, ref, energy):
        scores = []
        for pulse in ref:
            cross = signal.fftconvolve(wave, pulse[::-1], mode="valid", axes=0).sum(axis=1)
            scores.append(cross/np.maximum(energy*np.linalg.norm(pulse), 1e-12))
        return ndimage.maximum_filter1d(np.maximum(*scores), 49)

    s = steps[-1]
    refs = [bank(r) for r in (s.a, s.b)]
    marks = [(t, r.line, j) for r in rows for j, t in enumerate(r.clicks, 1)]
    for r in [v for v in rows if s.a.start < v.start < s.b.start] + [cue, s.c]:
        wave = filtered(r)
        power = (wave**2).sum(axis=1)
        energy = np.sqrt(np.convolve(power, np.ones(120), mode="valid"))
        score = np.minimum(*(response(wave, ref, energy) for ref in refs))
        origin = r.start - 500_000_000
        times = origin + np.rint((np.arange(len(score))+60)*(1e9/FS)).astype(np.int64)
        idx = signal.find_peaks(np.r_[-np.inf, score, -np.inf], height=.80, distance=1801)[0]-1
        detections = []
        for k in idx:
            t = int(times[k])
            near = [(line, j) for u, line, j in marks if abs(u-t) <= 2_000_000]
            detections.append((round((t-cue.start)/1e6, 3), round(float(score[k]), 4), near))
        print("scan", r.line, "ms from cue, score, nearby marks", detections)
        if r == cue:
            for z in steps:
                use = (times >= z.t) & (times < z.t+200_000_000)
                if times[0] > z.t or times[-1] < z.t+200_000_000:
                    raise ValueError("Partial forecast bin")
                print("covered bin", z.t, int(z.event), round(float(max(score[use])), 5))
        if r == s.c:
            print("control", r.line, "first two", [round(float(max(score[abs(times-t) <= 2_000_000])), 5)
                                                   for t in r.clicks[:2]])


def clip_order(rows):
    recs = list(dict.fromkeys(r["REC"] for r in rows[:218]))
    lines = sorted(range(2, 220), key=lambda n: (
        recs.index(rows[n-2]["REC"]), int(rows[n-2]["Whale"]), n))
    clips = [n for n in range(1204, 1423) if n != 1390]
    return dict(zip(lines, clips, strict=True))


def acoustic_pairs(blocks):
    pairs = defaultdict(lambda: defaultdict(list))
    for block in blocks:
        for s in block.steps:
            for cue in s.cues:
                pairs[s.c.rec][cue, s.c].append(s)
    return pairs


def competing(r, rows):
    return any(abs(t-u) <= 15*MS for t in r.clicks[:2] for q in rows
               if q.focal != r.focal for u in q.clicks)


def tails(calls, rows, sample, similarity):
    """Do a and b both resemble the incoming call more than the return?"""
    groups = []
    for r in calls:
        clean = []
        for t in r.clicks[2:]:
            if any(abs(t-u) <= 15*MS for other in rows if other != r for u in other.clicks):
                continue
            x = sample(r, t)
            if x is not None:
                clean.append(x)
        groups.append(clean)
    n = list(map(len, groups))
    label, scores = "short", []
    if min(n) >= 2:
        scores = [np.median([similarity(x, y) for x in ref for y in candidate])
                  for ref in groups[:2] for candidate in groups[2:]]
        delta = np.array(scores[1::2])-scores[::2]
        label = "c" if min(delta) > 0 else "A" if max(delta) < 0 else "split"
    print("tail", calls[0].rec, [r.line for r in calls], n, label,
          "aA ac bA bc", np.round(scores, 4).tolist())
    return label


def stereo(root, raw, blocks, rows):
    """Post hoc lag comparison. The waveform of c is an audit only."""
    from scipy import signal

    mapping = clip_order(raw)
    manifest = Path(__file__).parent / "lead-runs/clips.sha256"
    digests = {int(Path(name).stem): digest for digest, name in
               (line.split() for line in manifest.read_text(encoding="utf8").splitlines())}
    filt = signal.butter(4, (2000, 45000), "bandpass", fs=FS, output="sos")
    clips, delays, counts = {}, {}, Counter()

    def pulse(r, t):
        k = round(FS*(.5+(t-r.start)/S))
        z = clips[r][k-1800:k+1800]
        wave = signal.sosfiltfilt(filt, z, axis=0)
        # snippet uses the 500 ms crop origin. Center the local 30 ms window.
        short, shift = snippet(wave, 1800/FS - .5)
        span = z[1740+shift:1860+shift]
        power = np.sum(wave**2, axis=1)
        if span.min() <= -32768 or span.max() >= 32767:
            return None, "clip"
        if power[1800+shift] < 16*np.median(power) or not power[1800+shift]:
            return None, "weak"
        return short, ""

    def measure(r):
        clips[r] = get_clip(root, mapping[r.line], raw[r.line-2], digests)
        values = []
        for t in r.clicks[:2]:
            short, flag = pulse(r, t)
            if flag:
                return flag
            values.append(lag(short))
        if competing(r, rows):
            return "near"
        return np.array(values)

    def overlap(q, c):
        x, y = clips[q], clips[c]
        start = round((c.start-q.start)*FS/S)
        if min(len(x)-start, len(y)) < FS//20:
            return "short"
        for shift in range(start-120, start+121):
            n = min(len(x)-shift, len(y))
            if np.array_equal(x[shift:shift+n], y[:n]):
                return "exact"
        return "conflict"

    def different(v, center):
        return np.ptp(v) <= 2 and (min(v) > center+4 or max(v) < center-4)

    for group in acoustic_pairs(blocks).values():
        for (q, c), steps in group.items():
            s = steps[-1]
            calls = (s.a, s.b, q, c)
            if any(r.line not in mapping for r in calls):
                continue
            for r in calls:
                if r not in delays:
                    delays[r] = measure(r)
            a, b, x, y = [delays[r] for r in calls]
            copies = overlap(q, c)
            ready = q.start+15*MS <= q.clicks[1] <= s.t-15*MS
            earlier = separate = same = swap = False
            if not any(isinstance(v, str) for v in (a, b)):
                prior = np.r_[a, b]
                center = np.median(prior)
                earlier = max(abs(prior-center)) <= 2
                if earlier and not isinstance(x, str):
                    separate = different(x, center)
                    if not isinstance(y, str):
                        same = max(abs(y-center)) <= 2
                        swap = different(y, center) and max(abs(x-center)) <= 2
            ok = copies != "conflict"
            for k, use in (("pairs", True), (copies, True), ("ready", ready),
                           ("stable", earlier), ("prior", ready and separate),
                           ("both", ready and separate and same and ok), ("swap", ready and swap and ok)):
                counts[int(s.event), k] += int(use)
            print("stereo", [r.line for r in calls], [mapping[r.line] for r in calls], copies,
                  "hit ready", int(s.event), ready, "a b A c us",
                  [v if isinstance(v, str) else np.round(v, 3).tolist() for v in (a, b, x, y)],
                  "stable separate same swap", earlier, separate, same, swap)
            label = tails(calls, rows, lambda r, t: pulse(r, t)[0], similarity)
            counts[int(s.event), "tail "+label] += 1
            if c.line in (28, 218):
                for r in rows:
                    if s.a.start < r.start < s.b.start and r not in clips:
                        clips[r] = get_clip(root, mapping[r.line], raw[r.line-2], digests)
                scan(steps, q, clips, rows, filt)
    print("stereo (hit, status)", dict(counts))


def sound(root, blocks, books, pulses):
    """T-108 waveform test, additionally rejecting full-scale snippets."""
    import soundfile as sf
    from scipy import ndimage, signal

    sos = signal.butter(4, [3000, 20000], fs=60000, btype="bandpass", output="sos")

    def pulse(f, t):
        k = round(t*60000/S)
        if k < 1800 or k+1800 > len(f):
            return None, "edge", math.nan
        f.seek(k-1800)
        raw = f.read(3600)
        wave = signal.sosfiltfilt(sos, raw)
        power = ndimage.uniform_filter1d(wave**2, 15)
        peak = 1680+np.argmax(power[1680:1921])
        if power[peak] <= 0 or power[peak] < 16*np.median(power):
            return None, "weak", math.nan
        span = slice(peak-42, peak+42)
        if raw[span].min() <= -1 or raw[span].max() >= 1-2**-15:
            return None, "clip", math.nan
        return wave[span], "", k+peak-1800

    def match(a, b):
        windows = np.lib.stride_tricks.sliding_window_view(b, 60)
        center = a[12:-12]
        scale = np.linalg.norm(center)*np.linalg.norm(windows, axis=1)
        return np.max(np.abs(windows @ center)/np.maximum(scale, 1e-18))

    def compare(first, last):
        waves, flags, peaks = zip(*first, *last)
        status = ",".join(sorted(set(flags)-{""}))
        if status:
            return math.nan, math.nan, status, peaks
        a, b, d, e = waves
        within = min(match(a, b), match(d, e))
        across = max(match(x, z) for x in (a, b) for z in (d, e))
        status = "pass" if within >= .65 and across < .55 else "uncertain"
        return within, across, status, peaks

    counts, prior = Counter(), Counter()
    for rec, group in acoustic_pairs(blocks).items():
        path = checked(root, "S04", rec+".flac", ("may-audio.sha256",))
        with sf.SoundFile(path) as f:
            if (f.samplerate, f.channels, f.subtype) != (60000, 1, "PCM_16"):
                raise ValueError(rec)
            for (cue, c), steps in group.items():
                s = steps[-1]
                hit = s.event
                b, x, y = [[pulse(f, t) for t in r.clicks[:2]] for r in (s.b, cue, c)]
                within, across, verdict, peaks = compare(x, y)
                counts[int(hit), verdict] += 1
                print("audio", rec, cue.line, c.line, int(hit),
                      f"{within:.4f}", f"{across:.4f}", verdict)
                u, v, status, _ = compare(b, x)
                ready = sum(z.t >= cue.clicks[1]+30*MS for z in steps)
                near = [r.line for r in (s.b, cue, c) if competing(r, books[rec])]
                print("prior", rec, s.b.line, cue.line, c.line, int(hit),
                      f"{u:.4f}", f"{v:.4f}", status, "ready steps", ready, "near", near)
                if verdict == "pass":
                    print("timing ms A1 to c1, A2 to forecast and c1", (c.start-cue.start)/MS,
                          (s.t-cue.clicks[1])/MS, (c.start-cue.clicks[1])/MS,
                          "peak lags c1-A1 c1-A2", (peaks[2]-peaks[0])/60, (peaks[2]-peaks[1])/60)
                prior[int(hit), status] += 1
                prior[int(hit), "ready"] += bool(ready)
                prior[int(hit), "prior"] += bool(ready and status == "pass")
                prior[int(hit), "both"] += bool(ready and status == verdict == "pass")
                label = tails((s.a, s.b, cue, c), books[rec], lambda r, t: pulse(f, t)[0], match)
                prior[int(hit), "tail "+label] += 1
                u, x, y = [pulses.get((rec, r.line)) for r in (s.b, cue, c)]
                if None in (u, x, y):
                    label = "missing"
                elif min(abs(x-y), abs(u-x))*10 > 1 and abs(u-y)*20 <= 1:
                    label = "c"
                elif min(abs(x-y), abs(u-y))*10 > 1 and abs(u-x)*20 <= 1:
                    label = "A"
                else:
                    label = "unclear"
                prior[int(hit), "spacing "+label] += 1
                print("May IPI b A c", rec, s.b.line, cue.line, c.line, u, x, y, label)
    print("waveform (hit, status)", dict(counts))
    print("prior waveform (hit, status)", dict(prior))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    rows = read(root)
    mapping = clip_order(rows)
    for pair in [(42, 43), (140, 141)]:
        inspect(root, rows, mapping, *pair)
