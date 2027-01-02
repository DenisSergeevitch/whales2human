"""Reconstruct T-3589 and measure conditional detection on paired insertions."""
from collections import Counter
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal.windows import tukey

HERE = Path(__file__).resolve().parent
inputs = runpy.run_path(str(HERE / "inputs.py"))
F, grid = inputs["F"], inputs["grid"]


def position(t):
    return round(F * t) - max(0, grid(t) - 40000)


def peaks(raw, time, width, measure):
    center = position(time)
    w = round(width * F)
    assert w <= center < raw.shape[1] - w
    window = np.array([measure(x)[center-w:center+w+1] for x in raw])
    return window.max(axis=1), window.argmax(axis=1) - w


def screen(root, parent, queries, measure):
    pins = parent["manifest"]()
    expected = {name: digest for name, _, _, digest in
                (line.split() for line in (HERE / "cuts.txt").read_text().splitlines())}
    assert queries.keys() == expected.keys()
    donors, quiet = [], []
    counts = Counter()
    for name, rows in sorted(queries.items()):
        digest, data = inputs["cuts"](root, name, rows, pins[name])
        assert digest == expected[name], name
        raw = {k: v / 2**31 for k, v in data.items()}
        for q in rows:
            kind = "natural" if q.target is None else "hidden"
            counts[kind] += 1
            base = np.minimum(*(peaks(raw[grid(t)], t, .025, measure)[0] for t in (q.a, q.b)))
            if np.any(base < 4):
                counts[kind + "_excluded"] += 1
                continue
            threshold = np.maximum(4, base / 8)
            mid = (q.a + q.b) / 2
            decoy = mid + q.shift
            strength, delta = peaks(raw[grid(mid)], mid, q.width, measure)
            hit = strength >= threshold
            shifted = peaks(raw[grid(decoy)], decoy, q.width, measure)[0] >= threshold
            if q.target is None:
                for i, phone in enumerate((1, 4)):
                    counts[f"hit{phone}"] += int(hit[i])
                    counts[f"shift{phone}"] += int(shifted[i])
                if not hit[0]:
                    counts["quiet_hit4"] += int(hit[1])
                    counts["quiet_shift4"] += int(shifted[1])
                    quiet.append((name, q, threshold, raw[grid(mid)]))
                continue

            mark = raw[grid(q.target)]
            if peaks(mark, q.target, .025, measure)[0][0] >= base[0]:
                continue
            counts["weak"] += 1
            counts["weak_hit1"] += int(hit[0])
            counts["weak_hit4"] += int(hit[1])
            error = round(mid * F) + delta[1] - round(q.target * F)
            counts["weak_exact4"] += int(hit[1] and abs(error) <= 400)
            c = position(q.target)
            pulse = mark[:, c-800:c+801]
            assert pulse.shape == (2, 1601)
            if np.max(np.abs(pulse)) >= .999:
                counts["donor_clip"] += 1
                continue
            donors.append((q.target, pulse * tukey(1601, .5)))
    print("screen", dict(sorted(counts.items())))
    assert [counts[k] for k in ("natural", "natural_excluded", "hit1", "hit4",
                                "shift1", "shift4", "quiet_hit4", "quiet_shift4")] == [
                                    30, 0, 20, 20, 9, 8, 0, 1]
    assert len(quiet) == 10 and len(set(x[0] for x in quiet)) == 6
    assert sum(q.prior for _, q, _, _ in quiet) == 8
    assert donors and counts["weak"] == counts["weak_hit1"]
    return donors, quiet


def challenge(donors, quiet, measure):
    for name, q, threshold, raw in quiet:
        mid = (q.a + q.b) / 2
        c = position(mid)
        for gain in (.5, 1., .25):
            for target, pulse in donors:
                for sign in (1, -1):
                    trial = raw.copy()
                    cut = trial[:, c-800:c+801]
                    cut += sign * gain * pulse
                    key = (name, q.a, q.prior, gain, target, sign)
                    if np.max(np.abs(cut)) >= .999:
                        yield key, "clip"
                        continue
                    strength, offset = peaks(trial, mid, q.width, measure)
                    if strength[0] >= threshold[0]:
                        status = "first"
                    elif strength[1] < threshold[1]:
                        status = "miss"
                    else:
                        status = "exact" if abs(offset[1]) <= 400 else "broad"
                    yield key, status


def report(rows):
    print("file start_s prior gain total clip miss1 hit4 exact4 joint_miss")
    groups = {}
    for (name, a, prior, gain, target, sign), status in rows:
        groups.setdefault((name, a, prior, gain), Counter())[status] += 1
    for (name, a, prior, gain), z in groups.items():
        recovered = z["exact"] + z["broad"]
        print(name[17:23], a, int(prior), gain, z.total(), z["clip"],
              z["miss"] + recovered, recovered, z["exact"], z["miss"])
    print("gain subset gaps trials clip miss1 hit4 exact4 joint_miss gaps_with_miss fully_detected")
    for gain in (.5, 1., .25):
        for omit in ["all", "prior"] + sorted({k[0] for k in groups}):
            sub = [v for (f, _, prior, g), v in groups.items()
                   if g == gain and f != omit and (omit != "prior" or prior)]
            z = sum(sub, Counter())
            recovered = z["exact"] + z["broad"]
            print(gain, omit if omit in ("all", "prior") else "-" + omit[17:23],
                  len(sub), z.total(), z["clip"], recovered + z["miss"], recovered,
                  z["exact"], z["miss"], sum(bool(v["miss"]) for v in sub),
                  sum(not (v["clip"] or v["miss"]) for v in sub))


if __name__ == "__main__":
    parent, queries = inputs["design"]()
    measure = parent["strength"]
    bank, gaps = screen(Path(sys.argv[1]), parent, queries, measure)
    print("donor mark seconds", *(t for t, _ in bank))
    report(challenge(bank, gaps, measure))
    # Illustrate the decision for the first donor in the dominant gap.
    name, q, threshold, raw = next(item for item in gaps
                                   if item[0].endswith("T082138Z.flac") and item[1].a == 476.7349)
    mid = (q.a + q.b) / 2
    c = position(mid)
    example = raw.copy()
    example[:, c-800:c+801] += .5 * bank[0][1]
    strength, _ = peaks(example, mid, q.width, measure)
    print("example file, midpoint, donor, gain, peaks, thresholds",
          name, round(mid, 6), bank[0][0], .5, *strength.round(2), *threshold.round(2))
