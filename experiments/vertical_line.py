"""Usage: python3 -I experiments/vertical_line.py DATA_DIR [--procs N] [--figure]

Why do the delays on the 2018 vertical array not fit its published shape? Reads the 30 recordings of S06's deployment 1
in DATA_DIR/S06V (pinned by vertical.sha256): five channels at 288 kHz, channel 2 empty.

It prints (1) where the cable's sync pulse falls within each second on every channel; (2) the largest delays between
neighbouring hydrophones, for sounds from above and from below, and the cable they need; (3) how far the two lower
sections must be bent; (4) how many sources two delays alone keep apart, and how fast they click. Nothing here compares
when two whales click. Click tables are kept in DATA_DIR/S06V-clicks. --figure draws vertical-line.svg.
"""

import argparse
import hashlib
import multiprocessing
import wave
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

RATE, LOW = 288000, 48000  # Hz: the recordings, and what the clicks are matched at
USED = (2, 0, 3, 4)  # channels 3, 1, 4, 5, counted from 0; delays are relative to channel 3
BAND, STRONG, REACH = (2000, 20000), 20, 0.062  # Hz; peak over the local median; largest delay searched, s
SPEED, PUBLISHED = 1540.0, 20.0  # m/s in warm surface water; m between hydrophones, Jacobs et al. 2024, p. 3
LATE = 18 * 60  # s; from then on a ticking sound next to channel 3 fills the table, so (2) to (4) stop there
KNOWN = (4 * 60 + 39.195667, 44.4722, -15.1944, 15.9306)  # the click of vertical-order.md: s, ms to channels 1, 4, 5
FILE, T, SNR, D1, R1, D4, R4, D5, R5 = range(9)  # columns: delay to channel 3 in ms and correlation
SAME, HOLD = 0.6, 25  # ms and s: a click joins a track if both delays are this close and the track is not older


def read(path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (RATE, 5, 2)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 5)


def pulse(x):
    """Sample of each whole second at which a channel jumps in most seconds, and how far it stands out."""
    out = []
    for c in range(5):
        jump = np.abs(np.diff(x[:, c].astype(np.float32), 2))
        n = len(jump) // RATE
        usual = np.median(jump[: n * RATE].reshape(n, RATE), 0)
        at = int(usual.argmax()) + 1
        out.append((at - RATE if at > RATE // 2 else at, usual.max() / usual.mean()) if usual.max() else (None, 0.0))
    return out


def clicks(x):
    """Clicks of channel 3 and the best match of each on the others: time, strength in dB, then delay and correlation."""
    low = np.stack([resample_poly(x[:, c].astype(np.float32), 1, RATE // LOW) for c in USED])
    y = sosfiltfilt(butter(4, BAND, "bandpass", fs=LOW, output="sos"), low, axis=1).astype(np.float32)
    power, block = uniform_filter1d(y[0] ** 2, 14), LOW // 2
    n = len(power) // block
    usual = np.median(power[: n * block].reshape(n, block), 1)
    loud = power / np.interp(np.arange(len(power)), (np.arange(n) + 0.5) * block, usual)
    wide, reach, out = int(0.0025 * LOW), int(REACH * LOW), []
    for p in find_peaks(loud, height=STRONG, distance=LOW // 100)[0]:
        a, b = p - wide // 3, p + wide
        if a < reach or b + reach > y.shape[1]:
            continue
        own, row = y[0, a:b], [p / LOW, 10 * np.log10(loud[p])]
        for other in y[1:]:
            near = other[a - reach : b + reach]
            size = np.convolve(near**2, np.ones(len(own)), "valid") * (own**2).sum()
            match = np.correlate(near, own, "valid") / np.sqrt(size + 1e-9)
            j = int(np.abs(match).argmax())
            row += [(j - reach) / LOW * 1000, match[j]]
        out.append(row)
    return np.array(out).reshape(-1, 8)


def one(job):
    """Pulse and clicks of one recording; the clicks from a table if it was made before."""
    path, number, digest, tables = job
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")
    x, table = read(path), tables / f"{path.stem}.npy"
    if not table.exists():
        np.save(table, clicks(x))
    rows = np.load(table)
    rows[:, 0] += 60 * (number - 1)
    return pulse(x), np.column_stack([np.full(len(rows), number), rows])


def edge(size):
    """The delay that 99% of those from 12 to 18 ms stay below."""
    return np.percentile(size[(size >= 12) & (size < 18)], 99)


def lengths(rows):
    print("== Delays between neighbouring hydrophones, clicks matched at 0.85 or better")
    print(f"  {PUBLISHED:.0f} m allow at most {1000 * PUBLISHED / SPEED:.1f} ms at {SPEED:.0f} m/s")
    steps, most = (0, 12, 13, 14, 15, 15.5, 16, 16.25, 16.5, 16.75, 17, 17.5, 18, 20), []
    print("  ms:        " + " ".join(f"{a:>5g}-{b:<5g}" for a, b in pairwise(steps)).rstrip())
    for name, d, r, below in (("5 and 3", D5, R5, 1), ("3 and 4", D4, R4, -1)):
        delay = below * rows[np.abs(rows[:, r]) >= 0.85, d]  # positive if the sound comes from below
        print(f"  {name}:   " + " ".join(f"{k:^11d}" for k in np.histogram(np.abs(delay), steps)[0]).rstrip())
        most.append(edge(np.abs(delay)))
        print(
            f"    {((np.abs(delay) >= 13) & (np.abs(delay) < 18)).sum()} from 13 to 18 ms; edge {most[-1]:.2f} ms, {most[-1] * SPEED / 1000:.1f} m; from below {edge(delay):.2f}, from above {edge(-delay):.2f}"
        )
    top = rows[(rows[:, D5] < -14) & (rows[:, D4] > 12) & (np.abs(rows[:, [R1, R4, R5]]).min(1) >= 0.75)]
    top = top[(top[:, D1] < -44) & (top[:, D1] > -52) & (top[:, D5] > -18) & (top[:, D4] < 18)]
    whole = np.median(top[:, D4] - top[:, D1])
    print(
        f"  {len(top)} sounds from the top end reach 1, 5, 3 and 4 in turn; from 1 to 4 they take {whole:.1f} ms (median), {whole * SPEED / 1000:.0f} m instead of {4 * PUBLISHED:.0f}"
    )
    return most


def bend(rows, most):
    pair = rows[np.abs(rows[:, [R4, R5]]).min(1) >= 0.75]
    along = pair[:, [D5, D4]] / np.array([most[0], -most[1]])  # cosine of the angle to either section, distant source
    fair = np.abs(along).max(1) < 0.9  # near the ends the angle is too uncertain
    turn = np.abs(np.degrees(np.arccos(along[fair, 0]) - np.arccos(along[fair, 1])))
    block = (pair[fair, T] // 120).astype(int)
    print("== Least bend between the sections 5-3 and 3-4 that a distant source needs, median and 90th percentile")
    some = [np.percentile(turn[block == b], (50, 90)) for b in range(LATE // 120)]
    print(
        "  " + ", ".join(f"min {2 * b}-{2 * b + 2}: {m:.0f} and {h:.0f}" for b, (m, h) in enumerate(some)) + " degrees"
    )


def matched(rows):
    return rows[(np.abs(rows[:, [R4, R5]]).min(1) >= 0.7) & (np.abs(rows[:, [D4, D5]]).max(1) < 18)]


def sources(rows):
    """Tracks: clicks whose delays from channel 3 to 5 and to 4 both change slowly. If several tracks fit a click, the
    one heard last gets it. Otherwise a track and a stale double of it would share one click train."""
    alive, done = [], []
    for row in matched(rows):
        done += [k for k in alive if row[T] - k[0] > HOLD]
        alive = [k for k in alive if row[T] - k[0] <= HOLD]
        fit = [k for k in alive if max(abs(row[D5] - k[1]), abs(row[D4] - k[2])) < SAME]
        if fit:
            k = max(fit, key=lambda k: k[0])
            k[0], k[1], k[2] = row[T], *(0.6 * np.array(k[1:3]) + 0.4 * row[[D5, D4]])
            k[3].append(row)
        else:
            alive.append([row[T], row[D5], row[D4], [row]])
    return [np.array(k[3]) for k in done + alive if len(k[3]) >= 25]


def skipped(rows, tracks):
    """How many gaps of 0.8 to 1.2 s have another click with the same delays in their middle half: a split train."""
    good, place, hit, every = matched(rows), [D5, D4], 0, 0
    for s in tracks:
        for a, b in pairwise(s):
            wait = b[T] - a[T]
            if 0.8 <= wait < 1.2:
                near = good[np.searchsorted(good[:, T], a[T] + wait / 4) : np.searchsorted(good[:, T], b[T] - wait / 4)]
                hit += (np.abs(near[:, place] - (a[place] + b[place]) / 2).max(1) < SAME).any()
                every += 1
    return hit, every


def crowd(rows):
    below = [s for s in sources(rows) if np.median(s[:, D5]) > -10]  # without the sounds from the top end
    counts = []
    for t in range(0, LATE, 10):
        now = [s[np.abs(s[:, T] - t) < 15] for s in below if s[0, T] <= t <= s[-1, T]]
        apart = []  # a track that broke or split stays one source: only places 1 ms apart count
        for s in sorted((x for x in now if len(x)), key=len, reverse=True):
            place = np.median(s[:, [D5, D4]], 0)
            if all(np.abs(place - p).max() >= 1 for p in apart):
                apart.append(place)
        counts.append(len(apart))
    low, high = np.percentile(counts, (10, 90))
    print("== Sources told apart by the delays to 4 and 5 alone, tracks of 25 or more clicks")
    print(
        f"  at the same moment and at least 1 ms apart: median {np.median(counts):.0f}, mostly {low:.0f} to {high:.0f}, at most {max(counts)}"
    )
    gaps = np.concatenate([np.diff(s[:, T]) for s in below])
    share = [100 * ((gaps >= a) & (gaps < b)).mean() for a, b in ((0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 99))]
    print(
        "  gaps between the clicks of a track: {:.0f}% under 0.4 s, {:.0f}% to 0.8, {:.0f}% to 1.2, {:.0f}% longer".format(
            *share
        )
    )
    hit, every = skipped(rows, below)
    print(f"  {hit} of {every} gaps of 0.8 to 1.2 s have a click with the same delays in their middle half")


def figure(rows):
    """Both delays against time, with the largest that the published spacing allows."""
    wide, high, left, top = 960, 250, 62, 26
    good = rows[(np.abs(rows[:, [R4, R5]]).min(1) >= 0.75) & (np.abs(rows[:, [D4, D5]]).max(1) < 18)]
    end = LATE // 60
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {2 * high + 108}" font-family="sans-serif" font-size="14">',
        f'<rect width="{wide}" height="{2 * high + 108}" fill="#fff"/>',
    ]
    for k, (name, d) in enumerate((("channel 5 after channel 3, ms", D5), ("channel 4 after channel 3, ms", D4))):
        y0 = top + k * (high + 34)
        x = left + good[:, T] / 60 / end * (wide - left - 14)
        y = y0 + (18 - good[:, d]) / 36 * high
        out.append(f'<text x="{left}" y="{y0 - 8}" fill="#222">{name}</text>')
        if not k:
            out.append(
                f'<text x="{wide - 14}" y="{y0 - 8}" text-anchor="end" fill="#c0392b">dashed: the most that 20 m allow</text>'
            )
        for v in (-15, 0, 15):
            at = y0 + (18 - v) / 36 * high
            out.append(f'<path d="M{left} {at:.1f}H{wide - 14}" stroke="#ddd"/>')
            out.append(f'<text x="{left - 8}" y="{at + 5:.1f}" text-anchor="end" fill="#555">{v}</text>')
        for v in (-1, 1):
            at = y0 + (18 - v * 1000 * PUBLISHED / SPEED) / 36 * high
            out.append(f'<path d="M{left} {at:.1f}H{wide - 14}" stroke="#c0392b" stroke-dasharray="6 5"/>')
        dots = "".join(f"M{a} {b}h2" for a, b in sorted({(round(a), round(b)) for a, b in zip(x, y, strict=True)}))
        out.append(f'<path d="{dots}" stroke="#1f5f8b" stroke-width="2" fill="none"/>')
    base = top + 2 * high + 34
    for m in range(0, end + 1, 5):
        x = left + m / end * (wide - left - 14)
        out.append(f'<text x="{x:.0f}" y="{base + 20}" text-anchor="middle" fill="#555">{m}</text>')
    out.append(
        f'<text x="{wide - 14}" y="{base + 40}" text-anchor="end" fill="#555">minutes from 18:57:42, 13 April 2018</text></svg>'
    )
    Path(__file__).with_name("vertical-line.svg").write_text("\n".join(out) + "\n")
    print(f"vertical-line.svg: {len(good)} clicks")


def share_first(rows):
    """Share of the clicks matched on 4 and 5 that reach both of them more than 12 ms after channel 3."""
    both = rows[np.abs(rows[:, [R4, R5]]).min(1) >= 0.75]
    return (both[:, [D4, D5]].min(1) > 12).mean()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--figure", action="store_true")
    args = ap.parse_args()
    tables = args.data / "S06V-clicks"
    tables.mkdir(exist_ok=True)
    pinned = [x.split() for x in Path(__file__).with_name("vertical.sha256").read_text().splitlines() if x]
    jobs = [(args.data / "S06V" / name, i + 1, digest, tables) for i, (digest, name) in enumerate(pinned)]
    with multiprocessing.get_context("spawn").Pool(args.procs) as pool:
        got = pool.map(one, jobs, chunksize=1)
    rows = np.concatenate([r for _, r in got])
    early, late = rows[rows[:, T] < LATE], rows[rows[:, T] >= LATE]
    if args.figure:
        return figure(early)
    print("== The cable's sync pulse: files in which it falls within a sample of the full second, and its height")
    for c in range(5):
        found = [p[c] for p, _ in got if p[c][0] is not None]
        on = [high for at, high in found if abs(at) <= 1]
        height = f", {min(on):.0f} to {max(on):.0f} times the usual jump" if on else " (an empty channel)"
        print(f"  channel {c + 1}: {len(on)} of {len(found)}{height}")
    print(f"== {len(rows)} clicks on channel 3 in {len(got)} files")
    same = rows[np.abs(rows[:, T] - KNOWN[0]).argmin(), [D1, D4, D5]]
    print(
        f"  the click of vertical-order.md, delays to 1, 4 and 5: {', '.join(f'{x:+.2f}' for x in same)} ms; published {', '.join(f'{x:+.2f}' for x in KNOWN[1:])}"
    )
    print(
        f"  left out below: {len(late)} from minute {LATE // 60} on, half of them within {np.median(np.diff(late[:, T])):.2f} s of the last; {100 * share_first(late):.0f}% of those matched on 4 and 5 reach channel 3 first, both others over 12 ms later (before: {100 * share_first(early):.1f}%)"
    )
    bend(early, lengths(early))
    crowd(early)


if __name__ == "__main__":
    main()
