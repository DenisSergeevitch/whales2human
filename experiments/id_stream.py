"""#1468. Assign one marked click after four labelled marks."""
from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf

join = runpy.run_path(str(Path(__file__).with_name("stereo_caller_label.py")))
FS = join["FS"]


def opportunities(rows, crops, first):
    by_rec = defaultdict(list)
    for r in rows:
        by_rec[r["rec"]].extend((round(t*FS), r["line"], k)
                                for k, t in enumerate(r["t"]))
    for rec, marks in sorted(by_rec.items()):
        marks.sort()
        used = set()
        for i in range(4, len(marks)):
            group = marks[i-4:i+1]
            times = np.array([m[0] for m in group])
            past = [m[1] for m in group[:4]]
            a, b = past[:2]
            if a == b or sorted(past[2:]) != sorted((a, b)):
                continue
            if used.intersection(past) or a not in crops or b not in crops:
                continue
            if first and [m[2] for m in group[:4]] != [0, 0, 1, 1]:
                continue
            if (min(np.diff(times)) <= 720 or times[3]-times[0] > 72000
                    or times[4]-times[3] > 72000):
                continue
            path, onset = crops[a]
            frames = np.rint(times + (.5-onset)*FS).astype(int)
            if frames[0] < 360 or frames[-1]+360 >= sf.info(path).frames:
                yield None
                continue
            used.update(past)
            yield group, path, frames


def pulse(cut):
    mono = cut[120:601, 0]
    height = abs(mono-mono.mean())
    peak = 120 + height.argmax()
    pair = cut[peak-60:peak+60]
    delay = np.nan
    if np.all(np.sum((pair*np.hanning(120)[:, None])**2, axis=0) > 0):
        delay = join["delay_m1"](pair)[0]
    return np.log(max(height.max(), 1e-12)), delay


def choose(a, b):
    if not np.isfinite(a+b) or abs(a-b) <= 1e-9:
        return "-"
    return "A" if a < b else "B"


def classify(t, labels, cuts):
    level, lag = np.array([pulse(c) for c in cuts]).T
    costs = []
    means = []
    for label in "AB":
        i, j = np.flatnonzero(labels == label)
        costs.append((np.mean(abs(level[[i, j]]-level[4])),
                      abs(np.log((t[4]-t[j])/(t[j]-t[i]))),
                      np.mean(abs(lag[[i, j]]-lag[4]))))
        means.append(level[[i, j]].mean())
    vol, rhythm, delay = [choose(a, b) for a, b in zip(*costs)]
    combined = vol if vol == rhythm != "-" else delay
    return "A"+vol+rhythm+delay+combined, abs(means[0]-means[1])*20/np.log(10)


def hits(trials):
    return np.array([r["correct"] for r in trials], dtype=int).reshape(-1, 5).sum(axis=0)


def replay(rows, crops, first=False):
    inventory = {r["line"]: r for r in rows}
    jobs = list(opportunities(rows, crops, first))
    print("first only", first, "attempts", len(jobs), "uncovered", jobs.count(None))
    if not first and len(jobs)-jobs.count(None) != 39:
        raise ValueError("Check opportunity count")
    trials = []
    seen = Counter()
    for job in jobs:
        if job is None:
            continue
        group, path, frames = job
        a, b = (m[1] for m in group[:2])
        labels = {a: "A", b: "B"}
        with sf.SoundFile(path) as wav:
            assert wav.samplerate == FS and wav.channels == 2
            cuts = []
            for t in frames:
                wav.seek(t-360)
                cuts.append(wav.read(721))
        prediction, db = classify(np.array([m[0] for m in group]),
                                  np.array([labels[m[1]] for m in group[:4]]), cuts)
        truth = labels.get(group[-1][1], "outside")
        seen.update(group)
        cluster = inventory[a]["cluster"]
        print("trial", a, b, cluster, truth, prediction, round(db, 2))
        trials.append(dict(correct=[v == truth for v in prediction], cluster=cluster,
                           mix="".join(sorted(inventory[i]["role"] for i in (a, b))),
                           low=db <= 6, clip=np.max(np.abs(cuts)) >= .999,
                           conflict=set(prediction[1:3]) == {"A", "B"},
                           outside=truth == "outside", tie="-" in prediction))
    print("constant level rhythm delay combined", len(trials), hits(trials))
    print("coverage check", hits(trials)/len(jobs))
    print("marks, unique, repeated", sum(seen.values()), len(seen), sum(n > 1 for n in seen.values()))
    scores = []
    for key in ("cluster", "mix", "low", "clip", "conflict", "outside", "tie"):
        for value in sorted({r[key] for r in trials}):
            subset = [r for r in trials if r[key] == value]
            print(key, value, len(subset), hits(subset))
            if key == "cluster":
                scores.append(hits(subset)/len(subset))
                print("omit", value, len(trials)-len(subset), hits(trials)-hits(subset))
    print("equal cluster", np.mean(scores, axis=0))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    join["verify"](root)
    rows = join["load_rows"](root/join["S19A_NAME"])
    join["clusters"](rows)
    crops = {r["line"]: (root/"S07"/f"{clip}.wav", r["start"])
             for clip, r in join["join_clips"](rows)}
    replay(rows, crops)
    replay(rows, crops, first=True)
