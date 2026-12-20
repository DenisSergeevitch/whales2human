"""A technical check on 2 March clips, no acoustic inputs distributed."""

import itertools
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, correlate, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import MS, S, prepare, read, selected, windows

FS = 120000


def load(folder):
    wav = {}
    for line in Path(__file__).with_name("clips.sha256").read_text().splitlines():
        digest, name = line.split()
        p = Path(folder) / Path(name).name
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        fs, q = wavfile.read(p)
        assert fs == FS and q.shape[1] == 2 and q.dtype == np.int16
        wav[int(p.stem)] = q
    return wav


def overlap(wav, p, q, d, eps=42):
    """Locate a 50 ms block in the predicted overlap. Then test every shared frame."""
    # Global sample i on p is i-shift on q.
    u, v = wav[p], wav[q]
    lo = max(0, d + eps)
    hi = min(len(u), d - eps + len(v))
    n = 6000
    if hi - lo < n:
        return []
    i = (lo + hi - n) // 2
    z = u[i : i + n]
    if np.ptp(z[:, 0].astype(int)) < 16 or np.max(np.abs(z.astype(float))) == 0:
        return []
    key = z.tobytes()
    start = i - d - eps
    sub = v[start : i - d + eps + n].tobytes()
    out = []
    offset = 0
    while (k := sub.find(key, offset)) >= 0:
        offset = k + 1
        if k % 4:
            continue
        shift = i - start - k // 4
        l = max(0, shift)
        h = min(len(u), len(v) + shift)
        out.append((shift, h - l, np.array_equal(u[l:h], v[l - shift : h - shift])))
    return out


def identify(wav, raw):
    # Candidate search covers every distinct call pair, including every competing deployment.
    bylen = defaultdict(list)
    rowmap = {}
    for rec, v in raw.items():
        for c in v:
            if not c.valid:
                continue
            d = round((c.end - c.t) * FS / S)
            rowmap[c.row] = (rec, c)
            for k in range(-2, 3):
                bylen[d + k].append(c)
    lookup = defaultdict(list)
    for f, z in wav.items():
        for c in bylen[len(z) - FS]:
            lookup[c.row].append(f)
    rivals = defaultdict(set)
    hits = defaultdict(list)
    candidates = 0
    for rec, v in raw.items():
        for x, y in itertools.combinations(v, 2):
            if not x.valid or not y.valid or y.t - x.t > 1500 * MS:
                continue
            dd = round((y.t - x.t) * FS / S)
            for f, g in itertools.product(lookup[x.row], lookup[y.row]):
                if f == g:
                    continue
                candidates += 1
                for delta, n, eq in overlap(wav, f, g, dd):
                    hits[x.row, y.row].append((f, g, delta, n, eq))
                    rivals[tuple(sorted([f, g]))].add((x.row, y.row))
    print(
        "candidates",
        candidates,
        "rowpairs",
        len(hits),
        "clip pairs",
        len(rivals),
        "other mappings",
        sum(len(q) > 1 for q in rivals.values()),
    )
    print("by recording", dict(Counter(rowmap[k[0]][0] for k in hits)))
    unique = {
        k: m[0]
        for k, m in hits.items()
        if len(m) == 1 and len(rivals[tuple(sorted(m[0][:2]))]) == 1
    }
    print("unique", len(unique), "complete PCM", sum(x[-1] for x in unique.values()))
    return unique, lookup


def cases(raw, links, lu):
    seq, _ = prepare(raw, selected(raw))
    for w in windows(seq, 999):
        if not w.switch or len(w.calls) < 8 or w.day != "2015-03-02":
            continue
        v = seq[w.key]
        n = next((i for i, x in enumerate(w.order[1:]) if x == "A"), len(w.order) - 1)
        idx = w.i
        before = v[max(0, idx - 2) : idx]
        after = w.calls[: 2 * max(n + 1, 4)]
        print("candidate", w.loc, w.order, "starts", len(after), "prior", len(before))
        for x, y in itertools.chain(
            zip(before[::2], before[1::2]), zip(after[::2], after[1::2])
        ):
            if (x.row, y.row) not in links:
                print("  unlinked", x.row, y.row, lu[x.row], lu[y.row])
                continue
            f, g, delta, over, full = links[x.row, y.row]
            print(
                "  linked",
                x.row,
                y.row,
                f,
                g,
                "ms",
                round(delta / 120, 4),
                "error ms",
                round(delta / 120 - (y.t - x.t) / MS, 5),
                "overlap",
                over,
                "full",
                full,
            )


def main(root, folder):
    raw = read(root, "S19A")
    wav = load(folder)
    links, lu = identify(wav, raw)
    cases(raw, links, lu)
    inspect(raw, wav, links)


def waveform(q, c, per_click=False):
    times = np.rint(np.cumsum([0.5] + [g / S for g in c.gaps]) * FS).astype(int)
    z = q.astype(float)
    filt = sosfiltfilt(
        butter(4, [2000, 35000], btype="bandpass", fs=FS, output="sos"), z, axis=0
    )
    amp = np.max(np.abs(filt), axis=1)
    # A local median in a 100 ms neighbourhood at each measured time.
    # Decimate background to 1.2 kHz via every 100th sample; peaks use full rate.
    from scipy.ndimage import median_filter

    bg = median_filter(amp[::100], size=121, mode="reflect")
    sn = 20 * np.log10(
        (maximum_filter1d(amp, size=481) + 1e-8)
        / (np.repeat(bg, 100)[: len(amp)] + 1e-8)
    )
    rng = np.random.default_rng(1321 + c.row)
    shifts = rng.integers(1201, len(z) - 1200, 999)
    dec = np.median(sn[(shifts[:, None] + times) % len(z)], axis=1)
    obs = sn[times]
    tail = int((dec >= np.median(obs)).sum())
    feats = []
    offsets = []
    for t in times:
        w = z[t - 240 : t + 241].copy()
        w -= np.mean(w, axis=0)
        power = np.mean(w * w, axis=0)
        window = filt[t - 240 : t + 241]
        cc = correlate(window[:, 0], window[:, 1], mode="full")
        lag = int(np.argmax(abs(cc[456:505]))) - 24
        f = np.fft.rfftfreq(len(w), 1 / FS)
        p = np.sum(abs(np.fft.rfft(w, axis=0)) ** 2, axis=1)
        bins = np.array([2, 5, 10, 20, 35, 50]) * 1000
        band = [np.sum(p[(f >= lo) & (f < hi)]) for lo, hi in itertools.pairwise(bins)]
        feat = [
            10 * np.log10(power.mean() + 1e-8),
            10 * np.log10((power[0] + 1e-8) / (power[1] + 1e-8)),
            lag,
        ]
        feats.append(
            feat + list(10 * np.log10((np.array(band) + 1e-8) / (sum(band) + 1e-8)))
        )
        offsets.append(int(np.argmax(amp[t - 240 : t + 241])) - 240)
    ok = obs[0] >= 12 and (obs >= 12).sum() * 3 >= 2 * len(obs)
    if per_click:
        return np.array(feats)
    return np.median(feats, axis=0), bool(ok), tail, obs, offsets


def classify(f, y):
    # Feature scaling is fit on training pairs. Classification of each held-out
    # call is unrestricted. No within-pair assignment constraint.
    ix = np.arange(len(y)) // 2
    pred = np.empty(len(y), dtype=int)
    for k in range(len(y) // 2):
        z = f[ix != k]
        labs = y[ix != k]
        sigma = z.std(0)
        scale = np.where(sigma < 1.0e-10, 1.0, sigma)
        cent = np.stack([z[labs == j].mean(0) for j in [0, 1]])
        dist = np.sum(((f[ix == k, None, :] - cent[None, :, :]) / scale) ** 2, axis=-1)
        pred[ix == k] = np.argmin(dist, axis=1)
    return pred


def benchmark(rows, calls, features):
    x = np.stack([features[r][0] for r in rows])
    y = np.array([calls[r].who - 1 for r in rows])
    assert all(set(p) == {0, 1} for p in y.reshape(-1, 2))
    for name, idx in [
        ("full", slice(None)),
        ("level", slice(0, 1)),
        ("stereo", slice(1, 3)),
        ("bands", slice(3, None)),
    ]:
        xx = x[:, idx]
        z = classify(xx, y)
        h = int((z == y).sum())
        scores = []
        for flip in itertools.product([0, 1], repeat=len(rows) // 2):
            v = y ^ np.repeat(flip, 2)
            scores.append(int((v == classify(xx, v)).sum()))
        print(
            " feature",
            name,
            h,
            len(rows),
            "mismatched",
            list(np.array(rows)[y != z].astype(int).tolist()),
            "tail",
            sum(q >= h for q in scores),
            len(scores),
            "mean",
            round(np.mean(scores), 3),
        )
    grouped = Counter((calls[r].who, features[r][1], features[r][2] <= 9) for r in rows)
    print(" quality (role, peak screen, decoys<=9)", dict(grouped))


def inspect(raw, wav, links):
    calls = {x.row: x for v in raw.values() for x in v}
    crop = {}
    for (i, j), (u, v, *_) in links.items():
        for row, f in ((i, u), (j, v)):
            assert row not in crop or crop[row] == f
            crop[row] = f
    features = {}
    # All five completely followed changes covered by the pinned WAVs.
    for lo, hi in [(16, 23), (42, 49), (112, 119), (114, 123), (69, 82)]:
        rows = list(range(lo, hi + 1))
        print("AUDIT", lo, hi)
        for i in rows:
            if i in features:
                continue
            feat, ok, tail, peaks, offset = features[i] = waveform(
                wav[crop[i]], calls[i]
            )
            print(
                " mark",
                i,
                "file",
                crop[i],
                "voice",
                calls[i].who,
                "pass",
                int(ok),
                "exceed",
                tail,
                "dB",
                round(peaks[0], 1),
                "peaks",
                int((peaks >= 12).sum()),
                len(peaks),
                "first err samples",
                offset[0],
                "level/stereo",
                np.round(feat[:3], 2).tolist(),
            )
        benchmark(rows, calls, features)
        for i in rows[::2]:
            dt = links[i, i + 1][2]
            estimated = dt + features[i + 1][-1][0] - features[i][-1][0]
            print(
                " starts",
                i,
                "nominal, peak ms",
                round(dt / 120, 4),
                round(estimated / 120, 4),
            )


if __name__ == "__main__":
    main(*sys.argv[1:])
