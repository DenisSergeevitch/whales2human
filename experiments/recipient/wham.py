"""Rebuild the 47 clip placements. No sound or external code is downloaded."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clips import check, components, extract, pcm
from forecast import EARLY, LATE, EXTRA, SEC as S, dialogues
from omissions import HERE, ticks
from review import read, write
from spectra import verify


def energy(signal, fs, narrow):
    order, high, width = (3, 20000, .000125) if narrow else (4, min(.43*fs, 30000), .0002)
    sos = butter(order, (3000 if narrow else 2000, high), fs=fs, btype="bandpass", output="sos")
    y = sosfiltfilt(sos, signal, axis=0)
    return uniform_filter1d(y**2, round(fs*width), axis=0).clip(min=0)


def fits(signal, fs, intervals, median):
    radius = round(.002*fs)
    centers = np.rint((.5 + np.cumsum([0]+intervals)/S)*fs).astype(int)
    frames = signal[centers[:, None]+np.arange(-radius, radius+1)]
    return frames.max(axis=1).min() >= 100*median and np.ptp(frames.argmax(axis=1)) <= .001*fs


def blind(signal, fs, centers, narrow):
    """All first-five templates in both orders. Do not test duration or later clicks."""
    radius = round(.002*fs)
    median = np.median(signal)
    peaks = maximum_filter1d(signal, 2*radius+1)
    valid = peaks >= 100*median
    if narrow:
        valid &= 4*peaks >= maximum_filter1d(signal, 2*round(.010*fs)+1)
    if median <= 0 or not valid[fs//2]:
        return set()
    idx = np.flatnonzero((centers[:, -1]+radius < len(signal)) &
                         valid[np.minimum(centers, len(signal)-1)].all(axis=1))
    if not len(idx):
        return set()
    windows = signal[centers[idx, :, None]+np.arange(-radius, radius+1)]
    spread = np.ptp(windows.argmax(axis=-1), axis=1)
    return set(idx[spread <= fs*(.00025 if narrow else .001)])


def anchors(folder, calls):
    """Return reciprocal timing matches with no passing wrong-order control."""
    db = [c for c in calls if len(c.times) >= 5 and min(np.diff(c.times)) >= .015*S]
    span = np.array([c.times[-1]-c.times[0] for c in db])/S
    gaps = np.array([c.gaps for c in db])
    raw = np.vstack([gaps, gaps[:, ::-1]])
    patterns = .5 + np.cumsum(np.column_stack([np.zeros(len(raw)), raw]), axis=1)/S
    matches, reject, lengths, centers = [], set(), {}, {}
    for i in range(1, 1502):
        fs, x = pcm(folder, i)
        lengths[i] = len(x), fs
        candidates = np.flatnonzero(abs(fs*(1+span)-len(x)) <= 2.0000001)
        if not len(candidates) or not x.any():
            continue
        power = energy(x, fs, False)
        total = power.sum(axis=1)
        median = np.median(total)
        for j in candidates:
            g = list(np.diff(db[j].times))
            if fits(total, fs, g[::-1], median) or any(
                    fits(total, fs, g[k:]+g[:k], median) for k in range(1, len(g))):
                reject.add(i)
            if fits(total, fs, g, median):
                matches.append((i, j))
    files, rows = Counter(i for i, _ in matches), Counter(j for _, j in matches)
    located = {}
    for i, j in matches:
        if files[i] != 1 or rows[j] != 1 or i in reject:
            continue
        fs, x = pcm(folder, i)
        if fs not in centers:
            centers[fs] = np.rint(patterns*fs).astype(int)
        flags = []
        for narrow in (False, True):
            channels = energy(x, fs, narrow).T
            flags.append(len(channels) == 2 and all(
                blind(y, fs, centers[fs], narrow) == {j} for y in channels))
        located[i] = (db[j], *flags)
    print("Eligible series, direct links, anchors, two-channel passes",
          len(db), len(matches), len(located), sum(a for _, a, _ in located.values()),
          sum(b for _, _, b in located.values()))
    return located, lengths


def assign(groups, anchors_by_id, lengths, spectral):
    placements, proposals = {}, {}
    for group, members in groups.items():
        hits = [(i, *anchors_by_id[i]) for i in members if i in anchors_by_id]
        if not hits:
            continue
        tags = {call.tag for _, call, *_ in hits}
        times = [call.times[0]/S - .5 - members[i]/lengths[i][1] for i, call, *_ in hits]
        if len(tags) != 1 or np.ptp(times) > .001:
            continue
        strict = len(hits) >= 2 or any(a for _, _, a, _ in hits)
        supported = strict or any(b for _, _, _, b in hits)
        for i, frames in members.items():
            origin = np.median(times) + frames/lengths[i][1]
            proposals[i] = hits[0][1].tag, ticks(f"{origin:.8f}")
            if not supported:
                continue
            direct = anchors_by_id[i][0].row if i in anchors_by_id else ""
            placements[i] = dict(tag=hits[0][1].tag, group=group, start=proposals[i][1],
                                 anchor=direct, rows=" ".join(str(c.row) for _, c, *_ in hits), strict=int(strict))
    errors = []
    for i, found in spectral.items():
        tag = found[0][1]
        starts = [t for _, _, t, _ in found]
        if i in proposals:
            predicted_tag, predicted = proposals[i]
            errors.extend(abs(predicted-t)/S for t in starts)
            if any(r[1] != predicted_tag for r in found) or max(errors) > .001:
                raise ValueError(f"Different clock or tag at {i}")
        if i not in placements and all(r[1] == tag for r in found) and np.ptp(starts) < .001*S:
            placements[i] = dict(tag=tag, group=i, start=int(np.median(starts)), anchor="", rows="", strict=0)
    print("Timing and spectral agreements, max difference (ms)", len(errors), 1000*max(errors))
    return placements


def recovery(folder, evidence, groups, probes):
    """Hide known series one at a time inside the located positive snippets."""
    results = Counter()
    events = set()
    for cid, tag, bins in probes:
        ids = {r["group"] for r in evidence if cid in r["matched_jobs"].split()}
        for group in ids:
            rows = [r for r in evidence if r["group"] == group]
            # Work in the union of the shared clips. Do not bridge gaps.
            origin = min(r["start_s"] for r in rows)
            end = max(r["end_s"] for r in rows)
            fs, _ = pcm(folder, group)
            audio = np.zeros((round((end-origin)*fs), 2), dtype=np.int16)
            filled = np.zeros(len(audio), dtype=bool)
            for r in rows:
                _, x = pcm(folder, r["clip"])
                i = round((r["start_s"]-origin)*fs)
                sl = slice(i, i+len(x))
                if not np.array_equal(audio[sl][filled[sl]], x[filled[sl]]):
                    raise ValueError("Waveforms disagree where clips overlap")
                audio[sl] = x
                filled[sl] = True
            if not filled.all():
                raise ValueError("Gap inside a reconstructed component")
            power = energy(audio, fs, False).sum(axis=1)
            known = {c.row: np.rint((np.array(c.times)/S-origin)*fs).astype(int) for c in groups[tag]
                     if c.times[0]/S < end+.1 and c.times[-1]/S >= origin-.1}
            selected = [c for c in groups[tag] if len(c.times) >= 5 and origin <= c.times[0]/S
                        and c.times[4]/S < end and any(a <= c.times[4] < b for a, b in bins)]
            for db in (20, 30, 40):
                peaks = find_peaks(power, height=max(100*np.median(power), power.max()*10**(-db/10)),
                                   distance=round(.035*fs))[0]
                for call in [None, *selected]:
                    keep = np.ones(len(peaks), dtype=bool)
                    for row, times in known.items():
                        if call and call.row == row:
                            continue
                        for t in times:
                            keep &= (peaks < t-.003*fs) | (peaks > t+.040*fs)
                    left = peaks[keep]
                    chains = [left[j:j+5] for j in range(len(left)-4)
                              if np.diff(left[j:j+5]).max() <= .5*fs]
                    if call is None:
                        for chain in chains:
                            stamp = round((origin+chain[-1]/fs)*S)
                            if any(a <= stamp < b for a, b in bins):
                                results[db, "residual"] += 1
                    else:
                        events.add(call.row)
                        stamps = known[call.row][:5]
                        results[db, "hits"] += all(np.any(abs(left-t) <= .002*fs) for t in stamps)
                        results[db, "chain"] += any(np.max(abs(c-stamps)) <= .002*fs for c in chains)
    for db in (20, 30, 40):
        print("dB, series, all five peaks, consecutive, residual candidates", -db, len(events),
              results[db, "hits"], results[db, "chain"], results[db, "residual"])


def rebuild(root, run, folder, output):
    check(folder)
    groups = dialogues(root, {day[:3] for day in EARLY + LATE})
    groups.update(dialogues(root, {"103"}, EXTRA))
    calls = [c for series in groups.values() for c in series]
    timing, lengths = anchors(folder, calls)
    spec = verify(root, folder)
    placed = assign(components(folder), timing, lengths, spec)

    windows = read(run / "primary/windows.csv")
    jobs = read(run / "primary/operator/key.csv")
    probes = []
    for job in jobs:
        t = ticks(job["start_s"])+5*S
        bins = [(t+j*S, t+(j+1)*S) for j in map(int, job["kept_seconds"].split())]
        if bins:
            probes.append((job["clip_id"], job["tag"], bins))
    verified = defaultdict(set)
    result = []
    for i, m in sorted(placed.items()):
        n, fs = lengths[i]
        lo = m["start"]
        hi = lo + round(n*S/fs)
        tag = m["tag"]
        wide = [w["window_id"] for w in windows if w["tag"] == tag
                and ticks(w["start_seconds"]) < hi and lo < ticks(w["end_seconds_exclusive"])]
        masked = [cid for cid, k, bins in probes if k == tag and any(a < hi and lo < b for a, b in bins)]
        # Confirm only complete 1..5 spectral matches inside the same retained seconds.
        for _, _, _, peaks in spec.get(i, []):
            if [j for j, _ in peaks[:5]] != [1, 2, 3, 4, 5]:
                continue
            stamps = [lo + round(sample*S/fs) for _, sample in peaks[:5]]
            choices = [c for c in groups[tag] if len(c.times) >= 5 and
                       all(abs(t-u) < .001*S for t, u in zip(c.times[:5], stamps))]
            if len(choices) == 1:
                c, = choices
                for cid, k, bins in probes:
                    if k == tag and any(a <= c.times[4] < b and a <= stamps[4] < b for a, b in bins):
                        verified[cid].add(c.row)
        if wide or masked:
            result.append(dict(clip=i, file=f"{i}.wav", tag=tag, group=m["group"],
                               start_s=lo/S, end_s=hi/S, windows=" ".join(wide), matched_jobs=" ".join(masked),
                               timing_anchor=m["anchor"], timing_group=m["rows"], first_rule=m["strict"],
                               spectral_ids=" ".join(r[0] for r in spec.get(i, []))))
    print("Distinct complete first fives by job", {k: sorted(v) for k, v in verified.items()})
    recovery(folder, result, groups, probes)
    write(output, result, newline="\n")
    if output.read_bytes() != (HERE / "wham.csv").read_bytes():
        raise ValueError("Different clip index. Inspect the generated CSV.")
    print("Verified placements", len(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "run", "wav", "output_csv"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--unpack", type=Path, nargs=2, help="optional public Parquet shards, in order")
    args = parser.parse_args()
    if args.unpack:
        extract(args.unpack, args.wav)
    rebuild(args.inputs, args.run, args.wav, args.output_csv)
