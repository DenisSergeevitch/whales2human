"""Score the frozen S07 matched shared-path experiment."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import wave

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

CLIPS = range(1204, 1423)
TAPS = (0, 6, 12, 18, 24)
NAMES = ("shared", "local", "relaxed", "wrong_parent")
TIE = 1e-10


def load_wavs(directory, manifest):
    pins = {}
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        digest, name = line.split(maxsplit=1)
        if name.startswith("S07/"):
            pins[int(Path(name).stem)] = digest
    if set(pins) != set(CLIPS):
        raise ValueError("Expected the 219 S07 pins from stereo-caller-label.sha256")
    raws = {}
    for clip in CLIPS:
        content = (directory / f"{clip}.wav").read_bytes()
        if sha256(content).hexdigest() != pins[clip]:
            raise ValueError(f"Hash mismatch for clip {clip}")
        with wave.open(BytesIO(content)) as wav:
            if (wav.getsampwidth(), wav.getnchannels(), wav.getframerate()) != (2, 2, 120000):
                raise ValueError(f"Unexpected PCM format for clip {clip}")
            raws[clip] = wav.readframes(wav.getnframes())
    return raws


def overlap_groups(raws):
    anchors = {}
    for clip, raw in raws.items():
        for block in (raw[:24000], raw[-24000:]):
            if len(block) != 24000:
                continue
            samples = np.frombuffer(block, "<i2")[::2]
            if len(np.unique(samples)) < 16:
                continue
            anchor_frame = int(np.argmax(np.abs(samples.astype(np.int32))))
            anchor_byte = anchor_frame * 4
            word = int.from_bytes(block[anchor_byte:anchor_byte + 4], "little")
            anchors.setdefault(word, []).append((clip, anchor_byte, block))

    words = np.array(sorted(anchors), dtype="<u4")
    edge_set = set()
    if len(words):
        for clip, raw in raws.items():
            frames = np.frombuffer(raw, "<u4")
            positions = np.searchsorted(words, frames)
            matches = np.flatnonzero(words[np.minimum(positions, len(words) - 1)] == frames)
            for frame in matches:
                for source, anchor_byte, block in anchors[int(frames[frame])]:
                    start = int(frame) * 4 - anchor_byte
                    if source != clip and start >= 0 and raw[start:start + 24000] == block:
                        edge_set.add(tuple(sorted((source, clip))))

    groups = {clip: clip for clip in CLIPS}
    edges = sorted(edge_set)
    for first, second in edges:
        left, right = sorted((groups[first], groups[second]))
        groups = {clip: left if group == right else group for clip, group in groups.items()}
    return groups, edges


def patch_donor(raw):
    pcm = np.frombuffer(raw, "<i2").reshape(-1, 2)
    if len(pcm) < 960:
        return [], None, "short_clip"
    signal = pcm.astype(np.float64)
    power_prefix = np.r_[0, np.cumsum(np.sum(signal**2, axis=1))]
    centers = np.arange(480, len(pcm) - 479)
    energy = power_prefix[centers + 12] - power_prefix[centers - 12]
    rail = np.any((pcm == -32768) | (pcm == 32767), axis=1)
    rail_prefix = np.r_[0, np.cumsum(rail)]
    unclipped = rail_prefix[centers + 480] == rail_prefix[centers - 480]
    candidates = np.flatnonzero((energy > 0) & (energy >= 10 * np.median(energy)) & unclipped)
    accepted = []
    for i in candidates[np.argsort(-energy[candidates], kind="stable")]:
        center = int(centers[i])
        if all(abs(center - previous) >= 5400 for previous in accepted):
            accepted.append(center)
            if len(accepted) == 4:
                break
    accepted.sort()
    if len(accepted) < 4:
        return accepted, None, "fewer_than_four"
    windows = []
    for center in accepted:
        window = signal[center - 480:center + 480] / 32768
        window = (window - window.mean(axis=0)) * np.hanning(960)[:, None]
        unit = normalize(window)
        if unit is None:
            return accepted, None, "zero_patch"
        windows.append(unit)
    return accepted, np.array(windows), "qualified"


def inventory(directory, manifest):
    raws = load_wavs(directory, manifest)
    groups, edges = overlap_groups(raws)
    donors, clips = {}, []
    for clip, raw in raws.items():
        group = groups[clip]
        if clip == 1390:
            clips.append([clip, group, "unmapped", []])
            continue
        centers, patches, reason = patch_donor(raw)
        clips.append([clip, group, reason, centers])
        if patches is not None and group not in donors:
            donors[group] = clip, patches
    return donors, clips, edges


def normalize(samples):
    norm = np.linalg.norm(samples)
    return samples / norm if norm > 0 else None


def shift(samples, lag):
    shifted = np.zeros_like(samples)
    if lag > 0:
        shifted[lag:] = samples[:-lag]
    elif lag < 0:
        shifted[:lag] = samples[-lag:]
    else:
        shifted[:] = samples
    return shifted


def filter_window(patch, weights):
    return sum(shift(patch, lag) * taps for lag, taps in zip(TAPS, weights.T))


def paired_scenes(donors):
    ids = sorted(donors)
    positions = range(len(ids))
    pairs = sorted({(a, ids[(i + offset) % len(ids)]) for a, i in zip(ids, positions)
                    for offset in (1, 7) if a != ids[(i + offset) % len(ids)]})
    generator = np.random.Generator(np.random.PCG64(812912))
    coefficients = 0.4 * np.array([[.55, 0, -.8, .2, 0], [-.45, .75, 0, -.25, .1]])
    for a, b in pairs:
        clip_a, patches_a = donors[a]
        clip_b, patches_b = donors[b]
        weights = coefficients[::-1] if (clip_a + clip_b) % 2 else coefficients
        for panel in ("fixed", "drift"):
            valid = True
            direct = []
            echo = []
            second_input = []
            for i, (source_a, source_b) in enumerate(zip(patches_a, patches_b)):
                direct_noise = normalize(generator.standard_normal((960, 2)))
                delayed_noise = normalize(generator.standard_normal((960, 2)))
                direct.append(source_a + direct_noise * 10**(-25 / 20))
                late_input = source_a if i < 2 else source_b
                first = filter_window(source_a, weights)
                second = filter_window(late_input, weights)
                if panel == "drift" and i >= 2:
                    for candidate in (first, second):
                        candidate[:, 0] = shift(candidate[:, 0], 12 * (i - 1))
                        candidate[:, 1] = shift(candidate[:, 1], 6 * (i - 1))
                        if i == 3:
                            candidate[:, 0] *= -1
                norm_first = np.linalg.norm(first)
                second_unit = normalize(second)
                if norm_first == 0 or second_unit is None:
                    valid = False
                    continue
                noise = delayed_noise * norm_first * 10**(-15 / 20)
                echo_unit = normalize(first + noise)
                second_unit = normalize(second_unit * norm_first + noise)
                if echo_unit is None or second_unit is None:
                    valid = False
                    continue
                observed_echo = echo_unit * norm_first
                echo.append(observed_echo)
                second_input.append(observed_echo.copy() if i < 2 else second_unit * norm_first)
            case = (np.array(direct), np.array(echo), np.array(second_input)) if valid else None
            yield panel, a, b, case


def design(patch):
    return np.column_stack([shift(patch, lag) for lag in TAPS])


def fit(direct, echoes):
    weights = []
    for channel in range(2):
        x = np.vstack([design(patch[:, channel]) for patch in direct[:2]])
        y = echoes[:2, :, channel].reshape(-1)
        gram = x.T @ x
        ridge = .001 * np.trace(gram) / 5
        if ridge <= 0:
            return None
        weights.append(np.linalg.solve(gram + ridge * np.eye(5), x.T @ y))
    return np.array(weights)


def similarity(prediction, observed):
    p = normalize(prediction)
    o = normalize(observed)
    return float(np.sum(p * o)) if p is not None and o is not None else None


def local_scores(x, y):
    lags = np.arange(-60, 61)
    start = np.maximum(-lags, 0)
    stop = len(x) - np.maximum(lags, 0)
    square_prefix = np.vstack([np.zeros(2), np.cumsum(x**2, axis=0)])
    clipped_power = square_prefix[stop] - square_prefix[start]
    delayed_norm = np.linalg.norm(y, axis=0)
    dot = np.column_stack([
        np.correlate(np.pad(y[:, channel], 60), x[:, channel], "valid")
        for channel in range(2)
    ])
    denom = np.sqrt(clipped_power) * delayed_norm
    by_channel = np.divide(np.abs(dot), denom, out=np.zeros_like(dot), where=denom > 0)
    shifted_joint = np.sqrt(np.sum(clipped_power, axis=1))
    denom_joint = shifted_joint * np.linalg.norm(y)
    ratio = np.divide(np.linalg.norm(y), shifted_joint, out=np.zeros_like(shifted_joint),
                      where=shifted_joint > 0)
    eligible = (ratio >= .2) & (ratio <= .8) & (denom_joint > 0)
    local = np.max(np.abs(dot.sum(axis=1)[eligible]) / denom_joint[eligible]) if eligible.any() else 0.
    return float(local), float(np.max(by_channel, axis=0).mean())


def score_case(case):
    if case is None:
        return None
    direct, echo, second_input = case
    weights = fit(direct, echo)
    combined = {}
    for label, candidates in (("echo", echo), ("second", second_input)):
        results = []
        for i in (2, 3):
            local, relaxed = local_scores(direct[i], candidates[i])
            shared = similarity(filter_window(direct[i], weights), candidates[i]) if weights is not None else None
            wrong = similarity(filter_window(direct[5 - i], weights), candidates[i]) if weights is not None else None
            results.append([shared, local, relaxed, wrong])
        combined[label] = results
    return combined


def summarize(rows, donors, clips, edges):
    result = {
        "inventory": {"clips": len(clips), "groups": len({row[1] for row in clips}),
                      "edges": len(edges), "donors": len(donors)},
        "clip_inventory": clips,
        "overlap_edges": edges,
        "donors": {str(group): clip for group, (clip, _) in sorted(donors.items())},
        "panels": {},
    }
    for panel in ("fixed", "drift"):
        source = [(a, b, scores) for kind, a, b, scores in rows if kind == panel]
        complete = []
        exceptions = []
        for a, b, scores in source:
            valid = (scores is not None and all(value is not None for windows in scores.values()
                                                  for window in windows for value in window))
            if not valid:
                exceptions.append([a, b, ["abstained"] * len(NAMES)])
                continue
            echo = np.array(scores["echo"]).mean(axis=0)
            second = np.array(scores["second"]).mean(axis=0)
            delta = echo - second
            signs = np.where(abs(delta) <= TIE, 0, np.sign(delta)).astype(int)
            complete.append((a, b, echo, second, signs))
            if np.any(signs < 1):
                exceptions.append([a, b, signs.tolist()])
        n = len(complete)
        methods = {}
        omitted = {}
        if n:
            signs = np.array([r[4] for r in complete])
            echo = np.array([r[2] for r in complete])
            second = np.array([r[3] for r in complete])
            for i, name in enumerate(NAMES):
                threshold = float(sorted(echo[:, i], reverse=True)[(4 * n + 4) // 5 - 1])
                wins = int(np.sum(signs[:, i] == 1))
                ties = int(np.sum(signs[:, i] == 0))
                methods[name] = {"wins": wins, "ties": ties, "reversals": n - wins - ties,
                                 "threshold": threshold, "echo_at_threshold": int(sum(echo[:, i] >= threshold)),
                                 "second_at_threshold": int(sum(second[:, i] >= threshold))}
            for donor in donors:
                subset = [r[4] for r in complete if donor not in r[:2]]
                if subset:
                    differences = (np.array(subset)[:, [0]] - np.array(subset)[:, 1:]) / 2
                    omitted[str(donor)] = [len(subset), *np.sum(differences, axis=0).tolist()]
        support = len(donors) >= 8
        passes = (support and n > 0 and all(
            2 * methods["shared"]["wins"] + methods["shared"]["ties"] >
            2 * methods[other]["wins"] + methods[other]["ties"] for other in NAMES[1:]
        ) and len(omitted) == len(donors) and all(min(row[1:3]) > 0 for row in omitted.values()))
        result["panels"][panel] = {
            "pairs": len(source), "scored_pairs": n, "late_candidate_windows": n * 4,
            "scored_components": len({group for r in complete for group in r[:2]}),
            "methods": methods, "omissions": omitted, "exceptions": exceptions, "passes": passes,
        }
    return result


def run(directory, manifest):
    donors, clips, edges = inventory(directory, manifest)
    rows = [(kind, a, b, score_case(case)) for kind, a, b, case in paired_scenes(donors)]
    return summarize(rows, donors, clips, edges)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.directory, args.manifest), separators=(",", ":")))
