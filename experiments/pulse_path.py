"""T-85. Compare a shared pulse interval to a surface reflection on two S09 buoys."""
import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfilt

PILOT = "2024-01-11"
DEPTH = {"B": 19.1, "D": 9.6}
BAND = butter(3, [4000, 22000], fs=100000, btype="bandpass", output="sos")
EDGE = .38  # pilot scale in m, compare to nominal .50
HALF = 30   # 60 samples = 0.6 ms


def predict(lag, depth, side=EDGE):
    return lag * side * np.sqrt(2/3) / depth


def inputs(root, pilot, download, manifest=Path(__file__).with_suffix(".sha256"), depths=DEPTH):
    for line in manifest.read_text().splitlines():
        digest, file, buoy = line.split()
        day = file[:10]
        if (day == PILOT) != pilot:
            continue
        path = root / f"{day}{buoy}.npy"
        if download and not path.exists():
            data = fetch(file, buoy, depths[buoy])
        else:
            data = np.load(path, allow_pickle=False, mmap_mode="r")
        if (data.shape != (4, 18000000) or data.dtype != "<f4" or
                hashlib.sha256(data.tobytes()).hexdigest() != digest):
            raise ValueError(f"Check S09 version and channel order for {path.name}")
        if download and not path.exists():
            root.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                np.save(out, data, allow_pickle=False)
        yield day, buoy, data


def fetch(file, buoy, depth):
    import h5py
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from lead_download import Archive  # S09 byte-range reader from T-87

    archive = Archive(file)
    with h5py.File(archive, "r") as f:
        g = f["recorders/Rec-" + buoy]
        if (float(g.attrs["array_side_length (m)"]) != .5 or
                float(g.attrs["array_depth_m"]) != depth or
                float(f.attrs["sample_rate_hz"]) != 100000):
            raise ValueError("Unexpected array or sampling rate")
        return np.array([archive.piece(g["channels/Tetra-" + k], 0, 180)
                         for k in ("Top", "A", "B", "C")], dtype="<f4")


def snippet(y, t):
    return y[t-HALF:t+HALF]


def slide(y, t, ref, radius):
    """Signed normalized dot products and window lengths in L2 norm."""
    piece = y[t-HALF-radius:t+HALF+radius]
    norm = np.sqrt(np.convolve(piece*piece, np.ones(len(ref)), "valid"))
    return np.correlate(piece, ref) / np.maximum(norm*np.linalg.norm(ref), 1e-18), norm


def repeats(top, counts):
    rms = np.sqrt(abs(uniform_filter1d(top*top, 30)))
    noise = np.median(rms)
    times = find_peaks(rms, height=8*noise, distance=1500)[0]
    counts["anchors"] = len(times)
    lags = np.arange(-700, 701)
    for t in times:
        if t < 1700 or t+1700 >= len(top):
            counts["edges"] += 1
            continue
        corr, weight = slide(top, t, snippet(top, t), 700)
        ok = (abs(lags) >= 100) & (weight >= max(.2*weight[700], 5*noise*np.sqrt(60)))
        i = np.argmax(abs(corr)*ok)
        if not ok[i] or abs(corr[i]) < .55:
            continue
        counts["repeats"] += 1
        yield *sorted((t, t+lags[i])), corr[i]


def locate(waves, t):
    """Find this pulse on each side without looking at any other pulse's lag."""
    ref = snippet(waves[0], t)
    shifts = []
    for side in waves[1:]:
        corr, _ = slide(side, t, ref, 36)
        j = np.argmax(corr)
        if corr[j] < .80 or corr[j] - max(corr[abs(np.arange(len(corr))-j) >= 4]) < .10:
            return None
        shifts.append(j-36)
    return np.array(shifts)


def blind(waves, first, lag, offset, depth):
    # No selection on the second side pulse. Look for an inverted copy.
    scores = []
    delta = round(predict(lag, depth))
    for side, t in zip(waves[1:], first + offset):
        ref = -snippet(side, t)
        scores.append([max(slide(side, t+lag+s, ref, 2)[0]) for s in (0, delta, -delta)])
    return np.mean(scores, axis=0)


def measure(data, depth, details):
    waves = [sosfilt(BAND, row) for row in data]
    counts, scores, cases = Counter(), [], []
    for t, u, sim in repeats(waves[0], counts):
        lag = u-t
        primary = abs(sim) >= .80
        if primary:
            counts["top-strong"] += 1
        a = locate(waves, t)
        if a is None:
            continue
        if primary:
            counts["first-pass"] += 1
        if sim <= -.80:
            scores.append(blind(waves, t, lag, a, depth))
        b = locate(waves, u)
        if b is None:
            continue
        d = np.r_[0, a]
        scale = np.sqrt(2)*np.linalg.norm(d-d.mean())*.0145
        cases.append([sim, lag, scale, *(b-a)])
        if details:
            print("pair", t, u, f"{sim:.6f}", *a, *b)
    print(dict(counts), "matched including weak", len(cases))
    blind_mean = np.mean(scores, axis=0) if scores else np.full(3, np.nan)
    print("First only, n and similarity zero / echo / opposite", len(scores), blind_mean.round(4))
    return np.array(cases).reshape(-1, 6), blind_mean


def errors(rows, buoy):
    # Microseconds. Score the average side gap minus Top, then vary the sides.
    lag, delta = rows[:, 1], rows[:, 3:]
    observed = delta.mean(axis=1)
    depth = DEPTH[buoy]
    p = predict(lag, depth)
    wrong = predict(lag, DEPTH["D" if buoy == "B" else "B"])
    pred = [0, predict(lag, depth, .50), p, -p, wrong, np.median(p)]
    loss = [abs(observed-v).mean() for v in pred]
    if len(rows) > 1:
        loss.append(np.mean([abs(observed-np.roll(p, k)).mean() for k in range(1, len(rows))]))
    else:
        loss.append(np.nan)
    saving = []
    for y in (delta, (delta.sum(axis=1, keepdims=True)-delta)/2):
        saving.extend((abs(y)-abs(y-p[:, None])).mean(axis=0))
    return 10*np.array(loss), 10*np.array(saving)


def run(args):
    results, control = {}, {}
    for day, buoy, data in inputs(args.root, args.pilot, args.download):
        print(day, buoy, flush=True)
        rows, control[day, buoy] = measure(data, DEPTH[buoy], args.details)
        if len(rows):
            print("Median effective edge (m)", round(float(np.median(rows[:, 2])), 4))
        for key, cutoff in (("inverted", -.80), ("same", .80), ("weak-inclusive", -.55)):
            group = rows[rows[:, 0]*np.sign(cutoff) >= abs(cutoff)]
            if not len(group):
                print(key, 0)
                continue
            loss, saving = errors(group, buoy)
            print(key, len(group), "zero nominal echo opposite wrong constant shifts", loss.round(3))
            print("Savings A B C omit-A omit-B omit-C", saving.round(3))
            results[day, buoy, key] = len(group), loss
    if args.pilot:
        return
    days = sorted({d for d, _ in control})
    keep = [d for d in days if all(results.get((d, b, "inverted"), (0,))[0] >= 10 for b in DEPTH)]
    print("Common dates", keep)
    for b in DEPTH:
        if not keep:
            continue
        table = np.array([results[d, b, "inverted"][1] for d in keep])
        print(b, "date mean", table.mean(axis=0).round(3))
        gain = table[:, 0] - table[:, 2]
        if len(keep) > 1:
            print("Omit each date, gain", ((gain.sum()-gain)/(len(keep)-1)).round(3))
        print("Blind", np.mean([control[d, b] for d in keep], axis=0).round(4))
        both = [d for d in keep if results.get((d, b, "same"), (0,))[0] >= 10]
        for key in ("inverted", "same"):
            if both:
                paired = np.mean([results[d, b, key][1] for d in both], axis=0)
                print(b, key, both, "mean saving", round(float(paired[0]-paired[2]), 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pilot", action="store_true", help="January 11 development data only")
    parser.add_argument("--download", action="store_true", help="retrieve missing slices from S09")
    parser.add_argument("--details", action="store_true", help="print zero-based Top samples, signed similarity and side shifts")
    run(parser.parse_args())
