"""Paired calibration of a protected stereo nuisance fit. See plan.md."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
from itertools import combinations
import json
import math
import os
from pathlib import Path
import subprocess
import wave

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.signal.windows import tukey

RATE = 120000
HALF = 90
OFFSETS = (-480, -240, 240, 480)
CLEAN_OFFSETS = (-2880, -2640, 2640, 2880)
MASKED_SEARCH = np.r_[np.arange(-600, -120), np.arange(121, 601)]
CLEAN_SEARCH = np.r_[np.arange(-3000, -2519), np.arange(2520, 3001)]
FILTER = butter(4, [4000, 30000], btype="bandpass", fs=RATE, output="sos")


@dataclass
class Crop:
    clip: int
    line: int
    rec: str
    slot: int
    origin: Decimal
    marks: tuple
    complete: bool
    raw: np.ndarray
    filtered: np.ndarray = None

    def frame(self, time):
        return round((time - self.origin) * RATE)

    def segment(self, center, half):
        left, right = center - half, center + half
        if left < 0 or right > len(self.raw):
            return None
        if np.any(np.abs(self.raw[left:right].astype(np.int32)) >= 32735):
            return None
        if self.filtered is None:
            self.filtered = sosfiltfilt(FILTER, self.raw.astype(float), axis=0)
        return self.filtered[left:right]

    def center(self, time):
        center = self.frame(time)
        segment = self.segment(center, 121)
        if segment is None:
            return None
        return center - 120 + int(np.argmax(np.sum(segment[1:] ** 2, axis=1)))


def decimal(value):
    value = Decimal(value.strip() or "NaN")
    return value if value.is_finite() else None


def read_inputs(audio, table, counts):
    manifest = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    if manifest.is_file():
        lines = manifest.read_text(encoding="ascii").splitlines()
    else:
        lines = subprocess.check_output(
            ["git", "show", "b03d103cabc09ad190b9404eef9f31bd250adbb5:experiments/stereo-caller-label.sha256"],
            cwd=manifest.parents[1], encoding="ascii",
        ).splitlines()
    digests = {name: sha for sha, name in (line.split() for line in lines)}
    expected_table = digests["S19A/dswp-2014-2016-retagged-maor-2025.csv"]
    if hashlib.sha256(table.read_bytes()).hexdigest() != expected_table:
        raise ValueError("S19A checksum mismatch")
    waves = {}
    for clip in range(1204, 1423):
        file = audio / f"{clip}.wav"
        if hashlib.sha256(file.read_bytes()).hexdigest() != digests[f"S07/{file.name}"]:
            raise ValueError(f"S07 checksum mismatch in {file.name}")
        if clip == 1390:
            continue
        with wave.open(str(file), "rb") as source:
            if (source.getframerate(), source.getnchannels(), source.getsampwidth()) != (RATE, 2, 2):
                raise ValueError(f"Unexpected WAV format in {file.name}")
            n = source.getnframes()
            raw = np.frombuffer(source.readframes(n), dtype="<i2").reshape(-1, 2)
        if len(raw) != n:
            raise ValueError(f"Truncated {file.name}")
        waves[clip] = raw

    mapped = []
    by_rec = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            wanted = (row["Tag"], row["Date"]) == ("sw061b", "02-03-2015")
            if line <= 219 and not wanted:
                raise ValueError(f"Unexpected deployment at line {line}")
            if not wanted:
                continue
            start = decimal(row["TsTo"])
            count = int(Decimal(row["nClicks"]))
            marks = [start] if start is not None and count > 0 else []
            for j in range(1, min(count, 41)) if marks else ():
                gap = decimal(row[f"ICI{j}"])
                if gap is None or gap <= 0:
                    break
                marks.append(marks[-1] + gap)
            slot = int(Decimal(row["Whale"]))
            by_rec[row["REC"]].extend((time, line, slot, ordinal)
                                      for ordinal, time in enumerate(marks))
            if line <= 219:
                mapped.append((line, row["REC"], slot, marks, bool(marks) and len(marks) == count,
                               start, decimal(row["Duration"])))
    rec_order = {rec: index for index, rec in enumerate(dict.fromkeys(row[1] for row in mapped))}
    mapped.sort(key=lambda row: (rec_order[row[1]], row[2], row[0]))
    crops = []
    for (clip, raw), (line, rec, slot, marks, complete, start, duration) in zip(waves.items(), mapped, strict=True):
        if start is None or duration is None or abs(len(raw) - RATE * (duration + 1)) > 2:
            counts["invalid_crop"] += 1
            continue
        crops.append(Crop(clip, line, rec, slot, start - Decimal(".5"), tuple(marks), complete, raw))
    for rec in by_rec:
        by_rec[rec].sort()
    return crops, by_rec


def components(crops, counts):
    edges = defaultdict(list)
    rec_parent = {crop.rec: crop.rec for crop in crops}

    def rec_root(rec):
        while rec_parent[rec] != rec:
            rec = rec_parent[rec]
        return rec

    for first, second in combinations(crops, 2):
        nominal = first.frame(second.origin)
        lower = max(nominal - 600, 1200 - len(second.raw))
        upper = min(nominal + 600, len(first.raw) - 1200)
        if lower > upper:
            continue
        shifts = []
        for shift in range(lower, upper + 1):
            start = max(0, shift)
            end = min(len(first.raw), shift + len(second.raw))
            if not np.array_equal(first.raw[start:start + 8], second.raw[start - shift:start - shift + 8]):
                continue
            if np.array_equal(first.raw[start:end], second.raw[start - shift:end - shift]):
                shifts.append(shift)
        if len(shifts) == 1:
            shift = shifts[0]
            edges[first.clip].append((second.clip, shift))
            edges[second.clip].append((first.clip, -shift))
            rec_parent[rec_root(second.rec)] = rec_root(first.rec)
            counts["verified_pair"] += 1
        elif first.rec == second.rec:
            counts["same_rec_unresolved_alignment"] += 1
    roots, bad = {}, set()
    for crop in crops:
        clip = crop.clip
        if clip in roots:
            continue
        roots[clip] = (clip, 0)
        queue = [clip]
        for node in queue:
            for neighbor, shift in edges[node]:
                expected = (clip, roots[node][1] + shift)
                if neighbor not in roots:
                    roots[neighbor] = expected
                    queue.append(neighbor)
                elif roots[neighbor] != expected:
                    bad.add(clip)
    for clip in (1257, 1301, 1326, 1335):
        if clip in roots:
            bad.add(roots[clip][0])
    counts["pcm_components"] = len({root for root, _ in roots.values()})
    counts["excluded_components"] = len(bad)
    return {clip: root for clip, (root, _) in roots.items() if root not in bad}, {
        rec: rec_root(rec) for rec in rec_parent
    }


def isolated(crop, ordinal, by_rec):
    time = crop.marks[ordinal]
    return not any(
        (line, other) != (crop.line, ordinal) and abs(time - other_time) <= Decimal(".015")
        for other_time, line, _, other in by_rec[crop.rec]
    )


def cosine(x, y):
    denominator = np.linalg.norm(x) * np.linalg.norm(y)
    return float(np.sum(x * y) / denominator) if denominator else 0.0


def target_template(crop, ordinal, by_rec):
    history = [j for j in range(ordinal) if isolated(crop, j, by_rec)][-3:]
    snippets = []
    for j in history:
        center = crop.center(crop.marks[j])
        segment = None if center is None else crop.segment(center, HALF)
        if segment is None:
            continue
        norm = np.linalg.norm(segment)
        if norm:
            snippets.append(segment / norm)
    if len(snippets) < 2:
        return None
    result = np.mean(snippets, axis=0)
    norm = np.linalg.norm(result)
    return result / norm if norm else None


def nuisance_donor(crop, ordinal, by_rec):
    for j in reversed(range(ordinal)):
        if isolated(crop, j, by_rec):
            center = crop.center(crop.marks[j])
            return None if center is None else crop.segment(center, 780)
    return None


def fit_nuisance(y, center, template):
    core = y[center - 60:center + 60]
    energy = float(np.sum(core ** 2))
    if not energy:
        return None
    choices = []
    for shift in range(-12, 13):
        start = 780 - shift - 60
        donor_core = template[start:start + 120]
        gain = max(0.0, np.sum(donor_core * core) / max(1e-300, np.sum(donor_core ** 2)))
        loss = float(np.sum((core - gain * donor_core) ** 2))
        choices.append((loss, abs(shift), shift, gain))
    loss, _, shift, gain = min(choices)
    if not gain or loss > .5 * energy:
        return None
    result = np.zeros_like(y)
    start = center + shift - 780
    left, right = max(0, start), min(len(y), start + len(template))
    result[left:right] = gain * template[left - start:right - start]
    return result


def best_match(y, centers, target):
    frames = centers[:, None] + np.arange(-HALF, HALF)
    windows = y[frames]
    numerators = np.sum(windows * target[None, :, :], axis=(1, 2))
    norms = np.sqrt(np.sum(windows * windows, axis=(1, 2)))
    scores = np.divide(numerators, norms, out=np.zeros_like(numerators), where=norms > 0)
    best = int(np.argmax(scores))
    return float(scores[best]), int(centers[best])


def calibration_case(y, removal, offsets, search, injection, target, match):
    center = len(y) // 2
    methods = []
    for background in (y, y - removal):
        negative, _ = match(background, center + search, target)
        positives = []
        for offset in offsets:
            sample = center + offset
            mixture = background.copy()
            mixture[sample - HALF:sample + HALF] += injection
            score, found = match(mixture, center + search, target)
            positives.append((score, abs(found - sample), found - center))
        methods.append((negative, positives))
    return methods


def planted(crops, by_rec, roots, blocks, counts, audit, match, fit):
    donors = []
    for crop in crops:
        if crop.clip not in roots or not crop.complete or len(crop.marks) < 4:
            continue
        last = len(crop.marks) - 1
        if not isolated(crop, last, by_rec):
            continue
        target = target_template(crop, last, by_rec)
        center = crop.center(crop.marks[last])
        wavelet = None if center is None else crop.segment(center, HALF)
        if target is not None and wavelet is not None:
            wavelet = wavelet * tukey(2 * HALF, .25)[:, None]
            if np.linalg.norm(wavelet):
                donors.append((crop, target, wavelet))
    counts["eligible_final_donors"] = len(donors)
    used = set()
    cases = []
    for crop in crops:
        if crop.clip not in roots or not crop.complete:
            audit.append(("planted", crop.clip, "excluded_component_or_incomplete"))
            continue
        root = roots[crop.clip]
        if root in used:
            audit.append(("planted", crop.clip, "component_already_used"))
            continue
        reason = "no_isolated_nuisance_pair"
        for j in reversed(range(1, len(crop.marks))):
            time = crop.marks[j]
            if not isolated(crop, j, by_rec):
                continue
            template = nuisance_donor(crop, j, by_rec)
            center = crop.center(time)
            if template is None or center is None:
                continue
            y = crop.segment(center, 3600)
            if y is None:
                reason = "missing_nuisance_context"
                continue
            if any(2280 <= abs(crop.frame(other) - center) <= 3240
                   for other, *_ in by_rec[crop.rec]):
                reason = "marked_clean_window"
                continue
            break
        else:
            audit.append(("planted", crop.clip, reason))
            continue
        legal = [(d, target, wavelet) for d, target, wavelet in donors
                 if d.rec == crop.rec and d.slot != crop.slot and roots[d.clip] != root and d.marks[-1] < time]
        if not legal:
            audit.append(("planted", crop.clip, "no_earlier_other_slot_donor"))
            continue
        donor, target, wavelet = min(legal, key=lambda item: (time - item[0].marks[-1], item[0].clip))
        removal = fit(y, 3600, template)
        if removal is None:
            audit.append(("planted", crop.clip, "poor_nuisance_fit"))
            continue
        if any(abs(cosine(target, removal[3600 + k - HALF:3600 + k + HALF])) > .85 for k in OFFSETS):
            audit.append(("planted", crop.clip, "template_ambiguity"))
            continue
        norm = np.linalg.norm(y[3600 - HALF:3600 + HALF])
        injection = wavelet * (10 ** (-12 / 20) * norm / np.linalg.norm(wavelet))
        cases.append(dict(clip=crop.clip, donor=donor.clip, rec=crop.rec, block=blocks[crop.rec],
                          masked=calibration_case(y, removal, OFFSETS, MASKED_SEARCH, injection, target, match),
                          clean=calibration_case(y, removal, CLEAN_OFFSETS, CLEAN_SEARCH, injection, target, match)))
        used.add(root)
    return cases


def local_mark(crop, at, target, by_rec, by_line, positive, match, fit):
    center = crop.frame(at)
    y = crop.segment(center, 1800)
    if y is None:
        return None
    available = sorted((abs(at - t), t, line, ordinal) for t, line, slot, ordinal in by_rec[crop.rec]
                       if slot != crop.slot and abs(crop.frame(t) - center) <= 600 and line in by_line)
    search = np.arange(1200, 2401)
    removal = np.zeros_like(y)
    nuisance = False
    for _, t, line, ordinal in available:
        template = nuisance_donor(by_line[line], ordinal, by_rec)
        if template is None:
            continue
        anchor = crop.center(t)
        if anchor is None:
            continue
        relative = 1800 + anchor - center
        if positive and abs(relative - 1800) < 180:
            return None
        fitted = fit(y, relative, template)
        if fitted is not None:
            removal = fitted
            search = search[np.abs(search - relative) > 120]
            nuisance = True
            break
    scores = []
    for samples in (y, y - removal):
        value, found = match(samples, search, target)
        scores.append((value, abs(found - 1800)))
    return scores, nuisance


def broad(crops, by_rec, roots, blocks, audit, match, fit):
    by_line = {crop.line: crop for crop in crops if crop.clip in roots and crop.complete}
    cases = []
    for stratum, back in (("last", 1), ("internal", 2)):
        used = set()
        for crop in crops:
            root = roots.get(crop.clip)
            if root is None or root in used or not crop.complete or len(crop.marks) < 4:
                audit.append((stratum, crop.clip, "component_or_incomplete_or_short"))
                continue
            ordinal = len(crop.marks) - back
            at = crop.marks[ordinal]
            target = target_template(crop, ordinal, by_rec)
            if target is None:
                audit.append((stratum, crop.clip, "prefix"))
                continue
            duplicate = any(crop.frame(t) == crop.frame(at) and (line, j) != (crop.line, ordinal)
                            for t, line, _, j in by_rec[crop.rec])
            neighbor = any(abs(t - at) <= Decimal(".005") for j, t in enumerate(crop.marks) if j != ordinal)
            placebo = crop.marks[0] - Decimal(".050")
            if duplicate or neighbor or any(abs(t - placebo) <= Decimal(".008") for t, *_ in by_rec[crop.rec]):
                audit.append((stratum, crop.clip, "ambiguous_mark_or_marked_placebo"))
                continue
            case = local_mark(crop, at, target, by_rec, by_line, True, match, fit)
            control = local_mark(crop, placebo, target, by_rec, by_line, False, match, fit)
            if case is None or control is None:
                audit.append((stratum, crop.clip, "missing_or_unresolved_local_window"))
                continue
            scores, nuisance = case
            negatives, _ = control
            methods = [(negative, [(score, error, None)])
                       for (negative, _), (score, error) in zip(negatives, scores, strict=True)]
            cases.append(dict(clip=crop.clip, rec=crop.rec, block=blocks[crop.rec],
                              stratum=stratum, nuisance=nuisance, broad=methods))
            used.add(root)
    return cases


def decisions(cases, regime):
    rows = []
    for case in cases:
        training = [other for other in cases if other["block"] != case["block"]]
        if len(training) < 20:
            rows.append(dict(case, scored=None))
            continue
        scores = []
        for method, (negative, positives) in enumerate(case[regime]):
            background = sorted(other[regime][method][0] for other in training)
            threshold = background[math.ceil(.95 * len(background)) - 1]
            hits = sum(value > threshold and error <= 60 for value, error, _ in positives)
            scores.append((hits, len(positives), int(negative > threshold), threshold))
        rows.append(dict(case, scored=scores))
    return rows


def totals(rows):
    return [[sum(row["scored"][m][k] for row in rows) for k in (0, 1, 2)] for m in range(2)]


def aggregated(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["scored"] is not None:
            groups[row["rec"]].append(row)
    return dict(
        support={rec: len(part) for rec, part in sorted(groups.items())},
        counts=totals([row for part in groups.values() for row in part]),
        by_rec={rec: totals(part) for rec, part in sorted(groups.items())},
    )


def evaluate(audio, table, match=best_match, fit=fit_nuisance, decide=decisions):
    counts = Counter()
    audit = []
    crops, by_rec = read_inputs(audio, table, counts)
    roots, blocks = components(crops, counts)
    raw_primary = planted(crops, by_rec, roots, blocks, counts, audit, match, fit)
    raw_broad = broad(crops, by_rec, roots, blocks, audit, match, fit)
    rows = {regime: decide(raw_primary, regime) for regime in ("masked", "clean")}
    rows.update({stratum: decide([row for row in raw_broad if row["stratum"] == stratum], "broad")
                 for stratum in ("last", "internal")})
    summary = {key: aggregated(value) for key, value in rows.items()}
    for stratum in ("last", "internal"):
        summary[stratum]["with_nuisance"] = aggregated([row for row in rows[stratum] if row["nuisance"]])
    supported = {rec for rec, n in summary["masked"]["support"].items() if n >= 5}
    summary["floor"] = dict(recs=len(supported), recipients=sum(summary["masked"]["support"][rec] for rec in supported))
    def rate(table, method, k):
        return float(np.mean([triplets[method][k] / (triplets[method][1] if k == 0 else n)
                              for n, triplets in table.values()])) if table else None

    comparable = {regime: {rec: (summary[regime]["support"][rec], summary[regime]["by_rec"][rec])
                           for rec in sorted(supported)} for regime in ("masked", "clean")}
    summary["rates"] = {
        regime: {"recovery": [rate(table, m, 0) for m in range(2)],
                 "negative": [rate(table, m, 2) for m in range(2)]}
        for regime, table in comparable.items()
    }
    summary["omission_deltas"] = {
        rec: difference for rec in sorted(supported)
        if len(supported) > 1
        for remaining in [{key: value for key, value in comparable["masked"].items() if key != rec}]
        for difference in [rate(remaining, 1, 0) - rate(remaining, 0, 0)]
    }
    summary["verdict"] = "insufficient support"
    if len(supported) >= 3 and summary["floor"]["recipients"] >= 30:
        ordinary, projected = summary["rates"]["masked"]["recovery"]
        clean_ordinary, clean_projected = summary["rates"]["clean"]["recovery"]
        old_alarm, new_alarm = summary["rates"]["masked"]["negative"]
        largest = min(supported, key=lambda rec: (-summary["masked"]["support"][rec], rec))
        delta = projected - ordinary
        passes = (delta >= .10 and new_alarm - old_alarm <= .02 and delta > clean_projected - clean_ordinary
                  and summary["omission_deltas"][largest] > 0)
        summary["verdict"] = "lead" if passes else "registered gain failed"
    summary["screen"] = dict(sorted(counts.items()))
    summary["exclusions"] = dict(sorted(Counter(f"{stage}:{reason}" for stage, _, reason in audit).items()))
    summary["uncalibrated"] = {key: sum(row["scored"] is None for row in value) for key, value in rows.items()}
    return summary, rows, audit


def main(match=best_match, fit=fit_nuisance, decide=decisions):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("--audit", type=Path, help="private output with every opportunity and exclusion")
    args = parser.parse_args()
    summary, rows, exclusions = evaluate(args.audio, args.table, match, fit, decide)
    print(json.dumps(summary, sort_keys=True, indent=2))
    if args.audit:
        args.audit.write_text(json.dumps(dict(rows=rows, exclusions=exclusions), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
