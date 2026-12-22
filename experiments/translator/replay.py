"""T-207. Reproduce the first-gap / preceding tag-motion comparison."""

import argparse
import hashlib
import io
import itertools
import struct
import time
import zipfile
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.spatial.distance import cdist

S19A_URL = "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv"
S01_URL = "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv"
S06_URL = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
# W02, experiments/dive.py. Suspected release in file seconds, before the buffer.
RELEASE = {
    "sw061b": 26830,
    "sw078a": 35600,
    "sw085a": 34260,
    "sw090b": 32485,
    "sw106a": 30655,
    "sw106b": 32175,
    "sw114b": 23390,
    "sw119a": 33470,
    "sw119b": 31620,
}
# Five additional possible pairs found on inspection, outside the unique matches.
DISPUTED = {7565, 7656, 7567, 7658, 7568, 7659, 8525, 8619, 8527, 8621}
MAT_HASHES = {
    name: digest
    for digest, name in (
        line.split()
        for line in Path(__file__).with_name("sensors.sha256").read_text().splitlines()
    )
}


def verified(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("SHA-256 mismatch")
    return data


def fetch_table(uri, sha, folder):
    if folder:
        raw = (folder / uri.split("/")[-1]).read_bytes()
        return pd.read_csv(io.BytesIO(verified(raw, sha)), low_memory=False)
    response = requests.get(uri, timeout=60)
    response.raise_for_status()
    return pd.read_csv(io.BytesIO(verified(response.content, sha)), low_memory=False)


def sensor_source(folder=None):
    """Read extracted files or fetch only the relevant ranges of the S06 v2 ZIP."""
    location = S06_URL

    def fetch(span):
        nonlocal location
        for attempt in range(9):
            try:
                headers = {"Range": "bytes=" + span, "Accept-Encoding": "identity"}
                with requests.get(
                    location, headers=headers, stream=True, timeout=90
                ) as r:
                    if r.status_code != 206:
                        raise ValueError(f"S06 HTTP {r.status_code}")
                    offset = int(r.headers["Content-Range"].split()[1].split("-")[0])
                    data = r.content
                    location = r.url
                    return offset, data
            except (requests.RequestException, ValueError, KeyError):
                if attempt == 8:
                    raise RuntimeError(
                        "Cannot fetch S06. Use --local with extracted originals."
                    ) from None
                location = S06_URL
                time.sleep(min(2**attempt, 25))

    entries = {}
    for filename, sha in MAT_HASHES.items():
        local = Path(folder) / filename if folder else None
        if local:
            raw = local.read_bytes()
        else:
            if not entries:
                start, tail = fetch("-65536")
                with zipfile.ZipFile(io.BytesIO(tail)) as archive:
                    entries = {Path(z.filename).name: z for z in archive.infolist()}
            z = entries[filename]
            pos = start + z.header_offset
            got, data = fetch(f"{pos}-{pos + z.compress_size + 1023}")
            if got != pos or data[:4] != b"PK\x03\x04" or z.compress_type != 8:
                raise ValueError("Unexpected ZIP format")
            j = 30 + sum(struct.unpack_from("<HH", data, 26))
            raw = zlib.decompress(data[j : j + z.compress_size], -15)
        m = loadmat(
            io.BytesIO(verified(raw, sha)), squeeze_me=True, variable_names=["p", "fs"]
        )
        fs = float(m["fs"])
        p = m["p"].astype(float)
        if fs not in (10, 12.5):
            raise ValueError("Unexpected sampling rate")
        p = p[np.floor(np.arange(int(len(p) * 10 / fs)) * fs / 10).astype(int)]
        p[0] = p[1]
        depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
        depth[:4] = np.nan
        yield "sw" + filename[5:9], depth


def dual_marks(a):
    # Determine uniqueness on all annotations before checking either role.
    drop = set()
    for _, day in a.groupby("day"):
        for (_, x), (_, y) in itertools.combinations(day.groupby("Tag"), 2):

            def intervals(frame):
                return frame.filter(regex="^ICI[0-9]+$").fillna(0).to_numpy(float)

            close = cdist(intervals(x), intervals(y), "chebyshev") < 0.002
            close &= x.nClicks.to_numpy()[:, None] == y.nClicks.to_numpy()
            i, j = np.where(close & (close.sum(1)[:, None] == 1) & (close.sum(0) == 1))
            for u, v in zip(x.iloc[i].itertuples(), y.iloc[j].itertuples()):
                if u.Focal == v.Focal == 1:
                    drop.update([u.codaNUM2018, v.codaNUM2018])
    return drop


def measurements(a, folder=None):
    rows = []
    for tag, p in sensor_source(folder):
        z = a[a.Tag == tag].copy()
        i = np.floor(z.TsTo.to_numpy() * 10).astype(int)
        if len(i) == 0 or i.min() < 60 or i.max() >= len(p) - 1:
            raise ValueError("Check coverage for " + tag)
        speed = (p[i - 10] - p[i - 60]) / 5
        if not np.isfinite(speed).all() or not (z.ICI1 > 0).all():
            raise ValueError("Missing history or first interval")
        z["y"] = np.where(speed > 0.5, 1, np.where(speed < -0.5, -1, 0))
        rows.append(z)
    return pd.concat(rows, ignore_index=True)


def choose_bounds(train, col):
    values = train[col].to_numpy() * 1000
    labels = train.y.to_numpy()
    if col == "ICI1":
        lo, hi = np.arange(50, 300, 10), np.arange(300, 500, 10)
    else:
        lo, hi = np.arange(100, 725, 25), np.arange(800, 1800, 50)

    # Sum of per-class recalls minus one, up to a constant scale.
    def rate(c, grid, rel):
        return rel(values[labels == c, None], grid).mean(0)

    objective = (rate(1, lo, np.less) - rate(0, lo, np.less))[:, None] + (
        rate(0, hi, np.less_equal) - rate(-1, hi, np.less_equal)
    )[None, :]
    i, j = np.unravel_index(objective.argmax(), objective.shape)
    return int(lo[i]), int(hi[j])


def replay_days(df, exclude_names=False):
    hits = []
    predictions = []
    for date, te in df.groupby("day"):
        held = {date}
        if exclude_names:
            # Drop whole dates with any shared name. UNID is a conservative group.
            held.update(df.loc[df.Name.isin(te.Name), "day"])
        tr = df[~df.day.isin(held)]
        if tr.y.nunique() != 3 or (exclude_names and set(tr.Name) & set(te.Name)):
            raise ValueError("Invalid training split")

        def rule(col, bounds, te=te):
            x = te[col].to_numpy() * 1000
            return np.where(x < bounds[0], 1, np.where(x > bounds[1], -1, 0))

        lohi = choose_bounds(tr, "ICI1")
        span = choose_bounds(tr, "Duration")
        pred = pd.DataFrame(
            {
                "majority": int(tr.y.mode().iloc[0]),
                "gap": rule("ICI1", lohi),
                "duration": rule("Duration", span),
                "fixed": rule("ICI1", (230, 450)),
            }
        )
        y = te.y.to_numpy()
        wins = pred.eq(y, axis=0)
        hits.append(
            dict(
                day=date,
                n=len(te),
                gap_bounds=lohi,
                duration_bounds=span,
                **{k: int(v) for k, v in wins.sum().items()},
            )
        )
        predictions.append(wins.assign(y=y))
    results = pd.DataFrame(hits)
    all_wins = pd.concat(predictions, ignore_index=True)
    by_class = all_wins.groupby("y").mean()
    total = {
        c: int(results[c].sum()) for c in ["n", "majority", "gap", "duration", "fixed"]
    }
    signs = np.array(list(itertools.product([-1, 1], repeat=len(results))))
    print(results.to_string(index=False))
    print("Totals:", total)
    print("Macro recall:", by_class.mean().round(4).to_dict())
    for baseline in ["majority", "duration"]:
        differences = ((results.gap - results[baseline]) / results.n).to_numpy()
        p = np.mean(abs(signs @ differences) >= abs(differences.sum()) - 1e-10)
        print(
            f"Equal-date gain over {baseline} {differences.mean():.4f}, "
            f"paired sign-flip p={p:.5f}"
        )
        print(
            f"Dates beating {baseline}:",
            int((differences > 0).sum()),
            "of",
            len(results),
        )
    return total


def main(folder):
    a = fetch_table(
        S19A_URL,
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        folder,
    )
    s = fetch_table(
        S01_URL,
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        folder,
    )
    a["day"] = a.Tag.str[:5]
    focal = a[a.Focal == 1]
    s01 = s[s.Whale == 1].REC.str[:6].value_counts()
    s19 = focal.Tag.value_counts()
    audit = pd.concat([s01, s19], axis=1, keys=["S01", "S19A"]).fillna(0).astype(int)
    print("Wearer counts before exclusions")
    print(audit.sort_index().to_string())
    print(audit.sum().to_dict())
    # The day indices are unique across years in this release.
    if len(a) != 3933 or len(s) != 3840 or len(focal) != 1423 or s01.sum() != 1394:
        raise ValueError("Unexpected input counts")
    removed = dual_marks(a)
    conflict = focal[focal.codaNUM2018.isin(removed)]
    print("Conflicting marks by date:", conflict.day.value_counts().to_dict())
    print("Excluded codaNUM2018:", *sorted(removed))
    keep = focal[~focal.codaNUM2018.isin(removed)]
    if (
        not a.codaNUM2018.is_unique
        or len(removed) != 92
        or set(keep.Tag) != {"sw" + f[5:9] for f in MAT_HASHES}
    ):
        raise ValueError("Check IDs, conflicts and pressure coverage")
    u = a[a.Tag == "sw133a"].sort_values("TsTo")
    v = s[s.REC.str.startswith("sw133a")].sort_values("TsTo")
    if (
        len(u) != 52
        or u.REC.tolist() != v.REC.tolist()
        or not np.allclose(
            v.TsTo.to_numpy() - u.TsTo.to_numpy(), 7446.3355, rtol=0, atol=0.00011
        )
    ):
        raise ValueError("Check sw133a clocks")
    print(
        "sw133a: 52 matched recording IDs in onset order, S01 minus S19A = 7446.3355 s"
    )
    g = measurements(keep, folder)
    original = g[g.day != "sw133"]
    print(
        "Original: tags, name labels, states",
        original.Tag.nunique(),
        original.Name.nunique(),
        original.y.value_counts().to_dict(),
    )
    print("sw061 cases where the fixed and refitted thresholds differ")
    changed = original[
        (original.day == "sw061")
        & (original.ICI1 * 1000 >= 220)
        & (original.ICI1 * 1000 < 230)
    ]
    print(changed[["codaNUM2018", "ICI1", "y"]].to_string(index=False))
    print("Original date holdouts")
    first = replay_days(original)
    print("Sensitivity: include sw133a using S19A seconds")
    larger = replay_days(g)
    print("Sensitivity: exclude all training dates sharing a test name")
    replay_days(g, exclude_names=True)
    print("Sensitivity: omit every date with dual assignments from the larger sample")
    replay_days(g[~g.day.isin(conflict.day)])
    print("W02 release guard: exclude onsets from 30 s before suspected release")
    limit = g.Tag.map(RELEASE).fillna(np.inf)
    valid = g.TsTo < limit - 30
    removed = g[~valid]
    print(removed[["Tag", "codaNUM2018", "TsTo"]].to_string(index=False))
    if (
        set(removed.Tag) != {"sw106a"}
        or len(removed) != 25
        or (removed.TsTo >= limit[~valid]).sum() != 24
    ):
        raise ValueError("Check release exclusions")
    guarded = g[valid]
    print("Guarded original, 13 dates")
    clean = replay_days(guarded[guarded.day != "sw133"])
    print("Guarded including sw133a, 14 dates")
    extended = replay_days(guarded)
    print("Guarded including sw133a, also exclude shared names")
    strict = replay_days(guarded, exclude_names=True)
    print("Guarded 14 dates, remove ten additional disputed assignments")
    if not DISPUTED.issubset(guarded.codaNUM2018):
        raise ValueError("Check disputed assignments")
    fewer = guarded[~guarded.codaNUM2018.isin(DISPUTED)]
    replay_days(fewer)
    replay_days(fewer, exclude_names=True)
    print("Original without the entire sw106 date")
    replay_days(original[original.day != "sw106"])
    for actual, expected in [
        (clean, (1275, 686, 939, 801, 943)),
        (extended, (1306, 686, 970, 901, 974)),
        (strict, (1306, 409, 795, 830, 974)),
    ]:
        if (
            tuple(actual[k] for k in ("n", "majority", "gap", "duration", "fixed"))
            != expected
        ):
            raise ValueError("Unexpected release sensitivity result")
    if first != {
        "n": 1300,
        "majority": 711,
        "gap": 951,
        "duration": 879,
        "fixed": 955,
    } or larger != {
        "n": 1331,
        "majority": 711,
        "gap": 982,
        "duration": 919,
        "fixed": 986,
    }:
        raise ValueError("Replay differs from the reported totals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--local",
        type=Path,
        help="Offline folder containing both CSVs and all 22 MAT files",
    )
    main(parser.parse_args().local)
