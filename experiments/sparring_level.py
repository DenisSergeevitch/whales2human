"""T-195. Relative level changes at the recorder. Read figures in memory."""
import argparse
import hashlib
from collections import Counter
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from scipy.signal import find_peaks

SHA = "7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa"
# Page, expected orange/teal counts, first and last ticks, orange track name.
PLOTS = {
    3: (37, (102, 95), (91.5, 34), (834.5, 48), "Ali"),
    8: (16, (82, 53), (38.5, 0), (800, 22), "Ali"),
    4: (32, (142, 74), (38.5, 48), (766, 66), "Daren"),
    9: (34, (79, 49), (91.5, 26), (834.5, 40), "Daren"),
}



def read(path, bottom):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Use the pinned v1 PDF")
    doc = PdfReader(path)
    output = {}
    for scene, (page, counts, _, _, first) in PLOTS.items():
        assets = doc.pages[page-1]["/Resources"]["/XObject"]
        image, = [v.get_object() for v in assets.values() if v.get_object()["/Subtype"] == "/Image"]
        assert (image["/Width"], image["/Height"]) == (1946, 2149)
        pixels = np.frombuffer(image.get_data(), np.uint8).reshape((2149, 1946, 3))
        r, g, b = pixels[420, 964+35:964+836].T.astype(float)
        # Basis and thresholds from PR #130, applied also to S3b and S5b.
        coef = np.linalg.solve([[38, -51], [30, 14]], np.stack([r-g, g-b]))
        u, v, w = np.moveaxis(pixels[100:400, 964:964+837], -1, 0).astype(float)
        marker = np.linalg.solve([[38, -51], [30, 14]], np.stack([u-v, v-w]).reshape(2, -1))
        marker = marker.reshape(2, 300, -1)
        tracks = {}
        second = "Daren" if first == "Ali" else "Ali"
        for name, profile, expected in zip([first, second], coef, counts):
            cols = 35+find_peaks(profile, height=.16, prominence=.10, wlen=5)[0]
            assert len(cols) == expected
            m = marker[int(name != first)]
            good = m[:, cols] >= 1.5
            edge = 299-good[::-1].argmax(axis=0) if bottom else good.argmax(axis=0)
            # dB up to a track-specific constant. No cross-track subtraction.
            tracks[name] = cols, np.where(good.any(axis=0), -edge/9.7, np.nan)
        output[scene] = tracks
    return output


def valid(track, lo, hi, dt):
    cols, db = track
    if lo < 0 or hi >= len(db) or not np.isfinite(db[lo:hi+1]).all():
        return False
    gaps = np.diff(cols[lo:hi+1])*dt
    return bool(np.all((gaps >= .05) & (gaps <= .6)))


def change(db, end):
    return np.clip(np.median(db[end-2:end+1])-np.median(db[end-5:end-2]), -4, 4)


NAMES = "B A last six reverse stale trend both rotated"


def errors(scene, name, a, b, details):
    _, _, (x0, t0), (x1, t1), _ = PLOTS[scene]
    dt = (t1-t0)/(x1-x0)
    ax, ay = a
    bx, by = b
    excluded = Counter()
    rows, flags, future, delay, donors = [], [], [], [], []
    next_free = 0
    for j, x in enumerate(bx):
        i = np.searchsorted(ax, x-.1/dt, side="right")-1
        if not valid(b, j-5, j, dt):
            excluded["B past"] += 1
        elif i < 0 or (x-ax[i])*dt > .6:
            excluded["no recent A"] += 1
        elif not valid(a, i-5, i, dt):
            excluded["A past"] += 1
        elif j+3 >= len(bx):
            excluded["end"] += 1
        elif not valid(b, j, j+3, dt):
            excluded["B target"] += 1
        else:
            donors.append(i)
            base = np.median(by[j-2:j+1])
            target = np.median(by[j+1:j+4])
            move = change(ay, i)/4
            own = change(by, j)/4
            k = np.searchsorted(ax, x-1.1/dt, side="right")-1
            stale = change(ay, k)/4 if valid(a, k-5, k, dt) else 0
            rows.append([base-target, move, by[j]-target, np.median(by[j-5:j+1])-target,
                         base-move-target, base+stale-target, base+own-target,
                         base+own+move-target])
            disjoint = j >= next_free
            if disjoint:
                next_free = j+3
            clear = bx[j+1]-x > 8 and not np.any((ax > x) & (ax <= x+8))
            apart = np.min(abs(bx[j-5:j+4, None]-ax)) > 1
            flags.append([disjoint, move != 0 and move*own <= 0, clear, apart])
            if valid(b, j+3, j+4, dt):
                d = base-np.median(by[j+2:j+5])
                delay.append([abs(d), abs(d+move)])
            k = np.searchsorted(ax, bx[j+3], side="right")-1
            if k >= 0 and ax[k] > x and valid(a, k-5, k, dt):
                future.append([abs(base-target), abs(base+move-target),
                               abs(base+change(ay, k)/4-target)])
            if details:
                print("case", scene, name, i+1, j+1, *np.round(rows[-1], 7))
    print("counts", scene, name, len(bx), dict(excluded), len(rows), len(set(donors)))
    vals = np.array(rows).reshape(-1, 8)
    d, shift = vals[:, 0], vals[:, 1].copy()
    vals[:, 1] = d+shift
    # Mean of all nonidentity circular shifts for each target.
    rotated = np.full(len(rows), np.nan)
    if len(rows) > 1:
        rotated = np.mean([abs(d+np.roll(shift, r)) for r in range(1, len(rows))], axis=0)
    loss = np.column_stack([abs(vals), rotated])
    result = {"all": loss, "delay": np.array(delay).reshape(-1, 2),
              "future": np.array(future).reshape(-1, 3)}
    for label, select in zip(("disjoint", "opposed", "clear", "apart"),
                             np.array(flags, bool).reshape(-1, 4).T):
        result[label] = loss[select, :2]
    return result


def show(label, a):
    print(label, len(a), *(np.round(a.mean(axis=0), 6) if len(a) else []))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--bottom", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    print("recipient", NAMES)
    tracks = read(args.pdf, args.bottom)
    for pair in [(3, 8), (4, 9)]:
        summary = {}
        for scene in pair:
            groups = []
            for name in ("Ali", "Daren"):
                other = "Ali" if name == "Daren" else "Daren"
                result = errors(scene, name, tracks[scene][other], tracks[scene][name], args.details)
                show(f"{scene} {name}", result["all"])
                print("clear", scene, name, len(result["clear"]))
                groups.append(result)
            for key in groups[0]:
                data = np.vstack([r[key] for r in groups])
                show(f"{scene} {key}", data)
                if len(data):
                    summary.setdefault(key, []).append(data.mean(axis=0))
        for key, means in summary.items():
            if len(means) == 2:
                show(f"equal {pair} {key}", np.array(means))


if __name__ == "__main__":
    main()
