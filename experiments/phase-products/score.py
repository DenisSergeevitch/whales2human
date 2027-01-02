"""Can a stationary channel explain these paired click waveforms?"""
from collections import defaultdict
import csv
import hashlib
from itertools import permutations
from pathlib import Path
import runpy
import sys

import numpy as np

BASE = Path(__file__).resolve().parent.parent
BLE = BASE / "ble-missing-middle"
GENERATOR = "cd1850b58523a4d413cece739d539cf700b1b620b9cb02b85077dba4c2e3ff8f"
SHEET = "7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d"
TOL = 1e-10
ORDERS = list(permutations(range(3)))
NAMES = ["Q", "M", "P", "corr"]


def verified(path, digest):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        raise ValueError(f"Unexpected inputs: {path.name}")
    return path


def features(x, y, pairs, local):
    """Compare two arrays of shape (clicks, samples, channels) in a given order.

    pairs lists distinct click indices to compare as (i, j), local lists
    single indices for direct correlation. Return mean Q, M, P, correlation
    or None if the measurement is undefined. Larger scores favour this order.
    """
    n = x.shape[1]
    a, b = (np.fft.rfft(t, n=2*n, axis=1)[:, 1:n] for t in (x, y))
    i, j = np.array(pairs).T
    u, v = a[i]*b[j], a[j]*b[i]
    z = u*v.conj()
    amp = np.abs(z)
    mass = amp.sum(axis=1)
    den = np.linalg.norm(u, axis=1)*np.linalg.norm(v, axis=1)
    # Sum over all unordered bin pairs. The FFT computes each separation
    # independently. Right padding prevents circular wrap.
    fft = np.fft.fft(z, n=2*n, axis=1)
    ac = np.fft.ifft(fft*fft.conj(), axis=1)[:, 1:n-1]
    weight = (mass**2 - (amp**2).sum(axis=1))/2
    if np.any(den <= 0) or np.any(weight <= 0):
        return None
    m = mass / den
    p = np.abs(ac).sum(axis=1) / weight
    corr = []
    for ix in local:
        for left, right in zip(x[ix].T, y[ix].T):
            norm = np.linalg.norm(left)*np.linalg.norm(right)
            if norm == 0:
                return None
            corr.append(np.max(np.abs(np.correlate(left, right, "full")))/norm)
    values = np.array([(m*p).mean(), m.mean(), p.mean(), np.mean(corr)])
    return values if np.isfinite(values).all() else None


def wins(x):
    return np.where(abs(x) <= TOL, .5, x > 0)


def arrays(*values):
    return " ".join(f"{i:g}" for i in np.ravel(values))


def synthetic(folder, metric=features):
    """Reuse the frozen T-3118 generator, including noise, order and masks."""
    gen = runpy.run_path(str(verified(BASE/"recheck-shared-echo-path"/"score.py", GENERATOR)))
    donors, clips, edges = gen["inventory"](folder, BASE/"stereo-caller-label.sha256")
    counts = len(clips), len({v[1] for v in clips}), len(edges), len(donors)
    if counts != (219, 150, 71, 100):
        raise ValueError("Donor inventory changed")
    data, prior = defaultdict(dict), defaultdict(list)
    for mode, a, b, case in gen["paired_scenes"](donors):
        if case is None:
            print("unscored fixture", mode, a, b)
            continue
        old = gen["score_case"](case)
        diff = np.subtract(old["echo"], old["second"]).mean(axis=0)
        prior[mode].append(wins(diff))
        x, true, other = case
        swap = true[[0, 1, 3, 2]]
        reverse = true.copy()
        reverse[2:] = reverse[2:, ::-1]
        values = [metric(x, y, [(0,2), (0,3), (1,2), (1,3)], (2,3))
                  for y in (true, other, swap, reverse)]
        if any(v is None for v in values):
            print("unscored waveform", mode, a, b)
        else:
            data[mode][a,b] = np.array(values)
    for mode, expected in [("fixed", (200, 198)), ("drift", (50, 197))]:
        if mode in prior and tuple(np.sum(prior[mode], axis=0)[[0,2]]) != expected:
            raise ValueError("Old ranking changed")
    return data


def report_plant(data):
    print("Methods:", *NAMES)
    for mode, panel in data.items():
        print(mode, len(panel), "paired credits, ties, Q range after one donor omission")
        ids = np.array(list(panel))
        values = np.array(list(panel.values()))
        allowed = [(ids != d).all(axis=1) for d in np.unique(ids)]
        for i, label in enumerate(["other", "swap", "reverse"], 1):
            w = wins(values[:,0] - values[:,i])
            lo, hi = np.percentile([w[t,0].mean() for t in allowed], [0,100])
            gap = min((w[t,0]-w[t,1]).mean() for t in allowed)
            print(label, arrays(w.sum(axis=0)), "|", arrays((w == .5).sum(axis=0)),
                  f"| {lo:.3%} to {hi:.3%}, min Q-M {gap:.3%}")
        thresholds = []
        for a, b in ids:
            train = np.array([v[0] for ij, v in data["fixed"].items() if not {a,b}.intersection(ij)])
            floor = (4*len(train)+4)//5
            thresholds.append(np.sort(train, axis=0)[-floor])
        for i, label in enumerate(["true", "other", "swap", "reverse"]):
            print("accepted", label, arrays(np.sum(values[:,i] >= thresholds, axis=0)))


def field_rows(folder, views=((2, 0),)):
    """Read the nominated (zero-based channel, sample offset) views together."""
    import soundfile as sf

    sheet = verified(BLE/"echo-pairs.csv", SHEET)
    with sheet.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    missing = {r["pair"] for r in rows if any(k.startswith("raw_") and not v for k,v in r.items())}
    pins = {}
    for file in ("audio.sha256", "echo.sha256"):
        for line in (BLE/file).read_text(encoding="utf-8").splitlines():
            digest, name = line.split()
            pins[name] = digest
    requests = defaultdict(list)
    invalid = set()
    for row in rows:
        if row["pair"] in missing:
            continue
        case = row["day"], int(row["pair"])
        for phone, letters in (("384", "ab"), ("705", "cd")):
            name = "AMAR" + phone + "." + row["file"+phone] + ".flac"
            pos = [int(row[f"raw_{k}_{i}"]) for k in letters for i in range(3)]
            if np.min(np.diff(sorted(pos))) < 128:
                invalid.add(case)
            requests[name].append((case, row["reference"], phone, pos))
    if len(requests) != 26 or len(rows) != 134 or len(missing) != 24:
        raise ValueError("Unexpected field panel")
    events = {}
    for name, req in sorted(requests.items()):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        with sf.SoundFile(path) as f:
            if (f.channels, f.samplerate) != (4, 16000):
                raise ValueError("Unexpected rate or channels")
            for case, kind, phone, positions in req:
                if any(min(positions)+delta < 65 or max(positions)+delta+64 > len(f)
                       for _, delta in views):
                    invalid.add(case)
                    continue
                patches = []
                for t in positions:
                    blocks = {}
                    for _, delta in views:
                        if delta not in blocks:
                            f.seek(t + delta - 65)
                            blocks[delta] = f.read(129)
                    clip = np.stack([blocks[d][:,c] for c,d in views], axis=1)
                    patches.append(np.diff(clip, axis=0)*np.hanning(128)[:,None])
                events[case,kind,phone] = np.array(patches)
    return events, invalid


def field(events, invalid, metric=features):
    # axes per comparison: E/D, station, forward/reversed, permutation, method
    panel = {}
    for case in sorted({k[0] for k in events} - invalid):
        values = []
        for kind in "ED":
            for phone in ["384", "705"]:
                clips = events[case,kind,phone]
                for step in (1, -1):
                    for order in ORDERS:
                        values.append(metric(clips[:3], clips[3:][list(order), ::step],
                                             [(0,1), (0,2), (1,2)], (0,1,2)))
        if any(v is None for v in values):
            invalid.add(case)
        else:
            panel[case] = np.array(values).reshape(2,2,2,6,4)
    return panel


def report_field(panel, invalid):
    print("field", len(panel), "additional exclusions", sorted(invalid))
    days = np.array([k[0] for k in panel])
    all_values = np.array(list(panel.values()))
    print("Methods:", *NAMES)
    for label, values in (("both", all_values.mean(axis=2)), ("384", all_values[:,:,0]),
                          ("705", all_values[:,:,1])):
        margin = values[:,:,:,0] - values[:,:,:,1:].max(axis=3)
        exact = (margin > TOL)
        print(label, "order wins E then D", arrays(exact[:,:,0].sum(axis=0)))
        print(label, "reversed", arrays(exact[:,:,1].sum(axis=0)))
        print(label, "supplied E over D", arrays(wins(values[:,0,0,0] - values[:,1,0,0]).sum(axis=0)))
        if label == "both":
            rates, reverse = [], []
            for day in sorted(set(days)):
                keep = exact[days == day,:,0]
                print(day, len(keep), arrays(keep.sum(axis=0)))
                rates.append(keep.mean(axis=0))
                reverse.append(exact[days == day,:,1].mean(axis=0))
            print("equal-date rates E then D", arrays(np.mean(rates, axis=0)))
            print("equal-date reversed E then D", arrays(np.mean(reverse, axis=0)))
            diffs = [r[0,0]-r[1,0] for r in rates]
            omit = [(sum(diffs)-d)/(len(diffs)-1) for d in diffs]
            print("Q E-D dropping one date", arrays(omit))
            print("Q misses E", [k[1] for k, hit in zip(panel, exact[:,0,0,0]) if not hit])
            print("Q hits D", [k[1] for k, hit in zip(panel, exact[:,1,0,0]) if hit])
            print("Q in order", ORDERS)
            for key, values_by_role in zip(panel, values):
                if key[1] in (1, 43, 53):
                    print(key, "E then D", arrays(values_by_role[:,0,:,0]))


if __name__ == "__main__":
    if sys.argv[1] != "-":
        report_plant(synthetic(Path(sys.argv[1])))
    if sys.argv[2] != "-":
        records, drop = field_rows(Path(sys.argv[2]))
        report_field(field(records, drop), drop)
