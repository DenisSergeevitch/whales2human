"""Count close timing approaches in the named Guadeloupe recording, S188G.

The cross-file windows assume sample continuity as a sensitivity only.
See guadeloupe-remaining-plan.md. No hearing, source or species assignment.
"""

from __future__ import annotations
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from hashlib import file_digest
import io
import json
from pathlib import Path
import zipfile
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
import soundfile as sf

RATE = 256_000
MS = RATE // 1000
WIDTH = 64
SIDE = 192
REG = 128
FILTER = butter(4, (4000, 30000), "bandpass", fs=RATE, output="sos")
MODES = ("short", "positive", "long")
SIZE = 7_865_129_049
DIGEST = "814736566a2bd0ac70a32ff7f8335e705d1aa2e241b604584e0257243e6a3bae"
CUT = 30 * RATE
DAY = datetime(2025, 3, 9, 12, 30)
ROOT = "Data_ATALANTE_Bruit_Guadeloupe/"


def filename(i):
    return (DAY + timedelta(minutes=i)).strftime("SBW1597_%Y%m%d_%H%M%S.wav")


def verify(path):
    with path.open("rb") as f:
        if (
            path.stat().st_size != SIZE
            or file_digest(f, "sha256").hexdigest() != DIGEST
        ):
            raise ValueError("Use the original SEANOE ZIP 121020")
    with zipfile.ZipFile(path) as z:
        if sorted(z.namelist()) != [ROOT + filename(i) for i in range(241)]:
            raise ValueError("Wrong member list")


def audio(z, i):
    info = z.getinfo(ROOT + filename(i))
    if info.file_size != 46_080_324 or info.compress_type != 8:
        raise ValueError("Wrong member size or format")
    data = z.read(info)
    with sf.SoundFile(io.BytesIO(data)) as s:
        if (s.channels, s.frames, s.samplerate, s.subtype) != (
            1,
            60 * RATE,
            RATE,
            "PCM_24",
        ):
            raise ValueError("Unexpected WAV format")
        return s.read(dtype="float64")


@dataclass(frozen=True)
class Echo:
    start: int
    other: int
    lag: int
    similarity: float


@dataclass(frozen=True)
class Run:
    marks: tuple
    period: int

    @property
    def end(self):
        return self.marks[-1].start

    @property
    def lag(self):
        return self.marks[-1].lag

    @property
    def footprint(self):
        return {x for e in self.marks for x in (e.start, e.other)}


def pulses(y):
    if len(y) % RATE:
        raise ValueError("Expected full seconds")
    frames = y.reshape((-1, WIDTH))
    # Use prior whole seconds only. A stable energy ceiling uses 3ms to either side.
    energy = np.sum(frames * frames, axis=1)
    cut = np.median(energy.reshape((-1, RATE // WIDTH)), axis=1)
    loud = energy.reshape((-1, RATE // WIDTH))[1:] >= 16 * cut[:-1, None]
    active = energy > 0
    active[: RATE // WIDTH] = False
    active[RATE // WIDTH :] &= loud.ravel()
    active &= energy == maximum_filter1d(energy, 2 * (3 * MS // WIDTH) + 1)
    centers = np.nonzero(active)[0] * WIDTH + WIDTH // 2
    return centers[centers < len(y) - 4 * MS]


def similarity(y, a, b, left=-REG, right=REG):
    """Best normalized waveform match over allowed sample shifts at b."""
    segment = y[a - SIDE : a + SIDE]
    patch = y[b - SIDE + left : b + SIDE + right]
    total = np.concatenate(([0.0], np.cumsum(np.square(patch))))
    power = total[2 * SIDE :] - total[: -2 * SIDE]
    direct = float(segment @ segment)
    if direct <= 0:
        return 0, 0.0, 0.0
    c = np.correlate(patch, segment, mode="valid") / np.sqrt(
        np.maximum(power, 1.0e-30) * direct
    )
    j = int(np.argmax(np.abs(c)))
    return left + j, float(c[j]), float(power[j] / direct)


def echoes(y, peaks):
    found = {m: [] for m in MODES}
    candidates = Counter()
    for name, lo, hi in (("short", 12 * MS, 54 * MS), ("long", 60 * MS, 102 * MS)):
        left_index = np.searchsorted(peaks, peaks + lo - REG)
        right_index = np.searchsorted(peaks, peaks + hi + REG, side="right")
        candidates[name] = int(sum(right_index - left_index))
        for p, first, last in zip(peaks, left_index, right_index, strict=True):
            if first == last:
                continue
            a = int(p)
            for q in peaks[first:last]:
                b = int(q)
                diff = b - a
                shift, c, ratio = similarity(
                    y, a, b, max(-REG, lo - diff), min(REG, hi - diff)
                )
                if abs(c) < 0.65 or not 0.07**2 <= ratio <= 1:
                    continue
                if name == "long" and c >= 0:
                    continue
                mode = "positive" if c > 0 else name
                found[mode].append(Echo(a, b, diff + shift, c))
    return candidates, found


def select(edges):
    left = Counter(e.start for e in edges)
    right = Counter(e.other for e in edges)
    used = []
    loss = Counter()
    for e in edges:
        if left[e.start] > 1:
            loss["duplicate_start"] += 1
        elif right[e.other] > 1:
            loss["shared_end"] += 1
        elif e.start in right:
            loss["earlier_reflection"] += 1
        else:
            used.append(e)
    assert len(used) + sum(loss.values()) == len(edges)
    assert len({p for e in used for p in (e.start, e.other)}) == len(used) * 2
    return used, loss


def histories(events):
    """One candidate per last mark, with its most recent qualifying predecessors."""
    out = []
    counts = Counter()
    for j, end in enumerate(events):
        previous = []
        for i in range(j - 1, -1, -1):
            if abs(events[i].lag - end.lag) <= MS:
                previous.append(events[i])
                if len(previous) == 3:
                    break
        for n in (2, 3, 4):
            if len(previous) < n - 1:
                continue
            group = tuple(reversed(previous[: n - 1])) + (end,)
            lag = [x.lag for x in group]
            if max(lag) - min(lag) > MS:
                continue
            counts[f"tight{n}"] += 1
            gaps = sorted(q.start - p.start for p, q in zip(group, group[1:]))
            median = (gaps[(n - 2) // 2] + gaps[(n - 1) // 2]) // 2
            if gaps[0] < 350 * MS or gaps[-1] > 1500 * MS:
                continue
            if 100 * max(abs(x - median) for x in gaps) > 15 * median:
                continue
            counts[f"regular{n}"] += 1
            if n == 4:
                out.append(Run(group, median))
    return out, counts


def lag_separation(a, b):
    x = [e.lag for e in a.marks]
    z = [e.lag for e in b.marks]
    return max(min(x) - max(z), min(z) - max(x))


def same_offset(a, b):
    shift = [x.start - y.start for x, y in zip(a.marks, b.marks, strict=True)]
    return max(shift) - min(shift) <= 3 * MS


def recent(runs, joined):
    stats = Counter()
    accepted = []
    for j, b in enumerate(runs):
        if joined and not 20 * RATE <= b.end < 40 * RATE:
            continue
        picked = False
        for i in range(j - 1, -1, -1):
            a = runs[i]
            age = b.end - a.end
            if age >= 1500 * MS:
                break
            if age < 0:
                raise ValueError("Wrong history order")
            if age >= a.period:
                continue
            stats["recent"] += 1
            common = len(a.footprint & b.footprint)
            if common:
                stats["shared"] += 1
                stats[f"shared_{common // 2}"] += 1
            elif lag_separation(a, b) < 4 * MS:
                stats["similar_lag"] += 1
            elif same_offset(a, b):
                stats["parallel"] += 1
            else:
                stats["eligible_links"] += 1
                if not picked:
                    accepted.append((a, b))
                    picked = True
        if not picked:
            stats["no_other"] += 1
    stats["anchors"] = stats["no_other"] + len(accepted)
    return accepted, stats


def later(b, events, horizon, lag):
    return [
        e.start - b.end
        for e in events
        if b.end < e.start <= b.end + horizon and abs(e.lag - lag) <= MS
    ]


def two_clocks(links, events, delay):
    rows = []
    for a, b in links:
        age = b.end - a.end
        delta = b.period + age - a.period
        near = 10 * MS <= abs(delta) <= 100 * MS
        sgn = 1 if delta > 0 else -1 if delta < 0 else 0
        final_gap = b.end - b.marks[-2].start
        row = dict(
            t=b.end,
            other=a.end,
            age=age,
            delta=delta,
            median=b.period,
            last=final_gap,
            direction=sgn,
            near=near,
            not_started=sgn * (final_gap - b.period) <= 0,
            straddles=min(m.start for m in a.marks + b.marks) < CUT <= b.end,
            edge_pulse=any(abs(t - CUT) <= 110 * MS for t in a.footprint | b.footprint),
            delay_cross=any(
                t < CUT <= t + delay for t in (m.start for m in a.marks + b.marks)
            ),
            follow_cross=b.end + delay < CUT <= b.end + 2 * RATE + 60 * MS + delay,
        )
        gap = later(b, events, 2 * RATE + 60 * MS, b.lag)
        if b.end + 2 * RATE + 60 * MS + delay > 60 * RATE:
            row["status"] = "edge"
        elif not gap or gap[0] > 2 * RATE:
            row["status"] = "missing"
        elif gap[0] <= delay:
            row["status"] = "early"
        elif len(gap) > 1 and gap[1] - gap[0] <= 60 * MS:
            row["status"] = "ambiguous"
        else:
            if near:
                assert sgn * (2 * delta - sgn * a.period) < 0
            forecasts = [
                b.period,
                b.period + 10 * MS * sgn,
                final_gap,
                b.period - 10 * MS * sgn,
            ]
            row.update(
                status="scored" if near else "far",
                observed=gap[0],
                errors_ms=[abs(x - gap[0]) / MS for x in forecasts],
            )
        rows.append(row)
    return rows


def screen(raw, joined):
    y = sosfilt(FILTER, raw)
    pk = pulses(y)
    trials, edges = echoes(y, pk)
    result = {"peaks": len(pk), "trials": dict(trials)}
    for mode in MODES:
        events, loss = select(edges[mode])
        runs, stats = histories(events)
        links, counts = recent(runs, joined)
        delay = (110 if mode == "long" else 60) * MS
        pairs = two_clocks(links, events, delay)
        result[mode] = dict(
            kept=len(events),
            matches=len(edges[mode]),
            **loss,
            **stats,
            **counts,
            paired=len(links),
            near=sum(p["near"] for p in pairs),
            scored=sum(p["status"] == "scored" for p in pairs),
            pairs=pairs,
        )
    return result


def windows(z, step):
    # Compare only schedules fixed in advance. Decode within memory.
    if step == 0:
        for i in range(241):
            yield i, audio(z, i)
    else:
        for i in range(241 - step):
            x = np.empty(60 * RATE)
            x[:CUT] = audio(z, i)[CUT:]
            x[CUT:] = audio(z, i + step)[:CUT]
            yield i, x


def tests():
    def run(t, p, lag):
        return Run(
            tuple(Echo(t + k * p, t + k * p + lag, lag, -1.0) for k in (-3, -2, -1, 0)),
            p,
        )

    a = run(CUT - 65 * MS, 520 * MS, 14 * MS)
    b = run(CUT, 470 * MS, 21 * MS)
    links, counts = recent([a, b], True)
    assert counts["anchors"] == 2 and links == [(a, b)]
    result = two_clocks(links, [Echo(CUT + 480 * MS, 0, b.lag, -0.9)], 60 * MS)[0]
    assert result["straddles"] and result["edge_pulse"]
    assert result["near"] and result["errors_ms"] == [10.0, 0.0, 10.0, 20.0]
    assert not recent([a, run(CUT, 520 * MS, 21 * MS)], True)[0]
    assert not recent([a, run(CUT, 470 * MS, 17 * MS)], True)[0]
    assert not recent([a, run(40 * RATE, 480 * MS, 20 * MS)], True)[0]
    assert recent([run(20 * RATE, 500 * MS, 15 * MS)], True)[1]["anchors"] == 1
    assert two_clocks(links, [], 60 * MS)[0]["status"] == "missing"
    for dt in (9, 10, 100, 101):
        earlier = run(CUT - (dt + 50) * MS, 520 * MS, 14 * MS)
        assert two_clocks([(earlier, b)], [], 60 * MS)[0]["near"] == (10 <= dt <= 100)


def main():
    if not __debug__:
        raise ValueError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("schedule", choices=["files", "joins", "decoy"])
    args = parser.parse_args()
    step = {"files": 0, "joins": 1, "decoy": 11}[args.schedule]
    tests()
    verify(args.zip)
    with zipfile.ZipFile(args.zip) as z:
        for i, x in windows(z, step):
            row = dict(index=i, step=step, **screen(x, bool(step)))
            print(json.dumps(row, allow_nan=False), flush=True)
            del x


if __name__ == "__main__":
    main()
