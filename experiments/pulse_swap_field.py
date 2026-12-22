"""Locate the missing second pulse in unmodified S04 audio. No files written."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
from types import SimpleNamespace

import numpy as np


def library():
    file = Path(__file__).with_name("pulse_swap.py")
    digest = "ee0a3f28d9ca90ec52d0013623387611c65d24afd047d9f90df6eb03ae0c8f14"
    if not __debug__ or file.is_symlink() or not file.is_file() or file.stat().st_size > 100_000:
        raise ValueError("Check interpreter flags and module path")
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError("Check version of pulse_swap.py")
    return SimpleNamespace(**runpy.run_path(str(file)))


def visible(release, file, x, role):
    for i, (credit, t) in release.sheets[file].items():
        if (role == credit and len(t) >= 3 and (file, i) not in release.dupes
                and t[0] >= 180 and t[2]+180 <= len(x) and t[2]-t[0] > 4800):
            yield i, t[0], t[2]


def anchors(lib, reader, x, start, end):
    return [lib.feature(x, reader.center(x, k)[0]) for k in (start, end)]


def compare(lib, candidates, refs):
    return lib.winners({k: lib.scores(v, refs[0]) + lib.scores(v, refs[1])
                        for k, v in candidates.items() if v is not None})


def locate(lib, reader, x, start, end):
    """No other worksheet fields. Choose before inspecting hidden marks."""
    assert len(x) == end+180
    lo, hi = start+2400, end-2400
    positions = lib.peaks(x, lo, hi)
    candidates = {k: lib.feature(x, k) for k in positions}
    original = compare(lib, candidates, anchors(lib, reader, x, start, end))
    avg = x[lo:hi].mean()
    controls = lib.winners({
        k: [-abs(2*k-start-end), v[2], abs(float(x[k])-avg), abs(float(x[k]))]
        for k, v in candidates.items() if v is not None}, width=4)
    shifted = None
    if start >= 1980:
        shifted = compare(lib, candidates, anchors(lib, reader, x, start-1800, end-1800))[0]
    return positions, original, controls, shifted


def freeze(lib, reader, release):
    results, primary = {}, {}
    for file in reader.allfiles:
        x = release.decode(file)
        results[file], primary[file] = {}, {}
        for i, a, c in visible(release, file, x, 0):
            record = locate(lib, reader, x[:c+180], a, c)
            results[file][i] = record
            pos, choices, controls, shifted = record
            primary[file][i] = dict(c=pos, s=choices[:4]+controls+[shifted])
        n = sum(role == 0 for role, _ in release.sheets[file].values())
        print(file, "retained", len(results[file]), "excluded", n-len(results[file]))
    digest = sha256(json.dumps(primary, separators=(",", ":"), sort_keys=True).encode()).hexdigest()
    print("first replay predictions", digest)
    assert digest == "c427cc2e5acbc55be33481624b300b412e160e598fb5d5da12ea55d134c7803e"
    return results


def success(k, a, b, c):
    return int(k is not None and abs(k-b) <= 120 and (2*k-a-c)*(2*b-a-c) > 0)


def assess(ann, i, result):
    a, b, c = ann[i][1][:3]
    side = 2*b-a-c
    positions, original, controls, shifted = result
    clean = all(j == i or not a <= t[0] <= c for j, (_, t) in ann.items())
    valid = a >= 1980 and all(abs(u-v) > 360 for u in (a-1800, c-1800)
                              for _, seq in ann.values() for v in seq)
    hits = [success(z, a, b, c) for z in original + controls]
    evidence = [int(any(abs(k-b) <= 120 for k in positions)),
                int(any(success(k, a, b, c) for k in positions)), *hits,
                int(valid), valid * success(shifted, a, b, c)]
    return int(np.sign(side)), abs(side) > 480, clean, valid, evidence


def rival_check(lib, reader, release, file, predicted):
    """After locking predictions, ask how many targets had an opposing candidate."""
    ann = release.sheets[file]
    x = release.decode(file)
    refs = list(visible(release, file, x, 0))
    stats, ratios = Counter(), []
    for i, (pos, choices, controls, _) in predicted.items():
        a, b, c = ann[i][1][:3]
        def contrast(t):
            return 2*t-a-c

        if abs(contrast(b)) <= 480:
            continue
        won = success(choices[0], a, b, c)
        rivals = [(r, t) for j, (r, times) in ann.items() if i != j for t in times
                  if a+2400 <= t < c-2400 and abs(t-b) >= 360
                  and contrast(t)*contrast(b) < 0 and abs(contrast(t)) > 480]
        found = {r: [k for k in pos if any(role == r and success(k, a, t, c)
                                           for role, t in rivals)] for r in (0, 1)}
        target = [k for k in pos if success(k, a, b, c)]
        both = bool(target and (found[0] or found[1]))
        wearer = bool(target and found[1])
        stats["n"] += 1
        stats["annotated"] += bool(rivals)
        if found[0] or found[1]:
            stats["detected"] += 1
            stats["wave"] += won
            stats["spectrum"] += success(choices[4], a, b, c)
            stats["height"] += success(controls[2], a, b, c)
            stats["same_label"] += bool(found[0])
        stats["both_same_label"] += bool(target and found[0])
        stats["both_wearer"] += wearer
        if both:
            stats["both"] += 1
            stats["both_wave"] += won
        if wearer:
            # pos is already in descending height order. The labels narrow the list.
            j, k = target[0], found[1][0]
            if abs(j-k) >= 360:
                mean = x[a+2400:c-2400].mean()
                ratios.append(abs(float(x[j])-mean) / abs(float(x[k])-mean))
                stats["forced"] += 1
                stats["quieter"] += int(ratios[-1] < 1)

        # A reference in the same file with its last anchor fully in the past.
        prior = [(v, -j, u) for j, u, v in refs if v+180 < a-180]
        if prior:
            v, _, u = max(prior)
            cuts = {k: lib.feature(x, k) for k in pos}
            decoy = compare(lib, cuts, anchors(lib, reader, x, u, v))
            for key in (["all", "both_wearer"] if wearer else ["all"]):
                stats[key+"_trials"] += 1
                stats[key+"_original"] += won
                stats[key+"_earlier"] += success(decoy[0], a, b, c)
    return stats, ratios


def main():
    lib = library()
    reader, release = lib.inputs()
    predicted = freeze(lib, reader, release)
    print("N, within 2 ms, with sign,", *lib.METHODS,
          "midpoint, loud core, height, absolute, shifted valid, shifted wins")
    for day, files in reader.panels().items():
        table = []
        checks, levels = Counter(), []
        for f in files:
            field = [assess(release.sheets[f], i, row) for i, row in predicted[f].items()]
            table.extend(field)
            if field:
                print(day, f, len(field), *np.sum([r[-1] for r in field], axis=0))
            if day != "23+":
                counts, ratios = rival_check(lib, reader, release, f, predicted[f])
                checks.update(counts)
                levels.extend(ratios)
                print(day, f, "competition", dict(sorted(counts.items())))
        for group in ("all", "free", "other_start", "shift_valid"):
            for safe in (0, 1):
                for sign in (None, -1, 0, 1):
                    sub = [v for direction, strict, free, valid, v in table
                           if (not safe or strict) and (sign is None or direction == sign)
                           and (group == "all" or (group == "shift_valid" and valid)
                                or (group == "free" and free) or (group == "other_start" and not free))]
                    if sub:
                        print(day, group, safe, sign, len(sub), *np.sum(sub, axis=0))
        if checks:
            print(day, "competition", dict(sorted(checks.items())))
        if levels:
            print(day, "ratio range", min(levels), max(levels))


if __name__ == "__main__":
    main()
