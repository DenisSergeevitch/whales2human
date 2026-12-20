"""Stress tests of March acoustic assignments and the timing of the transfer."""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, correlate, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clocks import shifted
from march import FS, classify, identify, load, waveform
from runs import MS, S, prepare, read, windows


def learn(z, y, q):
    scale = z.std(axis=0)
    cent = np.stack([z[y == who].mean(axis=0) for who in (0, 1)])
    diff = ((q[:, None, :] - cent[None, :, :]) / np.where(scale > 1e-10, scale, 1)) ** 2
    return np.argmin(diff.sum(axis=-1), axis=1)


def alltests(raw, wav, links):
    cmap = {c.row: c for v in raw.values() for c in v}
    rec = {c.row: k for k, v in raw.items() for c in v}
    feat = {}
    for (r, t), (f, g, *_) in links.items():
        for i, j in [(r, f), (t, g)]:
            feat[i] = waveform(wav[j], cmap[i], per_click=True)
    for start, stop in [(16, 23), (42, 49), (112, 119), (114, 123), (69, 82)]:
        rows = np.arange(start, stop + 1)
        y = np.array([cmap[r].who - 1 for r in rows])
        print("series", start, stop)
        for name, how in [
            ("first", lambda z: z[0]),
            ("rest", lambda z: np.median(z[1:], axis=0)),
            ("all", lambda z: np.median(z, axis=0)),
        ]:
            x = np.stack([how(feat[r]) for r in rows])
            predicted = classify(x, y)
            print(
                "  whole calls",
                name,
                len(rows),
                "mistakes",
                rows[predicted != y].tolist(),
            )
        # Other training pairs include every pair ending before the chosen test window
        # within this deployment, and whole prior recordings only, reported separately.
        for strict in [False, True]:
            train = sorted(
                {
                    r
                    for a, b in links
                    if rec[a][:6] == rec[start][:6]
                    and cmap[b].t < cmap[start].t
                    and (not strict or rec[b] != rec[start])
                    for r in (a, b)
                }
            )
            if not train:
                continue
            lab = np.array([cmap[i].who - 1 for i in train])
            z = np.stack([np.median(feat[r], axis=0) for r in train])
            if len(set(lab)) != 2:
                continue
            for title, sl in [
                ("all", slice(None)),
                ("power", slice(0, 1)),
                ("bands", slice(3, None)),
            ]:
                p = learn(z[:, sl], lab, x[:, sl])
                print(
                    "  earlier",
                    "other clips" if strict else "any",
                    len(train),
                    title,
                    "mistakes",
                    rows[p != y].tolist(),
                )
        mistakes = []
        for j, i in enumerate(rows):
            sel = np.arange(len(rows)) // 2 != j // 2
            # Compare each individual pulse summary with the other pairs' coda centroids.
            p = learn(x[sel], y[sel], feat[i])
            mistakes.extend((int(i), int(k) + 1) for k in np.flatnonzero(p != y[j]))
        print(
            "  click mistakes",
            len(mistakes),
            "of",
            sum(len(feat[i]) for i in rows),
            mistakes,
        )
        comp = []
        for i, j in zip(rows[::2], rows[1::2]):
            aa, bb = [np.cumsum([cmap[k].t, *cmap[k].gaps]) for k in [i, j]]
            nearest = np.min(abs(aa[:, None] - bb[None, :]), axis=1) / MS
            if min(nearest) < 4:
                comp.append((int(i), round(float(min(nearest)), 4)))
        print("  marks within 4 ms of the other", comp)


def waveform_test(wav, links):
    f, _g, d, _n, ok = links[71, 72]
    assert ok
    # Find actual near-centre transients on a single common recording, compare waveform lags.
    x = sosfiltfilt(
        butter(4, (2000, 35000), fs=FS, btype="bandpass", output="sos"),
        wav[f].astype(float),
        axis=0,
    )
    for j in (0, 1):
        for size in (60, 120, 240):
            centres = [
                t + np.argmax(abs(x[t - 240 : t + 241, j])) - 240
                for t in (FS // 2, FS // 2 + d)
            ]
            a, b = [x[c - size : c + size + 1, j] for c in centres]
            corr = abs(correlate(a, b, mode="full")) / (
                np.linalg.norm(a) * np.linalg.norm(b)
            )
            print(
                "  12ms channel",
                j + 1,
                "half window",
                size,
                "delay",
                round((centres[1] - centres[0]) / 120.0, 4),
                "max normalized correlation",
                round(float(max(corr)), 4),
                "rms dB difference",
                round(float(20 * np.log10(np.linalg.norm(b) / np.linalg.norm(a))), 3),
            )


def lag(raw):
    for k, start, end in [("sw061b001_513", 69, 82), ("sw061b001_3872", 114, 123)]:
        v = raw[k]
        a = next(x.who for x in v if x.row == start)
        for delta in [-100, -50, -10, 0, 10, 50, 100]:
            q = shifted(v, a, delta * MS)
            st = sorted(c for c in q if start <= c.row <= end)
            verify = windows(prepare({k: q})[0], 999)
            w = next((e for e in verify if e.calls[0] == st[0]), None)
            assert w and w.calls[: len(st)] == tuple(st)
            print(
                "  recorded leader",
                start,
                "shift A later ms",
                delta,
                w.order[: len(st) // 2],
            )
        print(
            "  onset time from first",
            [(c.row, round((c.t - v[0].t) / S, 4)) for c in v if start <= c.row <= end],
        )


def depth(raw, folder):
    path = Path(folder) / "S06/sw15_061bprh10.mat"
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"
    )
    z = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
    assert z["fs"] == 10
    p = z["p"]
    for l, r in ((16, 23), (42, 49), (69, 82), (114, 123)):
        v = [x for y in raw.values() for x in y if l <= x.row <= r]
        i, j = round(v[0].t * 10 / S), round(v[-1].end * 10 / S)
        print(
            "  March tag depth",
            l,
            "at times",
            i / 10,
            j / 10,
            "m",
            np.round([p[i], p[j]], 2).tolist(),
            "change for origin +/-10s",
            np.round(
                np.percentile(p[j - 100 : j + 101] - p[i - 100 : i + 101], [0, 100]), 3
            ).tolist(),
        )


def main(root, folder, sensors):
    raw = read(root, "S19A")
    wav = load(folder)
    links, _ = identify(wav, raw)
    alltests(raw, wav, links)
    waveform_test(wav, links)
    lag(raw)
    depth(raw, sensors)


if __name__ == "__main__":
    main(*sys.argv[1:])
