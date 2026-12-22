"""Cross-channel window matching in S07. See channel-abx-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

W = run_path(str(Path(__file__).with_name("waveforms.py")))


def spectra(samples, rate, frames):
    """Return log spectrum without its mean, and a scalar log level."""
    half = round(rate * .002)
    windows = samples[frames[:, :, None] + np.arange(-half, half), np.arange(2)[:, None]]
    fft = np.fft.rfft(windows * np.hanning(2 * half), n=rate // 50)
    power = (abs(fft[..., 40:160]) ** 2).reshape(5, 2, 12, 10).sum(-1)
    logs = np.log1p(power)
    return logs - logs.mean(-1, keepdims=True), np.log1p(power.sum(-1, keepdims=True))


def offset(feat):
    return (feat[:3, 0] - feat[:3, 1]).mean(axis=0)


def choose(feat, delta=0, joint=False):
    """Each query scores 1, 0, or 0.5. No time variable enters the distances."""
    bank, query = feat[3:, 0], feat[3:, 1] + delta
    dist = ((query[:, None] - bank) ** 2).sum(-1)
    margins = np.diag(dist[:, ::-1]) - np.diag(dist)
    if joint:
        margins[:] = margins.sum()
    return tuple((np.sign(margins) + 1) / 2)


def extract(files, groups, swap):
    omitted, trials = Counter(), {}
    by_rate = defaultdict(list)
    for k, path in files.items():
        if groups[k] != k:
            omitted["other view"] += 1
            continue
        if k == groups[1301]:
            omitted["1301 group"] += 1
            continue
        rate, samples = W["read"](path)
        if samples.shape[1] == 1:
            omitted["mono"] += 1
            continue
        if np.array_equal(*samples.T):
            omitted["identical"] += 1
            continue
        if swap:
            samples = samples[:, ::-1]
        half, shift = round(.002 * rate), round(.010 * rate)
        pulses, _ = W["measure"](samples, rate)
        frames = [(p.frame, p.frame + p.lag) for p in pulses if p.lag is not None
                  and min(p.frame, p.frame+p.lag) >= half + shift
                  and max(p.frame, p.frame+p.lag) + half <= len(samples)][:5]
        if len(frames) < 5:
            omitted["too few"] += 1
            continue
        frames = np.asarray(frames)
        shape, level = spectra(samples, rate, frames)
        early, _ = spectra(samples, rate, frames - shift)
        scores = dict(raw=choose(shape), corrected=choose(shape, offset(shape)),
                      level=choose(level, offset(level)), early=choose(early, offset(early)),
                      joint=choose(shape, joint=True))
        assert choose(shape, offset(shape), True) == scores["joint"]
        trials[k] = (rate, frames, shape, scores)
        by_rate[rate].append(k)
    for ids in by_rate.values():
        if len(ids) > 1:
            for k, other in zip(ids, ids[1:] + ids[:1]):
                trials[k][-1]["foreign"] = choose(trials[k][2], offset(trials[other][2]))
    assert len(trials) + sum(omitted.values()) == len(files)
    print("omitted", dict(omitted))
    return trials, by_rate


def accuracy(trials, ids, key):
    return mean(float(mean(trials[k][-1][key])) for k in ids)


def gain(trials, ids):
    return accuracy(trials, ids, "corrected") - accuracy(trials, ids, "raw")


def summarize(trials, by_rate, details, swap):
    for rate, ids in [("all", list(trials)), *sorted(by_rate.items())]:
        print("rate", rate, "clips", len(ids))
        for key in ("raw", "corrected", "level", "early", "foreign", "joint"):
            pool = [k for k in ids if key in trials[k][-1]]
            if pool:
                c = Counter(q for k in pool for q in trials[k][-1][key])
                print(f"{key:10s} {accuracy(trials, pool, key):.6f} "
                      f"correct/tie/miss {c[1]}/{c[.5]}/{c[0]}")
        if ids:
            print("gain", round(gain(trials, ids), 6))
    if not trials:
        return None
    paired = Counter((float(sum(s["raw"])), float(sum(s["corrected"])))
                     for _, _, _, s in trials.values())
    print("paired raw,corrected totals per clip", sorted(paired.items()))
    robust = True
    for label, func in (("rate", lambda k: trials[k][0]), ("block", lambda k: (k-1)//100)):
        gains = [gain(trials, rem) for g in sorted(set(map(func, trials)))
                 if (rem := [k for k in trials if func(k) != g])]
        if gains:
            print("omit", label, len(gains), "min/max", round(min(gains), 6), round(max(gains), 6))
            robust &= min(gains) > 0
    if details:
        for k, (rate, frames, _, scores) in trials.items():
            windows = " ".join(f"{a},{b}" for a, b in frames)
            outcomes = " ".join(f"{key}={a:g},{b:g}" for key, (a, b) in scores.items())
            print("case", k, rate, windows, outcomes)
    if len(trials) < 100 or len(trials) - max(map(len, by_rate.values())) < 25:
        return None
    if not swap:
        for key in ("level", "early", "foreign"):
            ids = [k for k in trials if key in trials[k][-1]]
            robust &= bool(ids) and accuracy(trials, ids, "corrected") > accuracy(trials, ids, key)
    return (gain(trials, trials) >= .05 and accuracy(trials, trials, "corrected") >= .65
            and (swap or robust))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    files = W["inventory"](args.root / "S07")
    with (args.root / "groups.csv").open(newline="") as stream:
        groups = {int(Path(r["filename"]).stem): int(r["component_min_id"])
                  for r in csv.DictReader(stream)}
    if groups.keys() != files.keys() or len(set(groups.values())) != 1029:
        raise ValueError("Recreate the T-83 groups from the pinned S07 release")
    checks = []
    for swap in (False, True):
        print("direction", "reverse" if swap else "original")
        t, rates = extract(files, groups, swap)
        checks.append(summarize(t, rates, args.details, swap))
    print("verdict", "inconclusive" if None in checks else "candidate" if all(checks) else "retire")
