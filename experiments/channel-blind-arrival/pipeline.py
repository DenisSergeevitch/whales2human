"""Three-retained-receiver envelope tracking and candidate reconstruction."""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import ceil
from pathlib import Path
import sys

import h5py
import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from s09_3of4_pace import (BASE_PATH, DS, FS_E, RATE, SOS_SW, SOS_VH,
                           KeepAliveHDF5, env_from_raw_chunk, topk_xcorr,
                           xcorr_local)

BUOYS = ("A", "C", "D")
SPECS = [
    ("2023-12-11", "2023-12-11--22-17-30--02-03-33.hdf5", 6480, 720),
    ("2023-12-18", "2023-12-18--10-18-00--00-35-00.hdf5", 360, 540),
    ("2023-12-19", "2023-12-19--00-09-19--00-56-20.hdf5", 0, 1800),
]
DECOYS = {"CD": {"C": 3, "D": 7}, "A": {"A": 5}, "C": {"C": 5}, "D": {"D": 5}}


@dataclass
class Pair:
    group: tuple
    lines: tuple
    arrivals: tuple
    stations: tuple
    motion: tuple
    mm: tuple
    fit: object = None

    @property
    def date(self):
        return self.group[0]


def shift(values, seconds):
    """Delay without wraparound; pad with the first-20-second median."""
    n = seconds * FS_E
    if not n:
        return values.copy()
    out = np.empty_like(values)
    out[:n] = np.median(values[:20 * FS_E])
    out[n:] = values[:-n]
    return out


def stream(kconn, spec, out_npz):
    """Stream only A,C,D Tetra-Top audio; raw samples never enter the repo."""
    date, filename, start, duration = spec
    src = KeepAliveHDF5(kconn, filename)
    save, hashes = {}, {}
    with h5py.File(src, "r") as h:
        for buoy in BUOYS:
            key = f"recorders/Rec-{buoy}/channels/Tetra-Top"
            if key not in h:
                raise ValueError(f"missing_{buoy}")
            channel = h[key]
            if channel.shape[0] < (start + duration) * RATE:
                raise ValueError(f"too_short_{buoy}")
            sw = np.empty(duration * FS_E, dtype="<f4")
            vh = np.empty(duration * FS_E, dtype="<f4")
            zi_sw = np.zeros((SOS_SW.shape[0], 2), dtype=np.float64)
            zi_vh = np.zeros((SOS_VH.shape[0], 2), dtype=np.float64)
            digest = sha256()
            for offset in range(0, duration, 120):
                size = min(120, duration - offset)
                raw = src.piece(channel, start + offset, size)
                values = np.asarray(raw, dtype="<f4")
                if not np.all(np.isfinite(values)):
                    raise ValueError(f"nonfinite_{buoy}")
                digest.update(values.tobytes())
                a, b, zi_sw, zi_vh = env_from_raw_chunk(values, zi_sw, zi_vh)
                sw[offset * FS_E:(offset + size) * FS_E] = a
                vh[offset * FS_E:(offset + size) * FS_E] = b
            save[f"sw_{buoy}"], save[f"vh_{buoy}"] = sw, vh
            hashes[buoy] = digest.hexdigest()
    out_npz.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_npz, **save)
    return out_npz, hashes


def load_navigation(folder, spec):
    _, filename, start, duration = spec
    path = Path(folder) / (filename + ".acd.f64")
    values = np.fromfile(path, dtype="<f8")
    if values.size % 9:
        raise ValueError(f"bad_navigation_{filename}")
    values = values.reshape(-1, 9)
    if len(values) < start + duration:
        raise ValueError(f"short_navigation_{filename}")
    pos = {}
    for i, buoy in enumerate(BUOYS):
        pos[buoy] = values[start:start + duration, 3 * i:3 * i + 3].astype(np.float64)
        if not np.all(np.isfinite(pos[buoy])):
            raise ValueError(f"nonfinite_navigation_{buoy}")
    return pos


def track(env_npz, spec, pos, decoy=None):
    """Frozen all-three receiver tracker; returns candidate tracks and counts."""
    _, _, _, duration = spec
    data = np.load(env_npz)
    sw = {b: data[f"sw_{b}"].astype(np.float64) for b in BUOYS}
    vh = {b: data[f"vh_{b}"].astype(np.float64) for b in BUOYS}
    if decoy:
        for b, seconds in decoy.items():
            sw[b], vh[b] = shift(sw[b], seconds), shift(vh[b], seconds)
    ref = min(BUOYS, key=lambda b: float(np.median(sw[b][:20 * FS_E])))
    others = [b for b in BUOYS if b != ref]
    snr = {}
    for b in BUOYS:
        blocks = np.median(sw[b].reshape(-1, FS_E), axis=1)
        previous = np.concatenate([[blocks[0]], blocks[:-1]])
        snr[b] = sw[b] / np.maximum(np.repeat(previous, FS_E), 1e-12)
    logs = {b: np.log1p(snr[b]) for b in BUOYS}
    lim = {(a, b): int(ceil((np.linalg.norm(pos[a] - pos[b], axis=1).max() + 15.0)
                            / 1450.0 * FS_E))
           for a in BUOYS for b in BUOYS if a != b}
    margin = max(lim.values()) + 40
    idx, _ = signal.find_peaks(snr[ref], height=3.0, distance=int(0.025 * FS_E))
    idx = idx[(idx >= margin) & (idx < len(snr[ref]) - margin)]
    raw_count = len(idx)
    offsets = np.arange(-10, 11)
    if len(idx):
        ratio = 10.0 * np.log10(
            (np.sum(sw[ref][idx[:, None] + offsets] ** 2, axis=1) + 1e-12) /
            (np.sum(vh[ref][idx[:, None] + offsets] ** 2, axis=1) + 1e-12))
        idx = idx[ratio >= 6.0]

    tracks, active, short = [], [], []
    ambiguous = 0
    for event_index, t0 in enumerate(idx):
        t0 = int(t0)
        second = t0 / FS_E
        if event_index & 63 == 0:
            active[:] = [i for i in active if second - tracks[i][-1][0] <= 45.0]
            short[:] = [i for i in short if len(tracks[i]) < 3 and second - tracks[i][-1][0] <= 45.0]
        candidates = []
        for ci in active + short:
            last_second = tracks[ci][-1][0]
            dt = second - last_second
            if not 0.04 <= dt <= 45.0:
                continue
            expected = [float(np.median([row[1 + bi] for row in tracks[ci][-7:]]))
                        for bi in range(2)]
            rs, levels, observed, bins = [], [], [], []
            for bi, b in enumerate(others):
                center = t0 + int(round(expected[bi] * FS_E / 1000.0))
                if center - 28 < 0 or center + 29 >= len(logs[b]):
                    rs.append(0.0); levels.append(0.0); observed.append(np.nan); bins.append(-1)
                    continue
                r, lag, tb = xcorr_local(logs[ref], logs[b], t0, center, 12, h=12)
                rs.append(r); levels.append(float(snr[b][tb])); observed.append(lag); bins.append(tb)
            if (min(rs) >= 0.45 and all(r >= 0.65 and s >= 2.0 for r, s in zip(rs, levels))
                    and all(abs(observed[bi] - expected[bi]) <= 6.0 for bi in range(2))):
                previous = tracks[ci][-1]
                if any(abs(previous[4 + k] - ([t0] + bins)[k]) <= 2
                       for k in range(3) if previous[4 + k] >= 0):
                    continue
                error = float(np.mean([abs(observed[bi] - expected[bi]) for bi in range(2)]))
                if error <= 8.0 + 0.25 * dt:
                    score = float(np.mean(rs)) - 0.02 * error
                    candidates.append((score, ci, observed, bins))
        if candidates:
            candidates.sort(key=lambda row: row[0], reverse=True)
            if len(candidates) > 1 and candidates[0][0] - candidates[1][0] < 0.06:
                ambiguous += 1
                continue
            _, ci, observed, bins = candidates[0]
            tracks[ci].append((second, observed[0], observed[1], t0, bins[0], bins[1]))
            if len(tracks[ci]) == 3:
                active.append(ci)
                if ci in short:
                    short.remove(ci)
            continue

        choices = [topk_xcorr(logs[ref], logs[b], snr[b], t0, lim[(ref, b)],
                              h=12, kmax=5, rmin=0.58, smin=2.0) for b in others]
        if any(not choice for choice in choices):
            continue
        best = None
        for r0, lag0, tb0, s0 in choices[0]:
            for r1, lag1, tb1, s1 in choices[1]:
                if abs(tb0 - tb1) > lim[(others[0], others[1])]:
                    continue
                if min(r0, r1) < 0.68 or min(s0, s1) < 2.2:
                    continue
                key = (-(r0 + r1) / 2.0, tb0, tb1)
                if best is None or key < best[0]:
                    best = (key, [lag0, lag1], [tb0, tb1])
        if best is not None:
            _, observed, bins = best
            tracks.append([(second, observed[0], observed[1], t0, bins[0], bins[1])])
            short.append(len(tracks) - 1)
    emitted = [(ref, i, tr) for i, tr in enumerate(tracks) if len(tr) >= 10]
    stats = {"raw_peaks": raw_count, "spectral_peaks": len(idx), "tracks": len(tracks),
             "emitted_tracks": len(emitted), "ambiguous": ambiguous}
    return ref, emitted, stats


def ceilroot(value):
    from math import isqrt
    root = isqrt(value)
    return root + int(root * root < value)


def distance2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def reconstruct(spec, emitted, pos):
    """Reconstruct close pairs and local geometry; no outcome is evaluated here."""
    date, filename, start, duration = spec
    pairs, lines = [], 0
    for ref, track_id, track in emitted:
        ordered = sorted(track)
        for i, first in enumerate(ordered):
            for second in ordered[i + 1:]:
                if second[0] - first[0] > 0.0400000001:
                    break
                rows = []
                for row in (first, second):
                    arrivals = tuple(int(round(Fraction(row[0]).limit_denominator(10**9) * 10**6
                                                + Fraction(row[1 + j] * 1000).limit_denominator(10**9)))
                                     for j in range(3))
                    rows.append(arrivals)
                lines += 2
                mm = []
                for arrivals in rows:
                    for j, us in enumerate(arrivals):
                        sec = int(round(Fraction(us, 10**6)))
                        if sec < 0 or sec >= duration:
                            raise ValueError("arrival_outside_segment")
                        mm.append(tuple(int(round(v * 1000)) for v in pos[BUOYS[j]][sec]))
                origin = mm[0]
                mm = [(x - origin[0], y - origin[1], z) for x, y, z in mm]
                arrivals = tuple(rows)
                stations = tuple(mm[j + 3 * int(b < a)] for j, (a, b) in enumerate(zip(*arrivals)))
                motion = tuple(ceilroot(distance2(mm[j], mm[j + 3])) for j in range(3))
                pairs.append(Pair((date, filename, start, ref, track_id), (lines - 1, lines),
                                  arrivals, stations, motion, tuple(mm)))
    return pairs
