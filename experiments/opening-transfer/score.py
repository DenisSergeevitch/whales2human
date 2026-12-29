"""Reconstruct the May links and test fixed opening bits on two tags."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, pairwise, product
from math import log2
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd


class Row(NamedTuple):
    clip: str
    line: int
    role: int
    times: tuple


def load(root):
    calls, marks, audio = defaultdict(list), defaultdict(list), {}
    manifest = Path(__file__).resolve().parents[1] / "sensor-shape.sha256"
    selected = {"a15", "a16", "b19", "b21"}
    for record in manifest.read_text().splitlines():
        digest, name = record.split()
        path = root / name
        clip = path.stem.replace("sw140", "").replace("_Coda_", "")
        if path.suffix == ".flac" and clip not in selected:
            continue
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Bad digest for {name}")
        if path.suffix == ".flac":
            data, fs = sf.read(path, dtype="int16")
            if fs != 60000 or data.ndim != 1:
                raise ValueError(name)
            audio[clip] = data
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            count, role, _, _, *seconds = sheet.row_values(i)
            times = tuple(round(v * 60000) for v in seconds if isinstance(v, (int, float)))
            marks[clip].extend(times)
            if (role in (0, 1) and len(times) == count and times
                    and all(a < b for a, b in pairwise(times))):
                calls[clip].append(Row(clip, i + 1, int(role), times))
        print(clip, "rows/valid/marks", sheet.nrows - 1, len(calls[clip]), len(marks[clip]))
    if set(audio) != selected or len(calls) != 7:
        raise ValueError("Incomplete manifest")
    return calls, marks, audio


def links(calls):
    sides = [[r for clip in calls if clip.startswith(side) for r in calls[clip]
              if len(r.times) >= 4] for side in "ab"]
    degree, matches = Counter(), defaultdict(list)
    for a, b in product(*sides):
        if len(a.times) != len(b.times):
            continue
        delays = [y - x for x, y in zip(a.times, b.times)]
        if all(abs(y - x) <= 120 for x, y in pairwise(delays)):
            degree.update((a, b))
            matches[a.clip, b.clip].append((a, b, delays[0]))
    for clips, candidates in sorted(matches.items()):
        unique = [(a, b, d) for a, b, d in candidates if degree[a] == degree[b] == 1]
        print(*clips, "candidates/unique", len(candidates), len(unique))
        if len(unique) < 4:
            continue
        residuals = [d - median(t for r, _, t in unique if r != a) for a, _, d in unique]
        print("offset -1/0/+1", *(sum(abs(r + s) <= 900 for r in residuals)
                                   for s in (-60000, 0, 60000)))
        yield clips, [(a, b) for (a, b, _), r in zip(unique, residuals) if abs(r) <= 900]


def measure(row, marks, audio, shift, allow_clip):
    t = row.times
    cuts = [v + shift for v in t[:3]] + [t[0] - m * 60 for m in (48, 32, 16)]
    if min(cuts) < 0 or max(cuts) + 480 > len(audio):
        return 1
    if any(y - x < 480 for x, y in pairwise(sorted(cuts))):
        return 2
    for i, start in enumerate(cuts):
        own = int(i < 3 and start <= t[i] < start + 480)
        if sum(start <= m < start + 480 for m in marks) != own:
            return 3
    x = np.stack([audio[s:s + 480] for s in cuts]) / 32768.
    if not allow_clip and np.abs(x).max() >= .999:
        return 4
    power = abs(np.fft.rfft(x, n=1440)) ** 2
    bands = power[:, 24:216].reshape(6, 2, 96).sum(axis=2)
    if np.any(bands.sum(axis=1) == 0):
        return 5
    raw, pre = np.split(bands, 2)
    adjusted = np.maximum(0, raw - np.median(pre, axis=0))
    return tuple(median(h / (l + h) if l + h else 0.5 for l, h in b)
                 for b in (raw, pre, adjusted))


def screen(pairs, marks, audio, shift, allow_clip):
    rejected, kept = Counter(), {}
    for pair in sorted(pairs, key=lambda p: (p[0].times[0], p[0].line)):
        values = tuple(measure(r, marks[r.clip], audio[r.clip], shift, allow_clip) for r in pair)
        errors = [x for x in values if isinstance(x, int)]
        if errors:
            rejected[min(errors)] += 1
        else:
            kept[pair] = np.array(values)
    print("cuts", shift, "allow_clip", allow_clip, "n", len(kept),
          "short/intersect/other/clip/zero", *(rejected[i] for i in range(1, 6)))
    return kept


def gains(kept):
    bits = np.array(list(kept.values()))
    opposite = bits[:, ::-1, :]
    labels = bits[:, :, 0]
    matches = (labels[:, :, None] == opposite).mean(axis=(0, 1))
    shifted = mean(np.mean(labels == np.roll(opposite[:, :, 2], k, axis=0))
                   for k in range(1, len(kept)))
    roles = [(a.role, b.role) for a, b in kept]
    conditional = []
    for i, role in enumerate(roles):
        donors = [j for j, r in enumerate(roles) if role == r and i != j] or [i]
        conditional.append(np.mean(labels[i] == opposite[donors, :, 2]))
    return np.array([*matches, shifted, mean(conditional), 1]) + log2(2 / 3)


def show(values):
    return " ".join(f"{v:+.6f}" for v in values)


def order(values):
    """Post-score diagnostic. Each comparison is averaged over directions."""
    for stratify in (False, True):
        scores = {}
        for p, q in combinations(values, 2):
            if stratify and any(a.role != b.role for a, b in zip(p, q)):
                continue
            signs = np.sign(values[p] - values[q])
            concordance = signs[:, :1] * signs[::-1, 1:]
            scores[p, q] = (1 + concordance.mean(axis=0)) / 2
        if not scores:
            continue
        print("order same-role" if stratify else "order all", len(scores),
              "pre/adjusted", show(np.mean(list(scores.values()), axis=0)))
        drops = [[v for k, v in scores.items() if out not in k] for out in values]
        results = np.array([np.mean(d, axis=0) for d in drops if d])
        if len(results):
            print("order deletion min/max", show(results.min(axis=0)), show(results.max(axis=0)))


def returns(kept, calls, details=False):
    counts, seen, effects, predictors = Counter(), set(), [], []
    issues = []
    for (a, b), bits in kept.items():
        if a.role == b.role:
            counts["same credit"] += 1
            continue
        cue = b if a.role else a
        issues.append((cue, a, b, bits))
    for cue, a, b, bits in sorted(issues, key=lambda x: (x[0].clip, x[0].times[0], x[0].line)):
        start, cutoff = cue.times[0], cue.times[-1] + 480
        rows = sorted((r for r in calls[cue.clip] if r != cue and len(r.times) >= 3),
                      key=lambda r: (r.times[0], r.line))
        if any(r.times[0] <= cutoff and r.times[-1] >= start for r in rows):
            counts["overlap"] += 1
            continue
        prior = [r for r in rows if r.role and r.times[-1] < start
                 and start - r.times[0] <= 1800000]
        if not prior:
            counts["no prior"] += 1
            continue
        last = prior[-1]
        if last in seen:
            counts["repeat"] += 1
            continue
        seen.add(last)
        target = next((r for r in rows if r.role and cutoff < r.times[0] <= cutoff + 1800000), None)
        if not target:
            counts["no target"] += 1
            continue
        counts["scored"] += 1
        predictors.append(bits)
        base = (1 + sum(len(r.times) >= 5 for r in (last, cue))) / 4
        odds = base / (1 - base) * np.where(np.array(bits), 2., .5)
        pred = odds / (1 + odds)
        if len(target.times) < 5:
            pred, base = 1 - pred, 1 - base
        losses = -np.log2(pred)
        effects.append(-log2(base) - losses)
        if details:
            print("return", a.line, b.line, cue.clip, last.line, target.line,
                  "loss base/a RPX/b RPX", show([-log2(base), *losses.flat]),
                  "flips", *(int(x != y) for x, y in zip(*bits)))
    print("returns", dict(counts))
    if effects:
        print("return high a RPX/b RPX", *np.sum(predictors, axis=0).flat)
        print("gain a RPX/b RPX", show(np.mean(effects, axis=0).flat))
    return effects


def main(root, details=False):
    calls, marks, audio = load(root)
    groups = list(links(calls))
    print("gain columns: raw pre adjusted shifted same-role ceiling")
    for shift, allow_clip in [(0, False), (0, True), (-60, False), (60, False)]:
        scores, effects, supported = [], [], []
        for clips, pairs in groups:
            print(*clips)
            values = screen(pairs, marks, audio, shift, allow_clip)
            kept = {p: (v > 0.5).astype(int) for p, v in values.items()}
            if shift == 0 and not allow_clip:
                order(values)
                effects.extend(returns(kept, calls, details))
                if details:
                    for (a, b), (x, y) in kept.items():
                        if x[0] != y[2] or y[0] != x[2]:
                            print("miss rows", a.line, b.line, "a->b/b->a",
                                  int(x[0] != y[2]), int(y[0] != x[2]))
            if len(kept) < 2:
                continue
            bits = np.array(list(kept.values()))
            supported.append(len(kept) >= 5 and all(len(set(tag)) == 2
                                                   for tag in bits[:, :, 0].T))
            print("planted high a/b", *bits[:, :, 0].sum(axis=0),
                  "adjustment changes", np.sum(bits[:, :, 0] != bits[:, :, 2]))
            scores.append(gains(kept))
            print("gain", show(scores[-1]))
            if len(kept) >= 3:
                drop = np.array([gains({p: v for p, v in kept.items() if p != out}) for out in kept])
                print("omit one min", show(drop.min(axis=0)))
                print("omit one max", show(drop.max(axis=0)))
        if len(scores) == 2:
            print("equal windows", show(np.mean(scores, axis=0)))
        if len(scores) != 2 or not all(supported):
            print("inconclusive: support")
        elif all(s[2] > max(0, s[1], s[3], s[4]) + 1e-12 for s in scores):
            print("transfer passed")
        else:
            print("transfer failed")
        if effects:
            print("pooled returns", len(effects), show(np.mean(effects, axis=0).flat))
        if len(effects) > 1:
            drops = (np.sum(effects, axis=0) - np.array(effects)) / (len(effects) - 1)
            print("pooled omit one min", show(drops.min(axis=0).flat))
            print("pooled omit one max", show(drops.max(axis=0).flat))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true", help="print individual losses locally")
    args = parser.parse_args()
    main(args.data, args.details)
