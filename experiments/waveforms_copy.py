"""Test whether replay alone can recover 100 ms of held-out S07 audio.

Run alongside waveforms.py. See waveforms-copy-plan.md for the frozen rules.
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from waveforms import detect, inventory

GROUP_HASH = "a38497870a0e660f1dba21a1fb4001d507a3ae43133b2f96f37978efdabf5f1b"
ARMS = ("file", "remove", "group")


def fold(i):
    digest = hashlib.sha256(f"{i}.wav".encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big") % 5


def groups(path):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != GROUP_HASH:
        raise ValueError("Rebuild groups.csv with waveforms.py --groups")
    with path.open() as f:
        return {int(row["filename"][:-4]): int(row["component_min_id"])
                for row in csv.DictReader(f)}


def clips(folder):
    out = {}
    for i, path in inventory(folder).items():
        with wave.open(str(path)) as f:
            if f.getsampwidth() != 2:
                raise ValueError(path)
            fmt = f.getframerate(), f.getnchannels()
            out.setdefault(fmt, {})[i] = f.readframes(f.getnframes())
    return out


def locate(bank, prefixes, width, size):
    """Index eight-byte keys, then check each full prefix at every proposed frame."""
    index = defaultdict(list)
    for i, prefix in prefixes.items():
        index[int.from_bytes(prefix[:8], "little")].append(i)
    matches = defaultdict(list)
    keys = np.array(sorted(index), dtype="<u8")
    if not len(keys):
        return matches
    for j, raw in sorted(bank.items()):
        # Leave room for a full continuation, even for the last candidate.
        n = (len(raw) - 2*size)//width + 1
        if n <= 0:
            continue
        heads = np.ndarray((n,), dtype="<u8", buffer=raw, strides=(width,))
        positions = np.minimum(np.searchsorted(keys, heads), len(keys)-1)
        for frame in np.flatnonzero(keys[positions] == heads):
            pos = int(frame)*width
            for i in index[int(heads[frame])]:
                if j != i and raw.startswith(prefixes[i], pos):
                    matches[i].append((j, pos))
    return matches


def predict(i, candidates, bank, size, group, folds):
    # Filtering preserves numeric donor order and ascending frame order.
    for arm in ARMS:
        key = group[i] if arm == "group" else i
        allowed = [(j, pos) for j, pos in candidates
                   if folds[group[j] if arm == "group" else j] != folds[key]
                   and (arm != "remove" or group[i] != group[j])]
        if not allowed:
            yield arm, 0, None, None, None
            continue
        j, pos = allowed[0]
        yield arm, len(allowed), j, pos, bank[j][pos+size:pos+2*size]


def target_peak(raw, hz, nch):
    x = np.frombuffer(raw, "<i2")[::nch]
    sos = butter(3, [2000, 18000], fs=hz, btype="bandpass", output="sos")
    return any(hz//2 <= t < hz*59//100 for t, _, _ in detect(sosfilt(sos, x), hz))


def evaluate(folder, group):
    folds = {i: fold(i) for i in group}
    for (hz, nch), bank in sorted(clips(folder).items()):
        width = 2*nch
        size = hz//10*width
        prefixes = {i: raw[4*size:5*size] for i, raw in bank.items() if len(raw) >= 6*size}
        valid = {i: p for i, p in prefixes.items()
                 if len(np.unique(np.frombuffer(p, "<i2")[::nch])) >= 16}
        matches = locate(bank, valid, width, size)
        for i, raw in bank.items():
            if len(raw) < 6*size:
                print("short", i)
                continue
            prefix = prefixes[i]
            predictions = list(predict(i, matches[i], bank, size, group, folds))
            truth = raw[5*size:6*size]
            peak = target_peak(raw, hz, nch)
            for arm, count, donor, offset, copy in predictions:
                rotation = None if copy is None else copy[size//10:] + copy[:size//10]
                yield dict(query=i, hz=hz, channels=nch, group=group[i], arm=arm,
                           fold=folds[group[i] if arm == "group" else i],
                           diverse=i in valid, locations=count, donor=donor,
                           prefix_frame=None if offset is None else offset//width,
                           hit=copy == truth, repeat=prefix == truth,
                           rotated=rotation == truth, target_peak=peak)


def report(name, rows):
    hits = [r for r in rows if r["hit"]]
    issued = sum(r["locations"] > 0 for r in rows)
    print(name, "eligible", len(rows), "abstain", len(rows)-issued, "miss", issued-len(hits),
          "hit", len(hits), "multiple", sum(r["locations"] > 1 for r in rows),
          "repeat", sum(r["repeat"] for r in rows), "rotated", sum(r["rotated"] for r in rows),
          "both_controls_wrong", sum(not (r["repeat"] or r["rotated"]) for r in hits),
          "hit_with_peak", sum(r["target_peak"] for r in hits))


def main(folder, path, details):
    group = groups(path)
    rows = list(evaluate(folder, group))
    print("low diversity", sum(not r["diverse"] for r in rows if r["arm"] == "file"))
    for arm in ARMS:
        part = [r for r in rows if r["arm"] == arm]
        report(arm, part)
        for f in range(5):
            report(f"{arm} fold {f}", [r for r in part if r["fold"] == f])
        for fmt in sorted({(r["hz"], r["channels"]) for r in part}):
            report(f"{arm} {fmt}", [r for r in part if (r["hz"], r["channels"]) == fmt])
        report(f"{arm} no 48k stereo", [r for r in part if (r["hz"], r["channels"]) != (48000, 2)])
        report(f"{arm} no W04", [r for r in part if r["group"] != group[1301]])
        counts = Counter(r["group"] for r in part if r["hit"])
        if counts:
            left = [counts.total()-n for n in counts.values()]
            print(arm, "hit components", len(counts), "hits after dropping one", min(left), max(left))
    if details:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("groups_csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root / "S07", args.groups_csv, args.details)
