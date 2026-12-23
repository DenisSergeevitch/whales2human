"""Last-click matching on the S07/S19A stereo overlap. Offline only."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

m = runpy.run_path(str(Path(__file__).with_name("stereo_caller_label.py")))
root = Path(sys.argv[1])
m["verify"](root)
fs = m["FS"]
rows = m["load_rows"](root/m["S19A_NAME"])
m["clusters"](rows)
clips = {c["line"]: (i, c) for i, c in m["join_clips"](rows)}
times = np.concatenate([c["t"] for c in rows])
owners = np.concatenate([np.full(len(c["t"]), c["line"]) for c in rows])
sos = butter(4, [2000, 45000], fs=fs, btype="bandpass", output="sos")


diagnostics = []


def measure(a, b):
    # Both prefix templates end before either candidate. All six
    # snippets come from the same crop, whichever train it follows.
    end = min(a["end"], b["end"])
    tracks = []
    for c in (a, b):
        earlier = c["t"][c["t"] < end-.003]
        if len(earlier) < 2:
            return "prefix"
        tracks.append([*earlier[-2:], c["end"]])
    for c, marks in zip((a, b), tracks):
        for t in marks:
            if np.any((owners != c["line"]) & (abs(times-t) < .003)):
                return "collision"
    marks = np.array(tracks)
    for clip, c in sorted(clips[v["line"]] for v in (a, b)):
        file = root/"S07"/f"{clip}.wav"
        info = sf.info(file)
        assert info.samplerate == fs and info.channels == 2
        assert abs(info.frames-fs*(1+c["duration"])) <= 2.5
        frames = np.rint((marks.ravel()-c["start"]+.5)*fs).astype(int)
        if frames.min() >= .012*fs and frames.max() <= info.frames-.012*fs:
            break
    else:
        return "crop"
    x, _ = sf.read(file)
    z = sosfiltfilt(sos, x, axis=0)
    floor = np.median(abs(z), axis=0)
    peaks, lag, level = [], [], []
    for frame in frames:
        p = frame-240+np.argmax(abs(z[frame-240:frame+241]).sum(axis=1))
        if p in peaks:
            return "duplicate"
        peaks.append(p)
        if abs(x[p-60:p+61]).max() >= .999:
            return "clipped"
        if not (abs(z[p-3:p+4]).max(axis=0) > 10*floor).all():
            return "weak"
        delay, ncc, edge = m["delay_m1"](z[p-60:p+60])
        if edge or ncc < m["NCC_MIN"]:
            return "correlation"
        lag.append(delay)
        level.append(np.log(abs(z[p]).sum()))
    # Swapped minus direct squared cost is twice the product of contrasts.
    def hit(anchor, query):
        return .5+.5*np.sign((anchor[0]-anchor[1])*(query[0]-query[1]))

    def acoustic(seq):
        v = np.reshape(seq, (2, 3))
        return hit(v[:, :2].mean(1), v[:, 2])

    timing = hit(2*marks[:, 1]-marks[:, 0], marks[:, 2])
    # Descriptive checks only. Roles never enter the assignment rules.
    channel = np.log(np.maximum(abs(z[peaks]), 1e-30))
    levels = np.reshape(level, (2, 3)) * (20/np.log(10))
    contrast = levels[0]-levels[1]
    diff = np.subtract(*np.reshape(lag, (2, 3))[:, :2].mean(1))
    direction = {("W","O"): 1, ("O","W"): -1}.get((a["role"], b["role"]), 0)
    diagnostics.append((direction, contrast[:2].mean(), contrast[2],
                        acoustic(channel[:, 0]), acoustic(channel[:, 1]),
                        abs(diff), acoustic(lag)))
    return np.array([acoustic(lag), acoustic(level), timing, 1-acoustic(lag)])


results, excluded = [], Counter()
for (_, a), (_, b) in combinations(clips.values(), 2):
    if a["rec"] != b["rec"] or not (a["complete"] and b["complete"]):
        continue
    end = min(a["end"], b["end"])
    if end <= max(a["start"], b["start"]):
        continue
    outcome = measure(a, b)
    if isinstance(outcome, str):
        excluded[outcome] += 1
        print("exclude", a["line"], b["line"], outcome)
    else:
        i, j = sorted((a["line"], b["line"]))
        assert a["cluster"] == b["cluster"]
        results.append((end, i, j, a["cluster"], outcome))
        print("pair", i, j, a["cluster"], *outcome)
print("kept", len(results), excluded)
assert len(results)+sum(excluded.values()) == 56
clusters = sorted(set(x[3] for x in results))
if len(results) < 15 or len(clusters) < 3:
    print("Insufficient independent coverage for the planned screen.")
if not results:
    sys.exit(0)
all_hits = np.stack([x[-1] for x in results])
print("lag, level, timing, reversal", all_hits.sum(0), "ties", (all_hits == .5).sum(0))
means = []
for k in clusters:
    take = np.array([r[3] == k for r in results])
    means.append(all_hits[take].mean(0))
    print("cluster", k, sum(take), all_hits[take].sum(0),
          "omit", all_hits[~take].mean(0) if (~take).any() else None)
print("equal cluster", np.mean(means, axis=0))
used, disjoint = set(), []
for _, i, j, k, row in sorted(results):
    if not used.intersection((i, j)):
        used.update((i, j))
        disjoint.append(row)
print("disjoint", len(disjoint), np.sum(disjoint, axis=0))
roles, prefix, final, left, right, gap, correct = np.array(diagnostics).T
print("opposite roles", sum(roles != 0), "wearer louder",
      sum(roles*prefix > 0), sum(roles*final > 0))
for delta in (prefix, final):
    print("absolute dB min median max", np.percentile(abs(delta), [0, 50, 100]))
print("single channel hits", sum(left), sum(right))
for mask in (gap > 4, gap <= 4):
    print("lag hits and total", sum(correct[mask]), sum(mask))
