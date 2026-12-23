"""T-187. Mask the third window on receiver B. See third-pulse-views-plan.md."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import wave

import numpy as np
import xlrd


def verified(root, manifest, prefix):
    files = {}
    for line in Path(__file__).with_name(manifest).read_text().splitlines():
        digest, name = line.split()
        if not name.startswith(prefix):
            continue
        path = root / Path(name).name
        if not path.exists():
            path = root / ("labels" if name.endswith(".xls") else "data") / path.name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check {name}")
        files[path.stem, path.suffix] = path
    return files


def read_labels(path, tag):
    sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
    rows = {}
    for j in range(int(tag), sheet.nrows):
        v = sheet.row_values(j)
        marks = np.array([float(t) for t in v[4 if tag else 0:] if t != ""])
        rows[j+1] = (marks, int(v[1]) if tag else 0, v[3] if tag else 3.35)
    return rows


def tag_data(files, name):
    pcm = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
                                   "-i", str(files[name, ".flac"]), "-f", "s16le", "-"])
    return read_labels(files[name, ".xls"], True), np.frombuffer(pcm, "<i2")


def matching(a, b, origin):
    if origin is None:
        return [(i, i) for i in a if len(a[i][0]) >= 4]
    return [(i, j) for i, (x, _, _) in a.items() for j, (y, _, _) in b.items()
            if len(x) >= 4 and len(x) == len(y) and abs(x[0]-y[0]-origin) <= .010
            and max(abs(np.diff(x)-np.diff(y))) <= .002]


def levels(pcm, rate, time, spacing):
    width = round(rate*.001)
    ticks = round(time*rate) + np.rint(np.arange(3)*spacing*rate/1000).astype(int)
    idx = ticks[:, None] + np.arange(-width, width)
    before = idx - round(rate*.040)
    if before.min() < 0 or idx.max() >= len(pcm):
        return None, "edge"
    data = pcm[np.stack((idx, before))]
    if data.min() == -32768 or data.max() == 32767:
        return None, "rail"
    power = data.var(axis=2)
    if power.min() <= 0:
        return None, "zero"
    db = 10*np.log10(power)
    if min(db[0, :2]-db[1, :2]) < 6:
        return None, "weak"
    return (db[0], db[0, 2]-db[1, 2] >= 6), ""


def evaluate(a, b, matches, rate, audio, tag, adaptive):
    left, right = (Counter(pair[k] for pair in matches) for k in (0, 1))
    marks = [np.concatenate([v[0] for v in rows.values()]) for rows in (a, b)]
    flags = Counter()
    results = []
    for i, j in matches:
        x, fa, ia = a[i]
        y, fb, ib = b[j]
        if left[i] > 1 or right[j] > 1:
            flags["ambiguous"] += len(x)
            continue
        if np.ptp(x-y) > .001:
            flags["span"] += len(x)
            continue
        spacing = np.median([ia, ib]) if adaptive else 3.35
        if not 2 <= spacing <= 7:
            flags["spacing"] += len(x)
            continue
        good = []
        for k, pair in enumerate(zip(x, y), 1):
            if any((abs(t-m) < .018).sum() > 1 for t, m in zip(pair, marks)):
                flags["close"] += 1
                continue
            values = [levels(z, rate, t, spacing) for z, t in zip(audio, pair)]
            issue = next((reason for _, reason in values if reason), "")
            if issue:
                flags[issue] += 1
                continue
            good.append((k, values[0][0][0], values[1][0][0],
                         values[0][0][1] and values[1][0][1]))
        if len(good) < 3:
            flags["short"] += len(good)
            continue
        results.append((f"{i}/{j}", fa+fb == 1 and tag, len(x), good))
    print("candidate rows", len(matches), "clicks", sum(len(a[i][0]) for i,j in matches),
          "excluded clicks", dict(flags))
    return results


def losses(g):
    first, second, late = g.T
    predictions = [first, second, np.roll(second, -1), (first+second)/2, 2*second-first]
    return np.abs(np.column_stack(predictions) - late[:, None]).mean(axis=0)


def score(rows, name, strict=False, unique=False):
    errors, centered, count, contrasts = [], [], 0, []
    controls, controls_centered = [], []
    previous = []
    for key, assigned, size, clicks in rows:
        if unique and not assigned:
            continue
        keep = [x for x in clicks if x[3] or not strict]
        if len(keep) < 3:
            continue
        count += len(keep)
        a, b = (np.stack([x[k] for x in keep]) for k in (1, 2))
        g = b - a
        errors.append(losses(g))
        centered.append(losses(g-g.mean(0)))
        ar, br = a[:, 2]-a[:, 1], b[:, 2]-b[:, 1]
        # Offline decoys. Keep B's current middle level in both.
        diff = np.column_stack([br-np.roll(r, -1) for r in (ar, br)])
        controls.append(np.abs(diff).mean(0))
        controls_centered.append(np.abs(diff-diff.mean(0)).mean(0))
        pred = np.column_stack([ar[1:], br[:-1], ar[1:]+br[:-1]-ar[:-1]])
        previous.append(np.abs(br[1:, None]-pred).mean(0))
        contrasts.append(np.abs(g[:, 0]-g[:, 1]).mean())
        if name == "main":
            print(key, "one" if assigned else "other", len(keep), np.round(errors[-1], 4),
                  "clicks", ",".join(str(x[0]) for x in keep))
        if len(keep) == size == 7:
            for sensor, ratio in [("A", a[:, 2]-a[:, 0]), ("B", b[:, 2]-b[:, 0]),
                                  ("estimate B", ar+b[:, 1]-b[:, 0])]:
                print(name, key, sensor, "seven margins", np.round(ratio[[0, 6]]-ratio[3:5].mean(), 3))
    n = len(errors)
    if not n:
        print(name, "no eligible rows")
        return
    print(name, count, "clicks", n, "codas, MAE", np.round(np.mean(errors, axis=0), 4),
          "centered", np.round(np.mean(centered, axis=0), 4), "|g1-g2|", round(np.mean(contrasts), 4))
    print(name, "next ratios A and B", np.round(np.mean(controls, axis=0), 4),
          "centered", np.round(np.mean(controls_centered, axis=0), 4))
    print(name, "after first", count-n, "current A, previous B, corrected A",
          np.round(np.mean(previous, axis=0), 4))
    if n > 1:
        advantage = np.array(errors)[:, [0, 2]] - np.array(errors)[:, [1]]
        drop = (advantage.sum(0)-advantage)/(n-1)
        print("omit one, min and max gains vs first and shifted",
              np.round(drop.min(0), 4), np.round(drop.max(0), 4))


def block(left, right, rate, origin):
    a, x = left
    b, y = right
    matches = matching(a, b, origin)
    tag = origin is not None
    data = evaluate(a, b, matches, rate, (x, y), tag, False)
    score(data, "main")
    score(data, "late", strict=True)
    if tag:
        score(data, "one-wearer", unique=True)
        alt = evaluate(a, b, matches, rate, (x, y), tag, True)
        score(alt, "sheet-spacing")


def run(s04, remote):
    files = verified(s04, "third-pulse-views.sha256", "S04/")
    for i, j, origin in [(15, 19, -1.19), (16, 21, 18.275)]:
        print("S04", i, j)
        block(tag_data(files, f"sw140a_Coda_{i}"), tag_data(files, f"sw140b_Coda_{j}"),
              60000, origin)
    name = "CETI22-027"
    files = verified(remote, "paired-opening.sha256", "Remote/"+name)
    rows = read_labels(files[name, ".xls"], False)
    with wave.open(str(files[name, ".WAV"])) as src:
        if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (2, 2, 96000):
            raise ValueError(name)
        x, y = np.frombuffer(src.readframes(src.getnframes()), "<i2").reshape(-1, 2).T
    print(name, "identical", np.array_equal(x, y))
    block((rows, x), (rows, y), 96000, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s04", type=Path)
    parser.add_argument("remote", type=Path)
    args = parser.parse_args()
    run(args.s04, args.remote)
