"""Frozen exploratory S07 interior-click analysis. Write case details privately."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
import math
import os
import subprocess
from pathlib import Path
import wave

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.signal import butter, sosfiltfilt
from scipy.special import expit

FS = 120000
WAVS = tuple(n for n in range(1204, 1423) if n != 1390)
MANIFEST = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
PADDING = 6000
RAIL = .98 * 32768


@dataclass
class Coda:
    line: int
    rec: str
    role: int
    start: float
    duration: float
    count: int
    gaps: list
    offsets: list
    clip: int = 0


def finite(cell):
    try:
        value = float(cell)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def source_manifest():
    manifest_text = MANIFEST.read_text() if MANIFEST.exists() else subprocess.check_output(
        ["git", "show", "HEAD:experiments/stereo-caller-label.sha256"], text=True)
    return dict(line.split()[::-1] for line in manifest_text.splitlines())


def load_sources(folder, table):
    manifest = source_manifest()
    paths = {number: folder / f"{number}.wav" for number in WAVS}
    inputs = [(table, next(name for name in manifest if name.startswith("S19A/")))]
    inputs.extend((path, f"S07/{path.name}") for path in paths.values())
    for path, label in inputs:
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != manifest[label]:
                raise ValueError(f"Input hash mismatch: {label}")
    return read_codas(table), paths


def read_codas(table):
    codas = []
    order = {}
    with table.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if line > 219:
                break
            if row["Tag"] != "sw061b" or not row["REC"]:
                raise ValueError(f"Unexpected join row {line}")
            rec = row["REC"]
            order.setdefault(rec, len(order))
            count = int(float(row["nClicks"]))
            coda = Coda(line, rec, int(float(row["Whale"])), finite(row["TsTo"]),
                        finite(row["Duration"]), count, [], [0.0])
            for index in range(1, count):
                gap = finite(row.get(f"ICI{index}"))
                if gap is None or gap <= 0:
                    break
                coda.gaps.append(gap)
                coda.offsets.append(coda.offsets[-1] + gap)
            codas.append(coda)
    codas.sort(key=lambda coda: (order[coda.rec], coda.role, coda.line))
    for coda, number in zip(codas, WAVS, strict=True):
        coda.clip = number
    return codas


def pcm(path):
    with wave.open(str(path), "rb") as stream:
        if (stream.getnchannels(), stream.getframerate(), stream.getsampwidth()) != (2, FS, 2):
            raise ValueError(f"Unexpected WAV format: {path.name}")
        return np.frombuffer(stream.readframes(stream.getnframes()), dtype="<i2").reshape(-1, 2)


def signature(words, starts):
    return ((words[starts].astype(np.uint64) << 32) ^ words[starts + 31]
            ^ (words[starts + 7].astype(np.uint64) * np.uint64(0x9E3779B1))
            ^ (words[starts + 15].astype(np.uint64) * np.uint64(0x85EBCA77)))


def overlap_pairs(raw):
    words = {clip: signal.view("<u4").ravel() for clip, signal in raw.items()}
    keys, clips, samples = [], [], []
    for clip, frames in words.items():
        starts = np.arange(0, frames.size - 31, 4096)
        keys.extend(signature(frames, starts))
        clips.extend([clip] * starts.size)
        samples.extend(starts)
    order = np.argsort(keys)
    keys, clips, samples = (np.asarray(array)[order] for array in (keys, clips, samples))
    links = {}
    for clip, frames in words.items():
        locs = np.arange(frames.size - 31)
        candidates = signature(frames, locs)
        positions = np.searchsorted(keys, candidates)
        in_bounds = positions < len(keys)
        hits = locs[in_bounds][keys[positions[in_bounds]] == candidates[in_bounds]]
        for pos in hits:
            first = positions[pos]
            end = np.searchsorted(keys, candidates[pos], side="right")
            for index in range(first, end):
                other, other_pos = int(clips[index]), int(samples[index])
                if other == clip or (min(other, clip), max(other, clip)) in links:
                    continue
                left = min(PADDING, int(pos), other_pos)
                right = min(PADDING, frames.size - int(pos), words[other].size - other_pos)
                equal = frames[pos-left:pos+right] == words[other][other_pos-left:other_pos+right]
                if not equal[left:left+32].all():
                    continue
                before = np.flatnonzero(~equal[:left])
                after = np.flatnonzero(~equal[left:])
                start = int(before[-1] + 1 - left) if before.size else -left
                stop = int(after[0]) if after.size else right
                if stop - start >= PADDING:
                    if clip < other:
                        links[clip, other] = [int(pos + start), other_pos + start]
                    else:
                        links[other, clip] = [other_pos + start, int(pos + start)]
    return links


def components(ids, links):
    groups = {item: item for item in ids}
    for left, right in links:
        a, b = groups[left], groups[right]
        if a != b:
            low, high = sorted((a, b))
            groups = {item: low if group == high else group for item, group in groups.items()}
    return groups


def frame(seconds):
    return round(seconds * FS)


def annotated(codas):
    marks = defaultdict(list)
    for coda in codas:
        if coda.start is not None:
            marks[coda.rec].extend((coda.start + offset, coda.line) for offset in coda.offsets)
    return marks


def intervals(marks, coda, offsets, include_self=False):
    return any((include_self or other != coda.line) and
               any(coda.start + lo <= time <= coda.start + hi for lo, hi in offsets)
               for time, other in marks[coda.rec])


def select(codas, marks, counts, misses):
    provisional = defaultdict(list)
    for coda in codas:
        if coda.count != len(coda.offsets) or len({frame(.5 + t) for t in coda.offsets}) < coda.count:
            counts["malformed_rows"] += 1
            misses.append([coda.clip, None, "malformed_rows"])
            continue
        if coda.start is None:
            counts["missing_clock_rows"] += 1
            misses.append([coda.clip, None, "missing_clock_rows"])
            continue
        for k in range(1, coda.count - 1):
            counts["interior"] += 1
            before, after = coda.gaps[k-1:k+1]
            if min(before, after) < .060 or abs(before-after) < .010:
                counts["gap_screen"] += 1
                misses.append([coda.clip, k+1, "gap_screen"])
                continue
            t, prev = coda.offsets[k], coda.offsets[k-1]
            protected = [(t-0.004, t+0.004), (prev-0.004, prev+0.004),
                         (t-.034, t-.018), (t+.018, t+.034), (t-.019, t-.005)]
            if intervals(marks, coda, protected):
                counts["ambiguous"] += 1
                misses.append([coda.clip, k+1, "ambiguous"])
                continue
            provisional[coda.rec].append((coda, k, coda.start+t, before, after))

    retained = []
    for rows in provisional.values():
        rows.sort(key=lambda row: (row[2], row[0].line, row[1]))
        batches = []
        for row in rows:
            if not batches or row[2] - batches[-1][-1][2] > .002:
                batches.append([])
            batches[-1].append(row)
        for batch in batches:
            gaps = np.asarray([(r[3], r[4]) for r in batch])
            agrees = (np.ptp(gaps, axis=0) <= .002).all() and len(set(gaps[:, 0] > gaps[:, 1])) == 1
            eligible = min(batch, key=lambda r: (r[0].line, r[1])) if agrees else None
            if eligible is not None:
                retained.append(eligible)
            for row in batch:
                if row is not eligible:
                    reason = "duplicate_view" if agrees else "discordant_duplicate"
                    counts[reason] += 1
                    misses.append([row[0].clip, row[1]+1, reason])
    return retained


def peak(signal, center):
    return center - 240 + int(np.argmax(np.abs(signal[center-240:center+241])))


def power(signal, start, end):
    part = signal[start:end]
    return float(part @ part)


def energies(signal, p):
    return power(signal, p-30, p+30), power(signal, p-120, p-30) + power(signal, p+30, p+120)


def bg(signal, at):
    return [power(signal, at-3600, at-2640)/960, power(signal, at+2640, at+3600)/960]


def has_rail(signal, at):
    return bool(np.max(np.abs(signal[at-360:at+361])) >= RAIL)


def db(value):
    return 10 * math.log10(value)


def measure(signal, filtered, at, prior=None):
    p = peak(filtered, at)
    q = None if prior is None else peak(filtered, prior)
    if has_rail(signal, p) or (q is not None and has_rail(signal, q)):
        return "rail", None
    early, late = bg(filtered, at)
    floor = (early+late)/2
    inner, outer = energies(filtered, p)
    if min(early, late, inner-60*floor, outer-180*floor) <= 0:
        return "nonpositive", None
    if inner / 60 < 16*floor:
        return "low_snr", None
    compactness = db((inner-60*floor)/(outer-180*floor))
    if q is None:
        return None, compactness
    if not filtered[q]:
        return "nonpositive", None
    nuisance = [db(filtered[p]**2), db(filtered[q]**2), db(floor), db(late/early)]
    sham_at = peak(filtered, at-1440)
    a, b = energies(filtered, sham_at)
    sham = None if min(a, b) <= 0 or has_rail(signal, sham_at) else db(a/b)
    return None, (compactness, nuisance, db(inner/outer), sham)


def extract(selected, raw, sos, counts, misses):
    by_clip = defaultdict(list)
    for item in selected:
        by_clip[item[0].clip].append(item)
    cases = []
    for clip, items in by_clip.items():
        signal = raw[clip].astype(float)
        filtered = sosfiltfilt(sos, signal, axis=0)
        for coda, k, clock, before, after in items:
            t = .5 + coda.offsets[k]
            at, prior = frame(t), frame(.5 + coda.offsets[k-1])
            length = len(signal)
            end = length / FS - t
            orientation = int(before > after)
            counts[f"pre_measure_direction_{orientation}"] += 1
            if min(at-3600, prior-600) < PADDING or at+3600 > length-PADDING:
                counts["edge"] += 1
                misses.append([clip, k+1, "edge"])
                continue
            checked = [measure(signal[:, ch], filtered[:, ch], at, prior) for ch in range(2)]
            failures = sorted({reason for reason, _ in checked if reason is not None})
            if failures:
                for reason in failures:
                    counts[reason] += 1
                    misses.append([clip, k+1, reason])
                continue
            compact, nuisance, raw_compact, sham = zip(*(value for _, value in checked))
            counts[f"eligible_direction_{orientation}"] += 1
            counts["sham_unavailable_marks"] += int(None in sham)
            cases.append(dict(clip=clip, rec=coda.rec, line=coda.line, ordinal=k+1,
                              count=coda.count, orientation=orientation, anchor=at, prior=prior,
                              geometry=[clock, t, end, math.log(before+after), math.log(abs(before-after))],
                              gaps=[before, after], nuisance=nuisance, compact=compact,
                              raw_compact=raw_compact, sham=sham))
    return sorted(cases, key=lambda item: (item["line"], item["ordinal"]))


def match_edges(cases, *, use_audio=True):
    limit = np.array([300., .20, .20, .35, .70])
    strata = defaultdict(lambda: [[], []])
    for index, case in enumerate(cases):
        strata[case["rec"], case["ordinal"], case["count"]][case["orientation"]].append(index)
    edges = []
    for negatives, positives in strata.values():
        for i in positives:
            a = cases[i]
            for j in negatives:
                b = cases[j]
                if a["clip"] == b["clip"]:
                    continue
                delta = np.abs(np.subtract(a["geometry"], b["geometry"])) / limit
                if np.max(delta) > 1:
                    continue
                distance = delta.sum()
                if use_audio:
                    db_delta = np.max(np.abs(np.subtract(a["nuisance"], b["nuisance"])), axis=0) / 6
                    if np.max(db_delta) > 1:
                        continue
                    distance += db_delta.sum()
                edges.append((float(distance), i, j))
    return sorted(edges)


def choose(cases, edges, excluded=(), rec=None):
    used = set(excluded)
    selected = []
    for _, i, j in edges:
        a, b = cases[i], cases[j]
        if a["rec"] == rec or a["clip"] in used or b["clip"] in used:
            continue
        selected.append([i, j])
        used.update((a["clip"], b["clip"]))
    return selected


def points(a, b):
    return [float(x > y) + .5 * float(x == y) for x, y in zip(a, b, strict=True)]


def summarize(cases, pairs):
    scores = defaultdict(list)
    sham_scores = defaultdict(list)
    raw_scores = defaultdict(list)
    joint = Counter()
    for left, right in pairs:
        a, b = cases[left], cases[right]
        score = points(a["compact"], b["compact"])
        scores[a["rec"]].append(score)
        joint[tuple(score)] += 1
        if None not in a["sham"] and None not in b["sham"]:
            sham_scores[a["rec"]].append(points(a["sham"], b["sham"]))
            raw_scores[a["rec"]].append(points(a["raw_compact"], b["raw_compact"]))
    def avg(groups):
        return np.mean([np.mean(v, axis=0) for v in groups.values()], axis=0).tolist() if groups else None
    return dict(n=len(pairs), recs=len(scores), equal_rec=avg(scores),
                pooled=np.mean([v for group in scores.values() for v in group], axis=0).tolist() if scores else None,
                per_rec={key: [len(val), np.mean(val, axis=0).tolist()] for key, val in sorted(scores.items())},
                raw=avg(raw_scores), sham=avg(sham_scores),
                sham_n=sum(map(len, sham_scores.values())),
                joint={str(list(key)): val for key, val in sorted(joint.items())})


def fit(train, y, w):
    center = np.average(train, weights=w, axis=0)
    sd = np.sqrt(np.average((train-center)**2, weights=w, axis=0))
    keep = sd > 1e-12
    design = np.column_stack((np.ones(len(y)), (train[:, keep]-center[keep])/sd[keep]))
    def error(beta):
        z = design @ beta
        penalty = beta.copy()
        penalty[0] = 0
        return (np.sum(w*(np.logaddexp(0, z)-y*z)) + .5*(penalty @ penalty),
                design.T @ (w*(expit(z)-y)) + penalty)
    result = minimize(error, np.zeros(design.shape[1]), method="BFGS", jac=True,
                      options={"gtol": 1e-7})
    if not result.success and np.max(np.abs(result.jac)) > 1e-5:
        raise RuntimeError(result.message)
    def logits(data):
        return result.x[0] + ((data[:, keep]-center[keep])/sd[keep]) @ result.x[1:]
    return logits


def broad(cases, groups):
    if not cases or len({groups[c["rec"]] for c in cases}) < 2:
        return {"unsupported": "fewer than two eligible folds"}
    x = np.array([[c["ordinal"], c["count"], *c["geometry"], *np.mean(c["nuisance"], axis=0)]
                  for c in cases])
    compact = np.asarray([c["compact"] for c in cases])
    y = np.asarray([c["orientation"] for c in cases])
    labels = np.array([groups[c["rec"]] for c in cases])
    abundance = Counter(c["clip"] for c in cases)
    weight = np.array([1/abundance[c["clip"]] for c in cases])
    gains = defaultdict(lambda: defaultdict(list))
    for label in sorted(set(labels)):
        test = labels == label
        train = ~test
        if len(np.unique(y[train])) != 2:
            return {"unsupported": "a training fold has only one orientation"}
        z = fit(x[train], y[train], weight[train])(x[test])
        reference = np.logaddexp(0, z)-y[test]*z
        comparisons = [reference]
        for source in range(2):
            model = fit(np.column_stack((x[train], compact[train, source])), y[train], weight[train])
            for target in (source, 1-source):
                p = model(np.column_stack((x[test], compact[test, target])))
                comparisons.append(reference-(np.logaddexp(0, p)-y[test]*p))
        for index, results in zip(np.flatnonzero(test), zip(*comparisons), strict=True):
            row = cases[index]
            gains[row["rec"]][row["clip"]].append(results)
    panel = {rec: np.mean([np.mean(v, axis=0) for v in by_clip.values()], axis=0).tolist()
             for rec, by_clip in gains.items()}
    baseline, *improvements = np.mean(list(panel.values()), axis=0).tolist()
    return {"n": len(cases), "folds": len(set(labels)), "order": ["0->0", "0->1", "1->1", "1->0"],
            "baseline_loss": baseline, "candidate_losses": [baseline - g for g in improvements],
            "equal_rec_gain": improvements, "per_rec": {rec: v[1:] for rec, v in panel.items()}}


def plants(codas, eligible, raw, marks, sos):
    rng = np.random.Generator(np.random.PCG64(26122683))
    rec_total = Counter()
    used = set()
    checks = defaultdict(lambda: [0, 0., 0])
    details = []
    by_clip = {coda.clip: coda for coda in codas}
    offsets = np.arange(-48, 49)
    packet = np.cos(2*np.pi*9000*offsets/FS)*np.exp(-.5*(offsets/12)**2)
    anchor = 5400
    for item in eligible:
        clip, rec = item["clip"], item["rec"]
        if clip in used or rec_total[rec] >= 16:
            continue
        used.add(clip)
        rec_total[rec] += 1
        coda = by_clip[clip]
        at = frame(.5-.2)
        base = raw[clip][at-anchor:at+anchor].astype(float)
        if len(base) != 2*anchor or np.max(np.abs(base)) >= 32767 or intervals(
                marks, coda, [(-.245, -.155)], include_self=True):
            details.append([clip, "donor_unavailable"])
            continue
        big_first = bool(rng.integers(2))
        for label, low, high in (("ordinary", .8, 1.2), ("gain", .5, 2),
                                 ("noise", .8, 1.2), ("rail", .8, 1.2)):
            for positive in (False, True):
                for channel in range(2):
                    check = checks[label, positive, channel]
                    check[0] += 1
                    background = base[:, channel]
                    rms = np.sqrt(np.mean(background[anchor-3600:anchor-2640]**2))
                    results = []
                    for side in range(2):
                        gain = high if (side == 0) == big_first else low
                        trial = background.copy()
                        if label == "noise":
                            trial += .5 * background[::-1]
                        trial[anchor+offsets] += 8*rms*gain*packet
                        if side == 1 and positive:
                            trial[anchor+66+offsets] += 4*rms*gain*packet
                        if label == "rail":
                            trial = np.clip(8*trial, -32768, 32767)
                        results.append(measure(trial, sosfiltfilt(sos, trial), anchor))
                    score = None
                    if all(reason is None for reason, _ in results):
                        score = points([results[0][1]], [results[1][1]])[0]
                        check[1] += score
                        check[2] += 1
                    details.append([clip, label, positive, channel, big_first, results, score])
    return ({f"{regime}:{'positive' if positive else 'null'}:ch{ch}":
             {"attempted": total, "accepted": accepted, "accuracy": score/accepted if accepted else None}
             for (regime, positive, ch), (total, score, accepted) in sorted(checks.items())},
            dict(rec_total), details)


def run(folder, table):
    codas, paths = load_sources(folder, table)
    raw = {clip: pcm(path) for clip, path in paths.items()}
    for coda in codas:
        if coda.duration is None or abs(len(raw[coda.clip])/FS-1-coda.duration) > 2/FS:
            raise ValueError(f"Duration mismatch: clip {coda.clip}")
    overlaps = overlap_pairs(raw)
    by_clip = {coda.clip: coda.rec for coda in codas}
    groups = components(set(by_clip.values()), [(by_clip[a], by_clip[b]) for a, b in overlaps])
    counts = Counter(mapped=len(codas), nominal_marks=sum(c.count for c in codas))
    misses = []
    sos = butter(4, [2000, 20000], fs=FS, btype="bandpass", output="sos")
    marks = annotated(codas)
    cases = extract(select(codas, marks, counts, misses), raw, sos, counts, misses)
    edges = match_edges(cases)
    pairs = choose(cases, edges)
    paired_indices = {i for pair in pairs for i in pair}
    for i, case in enumerate(cases):
        if i not in paired_indices:
            misses.append([case["clip"], case["ordinal"], "unpaired"])
    swapped = [dict(case, nuisance=case["nuisance"][::-1], compact=case["compact"][::-1],
                    raw_compact=case["raw_compact"][::-1], sham=case["sham"][::-1]) for case in cases]
    swapped_pairs = choose(swapped, match_edges(swapped))
    primary = summarize(cases, pairs)
    swapped_score = summarize(swapped, swapped_pairs)
    if pairs != swapped_pairs or (primary["equal_rec"] is not None and
                                  primary["equal_rec"][::-1] != swapped_score["equal_rec"]):
        raise AssertionError("Channel swap changed matches or failed to exchange scores")
    leave_rec = {rec: summarize(cases, choose(cases, edges, rec=rec))["equal_rec"]
                 for rec in sorted(set(by_clip.values()))}
    leave_file = {clip: summarize(cases, choose(cases, edges, excluded=(clip,)))["equal_rec"]
                  for clip in sorted({case["clip"] for case in cases})}
    limits = [v for v in leave_file.values() if v is not None]
    calibration, donor_counts, plant_details = plants(codas, cases, raw, marks, sos)
    summary = dict(counts=dict(counts), pcm_pairs=len(overlaps), file_components=len(set(
                   components(raw, overlaps).values())), rec_groups=groups,
                   primary=primary, broad=broad(cases, groups), leave_rec=leave_rec,
                   leave_file_range=[np.min(limits, axis=0).tolist(), np.max(limits, axis=0).tolist()] if limits else None,
                   calibration=calibration, calibration_selected_by_rec=donor_counts)
    return dict(summary=summary, cases=cases, pairs=pairs, misses=misses, leave_file=leave_file,
                overlaps=[[a, b, *start] for (a, b), start in sorted(overlaps.items())], plants=plant_details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav_dir", type=Path)
    parser.add_argument("retag_csv", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    result = run(args.wav_dir, args.retag_csv)
    args.private_cases.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
