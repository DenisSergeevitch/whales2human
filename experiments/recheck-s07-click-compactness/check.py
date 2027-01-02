"""Independently reconstruct S07 candidate eligibility, acoustic scores and matching."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from math import isfinite, log, log10
import os
from pathlib import Path
import subprocess
import wave

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
from scipy.signal import iirfilter, sosfiltfilt

RATE = 120000
LIMIT = 32112.64
FILTER = iirfilter(4, [1/30, 1/3], btype="bandpass", ftype="butter", output="sos")


def input_rows(wav_dir, csv_path):
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        fields = {name: i for i, name in enumerate(next(reader))}
        rows = []
        sections = []
        for line, row in zip(range(2, 220), reader):
            value = lambda key: row[fields[key]]
            rec = value("REC")
            if rec not in sections:
                sections.append(rec)
            origin, n = float(value("TsTo")), int(float(value("nClicks")))
            gaps = []
            for index in range(1, n):
                raw = value(f"ICI{index}")
                dt = float(raw) if raw else 0
                if not isfinite(dt) or dt <= 0:
                    break
                gaps.append(dt)
            elapsed = np.r_[0., np.cumsum(gaps)].tolist()
            rows.append((sections.index(rec), int(float(value("Whale"))), line,
                         rec, origin, n, gaps, elapsed, float(value("Duration"))))
    rows.sort(key=lambda r: r[:3])
    clips = [n for n in range(1204, 1423) if n != 1390]
    path = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    text = path.read_text() if path.is_file() else subprocess.check_output(
        ["git", "show", "HEAD:experiments/stereo-caller-label.sha256"], text=True)
    values = {line.split()[1]: line.split()[0] for line in text.splitlines()}
    assert hashlib.sha256(csv_path.read_bytes()).hexdigest() == next(
        digest for name, digest in values.items() if name.startswith("S19A/"))
    waveforms = {}
    for clip, row in zip(clips, rows, strict=True):
        wave_path = wav_dir / f"{clip}.wav"
        assert hashlib.sha256(wave_path.read_bytes()).hexdigest() == values[f"S07/{clip}.wav"]
        with wave.open(str(wave_path)) as stream:
            assert (stream.getframerate(), stream.getsampwidth(), stream.getnchannels()) == (RATE, 2, 2)
            signal = np.frombuffer(stream.readframes(stream.getnframes()), dtype="<i2").reshape(-1, 2)
        assert abs((1+row[-1])*RATE-len(signal)) <= 2
        waveforms[clip] = signal
    return dict(zip(clips, rows, strict=True)), waveforms


def nearest_peak(x, center):
    ix = np.arange(center-240, center+241)
    return int(ix[np.abs(x[ix]).argmax()])


def channel_measure(y, x, at, prev=None):
    p = nearest_peak(x, at)
    q = None if prev is None else nearest_peak(x, prev)
    if any(np.abs(y[where-360:where+361]).max() >= LIMIT
           for where in (p, q) if where is not None):
        return "rail", None
    left = np.mean(np.square(x[at-3600:at-2640]))
    right = np.mean(np.square(x[at+2640:at+3600]))
    background = (left+right)*.5

    def pulse(center):
        e = np.square(x[center-120:center+120])
        return e[90:150].sum(), e[:90].sum()+e[150:].sum()

    main, flank = pulse(p)
    subtract = [main-60*background, flank-180*background]
    if min(left, right, *subtract) <= 0:
        return "nonpositive", None
    if main < 960*background:
        return "low_snr", None
    comp = 10*log10(subtract[0])-10*log10(subtract[1])
    if q is None:
        return None, comp
    if x[q] == 0:
        return "nonpositive", None
    s = nearest_peak(x, at-1440)
    a, b = pulse(s)
    sham = 10*log10(a/b) if min(a, b) > 0 and max(abs(y[s-360:s+361])) < LIMIT else None
    d = [20*log10(abs(x[p])), 20*log10(abs(x[q])), 10*log10(background), 10*log10(right/left)]
    return None, (comp, d, 10*log10(main/flank), sham)


def nominate(rows):
    marks = defaultdict(list)
    for entry in rows.values():
        _, _, line, rec, origin, _, _, elapsed, _ = entry
        if isfinite(origin):
            marks[rec].extend((origin+t, line) for t in elapsed)
    counts = Counter(mapped=len(rows), nominal_marks=sum(row[5] for row in rows.values()))
    rejected = []
    candidates = defaultdict(list)
    for clip, data in rows.items():
        _, _, line, rec, origin, n, gaps, elapsed, _ = data
        invalid = n != len(elapsed) or len(np.unique(np.rint((np.array(elapsed)+.5)*RATE))) != n
        if invalid or not isfinite(origin):
            reason = "malformed_rows" if invalid else "missing_clock_rows"
            counts[reason] += 1
            rejected.append((clip, None, reason))
            continue
        for k in range(1, n-1):
            counts["interior"] += 1
            previous, following = gaps[k-1], gaps[k]
            t = origin+elapsed[k]
            prior = origin+elapsed[k-1]
            protected = [(prior-.004, prior+.004), (t-.004, t+.004), (t-.019, t-.005),
                         (t-.034, t-.018), (t+.018, t+.034)]
            reason = None
            if abs(previous-following) < .010 or min(previous, following) < .060:
                reason = "gap_screen"
            elif any(other != line and any(lo <= instant <= hi for lo, hi in protected)
                     for instant, other in marks[rec]):
                reason = "ambiguous"
            if reason:
                counts[reason] += 1
                rejected.append((clip, k+1, reason))
            else:
                candidates[rec].append((t, line, k, clip, previous, following, n))
    selected = []
    for entries in candidates.values():
        entries.sort()
        times = np.array([e[0] for e in entries])
        for group in np.split(np.arange(len(entries)), np.flatnonzero(np.diff(times) > .002)+1):
            joined = [entries[index] for index in group]
            _, left, right = zip(*[(r[4] > r[5], r[4], r[5]) for r in joined])
            agrees = max(left)-min(left) <= .002 and max(right)-min(right) <= .002
            agrees &= len({a > b for a, b in zip(left, right)}) == 1
            keep = min(joined, key=lambda r: (r[1], r[2])) if agrees else None
            for row in joined:
                if row is keep:
                    selected.append(row)
                else:
                    reason = "duplicate_view" if agrees else "discordant_duplicate"
                    counts[reason] += 1
                    rejected.append((row[3], row[2]+1, reason))
    return sorted(selected, key=lambda r: (r[1], r[2])), marks, counts, rejected


def score_candidates(rows, waveforms):
    candidates, marks, counts, rejected = nominate(rows)
    cases = []
    active_clip = None
    for clock, line, k, clip, before, after, n in candidates:
        rec, elapsed = rows[clip][3], rows[clip][7]
        t = .5+elapsed[k]
        at, prior = int(np.rint(t*RATE)), int(np.rint((.5+elapsed[k-1])*RATE))
        raw = waveforms[clip]
        outcome = int(before > after)
        counts[f"pre_measure_direction_{outcome}"] += 1
        if min(at-3600, prior-600) < 6000 or at+3600 > len(raw)-6000:
            counts["edge"] += 1
            rejected.append((clip, k+1, "edge"))
            continue
        if clip != active_clip:
            active_clip = clip
            data = raw.astype(float).T.copy()
            filtered = [sosfiltfilt(FILTER, channel) for channel in data]
        measures = [channel_measure(y, x, at, prior) for y, x in zip(data, filtered)]
        reasons = {reason for reason, _ in measures if reason}
        if reasons:
            for reason in reasons:
                counts[reason] += 1
                rejected.append((clip, k+1, reason))
            continue
        compact, nuisance, raw_c, sham = (list(col) for col in zip(*(value for _, value in measures)))
        counts[f"eligible_direction_{outcome}"] += 1
        counts["sham_unavailable_marks"] += int(None in sham)
        cases.append(dict(clip=clip, rec=rec, line=line, ordinal=k+1, count=n, orientation=outcome,
                          anchor=at, prior=prior, gaps=[before, after], compact=compact,
                          geometry=[clock, t, len(raw)/RATE-t, log(before+after), log(abs(before-after))],
                          nuisance=nuisance, raw_compact=raw_c, sham=sham))
    return cases, marks, counts, rejected


def edges_for(cases):
    comparisons = []
    calipers = np.array([300., .20, .20, .35, .70, 6., 6., 6., 6.])
    for i, a in enumerate(cases):
        if not a["orientation"]:
            continue
        for j, b in enumerate(cases):
            if (b["orientation"] or a["clip"] == b["clip"] or
                    (a["rec"], a["ordinal"], a["count"]) != (b["rec"], b["ordinal"], b["count"])):
                continue
            diffs = np.abs(np.subtract(a["geometry"], b["geometry"]))
            db = np.abs(np.subtract(a["nuisance"], b["nuisance"])).max(axis=0)
            scaled = np.r_[diffs, db] / calipers
            if np.all(scaled <= 1):
                # The plan defines the order including row/ordinal tie breakers.
                comparisons.append((float(scaled[:5].sum()+scaled[5:].sum()), i, j))
    return sorted(comparisons)


def pairing(cases, edges, remove=None, omit=None):
    kept, used = [], {remove}
    for _, i, j in edges:
        if cases[i]["rec"] == omit:
            continue
        clips = {cases[i]["clip"], cases[j]["clip"]}
        if used.isdisjoint(clips):
            kept.append([i, j])
            used |= clips
    return kept


def compare_nested(actual, expected):
    if isinstance(expected, (list, tuple)):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected):
            compare_nested(a, b)
    elif isinstance(expected, dict):
        assert set(actual) == set(expected)
        for key, val in expected.items():
            compare_nested(actual[key], val)
    elif isinstance(expected, float):
        assert abs(actual-expected) <= 2e-8, (actual, expected)
    else:
        assert actual == expected, (actual, expected)


def recount(cases, pairs):
    joint = Counter()
    by_rec = defaultdict(list)
    sham_results = defaultdict(list)
    raw_results = defaultdict(list)
    for i, j in pairs:
        positive, negative = cases[i], cases[j]
        strata = positive["rec"]
        outcome = tuple(((np.sign(np.subtract(positive["compact"], negative["compact"]))+1)/2).tolist())
        by_rec[strata].append(outcome)
        joint[str(list(outcome))] += 1
        if None not in positive["sham"] and None not in negative["sham"]:
            for field, bucket in (("sham", sham_results), ("raw_compact", raw_results)):
                bucket[strata].append((np.sign(np.subtract(positive[field], negative[field]))+1)/2)
    def group_mean(bucket):
        return np.mean([np.mean(items, axis=0) for items in bucket.values()], axis=0).tolist() if bucket else None
    return dict(n=len(pairs), recs=len(by_rec), equal_rec=group_mean(by_rec),
                pooled=np.mean(sum(by_rec.values(), []), axis=0).tolist() if by_rec else None,
                per_rec={rec: [len(v), np.mean(v, axis=0).tolist()] for rec, v in by_rec.items()},
                sham=group_mean(sham_results), raw=group_mean(raw_results),
                sham_n=sum(map(len, sham_results.values())), joint=dict(joint))


def check_plants(result, rows, waveforms, cases, marks):
    state = np.random.Generator(np.random.PCG64(26122683))
    idx = np.arange(10800)
    peak = 5400
    t = (idx-peak)/RATE
    wave_shape = np.where(np.abs(idx-peak) <= 48, np.cos(18000*np.pi*t)*np.exp(-50_000_000*t*t), 0)
    echo = np.r_[np.zeros(66), wave_shape[:-66]]*.5
    assigned = Counter()
    used = set()
    attempts = []
    tallies = defaultdict(list)
    for entry in cases:
        clip, rec = entry["clip"], entry["rec"]
        if clip in used or assigned[rec] == 16:
            continue
        used.add(clip)
        assigned[rec] += 1
        start = rows[clip][4]-.2
        raw = waveforms[clip][30600:41400].astype(float).T.copy()
        if raw.shape != (2, 10800) or np.abs(raw).max() >= 32767 or any(
                rows[clip][4]-.245 <= stamp <= rows[clip][4]-.155 for stamp, _ in marks[rec]):
            attempts.append([clip, "donor_unavailable"])
            continue
        flip = bool(state.integers(2))
        assert np.isfinite(start)
        for regime, gains in (("ordinary", [.8, 1.2]), ("gain", [.5, 2]),
                              ("noise", [.8, 1.2]), ("rail", [.8, 1.2])):
            for planted in (False, True):
                for ch in range(2):
                    scale = 8*np.sqrt(np.mean(np.square(raw[ch, 1800:2760])))
                    gain = gains[::-1] if flip else gains
                    noise = raw[ch] + .5*raw[ch, ::-1] if regime == "noise" else raw[ch]
                    a = noise + gain[0]*scale*wave_shape
                    b = noise + gain[1]*scale*(wave_shape+echo if planted else wave_shape)
                    if regime == "rail":
                        a = np.maximum(-32768, np.minimum(32767, a*8))
                        b = np.maximum(-32768, np.minimum(32767, b*8))
                    measured = [channel_measure(x, sosfiltfilt(FILTER, x), peak) for x in (a, b)]
                    score = (1+float(np.sign(measured[0][1]-measured[1][1])))/2 if all(
                        reason is None for reason, _ in measured) else None
                    attempts.append([clip, regime, planted, ch, flip, measured, score])
                    tallies[f"{regime}:{'positive' if planted else 'null'}:ch{ch}"].append(score)
    compare_nested(attempts, result["plants"])
    compare_nested(dict(assigned), result["summary"]["calibration_selected_by_rec"])
    for key, scores in tallies.items():
        valid = [score for score in scores if score is not None]
        observed = {"attempted": len(scores), "accepted": len(valid),
                    "accuracy": sum(valid)/len(valid) if valid else None}
        compare_nested(observed, result["summary"]["calibration"][key])



def independent_losses(cases, expected, memberships):
    x = np.asarray([[c["ordinal"], c["count"], *c["geometry"],
                     *np.asarray(c["nuisance"]).mean(axis=0)] for c in cases])
    z = np.asarray([c["compact"] for c in cases])
    y = np.asarray([c["orientation"] for c in cases])
    weight = np.asarray([1/sum(c["clip"] == row["clip"] for c in cases) for row in cases])
    losses = np.zeros((len(cases), 5))

    def log_loss(features, test_features, response, weights, test_response):
        mean = np.sum(features*weights[:, None], axis=0)/sum(weights)
        scale = np.sqrt(np.sum((features-mean)**2*weights[:, None], axis=0)/sum(weights))
        index = scale > 1e-12
        a = np.c_[np.ones(len(features)), (features[:, index]-mean[index])/scale[index]]
        b = np.c_[np.ones(len(test_features)), (test_features[:, index]-mean[index])/scale[index]]
        penalty = np.diag([0]+[1]*int(index.sum()))
        beta = np.zeros(a.shape[1])
        for _ in range(80):
            probability = 1/(1+np.exp(-(a @ beta)))
            gradient = a.T @ (weights*(probability-response)) + penalty @ beta
            if np.max(np.abs(gradient)) < 1e-10:
                break
            hessian = a.T @ ((weights*probability*(1-probability))[:, None]*a)+penalty
            beta -= np.linalg.solve(hessian, gradient)
        else:
            raise AssertionError("Independent logistic optimization did not converge")
        linear = b @ beta
        return np.logaddexp(0, linear)-test_response*linear

    folds = np.asarray([memberships[c["rec"]] for c in cases])
    if len(set(folds)) < 2 or any(len(np.unique(y[folds != f])) < 2 for f in set(folds)):
        assert "unsupported" in expected
        return
    for fold in set(folds):
        testing = folds == fold
        training = ~testing
        losses[testing, 0] = log_loss(x[training], x[testing], y[training], weight[training], y[testing])
        for i, (source, target) in enumerate(((0, 0), (0, 1), (1, 1), (1, 0)), 1):
            losses[testing, i] = log_loss(np.c_[x[training], z[training, source]],
                                          np.c_[x[testing], z[testing, target]],
                                          y[training], weight[training], y[testing])
    file_losses = defaultdict(lambda: defaultdict(list))
    for case, values in zip(cases, losses):
        file_losses[case["rec"]][case["clip"]].append(values)
    by_rec = {rec: np.mean([np.mean(values, axis=0) for values in by_file.values()], axis=0)
              for rec, by_file in file_losses.items()}
    avg = np.mean(list(by_rec.values()), axis=0)
    compare_nested(len(cases), expected["n"])
    compare_nested(len(set(folds)), expected["folds"])
    compare_nested(float(avg[0]), expected["baseline_loss"])
    compare_nested(avg[1:].tolist(), expected["candidate_losses"])
    compare_nested((avg[0]-avg[1:]).tolist(), expected["equal_rec_gain"])
    compare_nested({rec: (v[0]-v[1:]).tolist() for rec, v in by_rec.items()}, expected["per_rec"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav_dir", type=Path)
    parser.add_argument("retag_csv", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    result = json.loads(args.private_cases.read_text(encoding="utf-8"))
    rows, audio = input_rows(args.wav_dir, args.retag_csv)
    cases, marks, counts, rejected = score_candidates(rows, audio)
    compare_nested(cases, result["cases"])
    assert dict(counts) == result["summary"]["counts"]
    edges = edges_for(cases)
    pairs = pairing(cases, edges)
    assert pairs == result["pairs"]
    compare_nested(recount(cases, pairs), result["summary"]["primary"])
    tested = {index for pair in pairs for index in pair}
    rejected.extend((c["clip"], c["ordinal"], "unpaired") for i, c in enumerate(cases) if i not in tested)
    assert Counter(rejected) == Counter(map(tuple, result["misses"]))
    for clip, expected in result["leave_file"].items():
        compare_nested(recount(cases, pairing(cases, edges, remove=int(clip)))["equal_rec"], expected)
    for rec, expected in result["summary"]["leave_rec"].items():
        compare_nested(recount(cases, pairing(cases, edges, omit=rec))["equal_rec"], expected)
    for a, b, i, j in result["overlaps"]:
        assert len(audio[a][i:i+6000]) == 6000
        assert len(audio[b][j:j+6000]) == 6000
        assert np.array_equal(audio[a][i:i+6000], audio[b][j:j+6000])
    # Reconstruct the REC grouping from directly checked exact-PCM witnesses.
    groups = {row[3]: {row[3]} for row in rows.values()}
    for a, b, _, _ in result["overlaps"]:
        joined = groups[rows[a][3]] | groups[rows[b][3]]
        for name in joined:
            groups[name] = joined
    memberships = {name: min(group) for name, group in groups.items()}
    assert memberships == result["summary"]["rec_groups"]
    independent_losses(cases, result["summary"]["broad"], memberships)
    check_plants(result, rows, audio, cases, marks)
    print(f"Verified {len(cases)} measured candidates, {len(pairs)} matched pairs, "
          f"{len(result['plants'])} calibration records and "
          f"{len(result['overlaps'])} exact-audio overlap witnesses.")


if __name__ == "__main__":
    main()
