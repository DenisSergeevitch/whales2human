"""T02 / #185. Check H1 return paths before assigning the Bahamas click series."""
import argparse
import hashlib
from pathlib import Path
import wave

import av
import numpy as np
from scipy import signal

FS = 48000
MS = 48
FILES = {
    "Bahamas-B2.mp4": "9598cb74325a2915beb7dcf2b405ed64343df2fd451b3cfdafbab963c4d0f66e",
    "hyd1.wav": "c3e740e75f37b8c63efee8993a263af19ba2a285276aebc7c6850e1817fae235",
    "hydgeom.txt": "47e7944cff0caebc91953150cfd637f83667f67abac416f7bd6fff539fe3614b",
    "autec1.txt": "44df29ec311191ce71dca56aa066b5741172dd4ec453f9640eeafd936a711b92",
    "autec2.txt": "88b27f97f9cdbee309c65cb6563b25ed0f8d4016dc5438e7ff8706abdd3d085d",
    "autec3.txt": "bf818fd489faec2916444a55cb99c45c2f4f7568bafe7f4bcc1b2f6862d0b1f6",
    "autec4.txt": "30485c3102404ba9b4c0c2050a37efb494811ea915efcf050cd6f87d86e2e80d",
    "autec5.txt": "de8ad3cc3ad85281da4d32d9f92015f1431abc9c94194ef445bd4a8b1d4e7695",
}


def audio(path):
    blocks = []
    left = right = both = 0.
    count = 0
    with av.open(str(path)) as f:
        for frame in f.decode(audio=0):
            assert frame.sample_rate == FS and frame.format.name == "fltp"
            assert abs(frame.time*FS-count) < 1
            x, y = frame.to_ndarray()
            blocks.append(x.copy())
            left += float(x@x)
            right += float(y@y)
            both += float(x@y)
            count += len(x)
    print("seconds, stereo cosine", count/FS, round(both/(left*right)**.5, 6))
    x = np.concatenate(blocks)
    hz, power = signal.welch(x, FS, nperseg=4096)
    print("energy percent under 1, 4, 8, 12, 16 kHz",
          np.round([100*power[hz < h*1000].sum()/power.sum() for h in (1, 4, 8, 12, 16)], 3))
    return x


def provenance(x, path):
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getsampwidth(), w.getnchannels()) == (FS, 2, 1)
        ref = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)/32768
    n = 4*FS
    for start in [FS, 9*FS]:
        part = ref[start:start+n]
        part -= part.mean()
        part /= np.linalg.norm(part)
        best = (0., 0)
        for i in range(0, len(x)-n+1, 40*FS):
            v = x[i:i+40*FS+n-1].astype(float)
            norm = np.r_[0, np.cumsum(v*v)]
            norm = np.sqrt(np.maximum(norm[n:]-norm[:-n], 1e-14))
            corr = signal.correlate(v, part, mode="valid", method="fft")/norm
            j = np.argmax(abs(corr))
            if abs(corr[j]) > abs(best[0]):
                best = (corr[j], i+j-start)
        print("WAV start, signed correlation, offset samples", start//FS,
              round(best[0], 6), best[1])


def peaks(x):
    # First differences. Keep the highest-energy bin within the 20 ms suppression.
    v = x[:len(x)//MS*MS].reshape(-1, MS)
    energy = np.einsum("ij,ij->i", v, v, dtype=float)
    threshold = np.concatenate([np.full(len(chunk), 12*np.median(chunk))
                                for chunk in np.array_split(energy, np.arange(10000, len(v), 10000))])
    pos = signal.find_peaks(energy, height=threshold, distance=20)[0]
    t = pos*MS+MS//2
    valid = (t >= 3*MS) & (t+11*MS < len(x))
    print("peak count, edge loss", len(t), (~valid).sum())
    return t[valid]


def echoes(x, t, sign=-1, shift=0):
    """One best admissible later pulse per earlier peak. Keep alternatives for audit."""
    hits = []
    count = 0
    for i, first in enumerate(t):
        direct = x[first-2*MS:first+2*MS].astype(float)
        direct -= direct.mean()
        norm = direct@direct
        matches = []
        for second in t[i+1:np.searchsorted(t, first+750*MS, side="right")]:
            count += 1
            j = second+shift*MS
            v = x[j-4*MS:j+4*MS].astype(float)
            sums = np.r_[0., v.cumsum()]
            squares = np.r_[0., (v*v).cumsum()]
            n = len(direct)
            energy = squares[n:]-squares[:-n]-(sums[n:]-sums[:-n])**2/n
            lag = np.arange(-2*MS, 2*MS+1)+second-first
            valid = ((energy >= .05**2*norm) & (energy <= norm) &
                     (lag >= 15*MS) & (lag <= 750*MS))
            if not valid.any():
                continue
            corr = sign*np.correlate(v, direct)/np.sqrt(norm*np.maximum(energy, 1.e-30))
            best = np.argmax(np.where(valid, corr, -np.inf))
            if corr[best] >= .55:
                matches.append((lag[best]/MS, corr[best]))
        if matches:
            matches.sort(key=lambda z: (-z[1], z[0]))
            hits.append((first, matches[0][0], matches[0][1], len(matches)))
    print("polarity shift pairs hits ambiguous", sign, shift, count, len(hits),
          sum(h[3] > 1 for h in hits))
    return np.array(hits, dtype=float).reshape(-1, 4)


def tracks(d):
    h = np.loadtxt(d/"hydgeom.txt", comments=";", skiprows=1, usecols=(1, 2, 3))[0]
    for k in range(1, 6):
        data = np.loadtxt(d/f"autec{k}.txt")
        t, xyz = data[:, 0], data[:, 1:]
        assert (np.diff(t) == 1).all()
        straight = np.linalg.norm(np.diff(xyz, n=2, axis=0), axis=1) < .01
        print("track range near-linear total interior", k, int(t[0]), int(t[-1]),
              straight.sum(), len(straight))
        image = xyz.copy()
        image[:, 2] *= -1
        excess = np.linalg.norm(image-h, axis=1)-np.linalg.norm(xyz-h, axis=1)
        yield k, int(t[0]), excess


def evaluate(d, detected, details):
    rng = np.random.default_rng(2005)
    passed, hits = [], []
    for k, start, excess in tracks(d):
        offsets = rng.integers(30, len(excess)-29, size=999)
        for label, h, speed, tol, shift in [
            ("primary", detected[0], 1500, 10, 0), ("narrow", detected[0], 1500, 5, 0),
            ("slow", detected[0], 1480, 10, 0), ("fast", detected[0], 1520, 10, 0),
            ("earlier", detected[0], 1500, 10, -10), ("later", detected[0], 1500, 10, 10),
            ("positive", detected[1], 1500, 10, 0), ("displaced", detected[2], 1500, 10, 0)
        ]:
            if h is None:
                continue
            idx = np.rint(h[:, 0]/FS).astype(int)-start+shift
            use = (idx >= 0) & (idx < len(excess))
            ix, lag = idx[use], h[use, 1]
            delay = excess*1000/speed
            ok = abs(delay[ix]-lag) <= tol
            blocks = np.unique(h[use, 0][ok]//(10*FS))
            null = (abs(delay[(ix-offsets[:, None]) % len(delay)]-lag) <= tol).sum(1)
            tail = (1+np.sum(null >= ok.sum()))/1000
            print(k, label, "tested hits bins shifted_mean tail", len(ix), ok.sum(),
                  len(blocks), round(null.mean(), 3), tail)
            if label == "primary":
                hits.extend((k, int(a), int(a)+round(dt*MS)) for a, dt, _, _ in h[use][ok])
                seconds = (h[use, 0][ok]//(10*FS)).astype(int)
                print(k, "omitting busiest bin", len(seconds)-np.bincount(seconds).max(initial=0))
                if details:
                    for sample, measured, corr, count in h[use][ok]:
                        print("hit", k, int(sample), round(measured, 4), round(corr, 4), int(count))
                if (ok.sum() >= 30 and len(blocks) >= 5 and ok.sum() >= 2*null.mean()
                        and tail <= .01):
                    passed.append(k)
    print("passing tracks", passed)
    return hits


def reuse(hits, peaks, x):
    by_late = {}
    earlier = {a for _, a, _ in hits}
    for k, a, end in hits:
        peak = int(peaks[np.argmin(abs(peaks-end))])
        assert abs(peak-end) <= 2*MS
        by_late.setdefault(peak, []).append((k, a, end))
    print("distinct late peaks, also direct", len(by_late), sorted(earlier.intersection(by_late)))
    for peak, assignments in by_late.items():
        if len(assignments) == 2:
            (u, a, t), (v, b, s) = sorted(assignments, key=lambda row: row[1])
            wave = [x[j-2*MS:j+2*MS] for j in (a, b, t, s)]
            corr = np.corrcoef(wave)
            print("reuse", peak, u, v, "fitted", t, s, "gaps ms",
                  round((b-a)/MS, 4), round((peak-b)/MS, 4),
                  "early vs returns", round(corr[0, 2], 4), round(corr[1, 3], 4),
                  "overlap samples", 4*MS-abs(s-t))


def plant(d, v, t):
    _, start, excess = list(tracks(d))[2]
    control = v.copy()
    targets = {}
    for i in range(0, len(excess)-1, 2):
        times = t[(t >= (start+i)*FS) & (t < (start+i+1)*FS)]
        if len(times):
            def strength(j):
                return np.sum(v[j-MS//2:j+MS//2]**2)
            a = max(times, key=strength)
            lag = round(excess[round(a/FS)-start]*FS/1500)
            b = a+lag
            control[b-2*MS:b+2*MS] -= .5*v[a-2*MS:a+2*MS]
            targets[a] = lag
    matches = echoes(control, peaks(control))
    found = sum(a in targets and abs(dt*MS-targets[a]) <= MS for a, dt, _, _ in matches)
    print("planted recovered / total", found, len(targets))
    evaluate(d, [matches, None, None], False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--plant", action="store_true")
    args = parser.parse_args()
    d = args.directory
    for name, sha in FILES.items():
        if hashlib.sha256((d/name).read_bytes()).hexdigest() != sha:
            raise ValueError(f"Check file {name}")
    x = audio(d/"Bahamas-B2.mp4")
    provenance(x, d/"hyd1.wav")
    v = np.diff(x, prepend=x[0])
    t = peaks(v)
    detected = [echoes(v, t), echoes(v, t, sign=1), echoes(v, t, shift=7)]
    hits = evaluate(d, detected, args.details)
    reuse(hits, t, v)
    if args.plant:
        print("artificial control, inverted echoes only")
        plant(d, v, t)


if __name__ == "__main__":
    main()
