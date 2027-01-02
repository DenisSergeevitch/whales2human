"""Independent, windowed replay of the frozen hearing-the-middle plan.

Usage: python -IB check.py EXPERIMENT S01 MAY REMOTE REFERENCE OUT
No import of the original implementation. All paths are explicit. Source data
stay local and unchanged; only OUT receives a compact audit summary.
"""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction
import hashlib
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
import xlrd

TAGS = {
    "078a",
    "085a",
    "090a",
    "091b",
    "097a",
    "100b",
    "106a",
    "114b",
    "115b",
    "119a",
    "133b",
    "134a",
}
MODELS = "OUMCLR"
IDENTITY = ("mask", "panel", "period", "key", "file", "line")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def tab(path, sep="\t"):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=sep))


def verify_sources(exp, s01, may, remote):
    paths = {}
    for manifest, folder, prefix in [
        ("inputs.sha256", may, "S04/"),
        ("may-audio.sha256", may, "S04/"),
        ("paired-opening.sha256", remote, "Remote/"),
    ]:
        for line in (exp.parent / manifest).read_text().splitlines():
            h, name = line.split()
            if name.startswith(prefix):
                file = folder / Path(name).name
                assert digest(file) == h, (file.name, "digest")
                paths[file.stem, file.suffix] = file
    assert digest(s01) == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    assert len(paths) == 120
    return paths


def to_micro(v):
    try:
        return round(D(v) * 1_000_000)
    except (ValueError, ArithmeticError):
        return 0


def training(src):
    seen = set()
    records = []
    counts = Counter()
    tag_counts = Counter()
    for line, row in enumerate(tab(src, ","), 2):
        counts["total"] += 1
        tag = row["REC"][2:6]
        tag_counts[tag] += 1
        if tag not in TAGS:
            counts["other"] += 1
            continue
        a, b, c = [to_micro(row[f"ICI{k}"]) for k in (1, 2, 3)]
        key = (tag, D(row["TsTo"]), a, b)
        if key in seen:
            counts["duplicate"] += 1
            continue
        seen.add(key)
        if not (25000 <= a <= 500000 and 25000 <= b <= 500000):
            counts["opening"] += 1
            continue
        counts[tag] += 1
        counts["retained"] += 1
        allowed = 38000 <= c <= 462000
        counts["voting" if allowed else "nonvoting"] += 1
        records.append((a, b, c if allowed else -1))
    day_max = {
        max((t for t in tag_counts if t[:3] == d), key=lambda t: tag_counts[t])
        for d in {t[:3] for t in tag_counts if t[:3] != "061"}
    }
    assert day_max == TAGS and sum(counts[t] for t in TAGS) == len(records)
    return np.array(records, dtype=np.int64), counts


def rhythm(a, b):
    return np.where(10 * a < 9 * b, -1, np.where(9 * a > 10 * b, 1, 0))


def features(a, b):
    x = np.log(a)
    y = np.log(b)
    total = np.log(a + b)
    return {
        "O": np.stack((x, y), axis=-1),
        "U": np.stack((np.minimum(x, y), np.maximum(x, y)), axis=-1),
        "M": np.expand_dims(total, -1),
        "C": np.expand_dims(total, -1),
        "L": np.expand_dims(y, -1),
    }


class Predictor:
    def __init__(self, dataset):
        self.gaps = dataset[:, 2]
        self.classes = rhythm(dataset[:, 0], dataset[:, 1])
        self.vectors = features(dataset[:, 0] / 1000, dataset[:, 1] / 1000)
        self.candidates = np.arange(50, 451, dtype=np.int64)

    def estimate(self, a, b, k):
        candidates = self.candidates
        vec = features(a / k, b / k)
        mode = rhythm(a, b)
        fallback = min(450, max(50, round(Fraction(a + b, 2 * k))))
        result = {}
        for method in "OUMCL":
            delta = self.vectors[method] - vec[method]
            dist = (delta * delta).sum(axis=-1)
            if method == "C":
                dist[self.classes != mode] = np.inf
            near = np.argsort(dist, kind="stable")[:40]
            gaps = self.gaps[near[np.isfinite(dist[near])]]
            mask = (gaps[None, :] > 0) & (
                np.abs(gaps[None, :] - candidates[:, None] * 1000) <= 12000
            )
            votes = mask.sum(axis=1)
            n = int(votes.max())
            if n == 0:
                result[method] = (fallback, 0)
                continue
            total = (mask * gaps).sum(axis=1)
            best = np.flatnonzero(votes == n)
            within = np.abs(total[best] - candidates[best] * 1000 * n)
            result[method] = (int(candidates[best[np.argmin(within)]]), n)
        result["R"] = (min(450, max(50, round(Fraction(b, k)))), -1)
        return result


def source_rows(path, may):
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    for index in range(int(may), sheet.nrows):
        yield index + 1, sheet.row_values(index)


def repeated(xls_files):
    # Historical #1058 mask: all gaps, rounded to six decimal places, same
    # gap count, all <2 ms from the first prior nonexcluded row, no nonpositive gap.
    known = defaultdict(list)
    excluded = []
    count = 0
    for path in sorted(xls_files):
        for line, row in source_rows(path, False):
            count += 1
            t = [a for a in row if a != ""]
            sequence = tuple(round(b - a, 6) for a, b in zip(t, t[1:]))
            if any(g <= 0 for g in sequence):
                continue
            same = next(
                (
                    (key, p)
                    for key, p, old in known[len(sequence)]
                    if all(abs(a - b) < 0.002 for a, b in zip(sequence, old))
                ),
                None,
            )
            if same:
                excluded.append((path.stem, line, same[0], same[1]))
            else:
                known[len(sequence)].append((path.stem, line, sequence))
    return excluded, count


class Energy:
    """Integer cumulative squared difference, native samples, bounded read.

    For centre c, differences indexed c-half through c+half-1 inclusive.
    The previous sample for the first difference is included in the read.
    """

    def __init__(self, audio, start, stop):
        assert 0 <= start < stop <= audio.frames
        audio.seek(start)
        self.raw = audio.read(stop - start, dtype="int16", always_2d=True)[:, 0]
        assert len(self.raw) == stop - start
        self.start = start
        self.stop = stop
        self.k = audio.samplerate // 1000
        first_difference = np.diff(self.raw.astype(np.int64))
        self.partial = np.concatenate(([0], np.cumsum(first_difference * first_difference)))

    def at(self, centres):
        offset = centres - self.start - 1
        half = self.k // 2
        assert np.min(offset - half) >= 0 and np.max(offset + half) < len(self.partial), (
            offset,
            half,
        )
        return self.partial[offset + half] - self.partial[offset - half]

    def peak(self, left, right):
        assert left <= right, (left, right)
        centres = np.arange(left, right + 1, dtype=np.int64)
        energy = self.at(centres)
        p = int(np.argmax(energy))
        return int(centres[p]), int(energy[p])

    def clipped(self, x):
        lo = x - 3 * self.k - self.start
        hi = x + 3 * self.k - self.start + 1
        assert 0 <= lo < hi <= len(self.raw)
        raw = self.raw[lo:hi].astype(np.int32)
        return np.abs(raw).max() >= 32760


def anchors(row, may, fs):
    i = 4 if may else 0
    try:
        x, z = row[i], row[i + 2]
        if not all(isinstance(t, (int, float)) and np.isfinite(t) for t in (x, z)):
            return None
        return round(x * fs), round(z * fs)
    except IndexError:
        return None


def scores(energy, center, d, threshold, back=False):
    k = energy.k
    step = -1 if back else 1
    at = [center + step * k * delay for delay in (d, d - 30, d + 30)]
    hit, left, right = [int(energy.peak(t - 12 * k, t + 12 * k)[1] >= threshold) for t in at]
    return hit, left, right, hit - (left + right) / 2


def measure(audio, pair, predict):
    first, third = pair
    k = audio.samplerate // 1000
    if not (0 <= first < audio.frames and 0 <= third < audio.frames):
        return "outside", None
    if not (50 * k <= third - first <= 1000 * k):
        return "span", None
    if first < 510 * k:
        return "past", None
    if audio.frames - third < 510 * k:
        return "future", None
    # Isolate all accesses to the would-be forecast prefix. No future samples
    # are read before all candidate delays have been computed.
    prefix = Energy(audio, first - 510 * k, third + 4 * k)
    x, ex = prefix.peak(first - 3 * k, first + 3 * k)
    z, ez = prefix.peak(third - 3 * k, third + 3 * k)
    y, ey = prefix.peak(x + 20 * k, z - 20 * k)
    a, b = y - x, z - y
    if not (25 * k <= a <= 500 * k and 25 * k <= b <= 500 * k):
        return "gap", None
    noise = max(1.0, float(np.median(prefix.at(first + k * np.arange(-120, -20)))))
    floor = min(ex, ey, ez)
    if floor < 4 * noise:
        return "weak", None
    predictions = predict.estimate(a, b, k)
    threshold = max(10 * noise, floor / 16)
    forward = Energy(audio, z - 4 * k, third + 510 * k)
    # Retrospective clipping includes the third's ±3 ms, possibly after issue.
    clipped = prefix.clipped(x) or prefix.clipped(y) or forward.clipped(z)
    row = dict(
        k=k, first=first, third=third, x=x, y=y, z=z, noise=noise, weakest=floor, rail=int(clipped)
    )
    for model, (d, n) in predictions.items():
        row[model + "d"] = d
        row[model + "votes"] = n
        for label, score in [
            ("f", scores(forward, z, d, threshold)),
            ("b", scores(prefix, x, d, threshold, True)),
        ]:
            for field, value in zip(("hit", "left", "right", ""), score):
                row[model + label + field] = value
    return "scored", row


def base_identity(mask, path, line, may):
    key = path.stem if may else path.stem.rstrip("abcdefghijklmnopqrstuvwxyz")
    period = ("2018-05-23" if key.startswith("sw143") else "2018-05-20") if may else "20" + key[4:6]
    return dict(
        mask=mask,
        panel="May" if may else "Remote",
        period=period,
        key=key,
        file=path.stem,
        line=line,
    )


def run_files(paths, predict, excluded, chronological=False):
    audit = []
    events = []
    order_check = Counter()
    for stem, suffix in sorted(paths):
        if suffix != ".xls":
            continue
        path = paths[stem, suffix]
        may = not stem.startswith("CETI")
        if chronological and may:
            continue
        audio_path = paths[stem, ".flac" if may else ".WAV"]
        cache = {}
        with sf.SoundFile(audio_path) as f:
            assert f.samplerate == (60000 if may else 96000) and f.subtype == "PCM_16"
            assert f.channels == (2 if stem == "CETI22-027" else 1)
            for mask in ("primary",) if may else ("primary", "prefix"):
                retained = []
                preceding = None
                sheet = list(source_rows(path, may))
                if chronological:
                    sheet.sort(
                        key=lambda item: (
                            anchors(item[1], may, f.samplerate) or (float("inf"), float("inf")),
                            item[0],
                        )
                    )
                for line, row in sheet:
                    identity = base_identity(mask, path, line, may)
                    pair = anchors(row, may, f.samplerate)
                    if mask == "primary" and (stem, line) in excluded:
                        status = "repeated"
                        result = None
                    elif pair is None:
                        status = "missing"
                        result = None
                    else:
                        if preceding is not None and pair[0] < preceding:
                            order_check[mask, identity["panel"], "decreasing"] += 1
                        preceding = pair[0]
                        matches = [
                            (j, x, z)
                            for j, x, z in retained
                            if abs(pair[0] - x) <= 15 * f.samplerate // 1000
                            and abs(pair[1] - z) <= 15 * f.samplerate // 1000
                        ]
                        if matches:
                            status = "same_anchors"
                            result = None
                            order_check[mask, identity["panel"], "same_anchors"] += 1
                            if any(x > pair[0] for _, x, _ in matches):
                                order_check[mask, identity["panel"], "later retained anchor"] += 1
                        else:
                            retained.append((line, *pair))
                            if line not in cache:
                                cache[line] = measure(f, pair, predict)
                            status, result = cache[line]
                    audit.append(identity | {"status": status})
                    if result is not None:
                        events.append(identity | result)
        print(stem, len(cache), flush=True)
    print("ANCHOR ORDER CHECK", dict(order_check))
    return audit, events


def serialize(path, rows):
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def compare_table(ours, theirs, key):
    def index(rows):
        return {tuple(str(r[k]) for k in key): r for r in rows}

    a, b = index(ours), index(theirs)
    assert len(a) == len(ours) and len(b) == len(theirs)
    missing = set(b) - set(a)
    excess = set(a) - set(b)
    differences = Counter()
    examples = []
    for k in a.keys() & b.keys():
        assert set(a[k]) == set(b[k]), k
        for name, value in a[k].items():
            ref = b[k][name]
            if isinstance(value, (int, float, np.number)) and ref != "":
                equal = abs(value - float(ref)) <= 5.1e-10
            else:
                equal = str(value) == ref
            if not equal:
                differences[name] += 1
                if len(examples) < 15:
                    examples.append((k, name, value, ref))
    print(
        "COMPARE",
        len(a),
        len(b),
        "missing",
        len(missing),
        "excess",
        len(excess),
        "disagreements",
        dict(differences),
        "example",
        examples,
    )
    if missing or excess:
        print("missing/excess samples:", sorted(missing)[:10], sorted(excess)[:10])
    assert not (differences or missing or excess), "Reproduction mismatch"
    return differences, missing, excess


def sample_groups(rows):
    primary = [r for r in rows if r["mask"] == "primary"]
    prefix = [r for r in rows if r["mask"] == "prefix"]
    may = [r for r in primary if r["panel"] == "May"]
    remote = [r for r in primary if r["panel"] == "Remote"]
    groups = {
        "May": may,
        "May-clean": [r for r in may if not r["rail"]],
        "Remote": remote,
        "Remote-clean": [r for r in remote if not r["rail"]],
        "Remote-prefix": prefix,
        "Remote-prefix-clean": [r for r in prefix if not r["rail"]],
    }
    for period in sorted({r["period"] for r in primary}):
        groups[period] = [r for r in primary if r["period"] == period]
    for file in sorted({r["key"] for r in remote}):
        groups[file] = [r for r in remote if r["key"] == file]
    return groups


def weighted(rows, key, equal_periods):
    if equal_periods:
        groups = defaultdict(list)
        for r in rows:
            groups[r["period"]].append(key(r))
        return mean(mean(g) for g in groups.values())
    return mean(key(r) for r in rows)


def aggregate(events):
    scores = []
    contrasts = []
    for name, rows in sample_groups(events).items():
        by_date = name in ("May", "May-clean")
        rail = sum(r["rail"] for r in rows)
        for model in MODELS:
            metric = lambda field: weighted(rows, lambda r: r[model + field], by_date)
            scores.append(
                dict(
                    sample=name,
                    n=len(rows),
                    rail=rail,
                    model=model,
                    n_hit=sum(r[model + "fhit"] for r in rows),
                    hit=metric("fhit"),
                    left=metric("fleft"),
                    right=metric("fright"),
                    score=metric("f"),
                    back=metric("b"),
                    zero_votes=sum(r[model + "votes"] == 0 for r in rows),
                )
            )
            if model == "O":
                continue

            def gain(r, f="f"):
                return r["O" + f] - r[model + f]

            g = weighted(rows, gain, by_date)
            h = weighted(rows, lambda r: gain(r, "fhit"), by_date)
            b = weighted(rows, lambda r: gain(r, "b"), by_date)
            omit = []
            unit = "period" if by_date else "key"
            for drop in {r[unit] for r in rows}:
                rest = [r for r in rows if r[unit] != drop]
                if rest:
                    omit.append(weighted(rest, gain, by_date))
            apart = [r for r in rows if abs(r["Od"] - r[model + "d"]) > 24]
            contrasts.append(
                dict(
                    sample=name,
                    n=len(rows),
                    rail=rail,
                    rival=model,
                    gain=g,
                    hit_gain=h,
                    back_gain=b,
                    adjusted=g - b,
                    omit_min=min(omit) if omit else "",
                    omit_max=max(omit) if omit else "",
                    wins=sum(gain(r) > 0 for r in rows),
                    losses=sum(gain(r) < 0 for r in rows),
                    ties=sum(gain(r) == 0 for r in rows),
                    apart=len(apart),
                    O_only=sum(r["Ofhit"] == 1 and r[model + "fhit"] == 0 for r in apart),
                    rival_only=sum(r["Ofhit"] == 0 and r[model + "fhit"] == 1 for r in apart),
                    both=sum(r["Ofhit"] == 1 and r[model + "fhit"] == 1 for r in apart),
                )
            )
    return scores, contrasts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("experiment", "s01", "may", "remote", "reference", "out"):
        p.add_argument(name, type=Path)
    p.add_argument(
        "--chronological",
        action="store_true",
        help="extra post hoc Remote anchor-order sensitivity",
    )
    a = p.parse_args()
    a.out.mkdir()
    paths = verify_sources(a.experiment, a.s01, a.may, a.remote)
    records, fit = training(a.s01)
    print("FIT", dict(sorted(fit.items())))
    ref_fit = {r["item"]: int(r["value"]) for r in tab(a.reference / "fit.tsv")}
    print("fit differences", [(k, v, fit[k]) for k, v in ref_fit.items() if v != fit[k]])
    mask, n = repeated(
        [p for (stem, suffix), p in paths.items() if stem.startswith("CETI") and suffix == ".xls"]
    )
    listed = [
        (r["file"], int(r["line"]), r["previous"], int(r["previous_line"]))
        for r in tab(a.experiment / "repeats.tsv")
    ]
    print("repeated mask", n, len(mask), "exact match", mask == listed)
    assert mask == listed and n == 1184
    audit, events = run_files(paths, Predictor(records), {(name, line) for name, line, *_ in mask})
    print(
        "PRIMARY EVENTS",
        Counter(r["panel"] for r in events if r["mask"] == "primary"),
        "ALL",
        len(events),
    )
    print("Audit:")
    compare_table(audit, tab(a.reference / "private-audit.tsv"), IDENTITY)
    print("Events:")
    compare_table(events, tab(a.reference / "private-events.tsv"), IDENTITY)
    scores, contrasts = aggregate(events)
    print("Score:")
    compare_table(scores, tab(a.reference / "score.tsv"), ("sample", "model"))
    print("Contrast:")
    compare_table(contrasts, tab(a.reference / "contrast.tsv"), ("sample", "rival"))
    # Retain derived counts, not data-derived per-row timestamps, in the portable result folder.
    serialize(a.out / "score.tsv", scores)
    serialize(a.out / "contrast.tsv", contrasts)
    for row in contrasts:
        if row["sample"] in ("May", "Remote"):
            print(
                "VERDICT INPUT",
                row["sample"],
                row["rival"],
                row["gain"],
                row["adjusted"],
                row["omit_min"],
            )
    summary = {(r["sample"], r["rival"]): r for r in contrasts}
    for model in "UMCLR":
        left = summary["May", model]
        right = summary["Remote", model]
        ok = all(
            r["gain"] >= 0.05 and r["adjusted"] > 0 and r["omit_min"] > 0 for r in (left, right)
        )
        print("VERDICT", model, "PASS" if ok else "FAIL")
    if a.chronological:
        _, alter_events = run_files(
            paths, Predictor(records), {(name, line) for name, line, *_ in mask}, True
        )
        base_events = [r for r in events if r["panel"] == "Remote"]
        for label in ("primary", "prefix"):
            before = {tuple(r[k] for k in IDENTITY) for r in base_events if r["mask"] == label}
            after = {tuple(r[k] for k in IDENTITY) for r in alter_events if r["mask"] == label}
            print(
                "CHRONOLOGICAL",
                label,
                "n",
                len(before),
                len(after),
                "removed",
                len(before - after),
                "added",
                len(after - before),
            )
            for model in "UMCLR":
                subset = [r for r in alter_events if r["mask"] == label]
                gain = mean(r["Of"] - r[model + "f"] for r in subset)
                print("CHRONOLOGICAL GAIN", label, model, gain)


if __name__ == "__main__":
    main()
