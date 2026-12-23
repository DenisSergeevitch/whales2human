"""Independent T02 recount. Requires NumPy; no imports from tempo_forecast.py.

Start with each role-2 cue rather than each role-1 target. Verify the event
manifest and predictions from tempo_forecast.py --events using least squares
on a ridge-augmented design (not normal equations or custom elimination).
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

TAGS = dict(zip(
    ("sw106a", "sw114a", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
     "2015-03-19", "2015-03-26", "2015-03-31"),
))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--events", type=Path, required=True)
    parser.add_argument("--identity-pairs", type=Path)
    parser.add_argument("--identity-exclusions", type=Path)
    parser.add_argument("--legacy-unscreened", action="store_true")
    args = parser.parse_args()
    assert hashlib.sha256(args.dialogues.read_bytes()).hexdigest() == (
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    recordings, onsets = defaultdict(list), defaultdict(list)
    tag_days = {**TAGS, **{b: TAGS[a] for a, b in (
        ("sw106a","sw106b"), ("sw114a","sw114b"), ("sw119a","sw119b"),
        ("sw078a","sw078b"), ("sw078a","sw078c"), ("sw090a","sw090b"))}}
    strata = defaultdict(lambda: defaultdict(list))
    with args.dialogues.open(newline="", encoding="utf-8-sig") as f:
        for number, r in enumerate(csv.DictReader(f), 2):
            name = r["REC"]
            tag = name[:6]
            if tag not in tag_days:
                continue
            n = int(r["nClicks"])
            gaps = np.array([float(r[f"ICI{k}"]) for k in range(1, n)])
            assert np.all(np.isfinite(gaps)) and np.all(gaps > 0)
            if int(r["Whale"]) == 1 and n >= 2:
                strata[tag_days[tag], n][tag].append((number, gaps))
            if tag not in TAGS:
                continue
            t = float(r["TsTo"])
            recordings[name].append(dict(row=number, role=int(r["Whale"]), t=t,
                                         n=n, end=t+gaps.sum(),
                                         span=gaps[:4].sum()))
            onsets[name[:6]].append((t, name))
    # Independent vectorized pair screen across tag groups, not call-by-call
    # combination enumeration. Preserve all pairs and compare exact locators.
    pair_map = {}
    for (day, _), by_tag in strata.items():
        for a, b in combinations(sorted(by_tag), 2):
            rows_a, ga = zip(*by_tag[a])
            rows_b, gb = zip(*by_tag[b])
            d = np.max(np.abs(np.array(ga)[:, None, :] -
                              np.array(gb)[None, :, :]), axis=2)
            for i, j in np.argwhere(d < .002):
                pair_map[tuple(sorted((rows_a[i], rows_b[j])))] = (day, d[i,j]*1000)
    assert all(pair in pair_map for pair in ((2259,2547),(2261,2549),(2263,2551)))
    if args.identity_pairs:
        with args.identity_pairs.open(newline="") as f:
            ref = {(int(r["row_a"]), int(r["row_b"])): (r["date"], float(r["max_gap_ms"]))
                   for r in csv.DictReader(f)}
        assert ref.keys() == pair_map.keys()
        for k, (day, delta) in pair_map.items():
            assert ref[k][0] == day and abs(ref[k][1]-delta) < 1e-9
    marked = {v for pair in pair_map for v in pair}
    disputed = set() if args.legacy_unscreened else marked
    rejected = {}
    # Independent duplicate screen across fragments of the same chosen tag.
    for seq in onsets.values():
        seq.sort()
        for i, (time, rec) in enumerate(seq):
            for t, other in seq[i+1:]:
                if t-time > .002:
                    break
                assert other == rec, "Cross-REC starts within 2 ms; review duplicates"
    selected = {}
    cue_coverage = Counter()
    for rec, calls in recordings.items():
        calls.sort(key=lambda c: (c["t"], c["row"]))
        for i, a in enumerate(calls):
            if a["role"] == 2 and a["n"] >= 5:
                cue_coverage["role2_five"] += 1
                if i == len(calls)-1:
                    cue_coverage["no_next_annotation"] += 1
                else:
                    following = calls[i+1]
                    margin = following["t"] - a["t"] - a["span"]
                    key = ("next_not_wearer" if following["role"] != 1 else
                           "short_target" if following["n"] < 5 else
                           "too_early" if margin < .25 else
                           "too_late" if margin > 10 else "passes_sequence_time")
                    cue_coverage[key] += 1
        for i, a in enumerate(calls[:-1]):
            b = calls[i+1]
            if (a["role"], b["role"]) != (2, 1) or min(a["n"], b["n"]) < 5:
                continue
            end5 = a["t"]+a["span"]
            if not .25 <= b["t"]-end5 <= 10:
                continue
            if sum(c["t"] == a["t"] for c in calls) != 1:
                continue
            if sum(c["t"] == b["t"] for c in calls) != 1:
                continue
            past = calls[:i]
            own = [c for c in reversed(past) if c["role"] == 1][:2]
            other = next((c for c in reversed(past) if c["role"] == 2), None)
            if len(own) != 2 or other is None:
                continue
            h = own+[other]
            if any(c["n"] < 5 or c["end"] >= a["t"] or
                   not 0 < a["t"]-c["t"] <= 60 or
                   sum(d["t"] == c["t"] for d in past) != 1 for c in h):
                continue
            if any(c["t"] <= end5 <= c["end"] for c in past):
                continue
            contaminated = [c["row"] for c in (own[1], own[0], b) if c["row"] in disputed]
            if contaminated:
                rejected[b["row"]] = (TAGS[rec[:6]], a["row"], tuple(contaminated))
                continue
            x = np.log([own[0]["span"], own[1]["span"], other["span"]]).tolist()
            x.extend(np.log1p([
                end5-own[0]["t"], own[0]["t"]-own[1]["t"], end5-other["t"],
                sum(a["t"]-30 <= c["t"] < a["t"] for c in past),
            ]).tolist())
            x.append(np.log(a["span"]))
            selected[b["row"]] = (TAGS[rec[:6]], a["row"], own[1]["row"],
                                  own[0]["row"], other["row"], x, np.log(b["span"]))
    if args.identity_exclusions:
        with args.identity_exclusions.open(newline="") as f:
            ref = {int(r["target"]): (r["date"], int(r["cue"]),
                                     tuple(map(int, r["disputed_rows"].split(";"))))
                   for r in csv.DictReader(f)}
        assert ref == rejected
    with args.events.open(newline="") as f:
        events = {int(r["target"]): r for r in csv.DictReader(f)}
    assert set(events) == set(selected), (set(events)-set(selected), set(selected)-set(events))
    dates = sorted({v[0] for v in selected.values()})
    scores = defaultdict(list)
    shifts = {}
    by_rec = defaultdict(list)
    for key, ref in events.items():
        by_rec[ref["rec"]].append(key)
    # Sort by target onset: eligible cue immediately precedes each target.
    for rec, keys in by_rec.items():
        onset = {c["row"]:c["t"] for c in recordings[rec]}
        keys.sort(key=lambda k: onset[k])
        if len(keys) > 1:
            shifts.update(zip(keys, keys[1:]+keys[:1]))
    for day in dates:
        train = [v for v in selected.values() if v[0] != day]
        for cols, model in [(7, "baseline"), (8, "enhanced")]:
            x = np.array([v[5][:cols] for v in train])
            y = np.array([v[6] for v in train])
            mu, sd = x.mean(axis=0), x.std(axis=0)
            sd[sd == 0] = 1
            z = (x-mu)/sd
            coef, *_ = np.linalg.lstsq(np.vstack((z, np.eye(cols))),
                                      np.r_[y-y.mean(), np.zeros(cols)], rcond=None)
            for key, v in selected.items():
                if v[0] != day:
                    continue
                ref = events[key]
                assert (ref["date"], *(int(ref[k]) for k in (
                    "cue", "prior0", "prior1", "prior_other"))) == v[:5]
                pred = y.mean()+((np.array(v[5][:cols])-mu)/sd) @ coef
                assert abs(pred-float(ref[model])) < 1e-9
                assert abs(v[6]-float(ref["y"])) < 1e-9
                assert abs(v[5][0]-float(ref["persistence"])) < 1e-9
                scores[(day, model)].append((pred-v[6])**2)
                if model == "enhanced":
                    if key in shifts:
                        zdecoy = np.array(v[5])
                        zdecoy[-1] = selected[shifts[key]][5][-1]
                        decoy = y.mean()+((zdecoy-mu)/sd) @ coef
                        assert abs(decoy-float(ref["decoy"])) < 1e-9
                    else:
                        assert not ref["decoy"]
            if model == "enhanced":
                print(day, "independent added slope", f"{coef[-1]:+.6f}")
    print(f"Independently reconstructed {len(selected)} events on {len(dates)} dates; "
          "all row locators and both sets of held-date predictions agree to 1e-9.")
    print("No selected-tag onsets within 2 ms across distinct REC groups.")
    print(f"Independently screened {len(pair_map)} candidate focal pairs, "
          f"{len(marked)} distinct rows; excluded {len(rejected)} opportunities; "
          f"verified {len(shifts)} rotated forecasts.")
    assert args.legacy_unscreened or not any(
        row in marked for k, v in selected.items() for row in (k, v[2], v[3]))
    print("Cue-first coverage (conditional on annotations):", dict(cue_coverage))
    for model in ("baseline", "enhanced"):
        print(model, f"{np.sqrt(np.mean([np.mean(scores[day, model]) for day in dates])):.6f}")


if __name__ == "__main__":
    main()
