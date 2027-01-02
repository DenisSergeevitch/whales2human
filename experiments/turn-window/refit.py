"""Refit from public anchor rows. Optional local checks use no network."""

import csv
import sys
from pathlib import Path
import numpy as np
from scipy import signal
import subprocess

fs = 44100
band = signal.butter(4, [3000, 15500], btype="bandpass", fs=fs, output="sos")


def extract(wav, t, blank):
    # Reset for each window and stop before the anchor.
    end = int(t * fs)
    y = signal.sosfilt(band, wav[end - 3 * fs : end].astype(float))
    env = np.sqrt(np.convolve(y * y, np.ones(10) / 10, mode="same"))
    floor = np.maximum(1, np.median(env.reshape(30, 4410), axis=1))
    loc = signal.find_peaks(env, distance=88)[0]
    width = signal.peak_widths(env, loc, rel_height=0.6)[0]
    peaks = []
    for i in loc[(width < 44.1) & (env[loc] > 10 * floor[loc // 4410])]:
        if not peaks or i - peaks[-1] >= blank * fs / 1000:
            peaks.append(i)
    return len(peaks), sum(i >= 2 * fs for i in peaks)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def estimate(x, y, target):
    # Logistic Newton iterations with explicit intercept pseudo-cases.
    design = np.vstack([x, np.eye(1, x.shape[1]), np.eye(1, x.shape[1])])
    truth = np.r_[y, 0, 1]
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0
    beta = np.zeros(x.shape[1])
    for _ in range(40):
        prob = 1 / (1 + np.exp(-design @ beta))
        grad = design.T @ (prob - truth) + penalty @ beta
        if np.max(abs(grad)) < 1e-10:
            break
        hessian = (design.T * (prob * (1 - prob))) @ design + penalty
        beta -= np.linalg.solve(hessian, grad)
    else:
        raise ArithmeticError("Newton fit did not converge")
    return 1 / (1 + np.exp(-target @ beta))


def replay():
    root = Path(__file__).parent
    if len(sys.argv) > 3:
        raise SystemExit("Usage: refit.py [SHEETS [MEDIA]]")
    rows = read(root / "anchors.csv")
    audio = {r["id"]: r for r in rows}
    assert len(rows) == len(audio) == 35
    if len(sys.argv) >= 2:
        for sheet in ("episodes69.csv", "audio69.csv"):
            local = read(Path(sys.argv[1]) / sheet)
            assert len(local) == 35 and {r["id"] for r in local} == audio.keys()
            for r in local:
                assert all(
                    r[k] == audio[r["id"]][k] for k in r.keys() & audio[r["id"]].keys()
                )
    expected = {(r["rule"], r["model"]): r for r in read(root / "scores.csv")}
    rotations = {
        (int(r["shift_D"]), int(r["shift_M"])): float(r["brier"])
        for r in read(root / "rotations.csv")
    }
    if len(sys.argv) == 3:
        for name in sorted({r["source"] for r in audio.values()}):
            args = ["-ac", "1"] if name == "main.mp4" else ["-af", "pan=mono|c0=c0"]
            wav = np.frombuffer(
                subprocess.check_output(
                    [
                        "ffmpeg",
                        "-loglevel",
                        "error",
                        "-i",
                        str(Path(sys.argv[2]) / name),
                        *args,
                        "-ar",
                        str(fs),
                        "-f",
                        "s16le",
                        "-",
                    ]
                ),
                "<i2",
            )
            for key, row in audio.items():
                if row["source"] != name:
                    continue
                for gap in (25, 80):
                    got = extract(wav, float(row["time"]), gap)
                    assert got == (
                        int(row["n" + str(gap)]),
                        int(row["last" + str(gap)]),
                    ), key
    order = {"D": 0, "M": 0}
    ordered = sorted(rows, key=lambda r: (r["source"], float(r["time"])))
    for r in ordered:
        if r["flag"] == "roles":
            reason = "roles"
        elif "?" in (r["judge1"], r["judge2"]):
            reason = "unknown"
        elif r["judge1"] != r["judge2"]:
            reason = "disagree"
        else:
            reason = "keep"
        group = r["id"][0]
        assert r["primary"] == reason
        assert r["rotation"] == (str(order[group]) if reason == "keep" else "")
        order[group] += reason == "keep"
    assert order == {"D": 13, "M": 4}
    for rule in ("both", "strict", "judge1", "judge2"):
        groups = [[], []]
        for r in ordered:
            if r["flag"] == "roles":
                continue
            if rule in ("both", "strict") and r["judge1"] != r["judge2"]:
                continue
            result = r.get(rule, r["judge1"])
            visual = [r[k] for k in ("A", "B", "overlap")]
            if result == "?" or (rule == "strict" and "?" in visual):
                continue
            row = [int(result), 1] + [{"0": -0.5, "1": 0.5, "?": 0}[v] for v in visual]
            for gap in ("25", "80"):
                count, last = int(r["n" + gap]), int(r["last" + gap])
                row.extend([(count - 15) / 30, (2 * last - (count - last)) / 20])
            groups[int(r["id"].startswith("M"))].append(row)
        d, m = map(np.array, groups)
        for name, ix in [
            ("base", [1]),
            ("motion", [1, 2, 3]),
            ("visual", [1, 2, 3, 4]),
            ("sound", [1, 5, 6]),
            ("all25", [1, 2, 3, 4, 5, 6]),
            ("all80", [1, 2, 3, 4, 7, 8]),
        ]:
            shifts = rule == "both" and name == "all25"
            scores = []
            for i in range(len(d) if shifts else 1):
                for j in range(len(m) if shifts else 1):
                    left, right = d[:, ix].copy(), m[:, ix].copy()
                    if shifts:
                        left[:, -2:] = np.roll(left[:, -2:], i, axis=0)
                        right[:, -2:] = np.roll(right[:, -2:], j, axis=0)
                    pd = estimate(right, m[:, 0], left)
                    pm = estimate(left, d[:, 0], right)
                    ed, em = (pd - d[:, 0]) ** 2, (pm - m[:, 0]) ** 2
                    score = np.mean(np.r_[ed, em])
                    scores.append(round(float(score), 6))
                    if shifts:
                        assert abs(score - rotations.pop((i, j))) <= 0.000002, (i, j)
                    if i == j == 0:
                        ref = expected.pop((rule, name))
                        assert len(ed) + len(em) == int(ref["n"])
                        assert d[:, 0].sum() + m[:, 0].sum() == int(ref["turns"])
                        for field, value in zip(
                            ("D", "M", "brier"), (ed.mean(), em.mean(), score)
                        ):
                            assert abs(float(ref[field]) - value) <= 0.000006, (
                                rule,
                                name,
                                field,
                            )
                        print(
                            rule,
                            name,
                            len(d),
                            len(m),
                            int(sum(d[:, 0])),
                            int(sum(m[:, 0])),
                            f"{score:.7f}",
                            f"{ed.mean():.7f}",
                            f"{em.mean():.7f}",
                        )
                        if shifts:
                            pos = np.r_[pd, pm] >= 0.5
                            y = np.r_[d[:, 0], m[:, 0]]
                            print(
                                "misses",
                                sum(~pos & (y == 1)),
                                "false",
                                sum(pos & (y == 0)),
                            )
            if shifts:
                print(
                    "shifts no worse",
                    sum(v <= scores[0] for v in scores[1:]),
                    len(scores) - 1,
                )

    assert not expected and not rotations


if __name__ == "__main__":
    replay()
