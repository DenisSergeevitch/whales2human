"""Delayed-copy test using S07 pulse waveforms.

Run python3 -I experiments/blind-gap-tracks/echo.py D. See plan.md for
the protocol. No mixed signals are written.
"""
import csv
import hashlib
import importlib.util
import io
import sys
from collections import Counter, defaultdict, namedtuple
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
FS = 120000
SOS = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")


def verify(path, digest):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(f"Unexpected revision of {path.name}")


def module(path):
    spec = importlib.util.spec_from_file_location("echo_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


verify(EXP / "stereo_caller_label.py",
       "6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e")
verify(EXP / "stereo-caller-label.sha256",
       "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383")
verify(EXP / "waveforms.py",
       "2a5056260764575f4def9d01c8638ddf63de12e56ce0689ca5d3615d277d7414")
stereo = module(EXP / "stereo_caller_label.py")
pcm = module(EXP / "waveforms.py")
run = module(HERE / "run.py")


def lag(raw, filtered, floor, p):
    """T-914 quality gates and M1 estimate in microseconds."""
    if p < 60 or p + 60 >= len(raw) or np.abs(raw[p-60:p+61]).max() >= .999:
        return None
    if not (np.abs(filtered[p-3:p+4]).max(axis=0) > 10*floor).all():
        return None
    delay, ncc, edge = stereo.delay_m1(filtered[p-60:p+60])
    return delay if not edge and ncc >= .70 else None


def donors(root, counts):
    stereo.verify(root)
    paths = {i: root / "S07" / f"{i}.wav" for i in range(1204, 1423)}
    output = io.StringIO()
    with redirect_stdout(output):
        pcm.overlap(paths, details=False, groups_only=True)
    groups = {int(Path(r["filename"]).stem): int(r["component_min_id"])
              for r in csv.DictReader(output.getvalue().splitlines())}
    assert groups.keys() == paths.keys()
    counts["components"] = len(set(groups.values()))
    rows = stereo.load_rows(root / stereo.S19A_NAME)
    times = defaultdict(list)
    for row in rows:
        times[row["rec"]].extend(row["t"])
    for rec in times:
        times[rec] = np.sort(times[rec])
    for clip, row in stereo.join_clips(rows):
        counts["mapped"] += 1
        rate, signal = pcm.read(paths[clip])
        if (rate != FS or signal.shape[1] != 2 or
                abs(len(signal) - FS*(row["duration"] + 1)) > 2.5):
            raise ValueError(f"Bad audio or mapping for clip {clip}")
        if not row["complete"] or len(row["t"]) < 5:
            continue
        counts["complete_5plus"] += 1
        t = row["t"][:5]
        marks = np.rint((t - t[0] + .5) * FS).astype(int)
        seq = times[row["rec"]]
        neighbors = (np.searchsorted(seq, t + .028, side="right")
                     - np.searchsorted(seq, t - .028))
        if (neighbors != 1).any() or min(marks[0], len(signal)-marks[-1]) < .028*FS:
            continue
        counts["isolated"] += 1
        raw = signal / 32768.
        y = sosfiltfilt(SOS, raw, axis=0)
        floor = np.median(np.abs(y), axis=0)
        centers = np.array([p-240 + np.argmax(np.abs(y[p-240:p+241]).sum(axis=1))
                            for p in marks])
        if any(lag(raw, y, floor, p) is None for p in centers):
            continue
        counts["usable"] += 1
        cuts = np.array([raw[p-80:p+81] for p in centers])
        cuts *= .5 / np.abs(cuts).max(axis=(1, 2), keepdims=True)
        yield clip, groups[clip], centers - centers[0] + FS//20, cuts


def mixtures(clip, direct, cuts):
    """The key is used only for scoring after blind inference."""
    rng = np.random.Generator(np.random.PCG64(2887000 + clip))
    base = rng.normal(0, .001, (direct[-1] + 150*FS//1000, 2))
    for p, cut in zip(direct, cuts):
        base[p-80:p+81] += cut
    for delay in (50, 58, 67):
        for missing in (3, 5):
            copied = [i for i in range(5) if i != missing-1]
            late = direct[copied] + delay*(FS//1000)
            key = sorted([(p, 0) for p in direct] + [(p, 1) for p in late])
            for shift in (0, 1):
                x = base.copy()
                for j, p in zip(copied, late):
                    x[p-80:p+81, 0] += .4 * cuts[j, :, 0]
                    x[p-80+shift:p+81+shift, 1] += .4 * cuts[j, :, 1]
                yield (delay, missing, shift), x, key


def infer(x):
    """The stereo mixture is the only input. Decode from peak times alone."""
    y = sosfiltfilt(SOS, x, axis=0)
    peaks, _ = find_peaks(np.abs(y).sum(axis=1), height=.05, distance=240)
    if len(peaks) != 9:
        return None
    times = micros(peaks)
    labels, alert = run.decode(times)
    if len(labels) != 9:
        return peaks, None
    a, b = [[t for t, z in zip(times, labels) if z == k] for k in (0, 1)]
    assert len(a) + len(b) == 9 and min(len(a), len(b)) >= 3
    eligible = (abs(a[0]-b[0]) < 150000 and
                all(abs(t-u) >= 20000 for t in a for u in b))
    veto = run.copy_veto(times, labels)
    floor = np.median(np.abs(y), axis=0)
    lags = [lag(x, y, floor, p) for p in peaks]
    good = [[d for z, d in zip(labels, lags) if z == k and d is not None]
            for k in (0, 1)]
    delta = (abs(float(np.median(good[0]) - np.median(good[1])))
             if min(map(len, good)) >= 3 else None)
    return peaks, (labels, eligible, alert, veto, delta)


def audit(prediction, key):
    """Nested strict counts, with a second tally allowing label errors."""
    out = Counter(attempts=1)
    if prediction is None:
        return out, None
    peaks, result = prediction
    out["nine"] = 1
    if any(abs(p-q) > 12 for p, (q, _) in zip(peaks, key)):
        return out, None
    out["located"] = 1
    if result is None:
        return out, None
    labels, eligible, alert, veto, delta = result
    if not eligible:
        return out, None
    out["eligible"] = 1
    two = delta is not None and delta > 4
    if alert and two:
        out["any_joint"] = 1
        out["any_survive"] = int(not veto)
    if len({u ^ v for u, (_, v) in zip(labels, key)}) != 1:
        return out, None
    out["exact"] = 1
    assert veto  # Four known pairs within 12 frames per mark.
    if not alert:
        return out, None
    out["alert"] = 1
    if delta is None:
        return out, None
    out["measured"] = 1
    out["strict"] = int(two)
    out["survive"] = int(two and not veto)
    return out, delta


def survivor_check(clip, group, arm, prediction, key, control):
    """Post hoc: did the same false split occur without the channel shift?"""
    peaks, (labels, _, _, _, delta) = prediction
    times = micros(peaks)
    true = tuple(z for p, z in key)
    planted = [p for p, z in key]
    pairs = [(i, j) for i in range(9) for j in range(i) if true[i] != true[j]]
    clear = (min(abs(times[i]-times[j]) for i, j in pairs) >= 20000 and
             min(abs(planted[i]-planted[j]) for i, j in pairs) >= 2400)
    same, reference = False, None
    if control is not None and control[1] is not None:
        other, eligible, alert, veto, reference = control[1]
        same = (eligible and alert and not veto and labels == other and
                reference is not None and reference <= 4)
    _, rough, loss, _ = run.rank(times)
    example = (clip, arm[0], arm[1], "".join(map(str, true)), "".join(map(str, labels)),
               rough, loss, delta, reference)
    return clip, group, clear, same, run.copy_veto(times, true), example


def micros(peaks):
    return tuple(round(int(p)*1_000_000 / FS) for p in peaks)


Trial = namedtuple("Trial", "shift located eligible alert joint copy union clip group")


def follow_up(sample):
    """Four denominators: successful decoding or eligibility, with or without the key."""
    print("\nFollow-up after first scores: counts as trials/donors/PCM_components.")
    print("Blind = all decodable nine-peak mixtures. Located adds the planting check.")
    print("Eligible adds the decoded start and cross-gap rules. Joint adds direction to alert.")
    print("right_shift panel subset total copy_veto union_veto survives_both")
    for shift in (0, 1):
        for use_key in (False, True):
            for gate in (False, True):
                panel = ("located" if use_key else "blind") + ("+eligible" if gate else "")
                rows = [r for r in sample if r.shift == shift and
                        (not use_key or r.located) and (not gate or r.eligible)]
                for name, selector in (("all", None), ("alert", "alert"), ("joint", "joint")):
                    cases = [r for r in rows if selector is None or getattr(r, selector)]

                    def size(subset):
                        return (f"{len(subset)}/{len({r.clip for r in subset})}/"
                                f"{len({r.group for r in subset})}")

                    print(shift, panel, name, size(cases),
                          size([r for r in cases if r.copy]),
                          size([r for r in cases if r.union]),
                          size([r for r in cases if not (r.copy or r.union)]))


def main(root):
    counts, first = Counter(), {}
    totals, sources = defaultdict(Counter), defaultdict(set)
    components = defaultdict(set)
    example = None
    survivors, sample = [], []
    for clip, group, centers, cuts in donors(root, counts):
        first.setdefault(group, clip)
        controls = {}
        for arm, x, key in mixtures(clip, centers, cuts):
            prediction = infer(x)
            result, delta = audit(prediction, key)
            delay, missing, shift = arm
            if not shift:
                controls[delay, missing] = delta
                paired = prediction if result["eligible"] else None
            elif result["strict"]:
                control = controls[delay, missing]
                result["paired"] = int(control is not None and control <= 4)
                if example is None:
                    example = (clip, delay, missing, delta, control)
            if prediction is not None:
                peaks, decoded = prediction
                union = run.union_veto(micros(peaks))
                assert not result["located"] or union
                if decoded is not None:
                    _, eligible, alert, veto, diff = decoded
                    joint = alert and diff is not None and diff > 4
                    sample.append(Trial(shift, result["located"], eligible, alert,
                                        joint, veto, union, clip, group))
            if shift and result["any_survive"]:
                survivors.append(survivor_check(clip, group, arm, prediction, key, paired))
            keys = [arm, ("all", "-", shift)]
            if first[group] == clip:
                keys.append(("one_per_component", "-", shift))
            for k in keys:
                totals[k].update(result)
                if result["strict"]:
                    sources[k].add(clip)
                    components[k].add(group)
    print("Donors:", dict(counts), "represented components:", len(first))
    columns = ("attempts nine located eligible exact alert measured strict survive "
               "paired any_joint any_survive").split()
    print("Strict = exact alert with measured lag difference >4 us.")
    print("Paired = shifted strict, no-shift exact alert measured <=4 us.")
    print("Any = include incorrect partitions. Survive = not flagged as a copy.")
    print("delay_ms missed right_shift", *columns, "strict_donors strict_components")
    for k in sorted(totals, key=str):
        row = totals[k]
        print(*k, *(row[c] for c in columns), len(sources[k]), len(components[k]))
    print("First shifted strict (clip, delay ms, missing, delta and control us):",
          example)
    if survivors:
        donor, groups, clear, same, caught, cases = zip(*survivors)
        print("\nPost hoc, shifted alerts surviving the first veto:", len(survivors),
              "donors", len(set(donor)), "components", len(set(groups)))
        print("True cross-gaps >=20 ms at planted and detected peaks:", sum(clear))
        print("Same eligible split, alert and no veto in measured control <=4 us:", sum(same))
        print("Veto on true labels:", sum(caught))
        print("First survivor (clip, delay ms, missing, true, decoded, R, L, delta and control us):",
              cases[0])
    follow_up(sample)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -I echo.py D")
    main(Path(sys.argv[1]))
