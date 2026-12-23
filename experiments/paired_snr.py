"""T02. Reconstruct the May 20 S04 tag comparison. See experiments/README.md."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import itertools
import json
import math
from pathlib import Path
from statistics import median

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt
import soundfile as sf
import xlrd

F = 60_000
EARLIER = {"a2", "a3", "a15", "a16", "b19", "b21", "b26"}
LAUNCH_OMITTED = {"b19", "b21", "b26"}
HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O so all input and replay checks are active.")


@dataclass(frozen=True)
class Series:
    rec: str
    row: int
    focal: str
    clicks: tuple

    @property
    def key(self):
        return f"{self.rec}.{self.row}"

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]

    @property
    def gaps(self):
        return tuple(y - x for x, y in itertools.pairwise(self.clicks))


def read(base, details=False):
    """Require the original, flat, checksum-matched S04 files."""
    pins = {}
    for b in ["inputs.sha256", "may-audio.sha256", "sensor-shape.sha256"]:
        for line in (HERE / b).read_text().splitlines():
            if "sw140" not in line:
                continue
            sha, key = line.split()
            name = Path(key).name
            assert pins.get(name, sha) == sha
            pins[name] = sha

    assert len(pins) == 42
    rows, paths, sizes = [], {}, {}
    for name, h in sorted(pins.items()):
        p = base / name
        assert sha256(p.read_bytes()).hexdigest() == h, f"Checksum mismatch: {p.name}"
        rec = p.stem[5] + p.stem.split("_")[-1]
        if p.suffix == ".flac":
            info = sf.info(p)
            assert info.channels == 1 and info.samplerate == F and info.subtype == "PCM_16"
            sizes[rec] = info.frames
            paths[rec] = p
            continue
        sheet = xlrd.open_workbook(p).sheet_by_index(0)
        for t in range(1, sheet.nrows):
            x = sheet.row_values(t)
            assert x[1] in (0.0, 1.0, "")
            role = "?" if x[1] == "" else str(int(x[1]))
            marks = tuple(round(y * F) for y in x[4 : 4 + int(x[0])])
            assert len(marks) == x[0] and all(a < b for a, b in itertools.pairwise(marks)), (
                p,
                t + 1,
                marks,
            )
            rows.append(Series(rec, t + 1, role, marks))
    assert len(paths) == 21 and set(paths) == {r.rec for r in rows}
    assert all(0 <= r.start <= r.end < sizes[r.rec] for r in rows)
    if details:
        for rec, path in paths.items():
            rr = [r for r in rows if r.rec == rec]
            print(
                json.dumps(
                    dict(
                        date="2018-05-20",
                        source="S04",
                        sheet=1,
                        launch_subset=rec not in LAUNCH_OMITTED,
                        subset_202_215=rec in EARLIER,
                        coverage="file seconds from zero, attachment unverified",
                        group="S04-2018-05-20",
                        split="exploratory",
                        view=rec,
                        samples=sizes[rec],
                        file_seconds=sizes[rec] / F,
                        rows=len(rr),
                        clicks=sum(len(r.clicks) for r in rr),
                        roles=Counter(r.focal for r in rr),
                        files={x: pins[x] for x in (path.name, path.with_suffix(".xls").name)},
                    )
                )
            )
    return rows, paths, sizes


def same(a, b, tol=120, reverse=False):
    return len(a.clicks) == len(b.clicks) >= 4 and all(
        abs(x - y) <= tol for x, y in zip(a.gaps, b.gaps[::-1] if reverse else b.gaps)
    )


def align(rows, tol=120, reverse=False, shift=0):
    """Require reciprocal uniqueness, then compare to other offsets in these files."""
    a, b = ([r for r in rows if r.rec[0] == k] for k in "ab")
    edges = [(u, v) for u in a for v in b if same(u, v, tol, reverse)]
    degree = Counter(q for p in edges for q in p)
    groups = defaultdict(list)
    for u, v in edges:
        if degree[u] == degree[v] == 1:
            groups[u.rec, v.rec].append((u, v))
    keep = []
    for group in groups.values():
        for u, v in group:
            other = [y.start - x.start for x, y in group if x != u]
            if other and abs(v.start - u.start + shift * F - median(other)) <= 900:
                keep.append((u, v))
    return (
        sorted(keep, key=lambda p: (p[0].rec, p[0].start)),
        len(edges),
        sum(map(len, groups.values())),
    )


def assess(rows, sizes, pairs, u, v):
    """Audit local marks. No assignment of physical sources or known listeners."""

    def pool(x):
        return [z for z in rows if z.rec == x.rec]

    def matches(z, x, y):
        return [
            w
            for w in pool(y)
            if abs((w.start - y.start) - (z.start - x.start)) <= 0.1 * F and same(z, w)
        ]

    def prior(x, z):
        return 0 < x.start - z.start <= 120 * F and z.end < x.start

    def early(x):
        return [
            z.key
            for z in pool(x)
            if z.focal == "1" and z.start < x.end + 0.3 * F and z.end >= x.start and z != x
        ]

    def later(x, y):
        entries = []
        for z in pool(x):
            if z.focal != "1" or not 0.3 * F <= z.start - x.end <= 3 * F or z == x:
                continue
            links = matches(z, x, y)
            if len(links) != 1 or matches(links[0], y, x) != [z]:
                kind = "unverified"
            else:
                kind = {"0": "supported", "1": "double", "?": "unknown"}[links[0].focal]
            entries.append((round((z.start - x.end) / F, 6), z.key, kind))
        return sorted(entries)

    def before(x):
        return [z.key for z in pool(x) if z.focal == "1" and 0.3 * F <= x.start - z.start <= 3 * F]

    def base(x):
        if x.start < 30 * F:
            return None
        return sum(z.focal == "1" and 0 < x.start - z.start <= 30 * F for z in pool(x))

    def external(a, b):
        return (
            a.focal == b.focal == "0"
            and len(a.clicks) >= 5
            and not any(same(f, a) or same(f, b) for f in rows if f.focal == "1")
        )

    refs = [
        b.start - a.start
        for a, b in pairs
        if (a.rec, b.rec) == (u.rec, v.rec) and external(a, b) and prior(u, a) and prior(v, b)
    ]
    ok = bool(refs) and abs(v.start - u.start - median(refs)) <= 0.1 * F
    cover = all(x.start >= 0 and x.end + 3 * F <= sizes[x.rec] for x in (u, v))
    past = early(u) + early(v)
    la, lb = later(u, v), later(v, u)
    code = "abstain"
    if (
        external(u, v)
        and ok
        and cover
        and not past
        and len(la) + len(lb) == 1
        and (la + lb)[0][2] == "supported"
    ):
        code = "A" if la else "B"
    return dict(
        A=u.key,
        B=v.key,
        roles=u.focal + v.focal,
        full_before=[x.start >= 3 * F for x in (u, v)],
        n=len(u.clicks),
        tA=round(u.start / F, 6),
        tB=round(v.start / F, 6),
        offset_ms=round((v.start - u.start) / 60, 4),
        max_gap_error_ms=round(max(abs(x - y) for x, y in zip(u.gaps, v.gaps)) / 60, 5),
        external=external(u, v),
        earlier_refs=len(refs),
        prior_match=ok,
        room_in_file=cover,
        early=past,
        history30=[base(u), base(v)],
        before=before(u) + before(v),
        later_A=la,
        later_B=lb,
        candidate_role=code,
    )


def measure(fs, raw, offsets, seconds=1.0, band=(2800.0, 5700.0)):
    """Median power of eligible 20 ms frames, then 5 ms click energy minus noise."""
    if not offsets or min(offsets) != offsets[0] or seconds < 0.2:
        raise ValueError("Provide the cue onset first and >=0.2 s of background")
    x = np.asarray(raw, dtype=float)
    n = round(fs * 0.020)
    frames = round(seconds * 50)
    stop = round(offsets[0] * fs) - n
    start = stop - frames * n
    last = round(max(offsets) * fs)
    if start < round(0.01 * fs) or last + round(0.015 * fs) >= len(x):
        raise ValueError("Insufficient margins")
    if abs(x[start : last + round(fs * 0.01)]).max() >= 0.9999:
        raise ValueError("Possible clipping in window")

    def filtered(lo, hi):
        return sosfiltfilt(butter(4, [lo, hi], fs=fs, btype="bandpass", output="sos"), x)

    broad = filtered(2500, min(20000, fs * 0.46))
    energy = uniform_filter1d(broad**2, round(0.0002 * fs))
    ref = np.median(energy[start:stop])
    if ref <= 0:
        raise ValueError("Silent or missing background")
    peaks = find_peaks(energy, height=64 * ref, distance=round(0.012 * fs))[0]
    peaks = peaks[(peaks > start - 0.03 * fs) & (peaks < stop + 0.01 * fs)]
    left = start + np.arange(frames) * n
    keep = ~np.any(
        (left[:, None] < peaks[None, :] + 0.03 * fs)
        & (left[:, None] + n > peaks[None, :] - 0.01 * fs),
        axis=1,
    )
    if keep.sum() < max(8, frames / 2):
        raise ValueError("Too many transient-contaminated frames")
    if np.any(np.all(x[start:stop].reshape(frames, n) == 0, axis=1)):
        raise ValueError("Potential dropout")
    y = filtered(*band)
    power = np.mean(y[start:stop].reshape(frames, n) ** 2, axis=1)
    floor = np.median(power[keep])
    if floor <= 0:
        raise ValueError("No measurable background")
    ratios = []
    for offset in offsets:
        center = round(offset * fs)
        h = round(0.0025 * fs)
        ratio = np.mean(y[center - h : center + h] ** 2) / floor - 1
        ratios.append(float(10 * np.log10(ratio)) if ratio > 0 else None)
    return dict(blocks=int(keep.sum()), background_dbfs=float(10 * np.log10(floor)), snr_db=ratios)


def estimate(paths, s, seconds, shift, cut):
    left = max(0, s.start - round((seconds + 0.52) * F))
    right = s.end + round((0.020 if cut else 0.6) * F)
    raw, rate = sf.read(paths[s.rec], start=left, stop=right)
    assert rate == F and raw.ndim == 1
    try:
        return measure(rate, raw, [(v - left) / F + shift for v in s.clicks], seconds), "ok"
    except ValueError as ex:
        return dict(blocks=0, background_dbfs=None, snr_db=[None] * len(s.clicks)), str(ex)


def calc(u, v, paths, seconds=1.0, shift=0.0, cut=False):
    a, qa = estimate(paths, u, seconds, shift, cut)
    b, qb = estimate(paths, v, seconds, shift, cut)
    points = list(zip(a["snr_db"], b["snr_db"]))
    valid = [(x, y) for x, y in points if x is not None and y is not None]
    n = len(valid)
    ok = n >= max(3, math.ceil(len(u.clicks) / 2))
    uu = median(x for x, y in valid) if ok else None
    vv = median(y for x, y in valid) if ok else None
    delta = vv - uu if ok else None
    vote = "?" if not ok or abs(delta) < 3 else "B" if delta > 0 else "A"
    z = dict(
        A=u.key,
        B=v.key,
        roles=u.focal + v.focal,
        seconds=seconds,
        shift=shift,
        quality_a=qa,
        quality_b=qb,
        blocks_a=a["blocks"],
        blocks_b=b["blocks"],
        N=len(u.clicks),
        both=n,
        background_a=a["background_dbfs"],
        background_b=b["background_dbfs"],
        SNR_A=uu,
        SNR_B=vv,
        B_minus_A=delta,
        higher=vote,
        wins_A=sum(x > y for x, y in valid),
        wins_B=sum(y > x for x, y in valid),
    )

    return z, points


def prefix_test(rows, paths, u, v):
    # Conditional on the two known files and marks. Other files have no common clock.
    ends = {u.rec: u.end, v.rec: v.end}
    prefix = [r for r in rows if r.rec in ends and r.end <= ends[r.rec]]
    matches = align(prefix)[0]
    # Keep all other files fixed as a separate test of removing just the two suffixes.
    suffix_removed = align([r for r in rows if r.rec not in ends or r.end <= ends[r.rec]])[0]
    next_starts = []
    for x in (u, v):
        following = [(r.start - x.end) / F for r in rows if r.rec == x.rec and r.start > x.end]
        assert following
        # Apply the offset to relative time, a sensitivity test, not a drift bound.
        next_starts.append([round(min(following) + shift, 6) for shift in (-0.1, 0, 0.1)])
    cut, _ = calc(u, v, paths, cut=True)
    return dict(
        prefix_keeps_pair=(u, v) in matches,
        prefix_matches=len(matches),
        other_files_fixed_keeps_pair=(u, v) in suffix_removed,
        cut_A=cut["SNR_A"],
        cut_B=cut["SNR_B"],
        cut_higher=cut["higher"],
        next_start_s_minus100_zero_plus100=next_starts,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--details", action="store_true", help="Include inventory, pair and per-click diagnostics"
    )
    args = parser.parse_args()
    rows, paths, sizes = read(args.folder, args.details)
    print(
        "Views, rows, clicks, Focal",
        len(paths),
        len(rows),
        sum(len(r.clicks) for r in rows),
        Counter(r.focal for r in rows),
    )
    for options in [{}, {"tol": 60}, {"reverse": True}, {"shift": 1}, {"shift": -1}]:
        kept, raw, unique = align(rows, **options)
        print(
            options,
            "edges, unique, aligned",
            raw,
            unique,
            len(kept),
            Counter(x.focal + y.focal for x, y in kept),
        )
    pairs = align(rows)[0]
    print(
        "File pairs and click positions",
        Counter((u.rec, v.rec) for u, v in pairs),
        sum(len(u.clicks) for u, v in pairs),
    )
    quality = Counter()
    for u, v in pairs:
        info = assess(rows, sizes, pairs, u, v)
        if info["external"]:
            info.update(prefix_test(rows, paths, u, v))
        if args.details or info["external"]:
            print(json.dumps(info))
        for seconds, shift in [(1, 0), (0.5, 0), (2, 0), (1, 0.03)]:
            if (seconds, shift) != (1, 0) and not (info["external"] or args.details):
                continue
            levels, points = calc(u, v, paths, seconds, shift)
            if (seconds, shift) == (1, 0):
                quality[info["roles"], levels["quality_a"], levels["quality_b"]] += 1
            if args.details:
                levels["per_mark_db"] = points
            if args.details or info["external"]:
                print(json.dumps(levels))
    print("Primary quality by role, A and B", quality)


if __name__ == "__main__":
    main()
