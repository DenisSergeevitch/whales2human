import argparse
import csv
import json
import os
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from math import log, log1p
from pathlib import Path
from random import Random
from statistics import mean, median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

PINS = (
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
)
TRACKS = {3: (0, 81356, 3, 4), 4: (0, 81356, 6, 5),
          8: (1, 85452, 8, 9), 9: (1, 85452, 11, 10)}
ROLES = ("Ali", "Daren")
MIN_GAP, MAX_GAP = Fraction(".050"), Fraction(".600")
NEWEST_AGE, OLDEST_AGE = Fraction(".100"), Fraction("1.350")
PAIR_MIN, PAIR_MAX = Fraction(".250"), Fraction(".750")
PRIMARY = (3, 8)


@dataclass(frozen=True)
class Mark:
    time: Fraction
    line: int
    optical: tuple | None


def read(paths):
    for path, expected in zip(paths, PINS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Input checksum differs: {path.name}")
    optical = defaultdict(list)
    with paths[2].open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            optical[int(row["session_id"]), Fraction(row["T_H0_clust"])].append((line, row))
    tracks = {(scene, role): [] for scene in TRACKS for role in ROLES}
    for file_number, path in enumerate(paths[:2]):
        lookup = {
            (session, f"scene{scene}", track): (scene, role)
            for scene, (file_id, session, *tracks_for_scene) in TRACKS.items()
            if file_id == file_number
            for role, track in zip(ROLES, tracks_for_scene)
        }
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for line, row in enumerate(csv.DictReader(stream), 2):
                if not row["track"]:
                    continue
                session, track = int(row["session_id"]), Fraction(row["track"])
                key = lookup.get((session, row["scene_id"], track))
                if key is None:
                    continue
                time = Fraction(row["T_H0"])
                matches = optical[session, time]
                position = None
                if len(matches) == 1:
                    optical_line, view = matches[0]
                    if (view["scene_id"] == row["scene_id"] and view["track"]
                            and Fraction(view["track"]) == track and view["final_ID"] == key[1]
                            and view["optical_subset"] == "1" and view["ref_anat_x_fov"]
                            and abs(Fraction(view["T_H0_loc"]) - time) <= Fraction(".001")):
                        try:
                            degrees = Fraction(view["ref_anat_x_fov"])
                        except ValueError:
                            degrees = None
                        if degrees is not None and abs(degrees) <= 59:
                            position = (optical_line, degrees)
                tracks[key].append(Mark(time, line, position))
    for track in tracks.values():
        track.sort(key=lambda mark: (mark.time, mark.line))
        if any(a.time >= b.time for a, b in zip(track, track[1:])):
            raise ValueError("Nonincreasing track clock")
    return tracks


def features(track, partner, partner_times, index):
    anchor = track[index]
    recent = track[max(0, index - 3):index + 1]
    own = [b.time - a.time for a, b in zip(recent, recent[1:])]
    if len(own) != 3 or any(not MIN_GAP <= gap <= MAX_GAP for gap in own):
        return None
    j = bisect_left(partner_times, anchor.time) - 1
    context = (0, 0, 0)
    if j >= 1:
        age = anchor.time - partner[j].time
        gap = partner[j].time - partner[j - 1].time
        if age <= MAX_GAP and MIN_GAP <= gap <= MAX_GAP:
            context = (1, float(age), log(float(gap)))
    candidates = [mark for mark in track[:index]
                  if mark.optical and NEWEST_AGE <= anchor.time - mark.time <= OLDEST_AGE]
    later = next((mark for mark in reversed(candidates) if anchor.time - mark.time <= MAX_GAP), None)
    earlier = None
    if later:
        earlier = next((mark for mark in reversed(candidates)
                        if PAIR_MIN <= later.time - mark.time <= PAIR_MAX), None)
    base = tuple(log(float(gap)) for gap in own) + context
    sample = None
    if earlier:
        span = later.time - earlier.time
        count_age_span = (len(candidates), float(anchor.time - later.time), float(span))
        motion = log1p(float(abs(later.optical[1] - earlier.optical[1]) / span))
        sample = (count_age_span, motion, (earlier.optical[0], later.optical[0]))
    missing = "no_recent_optical" if later is None else "no_earlier_optical" if sample is None else None
    return base, len(candidates), sample, missing


def collect(tracks):
    anchors = []
    for (scene, role), track in tracks.items():
        other = tracks[scene, ROLES[1 - ROLES.index(role)]]
        other_times = [mark.time for mark in other]
        file_id = TRACKS[scene][0]
        for i, mark in enumerate(track):
            record = dict(scene=scene, role=role, file=file_id, line=mark.line, time=mark.time)
            known = features(track, other, other_times, i)
            prefix = [candidate for candidate in other if candidate.time < mark.time]
            prefix_times = [candidate.time for candidate in prefix]
            changed = track[:i + 1] + [Mark(mark.time + Fraction(".001"), -1, (0, Fraction(42)))]
            at_cutoff = prefix + [Mark(mark.time, -2, (0, Fraction(-42)))]
            if known != features(changed, at_cutoff, prefix_times + [mark.time], i):
                raise AssertionError("Forecast changed after a cutoff perturbation")
            changed[i] = Mark(mark.time, mark.line, (0, Fraction(-42)))
            if known != features(changed, prefix, prefix_times, i):
                raise AssertionError("Anchor optical position altered the forecast")
            if known is None:
                anchors.append(dict(record, acoustic_history=False))
                continue
            acoustic, count, sample, missing = known
            next_mark = track[i + 1] if i + 1 < len(track) else None
            outcome = None
            if next_mark and next_mark.time - mark.time <= MAX_GAP:
                outcome = log(float(next_mark.time - mark.time))
            anchors.append(dict(record, acoustic_history=True, acoustic=acoustic, optical_count=count,
                                sample=sample, optical_missing=missing, outcome=outcome,
                                target_line=None if next_mark is None else next_mark.line,
                                target_time=None if next_mark is None else next_mark.time))
    return sorted(anchors, key=lambda row: (row["file"], row["time"], row["scene"], row["role"]))


def key(row, field):
    return row["file"], row[field]


def layout(rows):
    indices = np.array([i for i, row in enumerate(rows) if row["outcome"] is not None], dtype=int)
    endings = [(key(rows[i], "target_time"), i) for i in indices]
    endings.sort()
    times = [time for time, _ in endings]
    order = np.array([i for _, i in endings], dtype=int)
    prefixes = [order[:bisect_left(times, key(row, "time"))] for row in rows]
    if bisect_left([(0, Fraction(1)), (0, Fraction(2))], (0, Fraction(2))) != 1:
        raise AssertionError("Target at issue time entered training")
    return prefixes


def design_weights(features, prefixes):
    weights = np.full((len(features), len(features)), np.nan)
    slopes = weights.copy()
    for i, train in enumerate(prefixes):
        if len(train) < 12:
            continue
        past = features[train]
        center, scale = past.mean(axis=0), past.std(axis=0)
        active = np.ptp(past, axis=0) > 0
        standardized = np.zeros_like(past)
        point = np.zeros_like(center)
        standardized[:, active] = (past[:, active] - center[active]) / scale[active]
        point[active] = (features[i, active] - center[active]) / scale[active]
        matrix = standardized.T @ standardized + .1 * len(train) * np.eye(len(center))
        projections = np.linalg.solve(matrix, standardized.T)
        weights[i] = 0
        slopes[i] = 0
        weights[i, train] = 1 / len(train) + point @ projections
        slopes[i, train] = projections[-1]
    return weights, slopes


def values(matrix, outcomes):
    return matrix @ np.nan_to_num(outcomes, nan=0.)


def error(pred, outcomes, mask):
    return float(np.mean(np.abs(pred[mask] - outcomes[mask]))) if mask.any() else None


def pieces(rows, predictions, outcomes):
    scored = np.isfinite(outcomes) & np.isfinite(predictions["selection"])
    result = {}
    for scene in TRACKS:
        scene_mask = np.array([row["scene"] == scene for row in rows]) & scored
        result[scene] = {
            "n": int(scene_mask.sum()),
            "roles": {role: sum(bool(keep) and row["role"] == role for keep, row in zip(scene_mask, rows))
                      for role in ROLES},
            "mae": {name: error(pred, outcomes, scene_mask)
                    for name, pred in predictions.items() if name != "slope"},
        }
        if "slope" in predictions and scene_mask.any():
            result[scene]["median_slope"] = float(np.median(predictions["slope"][scene_mask]))
    return result


def verdict(scene_scores):
    if any(scene_scores[s]["n"] < 10 or min(scene_scores[s]["roles"].values()) < 2 for s in PRIMARY):
        return "unsupported"
    pooled = {name: mean(scene_scores[s]["mae"][name] for s in PRIMARY)
              for name in scene_scores[3]["mae"]}
    if (pooled["motion"] <= .95 * pooled["selection"]
            and all(pooled["motion"] < pooled[name] for name in ("acoustic", "last", "median"))
            and all(scene_scores[s]["mae"]["motion"] < scene_scores[s]["mae"]["selection"]
                    and scene_scores[s]["median_slope"] < 0 for s in PRIMARY)):
        return "pass"
    return "fail"


def gain(rows, pred, baseline, outcomes, keep=None):
    mask = np.isfinite(pred) & np.isfinite(baseline) & np.isfinite(outcomes)
    if keep is not None:
        mask &= keep
    gains = []
    for scene in PRIMARY:
        selected = mask & np.array([row["scene"] == scene for row in rows])
        if not selected.any():
            return None
        gains.append(error(baseline, outcomes, selected) - error(pred, outcomes, selected))
    return mean(gains)


def stability(rows, features, prefixes, pred, outcomes):
    retained = np.zeros(len(rows), dtype=bool)
    ending = {}
    mask = np.isfinite(outcomes) & np.isfinite(pred["motion"])
    lookup = defaultdict(list)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        role = row["scene"], row["role"]
        groups[role].append(i)
        if not mask[i]:
            continue
        lookup[role, row["sample"][2]].append(i)
        if role not in ending or row["time"] > ending[role]:
            retained[i] = True
            ending[role] = row["target_time"]
    delete_gains = []
    for group in lookup.values():
        keep = np.ones(len(rows), dtype=bool)
        keep[group] = False
        delete_gains.append(gain(rows, pred["motion"], pred["selection"], outcomes, keep))
    rng = Random(86)
    rotated_gains = []
    for _ in range(99):
        shifted = features.copy()
        for group in groups.values():
            if len(group) > 1:
                shifted[group, -1] = np.roll(features[group, -1], rng.randrange(1, len(group)))
        weights, _ = design_weights(shifted, prefixes)
        rotated_gains.append(gain(rows, values(weights, outcomes), pred["selection"], outcomes))
    valid_gains = [number for number in delete_gains if number is not None]
    valid_rotations = [number for number in rotated_gains if number is not None]
    return {
        "gain": gain(rows, pred["motion"], pred["selection"], outcomes),
        "disjoint_gain": gain(rows, pred["motion"], pred["selection"], outcomes, retained),
        "disjoint_counts": {scene: sum(bool(ok) and row["scene"] == scene for ok, row in zip(retained, rows))
                            for scene in TRACKS},
        "distinct_pairs": len(lookup),
        "maximum_reuses": max(map(len, lookup.values()), default=0),
        "deletion_gain_range": [min(valid_gains), max(valid_gains)] if valid_gains else None,
        "deletion_removed_scene": len(valid_gains) != len(delete_gains),
        "rotation_median_gain": median(valid_rotations) if valid_rotations else None,
    }


def calibration(rows, weights, slopes, own, outcomes, motion):
    rng = Random(186)
    order = sorted(np.flatnonzero(np.isfinite(outcomes)),
                   key=lambda i: (rows[i]["scene"], rows[i]["role"], rows[i]["time"]))
    distributions = [Counter(), Counter()]
    for _ in range(200):
        null = np.full(len(rows), np.nan)
        blocks = Counter()
        for i in order:
            group = rows[i]["scene"], rows[i]["role"]
            if blocks[group] % 8 == 0:
                common = rng.gauss(0, .15)
            blocks[group] += 1
            null[i] = own["median"][i] + common + rng.gauss(0, .15)
        injected = null + log(.90) * motion / log(2)
        for distribution, synthetic in zip(distributions, (null, injected)):
            synthetic_pred = {name: values(matrix, synthetic) for name, matrix in weights.items()}
            synthetic_pred.update(own, slope=values(slopes, synthetic))
            distribution[verdict(pieces(rows, synthetic_pred, synthetic))] += 1
    return dict(zip(("null", "injected"), distributions))


def analyze(anchors):
    wide = [row for row in anchors if row["acoustic_history"]]
    narrow = [row for row in wide if row["sample"] is not None]
    wide_prefixes, narrow_prefixes = layout(wide), layout(narrow)
    xw = np.array([row["acoustic"] for row in wide])
    xws = np.column_stack((xw, [(row["optical_count"], row["sample"] is not None) for row in wide]))
    xn = np.array([row["acoustic"] for row in narrow])
    xns = np.column_stack((xn, [row["sample"][0] for row in narrow]))
    xnm = np.column_stack((xns, [row["sample"][1] for row in narrow]))
    yw = np.array([row["outcome"] for row in wide], dtype=float)
    yn = np.array([row["outcome"] for row in narrow], dtype=float)
    wide_pred = {name: values(design_weights(x, wide_prefixes)[0], yw)
                 for name, x in (("acoustic", xw), ("selection", xws))}
    weights = {name: design_weights(x, narrow_prefixes)[0]
               for name, x in (("acoustic", xn), ("selection", xns))}
    weights["motion"], slopes = design_weights(xnm, narrow_prefixes)
    own = {"last": xn[:, 2], "median": np.median(xn[:, :3], axis=1)}
    narrow_pred = {name: values(matrix, yn) for name, matrix in weights.items()}
    narrow_pred.update(own, slope=values(slopes, yn))
    coverage = {}
    for scene in TRACKS:
        coverage[scene] = {}
        for role in ROLES:
            counters = Counter()
            for row in (row for row in anchors if row["scene"] == scene and row["role"] == role):
                counters["listed"] += 1
                if not row["acoustic_history"]:
                    counters["no_acoustic_history"] += 1
                    continue
                counters["wide_candidates"] += 1
                if row["sample"] is not None:
                    counters["narrow_candidates"] += 1
                else:
                    counters[row["optical_missing"]] += 1
                if row["outcome"] is None:
                    reason = "no_next" if row["target_line"] is None else "beyond_horizon"
                    counters[reason] += 1
                    if row["sample"] is not None:
                        counters[f"narrow_{reason}"] += 1
            coverage[scene][role] = counters
    availability = {}
    for scene in TRACKS:
        availability[scene] = {}
        for role in ROLES:
            availability[scene][role] = {}
            for label, usable in [("pair", True), ("no_pair", False)]:
                group = np.array([row["scene"] == scene and row["role"] == role
                                  and (row["sample"] is not None) == usable for row in wide])
                mask = group & np.isfinite(yw) & np.isfinite(wide_pred["acoustic"])
                availability[scene][role][label] = {
                    "anchors": int(group.sum()), "targets": int((group & np.isfinite(yw)).sum()),
                    "scored": int(mask.sum()),
                    "mae": {name: error(pred, yw, mask) for name, pred in wide_pred.items()},
                    "warmup": int((group & np.isfinite(yw) & ~np.isfinite(wide_pred["acoustic"])).sum()),
                }
    narrow_scores = pieces(narrow, narrow_pred, yn)
    summary = {
        "coverage": coverage, "wide": pieces(wide, wide_pred, yw), "availability": availability,
        "narrow": narrow_scores, "verdict": verdict(narrow_scores),
        "stability": stability(narrow, xnm, narrow_prefixes, narrow_pred, yn),
        "sensitivity": calibration(narrow, weights, slopes, own, yn, xnm[:, -1]),
        "narrow_warmup": {scene: sum(row["scene"] == scene and row["outcome"] is not None and not np.isfinite(p)
                                    for row, p in zip(narrow, narrow_pred["selection"]))
                          for scene in TRACKS},
    }
    for label, rows, pred in (("wide", wide, wide_pred), ("narrow", narrow, narrow_pred)):
        for i, row in enumerate(rows):
            row[label + "_prediction"] = {name: float(array[i]) if np.isfinite(array[i]) else None
                                           for name, array in pred.items()}
            row[label + "_absolute_error"] = {
                name: abs(float(array[i]) - row["outcome"])
                for name, array in pred.items()
                if name != "slope" and row["outcome"] is not None and np.isfinite(array[i])
            }
    cases = [{name: value for name, value in row.items() if name not in ("acoustic", "sample")}
             | ({"pair": row["sample"][2]} if row.get("sample") else {}) for row in anchors]
    return summary, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs=3, type=Path)
    parser.add_argument("--cases", type=Path, help="Write case locators and errors to a private file.")
    args = parser.parse_args()
    summary, cases = analyze(collect(read(args.inputs)))
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
