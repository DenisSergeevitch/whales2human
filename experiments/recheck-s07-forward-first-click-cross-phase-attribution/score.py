"""Forward attribution of catalogue labels from pinned S07 first clicks."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from hashlib import blake2b, sha256
from itertools import combinations
import json
import math
import os
from pathlib import Path
import subprocess
import wave

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.ndimage import maximum_filter1d
from sklearn.linear_model import LogisticRegression

FS = 120000
CLIPS = tuple(i for i in range(1204, 1423) if i != 1390)
CENTER = 60000
MANIFEST = "experiments/stereo-caller-label.sha256"
MANIFEST_SHA = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TAPER = np.hanning(240)
FREQ = np.fft.rfftfreq(240, 1 / FS)
BANDS = [(FREQ >= lo) & (FREQ < hi)
         for lo, hi in zip((2000, 4000, 12000, 16000, 32000),
                           (4000, 12000, 16000, 32000, 45000))]
PHASE_MASK = BANDS[1] | BANDS[3]
LAG_TICKS = np.arange(-128, 129)


def verify(wavs, table):
    root = Path(__file__).resolve().parents[2]
    path = root / MANIFEST
    raw = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", f"HEAD:{MANIFEST}"], cwd=root)
    if sha256(raw).hexdigest() != MANIFEST_SHA:
        raise ValueError("Manifest differs from the pinned version")
    for row in raw.decode().splitlines():
        digest, relative = row.split(maxsplit=1)
        file = table if relative.startswith("S19A/") else wavs / Path(relative).name
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input hash mismatch: {relative}")


def read_wav(path):
    with wave.open(str(path)) as source:
        if (source.getframerate(), source.getnchannels(), source.getsampwidth(),
                source.getcomptype()) != (FS, 2, 2, "NONE"):
            raise ValueError(f"Not 120 kHz stereo PCM16: {path.name}")
        return np.frombuffer(source.readframes(source.getnframes()), "<i2").reshape(-1, 2)


def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(zip(range(2, 220), csv.DictReader(source)))
    if len(rows) != 218 or any(row["Tag"] != "sw061b" for _, row in rows):
        raise ValueError("Wrong set of source lines")
    order = {rec: i for i, rec in enumerate(dict.fromkeys(row["REC"] for _, row in rows))}
    rows.sort(key=lambda item: (order[item[1]["REC"]], int(float(item[1]["Whale"])), item[0]))
    result = []
    for clip, (line, row) in zip(CLIPS, rows):
        arrival, duration = float(row["TsTo"]), float(row["Duration"])
        expected = int(float(row["nClicks"]))
        marks = [arrival]
        for i in range(1, min(expected, 41)):
            gap = float(row.get(f"ICI{i}") or 0)
            if not math.isfinite(gap) or gap <= 0:
                break
            marks.append(marks[-1] + gap)
        label = float(row["Focal"]) if row["Focal"].strip() else None
        result.append(dict(clip=clip, line=line, rec=row["REC"], time=arrival,
                           duration=duration, marks=marks, incomplete=len(marks) != expected,
                           label=label if label in (0, 1) else None))
    return result


def components(audio):
    """Forward PCM links from #83, using its channel-1 anchors and 50 ms rule."""
    seen = defaultdict(list)
    groups = {i: i for i in audio}
    for clip, pcm in audio.items():
        magnitude = np.abs(pcm[:, 0].astype(np.int32))
        left = maximum_filter1d(magnitude, 120, origin=59)
        right = maximum_filter1d(magnitude[::-1], 120, origin=59)
        peak = 1 + np.flatnonzero((magnitude[1:-1] > left[:-2])
                                 & (magnitude[1:-1] > right[:-2][::-1]))
        pending = []
        for i in peak[(peak >= 120) & (peak + 120 < len(pcm))]:
            key = blake2b(pcm[i-120:i+121].tobytes(), digest_size=16).digest()
            pending.append((key, i))
            for prior, j in seen[key]:
                if groups[prior] == groups[clip]:
                    continue
                other = audio[prior]
                before, after = min(i, j), min(len(pcm) - i, len(other) - j)
                bad = np.flatnonzero(np.any(
                    pcm[i-before:i+after] != other[j-before:j+after], axis=1))
                at = np.searchsorted(bad, before)
                lo = bad[at-1] + 1 if at else 0
                hi = bad[at] if at < len(bad) else before + after
                if hi - lo >= 6000 and np.unique(pcm[i-before+lo:i-before+hi, 0]).size >= 16:
                    old, new = max(groups[clip], groups[prior]), min(groups[clip], groups[prior])
                    groups = {k: new if v == old else v for k, v in groups.items()}
        for key, i in pending:
            seen[key].append((clip, i))
    if len(set(groups.values())) != 149:
        raise ValueError("Expected 149 PCM components")
    return groups


def lag_samples(tapered):
    spectra = np.fft.rfft(tapered, n=480, axis=0)
    cross = spectra[:, 0].conj() * spectra[:, 1]
    corr = np.fft.irfft(cross, n=480 * 32)[LAG_TICKS]
    index = int(np.argmax(corr))
    if index in (0, len(corr) - 1) or corr[index] <= 0:
        return None
    return float(LAG_TICKS[index] / 32)


def phase_terms(spectra, lag):
    cross = spectra[:, 0].conj() * spectra[:, 1]
    if np.any(np.abs(cross[PHASE_MASK]) == 0):
        return None
    terms = []
    for mask in (BANDS[1], BANDS[3]):
        unit = cross[mask] / np.abs(cross[mask])
        mean = np.mean(unit * np.exp(2j * np.pi * FREQ[mask] * lag / FS))
        terms.extend((mean.real, mean.imag))
    return np.array(terms)


def features(pcm):
    if len(pcm) <= CENTER + 179:
        return "window", {}
    search = pcm[CENTER-60:CENTER+61].astype(float)
    peak = CENTER - 60 + int(np.argmax(np.abs(search - search.mean(axis=0)).sum(axis=1)))
    click = pcm[peak-120:peak+120].astype(float)
    ambient = pcm[CENTER-3000:CENTER-600].astype(float)
    if np.max(np.abs(click)) >= 32735 or np.max(np.abs(ambient)) >= 32735:
        return "clip", {}
    click -= click.mean(axis=0)
    ambient -= ambient.mean(axis=0)
    level, noise = [20 * np.log10(np.maximum(1, np.sqrt(np.mean(x*x, axis=0))))
                    for x in (click, ambient)]
    snr = level - noise
    if np.any(snr < 6):
        return "snr", {}
    tapered = click * TAPER[:, None]
    spectra = np.fft.rfft(tapered, axis=0)
    power = np.abs(spectra)**2
    energy = np.array([power[mask].sum(axis=0) for mask in BANDS])
    if np.any(energy.sum(axis=0) <= 0):
        return "spectrum", {}
    fractions = np.log10(np.maximum(1e-12, energy[1:] / energy.sum(axis=0)))
    lag = lag_samples(tapered)
    if lag is None:
        return "lag", {}
    phase = phase_terms(spectra, lag)
    if phase is None:
        return "phase", {}
    base = np.r_[level, snr, fractions.T.ravel(), fractions[:, 0] - fractions[:, 1], lag]
    return None, dict(peak=peak, base=base, phase=phase, spectra=spectra)


def measure(rows, audio, groups, feature_fn):
    all_marks = sorted((t, row["line"], i) for row in rows for i, t in enumerate(row["marks"]))
    clock = [m[0] for m in all_marks]
    by_group = defaultdict(set)
    for row in rows:
        by_group[groups[row["clip"]]].add(row["rec"])
    for row in rows:
        pcm = audio[row["clip"]]
        if abs(len(pcm) - FS * (row["duration"] + 1)) > 2:
            raise ValueError(f"Duration disagrees at clip {row['clip']}")
        row["frames"] = len(pcm)
        row["group"] = groups[row["clip"]]
        t = row["time"]
        nearby = all_marks[bisect_left(clock, t-0.003):bisect_right(clock, t+0.003)]
        competition = [m[0] for m in nearby if m[1:] != (row["line"], 0)]
        previous = bisect_left(clock, t-0.025) < bisect_left(clock, t-0.005)
        row["post_cutoff"] = any(mark > t+0.0015 for mark in competition)
        reason, values = feature_fn(pcm)
        gates = [(row["label"] is None, "label"), (reason == "window", "window"),
                 (reason == "clip", "clip"), (bool(competition), "collision"),
                 (previous, "ambient_mark"), (reason is not None, reason),
                 (len(by_group[row["group"]]) != 1, "cross_rec_pcm")]
        row["exclusion"] = next((name for blocked, name in gates if blocked), None)
        row["flags"] = [name for blocked, name in gates if blocked and name is not None]
        row.update(values)


def edge_pairs(rows, key):
    edges = []
    for a, b in combinations(sorted(rows, key=lambda r: r["line"]), 2):
        if a["group"] != b["group"]:
            weight = key(a, b)
            if weight is not None:
                edges.append(((*weight, a["line"], b["line"]), a, b))
    used = set()
    for _, a, b in sorted(edges, key=lambda edge: edge[0]):
        if a["line"] not in used and b["line"] not in used:
            used.update((a["line"], b["line"]))
            yield a, b


def donor_key(a, b):
    delta = np.abs(a["base"] - b["base"])
    time = abs(a["time"] - b["time"])
    if a["label"] == b["label"] and time <= 60 and delta[1] <= 3 and delta[3] <= 6:
        return np.sqrt(np.mean(delta[8:12]**2)), time


def challenge_key(a, b):
    delta = np.abs(a["base"] - b["base"])
    time = abs(a["time"] - b["time"])
    if (a["label"] != b["label"] and time <= 60
            and max(delta[:2]) <= 3 and max(delta[2:4]) <= 6):
        return time, sum(delta[:2])


def hybrid_phase(target, donor):
    spectra = target["spectra"].copy()
    donor_right = donor["spectra"][:, 1]
    unit = np.divide(donor_right, np.abs(donor_right),
                     out=np.ones_like(donor_right), where=np.abs(donor_right) != 0)
    spectra[:, 1] = np.abs(spectra[:, 1]) * unit
    lag = lag_samples(np.fft.irfft(spectra, n=240, axis=0))
    return None if lag is None else phase_terms(spectra, lag)


def usable_training(rows):
    classes = Counter(row["label"] for row in rows)
    return len(rows) >= 20 and min(classes[0], classes[1]) >= 5


def matrix(rows, feature):
    return np.array([r["base"] if feature == "base" else np.r_[r["base"], r[feature]]
                     for r in rows])


def fit_predict(x, y, test):
    sd = x.std(axis=0)
    sd[sd == 0] = 1
    mean = x.mean(axis=0)
    fit = LogisticRegression(C=1, solver="liblinear", tol=1e-8,
                             max_iter=10000, random_state=137)
    fit.fit((x-mean)/sd, y)
    return fit.predict_proba((test-mean)/sd)[:, 1]


def predict(train, test, features_to_fit, fit_fn):
    y = np.array([r["label"] for r in train])
    probs = {key: fit_fn(matrix(train, key), y, matrix(test, key))
             for key in features_to_fit}
    probs["prevalence"] = np.full(len(test), y.mean())
    return [{key: float(p[i]) for key, p in probs.items()} for i in range(len(test))]


def count_pair(a, b):
    if a["label"] == 0:
        a, b = b, a
    scores = {}
    for name in ("base", "phase", "placebo"):
        d = a["panel"][name] - b["panel"][name]
        scores[name] = 0.5 if abs(d) <= 1e-12 else float(d > 0)
    return dict(focal=a["line"], other=b["line"], scores=scores)


def score(rows, fit_fn, hybrid_fn):
    order = defaultdict(list)
    for row in rows:
        order[row["rec"]].append(row)
    recs = sorted(order, key=lambda k: (min(r["time"] for r in order[k]), k))
    beginning = {k: min(r["time"]-0.5 for r in order[k]) for k in recs}
    end = {k: max(r["time"]-0.5+r["frames"]/FS for r in order[k]) for k in recs}
    donor_attempts, folds, pairs = [], [], []
    eligible = {k: [r for r in order[k] if r["exclusion"] is None] for k in recs}
    for group in eligible.values():
        for a, b in edge_pairs(group, donor_key):
            values = hybrid_fn(a, b), hybrid_fn(b, a)
            accepted = all(value is not None for value in values)
            donor_attempts.append(dict(a=a["line"], b=b["line"], accepted=accepted))
            if accepted:
                a["placebo"], b["placebo"] = values
                a["donor"], b["donor"] = b["line"], a["line"]
    for i, rec in enumerate(recs):
        prior = [name for name in recs[:i] if end[name] < beginning[rec]]
        train = [row for k in prior for row in eligible[k]]
        test = eligible[rec]
        train_donors = [row for row in train if "donor" in row]
        test_donors = [row for row in test if "donor" in row]
        natural_ok = i >= 3 and bool(test) and usable_training(train)
        panel_ok = i >= 3 and bool(test_donors) and usable_training(train_donors)
        folds.append(dict(rec=rec, prior=prior, train=len(train), test=len(test),
                          donor_train=len(train_donors), donor_test=len(test_donors),
                          natural=natural_ok, panel=panel_ok))
        if natural_ok:
            for row, prob in zip(test, predict(train, test, ("base", "phase"), fit_fn)):
                row["natural"] = prob
        if panel_ok:
            fit = predict(train_donors, test_donors, ("base", "phase", "placebo"), fit_fn)
            for row, prob in zip(test_donors, fit):
                row["panel"] = prob
            for a, b in edge_pairs(test_donors, challenge_key):
                pairs.append(dict(rec=rec, **count_pair(a, b)))
    return folds, donor_attempts, pairs


def calibration(rows, field):
    active = [r for r in rows if field in r]
    keys = list(active[0][field]) if active else []
    cells = defaultdict(list)
    for r in active:
        cells[r["rec"], r["group"]].append(r)
    block_scores = defaultdict(list)
    for (rec, _), items in cells.items():
        block_scores[rec].append([np.mean([(r[field][k]-r["label"])**2 for r in items])
                                  for k in keys])
    block = {rec: dict(zip(keys, np.mean(scores, axis=0)))
             for rec, scores in block_scores.items()}
    brier = {k: float(np.mean([stats[k] for stats in block.values()])) for k in keys}
    bins = {}
    for k in keys:
        cells_by_probability = [[] for _ in range(5)]
        for r in active:
            p = r[field][k]
            cells_by_probability[min(4, int(p*5))].append((p, r["label"]))
        bins[k] = [dict(n=len(cell), probability=float(np.mean(cell, axis=0)[0]),
                        observed=float(np.mean(cell, axis=0)[1])) if cell else dict(n=0)
                   for cell in cells_by_probability]
    return dict(n=len(active), components=len(cells), recs=len(block), brier=brier,
                blocks=block, bins=bins)


def summarize(rows, groups, folds, donors, pairs):
    scores = defaultdict(list)
    for pair in pairs:
        scores[pair["rec"]].append(pair["scores"])
    block = {rec: {k: float(np.mean([s[k] for s in cases])) for k in cases[0]}
             for rec, cases in scores.items()}
    natural = calibration(rows, "natural")
    panel = calibration(rows, "panel")
    primary_scores = {k: float(np.mean([b[k] for b in block.values()]))
                      for k in next(iter(block.values()), {})}
    primary_loo = {
        drop: {k: float(np.mean([b["phase"]-b[k] for rec, b in block.items() if rec != drop]))
               for k in ("base", "placebo")}
        for drop in block if len(block) > 1
    }
    natural_loo = {
        drop: float(np.mean([b["base"]-b["phase"] for rec, b in natural["blocks"].items()
                            if rec != drop]))
        for drop in natural["blocks"] if natural["recs"] > 1
    }
    gain = natural["brier"].get("base", 0) - natural["brier"].get("phase", 0)
    enough_pairs = len(pairs) >= 20 and len(block) >= 3
    pair_pass = enough_pairs and all(primary_scores["phase"]-primary_scores[k] >= 0.10
                                     for k in ("base", "placebo")) and all(
        d > 0 for deltas in primary_loo.values() for d in deltas.values())
    enough_natural = natural["n"] >= 60 and natural["recs"] >= 3
    calib_pass = enough_natural and gain >= 0.01 and all(v > 0 for v in natural_loo.values())
    natural.update(gain=gain if natural["brier"] else None, loo=natural_loo,
                   decision="pass" if calib_pass else (
                       "criterion_not_met" if enough_natural else "coverage_unresolved"))
    natural["rec_calibration"] = [
        dict(rec=rec, n=len(items), observed=float(np.mean([r["label"] for r in items])),
             **{k: float(np.mean([r["natural"][k] for r in items]))
                for k in natural["brier"]})
        for rec in natural["blocks"]
        for items in [[r for r in rows if r["rec"] == rec and "natural" in r]]
    ]
    return dict(mapped=len(rows), pcm_groups=len(set(groups.values())),
                eligible=sum(r["exclusion"] is None for r in rows),
                exclusions=dict(Counter(r["exclusion"] for r in rows if r["exclusion"])),
                incomplete=sum(r["incomplete"] for r in rows),
                post_cutoff_competitor=sum(r["post_cutoff"] for r in rows),
                donor_pairs_attempted=len(donors), donor_pairs_accepted=sum(d["accepted"] for d in donors),
                folds=folds, natural=natural, panel=panel,
                primary=dict(n=len(pairs), recs=len(block), blocks=block,
                             scores=primary_scores, loo=primary_loo,
                             decision="pass" if pair_pass else (
                                 "failed" if enough_pairs else "coverage_unresolved")))


def run(wavs, table, groups_fn=components, feature_fn=features, fit_fn=fit_predict,
        hybrid_fn=hybrid_phase):
    verify(wavs, table)
    rows = load_rows(table)
    audio = {clip: read_wav(wavs / f"{clip}.wav") for clip in CLIPS}
    groups = groups_fn(audio)
    measure(rows, audio, groups, feature_fn)
    del audio
    folds, donors, pairs = score(rows, fit_fn, hybrid_fn)
    summary = summarize(rows, groups, folds, donors, pairs)
    ledger = []
    for row in rows:
        item = {k: v for k, v in row.items() if k not in ("spectra", "marks")}
        for key in ("base", "phase", "placebo"):
            if key in item:
                item[key] = item[key].tolist()
        ledger.append(item)
    return dict(summary=summary, rows=ledger, donors=donors, pairs=pairs)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wavs", type=Path)
    parser.add_argument("retag", type=Path)
    parser.add_argument("cases", type=Path, help="Private case ledger")
    return parser.parse_args()


def main():
    args = arguments()
    result = run(args.wavs, args.retag)
    args.cases.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n",
                          encoding="utf-8")
    summary = result["summary"]
    natural, panel, primary = (summary[k] for k in ("natural", "panel", "primary"))
    print(f"mapped={summary['mapped']} eligible={summary['eligible']} "
          f"pcm_components={summary['pcm_groups']}")
    print(f"strict_pairs={primary['n']} primary={primary['decision']} "
          f"scores={primary['scores']}")
    print(f"natural_starts={natural['n']} brier={natural['brier']} "
          f"calibration={natural['decision']}")
    print(f"placebo_panel_starts={panel['n']} brier={panel['brier']}")


if __name__ == "__main__":
    main()
