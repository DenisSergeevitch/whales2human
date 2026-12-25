"""T-187. Pass a directory with S62R XLS and WAV files. Optionally add --may S04."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess
import wave

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, resample_poly, sosfiltfilt
import xlrd

HERE = Path(__file__).resolve().parent


def checked(root, name, hashes):
    path = root / name
    if not path.exists():
        path = root / ("labels" if name.endswith(".xls") else "data") / name
    if sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(f"Wrong release of {name}")
    return path


def samples(path):
    if path.suffix == ".flac":
        data = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                                        "-i", str(path), "-f", "s16le", "-"])
        return np.frombuffer(data, "<i2"), 60000
    with wave.open(str(path)) as stream:
        if stream.getsampwidth() != 2:
            raise ValueError(path)
        frames = stream.readframes(stream.getnframes())
        return np.frombuffer(frames, "<i2")[::stream.getnchannels()], stream.getframerate()


def cases(root, may=False):
    hashes = {}
    for manifest in (["inputs", "third-pulse-audio"] if may else ["paired-opening"]):
        for line in (HERE / (manifest + ".sha256")).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/sw140b_" if may else "Remote/"):
                hashes[Path(name).name] = digest
    seen = defaultdict(list)
    for name in sorted(hashes):
        if not name.endswith(".xls"):
            continue
        path = checked(root, name, hashes)
        ws = xlrd.open_workbook(str(path)).sheet_by_index(0)
        rows = [ws.row_values(i) for i in range(ws.nrows)]
        times = {i+1: np.array([float(x) for x in row[4 if may else 0:] if x != ""])
                 for i, row in enumerate(rows) if not may or i}
        marks = np.concatenate(list(times.values()))
        audio = None
        for i, t in times.items():
            if len(t) != 7 or (may and rows[i-1][1] not in (0, 1)):
                continue
            group = f"Focal{int(rows[i-1][1])}" if may else name[:6]
            if audio is None:
                file = path.stem + (".flac" if may else ".WAV")
                audio, fs = samples(checked(root, file, hashes))
            flags = []
            gaps = np.diff(t)
            if any(np.all(abs(gaps - prior) < .002) for prior in seen[group]):
                flags.append("repeat")
            seen[group].append(gaps)
            if np.any((abs(t[:, None]-marks) < .020).sum(1) > 1):
                flags.append("close")
            idx = np.rint(t*fs).astype(int)[:, None] + np.arange(-round(.003*fs), round(.017*fs))
            result = None
            if idx.min() < 0 or idx.max() >= len(audio):
                flags.append("edge")
            else:
                x = audio[idx]
                if x.min() == -32768 or x.max() == 32767:
                    flags.append("rail")
                if not flags:
                    prior = idx-round(.04*fs)
                    bg = audio[prior] if prior.min() >= 0 else None
                    result = measure(x, bg, fs)
                    if result is None:
                        flags.append("zero")
                    else:
                        result.update(signal=x, background=bg, rate=fs)
            yield group, path.stem, i, ",".join(flags), result


def measure(x, bg, fs):
    def ms(value):
        return round(value*fs/1000)

    def energy(signal, delay):
        centers = ms(3) + np.array([0, delay])
        idx = centers[:, None] + np.arange(-ms(1), ms(1))
        return ((signal[:, idx] - signal.mean(1)[:, None, None])**2).sum(2)

    sos = butter(4, [3000, 9000], btype="bandpass", fs=fs, output="sos")
    env = uniform_filter1d(sosfiltfilt(sos, x)**2, ms(.22), axis=1)
    blocks = np.lib.stride_tricks.sliding_window_view(env, ms(8), axis=1)
    lags = np.arange(int(np.ceil(.0024*fs)), int(np.floor(.006*fs))+1)
    a = blocks[:, ms(3)-ms(.5)]
    b = blocks[:, ms(3)-ms(.5)+lags]
    norm = np.linalg.norm(a, axis=1)[:, None] * np.linalg.norm(b, axis=2)
    score = np.einsum("ij,ikj->ik", a, b) / np.maximum(norm, 1e-20)
    best = lags[score.argmax(1)]
    lag = int(np.median(best))
    stable = np.count_nonzero((abs(best-lag) <= .0002*fs) & (score.max(1) >= .6)) >= 5
    values = {}
    for mode, delay in [("fixed", ms(6.7)), ("adaptive", 2*lag)]:
        p = energy(x, delay)
        if np.any(p <= 0):
            return None
        values[mode] = 10*np.log10(p[:, 1] / p[:, 0])
        values[mode+"_snr"] = bg is not None and np.all(p >= 10**.6 * energy(bg, delay))
    values.update(lag=1000*lag/fs, stable=stable)
    return values


def margins(x):
    return x[[0, 6]] - x[3:5].mean()


def hit(x):
    return min(margins(x)) > 0


def summary(rows, mode="fixed"):
    if not rows:
        return "0 eligible"
    x = np.stack([v[mode] for f, i, v in rows])
    hits = sum(map(hit, x))
    shift = sum(hit(np.roll(r, k)) for r in x for k in range(7))/7
    reverse = (hits + sum(map(hit, x[:, ::-1])))/2
    lo, hi = np.median([margins(r) for r in x], axis=0)
    strong = sum(min(margins(r)) > .5 for r in x)
    return (f"{hits}/{len(x)} shift={shift:.2f} reversal={reverse:.1f} "
            f"strong={strong} median={lo:+.3f}/{hi:+.3f}")


def stem(f):
    return f.rstrip("bc")


def excess(rows):
    return np.mean([hit(v["fixed"]) - sum(hit(np.roll(v["fixed"], k))
                    for k in range(7))/7 for f, i, v in rows])


def run(root, may=False):
    eligible, counts = defaultdict(list), defaultdict(Counter)
    for group, f, i, status, v in cases(root, may):
        counts[group][status or "keep"] += 1
        if status:
            print(group, f, i, status)
            continue
        eligible[group].append((f, i, v))
        print(group, f, i, "keep", *(f"{z:+.4f}" for m in ("fixed", "adaptive")
              for z in margins(v[m])), f"lag={v['lag']:.3f}",
              int(v["stable"]), int(v["fixed_snr"]), int(v["adaptive_snr"]))
    for group, count in counts.items():
        rows = eligible[group]
        print("\n", group, count)
        print("fixed", summary(rows))
        print("adaptive", summary(rows, "adaptive"))
        stable = [r for r in rows if r[2]["stable"]]
        for label, subset in [("stable", stable), ("stable+signal", [r for r in stable
                              if r[2]["fixed_snr"] and r[2]["adaptive_snr"]])]:
            for mode in ("fixed", "adaptive"):
                print(label, mode, summary(subset, mode))
        if not rows:
            continue
        levels = np.stack([v["fixed"] for _, _, v in rows])
        print("median change since click one (dB)", np.round(np.median(levels-levels[:, :1], axis=0), 2))
        files = Counter(f for f, _, _ in rows)
        for file in files:
            print(file, summary([r for r in rows if r[0] == file]))
        largest = files.most_common(1)[0][0]
        print("omit", largest, summary([r for r in rows if r[0] != largest]))
        stems = sorted(set(map(stem, files)))
        if len(stems) > 1:
            reduced = [excess([r for r in rows if stem(r[0]) != s]) for s in stems]
            weighted = np.mean([excess([r for r in rows if stem(r[0]) == s]) for s in stems])
            print("equal stems", round(weighted, 4), "omit one range", np.round([min(reduced), max(reduced)], 4))
            print("omit largest file's stem", summary([r for r in rows if stem(r[0]) != stem(largest)]))
        if group == "CETI23":
            print("omit 222-225", summary([r for r in rows if not 222 <= int(stem(r[0])[-3:]) <= 225]))
    return eligible


def background_control(tag, remote):
    """Repeat known calls over measured earlier windows. All arrays are 96 kHz."""
    def center(x):
        return x - x.mean(axis=-1, keepdims=True)

    def early(x):
        return np.linalg.norm(x[..., 192:384], axis=-1, keepdims=True)

    def score(x):
        ratio = np.linalg.norm(x[..., 835:1027], axis=-1) / early(x)[..., 0]
        # Linear amplitudes: the geometric mean is the mean in dB.
        ok = np.minimum(ratio, np.roll(ratio, 1, axis=1))**2 > (
            np.roll(ratio, -3, axis=1) * np.roll(ratio, -4, axis=1))
        return np.array([ok[:, 0].mean(), ok.mean()])

    if any(v["rate"] != 96000 for _, _, v in remote):
        raise ValueError("Background control requires 96 kHz")
    originals = np.stack([v["signal"] for _, _, v in tag]).astype(float)
    calls = center(resample_poly(originals, 8, 5, axis=-1))
    print("resampled hit and rotation rates", score(calls))
    normalized = calls / early(calls)
    by_file = defaultdict(list)
    for f, i, v in remote:
        if v["background"] is not None:
            mixed = normalized * early(center(v["signal"])) + center(v["background"])
            by_file[f].append(score(mixed))
    for f, results in by_file.items():
        print("mix", f, len(results), np.mean(results, axis=0))
    complete = np.concatenate(list(by_file.values()))
    print("mix all", len(complete), complete.mean(axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("remote", type=Path)
    parser.add_argument("--may", type=Path)
    args = parser.parse_args()
    remote = run(args.remote)
    if args.may:
        may = run(args.may, True)
        background_control(may["Focal1"], remote["CETI23"])
