"""Explore delayed arrivals in paired S04 tags. See arrival-plan.md for limits."""

import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d
import xlrd

hashes = {
    "sw140a_Coda_15.flac": "577804ca0c4f31110a7b09d96b04c82d2824ce3c8c4f02a8b3ed37d246fc6048",
    "sw140a_Coda_15.xls": "15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d",
    "sw140a_Coda_16.flac": "fcffb271eef54456b40434d609c2083ffacc39e36a0ff8e7050b51f1b573ad52",
    "sw140a_Coda_16.xls": "2706d776de13d96da97ee740bcd3835fe5beb38d862cb53ce70e3f7814e99c09",
    "sw140b_Coda_19.flac": "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1",
    "sw140b_Coda_19.xls": "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6",
    "sw140b_Coda_21.flac": "8ce8a330d56a47679daf59c1a81f8d82de29700bc5ab2c5b61084bb8bf7d4802",
    "sw140b_Coda_21.xls": "c46ecc57ed14c8db3d431ca5daae0f24ffbe02e5961b6ce598ac75f64a693905",
}


# Median of 9 and 13 previous #202 links respectively, in 60 kHz samples.
anchors = {("a15", "b19"): 71427, ("a16", "b21"): -1096490}
special = {("b19", 11): 4, ("a16", 23): 1}
fs = 60000


def load(root):
    calls, credit, pcm = {}, {}, {}
    for name, h in hashes.items():
        p = root / name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == h
        tag = name[5] + p.stem.split("_")[-1]
        if p.suffix == ".flac":
            head = p.read_bytes()[:26]
            u = int.from_bytes(head[18:26], "big")
            assert head[:4] == b"fLaC" and (u >> 44, (u >> 41) & 7, (u >> 36) & 31) == (fs, 0, 15)
            raw = subprocess.check_output(
                ["ffmpeg", "-v", "error", "-i", str(p), "-f", "s16le", "-"]
            )
            pcm[tag] = np.frombuffer(raw, "<i2")
            assert len(pcm[tag]) == (u % (2**36))
        else:
            calls[tag] = {}
            sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                t = np.array([round(x * fs) for x in r[4:] if x != ""])
                assert len(t) == r[0] and np.all(np.diff(t) > 0)
                calls[tag][i + 1] = t
                credit[tag, i + 1] = int(r[1])
    return calls, credit, pcm


def matches(calls, credit):
    for (a, b), lag in anchors.items():
        pairs = [
            (i, j)
            for i, x in calls[a].items()
            for j, y in calls[b].items()
            if len(x) == len(y) >= 4 and abs(y[0] - x[0] - lag) <= fs // 2
        ]
        for i, j in pairs:
            if sum(p == i or q == j for p, q in pairs) > 1:
                continue
            x, y = calls[a][i], calls[b][j]
            spread = np.ptp(y - x) / 60
            group = "tight" if spread <= 0.5 and credit[a, i] + credit[b, j] == 1 else "other"
            for t, r, v, s in [(a, i, x, y), (b, j, y, x)]:
                d = dict(
                    pair=f"{a}.{i}-{b}.{j}",
                    tag=t,
                    row=r,
                    focal=credit[t, r],
                    group=group,
                    spread_ms=spread,
                )
                yield dict(**d, labels="sheet"), v
                if (t, r) in special:
                    k = special[t, r]
                    z = v.copy()
                    z[k] = s[k] + round(np.median(np.delete(v - s, k)))
                    yield dict(**d, labels="projected"), z


sos = signal.butter(4, [2000, 20000], btype="bandpass", fs=fs, output="sos")


# Centered 0.5 ms energy envelope. Smooth over half a millisecond to be
# insensitive to single oscillations. Allow ±0.25 ms for peak search.
def rms(y, t):
    assert min(t) > 5000 and max(t) < len(y) - 5000
    z = np.stack([y[i - 5000 : i + 5000] for i in t]).astype(float) / 32768
    filtered = signal.sosfiltfilt(sos, z, axis=1)
    integral = np.column_stack([np.zeros(len(t)), np.cumsum(filtered**2, axis=1)])
    return np.sqrt(np.maximum(integral[:, 30:] - integral[:, :-30], 0) / 30)


CENTER = 4985


def profiles(y, t, comp):
    raw = rms(y, t)
    peak = maximum_filter1d(raw, size=31, axis=1)
    direct = raw[:, CENTER - 60 : CENTER + 61].max(axis=1)
    mask = np.zeros_like(raw, bool)
    for k, i in enumerate(t):
        for other in comp:
            ix = other - i + CENTER
            if -120 <= ix <= raw.shape[1] + 120:
                mask[k, max(0, ix - 120) : ix + 121] = True
    peak[mask] = np.nan
    return raw, peak / direct[:, None], direct


def fit(t, profiles, constant=False):
    # Intercept grid 0.1 ms, drift grid 0.1 ms/s. No later marks enter the score.
    start = np.arange(480, 3601, 6)
    rates = np.array([0.0]) if constant else np.arange(-50, 51) / 10.0
    seconds = (t[:3] - t[0]) / fs
    delays = start[None, None, :] + np.rint(
        seconds[:, None, None] * 60 * rates[None, :, None]
    ).astype(int)
    levels = profiles[np.arange(3)[:, None, None], CENTER + delays]
    inside = np.all((delays >= 480) & (delays <= 3600), axis=0)
    score = np.where(inside, np.min(levels, axis=0), np.nan)
    r, s = np.unravel_index(np.nanargmax(score), score.shape)
    predicted = np.rint(start[s] + (t - t[0]) / fs * 60 * rates[r]).astype(int)
    return predicted, score[r, s], rates[r]


def save(out, name, rows):
    with (out / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {
                    k: round(float(v), 7) if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
            )


def analyze(root, out):
    calls, credit, pcm = load(root)
    trials, details = [], []
    for meta, t in matches(calls, credit):
        tag = meta["tag"]
        comp = np.concatenate([s for i, s in calls[tag].items() if i != meta["row"]])
        raw, profile, direct = profiles(pcm[tag], t, comp)
        pred, train, rate = fit(t, profile)
        const, train0, _ = fit(t, profile, True)
        trials.append(
            dict(
                **meta,
                count=len(t),
                min_train=train,
                delay1=pred[0] / 60,
                rate=rate,
                constant_delay=const[0] / 60,
                min_constant=train0,
            )
        )
        for k, u in enumerate(t):
            q = profile[k]
            lag = pred[k]
            flank = q[CENTER + lag + np.array([-360, -240, -120, 120, 240, 360])]
            # Local direct is the original mark unless projected is requested.
            clip = bool(np.max(np.abs(pcm[tag][u - 120 : u + 121].astype(float))) >= 32736)
            details.append(
                dict(
                    **meta,
                    click=k + 1,
                    sample=u,
                    clip=clip,
                    train=k < 3,
                    strong=bool(train >= 0.1),
                    direct=direct[k],
                    moving_ms=lag / 60,
                    moving=q[CENTER + lag],
                    fixed=q[CENTER + const[k]],
                    mirror=q[CENTER - lag],
                    flank=np.nanmedian(flank),
                    n_flank=np.isfinite(flank).sum(),
                    nearby_max_ms=(
                        np.argmax(raw[k, CENTER + lag - 15 : CENTER + lag + 16]) + lag - 15
                    )
                    / 60,
                )
            )
    save(out, "tracks.csv", trials)
    save(out, "predictions.csv", details)
    print(
        len(trials),
        "tag views including",
        sum(r["labels"] == "projected" for r in trials),
        "projections",
    )
    for s in trials:
        test = [
            p
            for p in details
            if not p["train"] and all(s[k] == p[k] for k in ("tag", "row", "labels"))
        ]
        print(
            s["tag"],
            s["row"],
            s["labels"][0],
            s["group"],
            s["focal"],
            "fit",
            np.round([s[k] for k in ("delay1", "rate", "min_train")], 2),
            "later",
            np.round([p["moving"] for p in test], 2),
        )
    for group in ("tight", "other"):
        for focal in (0, 1, "both"):
            g = [
                r
                for r in details
                if r["labels"] == "sheet"
                and r["group"] == group
                and not r["train"]
                and focal in ("both", r["focal"])
            ]
            valid = [
                r for r in g if np.isfinite(r["moving"] + r["fixed"] + r["mirror"] + r["flank"])
            ]
            print(
                group,
                focal,
                "all",
                len(g),
                "valid",
                len(valid),
                "strong",
                sum(r["strong"] for r in valid),
                "hits, ≥10% moving/fixed/mirror/flank",
                *[sum(r[m] >= 0.1 for r in valid) for m in ["moving", "fixed", "mirror", "flank"]],
            )
    return trials, details


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    analyze(root, out)
