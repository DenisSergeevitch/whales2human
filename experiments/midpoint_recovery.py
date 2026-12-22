"""Audit missing T-91 continuations. Inputs stay outside the repository."""
import argparse
import csv
import hashlib
import sys
import wave
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from bisect import bisect_left
from collections import Counter
from itertools import accumulate
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import midpoint as original

WORKBOOK = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
ASSAYAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
AUDIO = "2f4772395931f7c1013a79bf73734c7f79a4e5a894b8afa891c80a0adddc4fc0"


def workbook_check(path, missing, reference):
    """Inspect worksheet XML only. No spreadsheet code runs."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != WORKBOOK:
        sys.exit("Wrong DSWP workbook")
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(path) as z:
        strings = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).find(ns+"sheetData")
    found = {g.b.row: [] for g in missing}
    by_tag = original.groups(missing, lambda g: g.b.tag)
    for row in rows:
        fields = {}
        for cell in row:
            v = cell.findtext(ns+"v")
            if v is not None:
                col = cell.get("r").rstrip("0123456789")
                fields[col] = strings[int(v)] if cell.get("t") == "s" else v
        for g in by_tag.get(fields.get("BE"), []):
            if "BD" in fields and abs(float(fields["BD"])*1e6 - g.b.clicks[0]) <= 2000:
                # At most 16 marks in this subset. The gap columns begin at E.
                n = int(fields["C"])
                gaps = tuple(float(fields[chr(69+i)])*1e6 for i in range(n-1))
                label = "same" if original.similar(gaps, g.b.gaps) else "changed"
                if not original.similar(gaps, reference[g.b.row]):
                    label += "-differs-from-Assayag"
                found[g.b.row].append((row.get("r"), n, label))
    print("workbook", Counter(tuple(a[2] for a in v) for v in found.values()))
    return found


def boundary_check(path, missing, recordings):
    """Compare the published annotations. Do not use these as waveform labels."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != ASSAYAG:
        sys.exit("Wrong Assayag CSV")
    with path.open(encoding="utf-8-sig", newline="") as f:
        table = list(enumerate(csv.DictReader(f), 2))
    labels, alternative, reference = {}, {}, {}
    for g in missing:
        b = g.b
        rows = [(n, r) for n, r in table if r["Tag"] == b.tag and
                abs(float(r["TsTo"])*1e6 - b.clicks[0]) <= 2000]
        if len(rows) != 1:
            raise ValueError(f"Check tag/time match for row {b.row}")
        n, r = rows[0]
        gaps = tuple(float(r[f"ICI{i}"])*1e6 for i in range(1, int(r["nClicks"])))
        reference[b.row] = gaps
        if not original.similar(gaps[:g.k-1], b.gaps):
            # Check whether the alternative actually ends later.
            label = f"changed-prefix,end-difference-us={sum(gaps)-sum(b.gaps):.1f}"
        elif len(gaps) == len(b.gaps):
            label = "same-length"
        else:
            y = gaps[g.k-1]
            other = [c for c in recordings[b.rec] if c.role == b.role and
                     0 < c.clicks[0] - b.clicks[-1] <= 500_000]
            label = f"extra-gap-us={y:.1f}"
            for c in other:
                delta = c.clicks[0] - b.clicks[-1] - y
                tail = original.similar(gaps[g.k:], c.gaps)
                label += f",start={c.row},delta-us={delta:.1f},same-tail={tail}"
            if 0.75*g.p < y <= 500_000:
                alternative[g] = y
        labels[g.b.row] = (n, label)
    print("Assayag", Counter(label.split(",")[0] for _, label in labels.values()))
    return labels, alternative, reference


def transients(path):
    """Return time in microseconds of prominent first differences, plus clip length."""
    with wave.open(str(path), "rb") as w:
        rate, channels, frames = w.getframerate(), w.getnchannels(), w.getnframes()
        if w.getsampwidth() != 2:
            raise ValueError(f"Expected PCM16 in {path.name}")
        pcm = np.frombuffer(w.readframes(frames), dtype="<i2").reshape(-1, channels)
    level = np.abs(np.diff(pcm.astype(np.int32), axis=0)).max(axis=1)
    # Strongest difference in each 1 ms bin, then suppress neighbors within 5 ms.
    width = rate // 1000
    bins = np.pad(level, (0, -len(level) % width)).reshape(-1, width)
    candidates = bins.argmax(axis=1) + width*np.arange(len(bins))
    keep = []
    for i in candidates[np.argsort(-level[candidates], kind="stable")]:
        if level[i] == 0 or len(keep) >= 40*frames//rate:
            break
        if all(abs(int(i)-j)*200 >= rate for j in keep):
            keep.append(int(i))
    return (np.array(sorted(keep))+1)*1e6/rate, frames*1e6/rate


def load_audio(folder):
    files = [folder/f"{i}.wav" for i in range(1, 1502)]
    hashes = "".join(hashlib.sha256(p.read_bytes()).hexdigest() for p in files)
    if hashlib.sha256(hashes.encode()).hexdigest() != AUDIO:
        sys.exit("Wrong S07 release")
    return {i: transients(p) for i, p in enumerate(files, 1)}


def nearby(peaks, when, tol=750):
    i = bisect_left(peaks, when-tol)
    return i < len(peaks) and peaks[i] <= when+tol


def alignments(audio, tasks, recordings):
    """Locate four B clicks, then look for independent timing support in that clip."""
    # Put clips on separate artificial timelines, with ample space between clips.
    stride = 100_000_000
    assert all(length < stride/2 for _, length in audio.values())
    times = np.concatenate([peaks + i*stride for i, (peaks, _) in audio.items()])
    times.sort()
    results = {}
    for b, k, reverse in tasks:
        t = b.clicks[k-1]
        before = b.gaps[k-4:k-1]
        relative = list(accumulate(before if reverse else reversed(before)))
        # Keep possible fourth clicks only when each earlier mark fits.
        anchors = times
        for lag in relative:
            expected = anchors - lag
            ix = np.searchsorted(times, expected-750)
            anchors = anchors[times[ix] <= expected+750]
            if not len(anchors):
                break
        hits = []
        for anchor in anchors:
            clip, pos = divmod(float(anchor), stride)
            clip = int(clip)
            peaks, length = audio[clip]
            used = [0] + [-lag for lag in relative]
            neighbors = sorted(s-t for c in recordings[b.rec] if c.role != b.role
                               for s in c.clicks if -1_500_000 <= s-t <= .75*b.gaps[k-2])
            for x in neighbors:
                if min(abs(x-j) for j in used) > 5000 and nearby(peaks, pos+x):
                    used.append(x)
            hits.append((clip, pos, len(used)-4, length-pos))
        results[b.row, k, reverse] = hits
    return results


def coherence(path, b, k, anchor, side=0):
    """Best normalized correlation of each prior pulse with the fourth."""
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        samples = np.frombuffer(w.readframes(w.getnframes()), "<i2")
        channel = samples[side::w.getnchannels()].astype(float)
    size, pad = round(.002*rate), round(.00075*rate)
    start = round((anchor-400)*rate/1e6)
    if start < 0 or start+size > len(channel):
        return []
    template = channel[start:start+size]
    template = template - template.mean()
    correlations = []
    for t in b.clicks[k-4:k-1]:
        left = start + round((t-b.clicks[k-1])*rate/1e6) - pad
        if left < 0:
            continue
        block = channel[left:left+size+2*pad]
        windows = np.lib.stride_tricks.sliding_window_view(block, size)
        centered = windows - windows.mean(axis=1, keepdims=True)
        norm = np.linalg.norm(centered, axis=1)*np.linalg.norm(template)
        valid = norm > 0
        if valid.any():
            correlations.append(float(np.max((centered[valid] @ template)/norm[valid])))
    return correlations


def challenge(folder, audio, matches, b, k, cue=None):
    """Return diagnostic counts for each timing hit, including rejected ones."""
    for i, pos, support, left in matches[b.row, k, False]:
        if support < 2:
            continue
        peaks = audio[i][0]
        prefix = all(nearby(peaks, pos+t-b.clicks[k-1]) for t in b.clicks[:k-4])
        incoming = cue is None or nearby(peaks, pos+cue)
        values = coherence(folder/f"{i}.wav", b, k, pos)
        correlated = sum(r >= .7 for r in values)
        if cue is not None and prefix and incoming and left >= 500_000:
            # Descriptive second-channel check. Only channel one sets the gate.
            other = coherence(folder/f"{i}.wav", b, k, pos, 1)
            print("waveform", b.row, i, "channels", np.round(values, 3), np.round(other, 3))
        yield i, pos, support, left, prefix, incoming, correlated


def audit(calls, missing, audio, labels, recordings, folder, workbook):
    """A file hit is a location to check. Multiple files can contain the same sound."""
    controls = []
    for day in original.groups(calls, lambda c: c.day).values():
        tags = Counter(c.tag for c in day if c.role == 1)
        tag = min(tags, key=lambda t: (-tags[t], t))
        controls.extend(c for c in day if c.tag == tag and c.role == 1
                        and len(c.gaps) >= 4 and c.gaps[3] <= 500_000)
    tasks = [(g.b, g.k, rev) for g in missing for rev in (False, True)]
    tasks += [(b, 4, False) for b in controls]
    matches = alignments(audio, tasks, recordings)

    def tally(title, probes):
        levels = Counter()
        for b, k, reverse in probes:
            hits = matches[b.row, k, reverse]
            pairs = [h for h in hits if h[2] >= 2]
            levels["rows"] += 1
            levels["four"] += bool(hits)
            levels["plus-two"] += bool(pairs)
            levels["covered"] += any(h[3] >= 500_000 for h in pairs)
            levels["covered-anchors"] += sum(h[3] >= 500_000 for h in pairs)
            if title == "mask":
                y = b.gaps[3]
                possible = [h for h in pairs if h[3] >= y+1000]
                levels["through-fifth"] += bool(possible)
                levels["found-fifth"] += any(nearby(audio[i][0], pos+y, 1000)
                                             for i, pos, _, _ in possible)
                strong = [(i, pos) for i, pos, _, left, _, _, count in
                          challenge(folder, audio, matches, b, k) if left >= y+1000 and count >= 2]
                levels["coherent"] += bool(strong)
                levels["coherent-found"] += any(nearby(audio[i][0], pos+y, 1000) for i, pos in strong)
        print(title, dict(levels))

    tally("unknown", tasks[0:2*len(missing):2])
    tally("reverse", tasks[1:2*len(missing):2])
    tally("mask", tasks[2*len(missing):])
    # Published W04 example. Count coincident marks in the two annotated
    # rows at the best single offset, independently of the missing cases.
    rows = {c.row: c for c in calls}
    pattern = [s for r in (110, 111) for s in rows[r].clicks]
    peaks = audio[1301][0]
    best = max(sum(nearby(peaks, p+(s-anchor)) for s in pattern)
               for p in peaks for anchor in pattern)
    print("1301, best aligned marks on rows 110/111", best, "of", len(pattern))
    print("B Assayag boundary workbook | four-mark hits | clip@seconds:other:ms:prefix:cue:correlations | decoys")
    viable = []
    for g in sorted(missing, key=lambda g: g.b.row):
        r = g.b.row
        hits = matches[r, g.k, False]
        details = []
        for i, pos, n, left, prefix, cue, corr in challenge(folder, audio, matches, g.b, g.k, g.x):
            details.append(f"{i}@{pos/1e6:.6f}:{n}:{left/1000:.1f}:{int(prefix)}:{int(cue)}:{corr}")
            if left >= 500_000 and prefix and cue and corr >= 2:
                viable.append((r, i, pos))
        decoys = sum(h[2] >= 2 for h in matches[r, g.k, True])
        print(r, *labels[r], workbook[r], "|", len(hits), "|", " ".join(details) or "-", "|", decoys)
    print("For individual review", viable)
    return viable


def write_windows(path, missing, forecasts):
    """Write requested excerpts on S01's relative clock, with a margin on each side."""
    with path.open("x", newline="", encoding="utf-8") as stream:
        out = csv.writer(stream)
        out.writerow(["B_row", "A_row", "REC", "start_s", "end_s", "has_forecast"])
        for g in sorted(missing, key=lambda g: g.b.row):
            start = min(g.b.clicks[0], g.a.clicks[0], g.b.clicks[-1] - 1_500_000)
            out.writerow([g.b.row, g.a.row, g.b.rec, (start - 100_000)/1e6,
                          (g.b.clicks[-1] + 600_000)/1e6, int(g in forecasts)])


def rescore(label, scores, forecasts, extra):
    outcomes = {g: g.y for g in scores}
    outcomes.update((g, y) for g, y in extra.items() if g in forecasts)
    dates = original.groups(outcomes, lambda g: g.b.day)
    print(label, len(outcomes), "history midpoint reverse repeat (date MAE, ms)")
    for model in ("history", "midpoint", "reverse", "repeat"):
        errors = [mean(abs(forecasts[g][model]-outcomes[g]) for g in day)
                  for day in dates.values()]
        print(model, f"{mean(errors)/1000:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("assayag", type=Path)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("wav_folder", type=Path)
    parser.add_argument("--windows", type=Path, help="write source locators to a new CSV")
    args = parser.parse_args()
    calls = list(original.read_calls(args.dialogues))
    recordings = original.groups(calls, lambda c: c.rec)
    targets, training = original.opportunities(calls)
    scores, forecasts = original.evaluate(targets, training, False)
    missing = [g for g in targets if g.y is None]
    if args.windows:
        write_windows(args.windows, missing, forecasts)
    labels, alternative, reference = boundary_check(args.assayag, missing, recordings)
    audio = load_audio(args.wav_folder)
    workbook = workbook_check(args.workbook, missing, reference)
    viable = audit(calls, missing, audio, labels, recordings, args.wav_folder, workbook)
    if viable:
        sys.exit("Review potential continuations before adding any outcomes.")
    rescore("Verified additions: 0", scores, forecasts, {})
    rescore("Boundary sensitivity", scores, forecasts, alternative)
