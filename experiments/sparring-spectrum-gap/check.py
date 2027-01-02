"""Reproduce the T02 spectrum audit from the five original CIAN files."""
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import hashlib
from pathlib import Path
import sys
import wave

import numpy as np

FS = 256000
MS = FS // 1000
N = 24714720
NAMES = ("Ali", "Daren")
SCENES = {3: ("081356", (3, 4)), 4: ("081356", (6, 5)),
          8: ("085452", (8, 9)), 9: ("085452", (11, 10))}
TOL = 1e-9


def check_inputs(root):
    pins = Path(__file__).with_name("plan.md").read_text().split("```text\n")[1].split("```")[0]
    assert len(pins.splitlines()) == 5
    for line in pins.splitlines():
        digest, name = line.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Different source version: {name}")


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def sample(seconds):
    return round(float(seconds) * FS)


def lag3(times, i):
    if i < 3:
        return None
    gaps = [(times[j]-times[j-1])/MS for j in range(i-2, i+1)]
    return gaps if min(gaps) >= 50 and max(gaps) <= 600 else None


def anchors(t, own_times, i, other, crowded):
    # The partner can be selected using only data through t-100 ms.
    own = lag3(own_times, i)
    if own is None:
        return "B_history"
    j = bisect_right(other, t-100*MS) - 1
    if j < 0 or t-other[j] > 600*MS:
        return "A_age"
    partner = lag3(other, j)
    if partner is None:
        return "A_history"
    if t in crowded or other[j] in crowded:
        return "nearby"
    return other[j], own + partner + [(t-other[j])/MS]


def spectrum(wav, t):
    if t < 256 or t+256 > N:
        return None
    wav.setpos(t-256)
    x = np.frombuffer(wav.readframes(512), dtype="<i2").reshape(512, 5)[:, [0, 1, 4]]
    if x.min() <= -32768 or x.max() >= 32767:
        return None
    x = (x - x.mean(axis=0)) * np.hanning(512)[:, None]
    power = abs(np.fft.rfft(x, axis=0))**2
    low, high = power[8:24].sum(axis=0), power[24:48].sum(axis=0)
    if np.any(low + high == 0):
        return None
    level = 10*np.log10(low + high)
    balance = 10*np.log10((high + 1e-12)/(low + 1e-12))
    return np.array([np.r_[np.median(x), x] for x in (level, balance)])


def scene(root, scene_id, optical):
    session, tracks = SCENES[scene_id]
    stem = "20230504_" + session
    labels = read_csv(root / (stem + "_validated_clicks.csv"))
    marks = sorted(sample(r["T_H0"]) for r in labels)
    crowded = {p for x, y in zip(marks, marks[1:]) if y-x <= 3*MS for p in (x, y)}
    name = "scene" + str(scene_id)
    trains = [sorted(sample(r["T_H0"]) for r in labels if r["scene_id"] == name
                     and r["track"] and float(r["track"]) == k) for k in tracks]

    def linked(t, b):
        matches = optical[session, t]
        if len(matches) != 1:
            return False
        r = matches[0]
        return bool(r["scene_id"] == name and r["track"] and float(r["track"]) == tracks[b]
                    and r["final_ID"] == NAMES[b] and float(r["optical_subset"]) == 1
                    and abs(float(r["T_H0_loc"])*FS-t) <= MS)

    cases = []
    with wave.open(str(root / (stem + "UTC_V12.wav"))) as wav:
        assert wav.getparams()[:4] == (5, 2, FS, N)
        audio = lru_cache(None)(lambda t: spectrum(wav, t))
        for b in (0, 1):
            counts = Counter()
            own, other = trains[b], trains[1-b]
            for i, t in enumerate(own):
                pair = anchors(t, own, i, other, crowded)
                assert pair == anchors(t, own[:i+1], i, other[:bisect_right(other, t)], crowded)
                if isinstance(pair, str):
                    counts[pair] += 1
                    continue
                a, history = pair
                if audio(t) is None or audio(a) is None:
                    counts["audio"] += 1
                    continue
                bl, bs = audio(t)
                al, asp = audio(a)
                features = np.array([[1-b, *history, *v] for v in zip(bl, al, bs, asp)])
                if i+1 == len(own):
                    counts["last"] += 1
                    continue
                if own[i+1]-t <= 3*MS:
                    counts["early"] += 1
                    continue
                flags = linked(t, b) and linked(a, 1-b)
                cases.append((t, b, a, features, (own[i+1]-t)/MS, flags,
                              flags and linked(own[i+1], b)))
                counts["scored"] += 1
            assert sum(counts.values()) == len(own)
            print(scene_id, NAMES[b], len(own), dict(counts))
    cases.sort(key=lambda c: (c[0], c[1]))
    return tuple(np.asarray(x) for x in zip(*cases))


def fit(x, y):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    z = (x-center)/scale
    w = np.linalg.solve(z.T @ z + 10*np.eye(x.shape[1]), z.T @ (y-y.mean()))
    intercept = y.mean()
    return lambda v: intercept + ((v-center)/scale) @ w


def report(label, err):
    if not len(err):
        print(label, "no cases")
        return
    base, full, median = err.mean(axis=0)
    d = err[:, 0] - err[:, 1]
    print(f"{label:15} {len(err):3}  base {base:.6f}  spectrum {full:.6f}  "
          f"median {median:.6f}  gain {100*(base-full)/base:+.3f}%  "
          f"W/L/T {(d>TOL).sum()}/{(d < -TOL).sum()}/{(abs(d)<=TOL).sum()}")


def shifts(x, y, b, model, observed):
    totals = []
    for side in (0, 1):
        block = x[b == side].copy()
        original = block[:, -1].copy()
        errors = []
        for offset in range(1, len(block)):
            block[:, -1] = np.roll(original, offset)
            errors.append(abs(model(block)-y[b == side]).sum())
        totals.append(errors)
    control = np.add.outer(*totals).ravel()/len(x)
    n = (control <= observed+TOL).sum()
    print(f"shift mean {control.mean():.6f}  as good {n}/{len(control)}")
    return n/len(control)


def main(root):
    check_inputs(root)
    optical = defaultdict(list)
    for r in read_csv(root / "localization_optical_dataset.csv"):
        if r["T_H0_clust"]:
            optical[r["session_id"], sample(r["T_H0_clust"])].append(r)
    data = {s: scene(root, s, optical) for s in SCENES}
    train, target = data[3][3:5]
    print("All errors in ms. Gain relative to baseline.")
    passed = []
    for ch, channel in enumerate(("array", "H0", "H1", "H2")):
        base = fit(train[:, ch, :-1], target)
        full = fit(train[:, ch, :], target)
        for s in ([8, 4, 9] if not ch else [8]):
            t, b, a, spectra, y, both, triple = data[s]
            x = spectra[:, ch, :]
            pred = np.column_stack([base(x[:, :-1]), full(x), np.median(x[:, 1:4], axis=1)])
            err = abs(pred-y[:, None])
            report(f"{s} {channel}", err)
            plain, plus, simple = err.mean(axis=0)
            if ch:
                passed.append(plus < plain)
                continue
            print("unique A", len(set(a)))
            for side in (0, 1):
                report(NAMES[side], err[b == side])
            report("first half", err[:len(t)//2])
            report("second half", err[len(t)//2:])
            report("both linked", err[both])
            report("three linked", err[triple])
            if s != 8:
                continue
            # Descriptive checks added after scoring. Keep the original fit.
            leave_out = [np.mean(err[a != mark, 1] - err[a != mark, 0]) for mark in set(a)]
            print(f"post hoc: leave one A out, excess {min(leave_out):.6f} to {max(leave_out):.6f} ms")
            print("post hoc: own median closer than spectrum", int((err[:,2] < err[:,1]).sum()))
            for i in [np.argmin(err[:, 0]-err[:, 1]), np.argmax(err[:, 0]-err[:, 1])]:
                print(f"B {NAMES[b[i]]} t={t[i]/FS:.7f} A={a[i]/FS:.7f} "
                      f"observed={y[i]:.5f} baseline={pred[i,0]:.5f} full={pred[i,1]:.5f}")
            if len(train) < 20 or len(y) < 10 or min(Counter(b).get(i,0) for i in (0,1)) < 3:
                print("INCONCLUSIVE: insufficient support")
                return
            rank = shifts(x, y, b, full, plus)
            primary = (plus <= .95*min(plain, simple) and rank <= .05 and
                       all(err[b == i,1].mean() < err[b == i,0].mean() for i in (0,1)))
            for mask in (both, triple):
                passed.append(mask.sum() >= 5 and err[mask,1].mean() < err[mask,0].mean())
    print("Primary criterion", primary, "Robustness criterion", all(passed))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
