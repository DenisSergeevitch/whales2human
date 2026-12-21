import argparse
import hashlib
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

ORIGINS = {
    "199": ({"a": "11:05:47", "b": "12:43:15", "c": "14:57:12"}, "72:00:00"),
    "182": ({"a": "16:55:53", "b": "17:17:16"}, "30:00:52"),
    "186": ({"a": "17:03:51", "b": "23:08:58"}, "35:46:32"),
}


def seconds(clock):
    return pd.Timedelta(clock).total_seconds()


def posture(row):
    h, p = np.sqrt([row.head_var, row.pitch_var])
    return [h, p, h - p, row.depth_mean, row.vspeed_mean, row.odba_rms]


def select(raw, group):
    origins, cutoff = ORIGINS[group]
    tags = {("sw05_" if group == "199" else "sw17_") + group + k: seconds(v)
            for k, v in origins.items()}
    data = raw[raw.ind.isin(tags)].copy()
    data["start"] = (data.ind.map(tags) + data.sfromtot).round(6)
    data["end"] = (data.start + data.duration).round(6)
    data.sort_values("start", inplace=True)
    data["prev"] = data.groupby("ind").key.shift()
    counts = Counter()
    cases = []
    for b in data.itertuples():
        t = b.start
        if t >= seconds(cutoff):
            counts["cutoff"] += 1
            continue
        if pd.isna(b.prev) or not 30 <= round(t - data.at[b.prev, "end"], 6) <= 600:
            counts["history"] += 1
            continue
        r = data.loc[b.prev]
        donors = data[(data.ind != b.ind) & (t - data.end).round(6).between(30, 600)]
        latest = donors[donors.end == donors.end.max()]
        if len(latest) != 1:
            counts["tie" if len(latest) else "no A"] += 1
            continue
        a = latest.iloc[0]
        if pd.isna(a.prev) or not 0 < round(a.start - data.at[a.prev, "end"], 6) <= 600:
            counts["no P"] += 1
            continue
        p = data.loc[a.prev]
        features = posture(r) + posture(a) + [abs(a.depth_mean - r.depth_mean)]
        features.extend(np.log([r.duration, p.duration, t - r.end, t - a.end]))
        shift = .02 * np.log2(a.duration / p.duration)
        if not np.isfinite(features + [shift]).all():
            counts["inputs"] += 1
            continue
        target = posture(b)[2]
        if not np.isfinite(target):
            counts["target"] += 1
            continue
        newer = ((data.ind == a.ind) & (data.start > a.start) & (data.start <= t)).any()
        cases.append(dict(group=group, B=b.key, R=r.key, A=a.key, P=p.key,
                          tag=a.ind, end=a.end, x=features, y=target, shift=shift,
                          first=r.end < a.end and not newer, prior=r.end < a.start))
    print(group, len(data), counts, len(cases))
    return pd.DataFrame(cases)


def forecast(x, y, test):
    center = x[~test].mean(0)
    z = (x - center) / x[~test].std(0)
    train = z[~test]
    mean = y[~test].mean()
    beta = np.linalg.solve(train.T @ train + 10 * np.eye(x.shape[1]),
                           train.T @ (y[~test] - mean))
    return mean + z[test] @ beta


def rotate(d, gain):
    rng = np.random.default_rng(6154)
    cues = d.drop_duplicates("A").sort_values("end").set_index("A")
    draws = []
    for _, rows in cues.groupby("tag"):
        indices = np.arange(len(rows)) - rng.integers(len(rows), size=(999, 1))
        draws.append(pd.DataFrame(rows["shift"].to_numpy()[indices], columns=rows.index))
    shifts = pd.concat(draws, axis=1)[d.A].to_numpy()
    residual = (d.y - d.base).to_numpy()
    savings = residual**2 - (residual - shifts)**2
    null = np.mean([savings[:, d.group == g].mean(1) for g in ORIGINS], axis=0)
    print("equal-date saving", gain, "matched", sum(null >= gain - 1e-14),
          "interval", np.quantile(null, [.025, .975]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5":
        raise ValueError("Expected S101B Data Sheet 1")
    with ZipFile(args.archive) as archive:
        raw = pd.read_csv(archive.open("IsojunnoMiller_2018_btab.csv"), low_memory=False)
    raw.rename(columns={"Unnamed: 0": "key"}, inplace=True)
    raw.set_index("key", drop=False, inplace=True)
    d = pd.concat([select(raw, g) for g in ORIGINS], ignore_index=True)
    x = np.stack(d.x)
    d["repeat"] = x[:, 2]
    for g in ORIGINS:
        test = d.group == g
        d.loc[test, "base"] = forecast(x, d.y.to_numpy(), test.to_numpy())
    d["plus"] = d.base + d["shift"]
    d["reverse"] = d.base - d["shift"]
    models = ["repeat", "base", "plus", "reverse"]
    loss = d[models].sub(d.y, axis=0)**2
    d["gain"] = loss.base - loss.plus
    for g, rows in d.groupby("group"):
        print(g, rows.A.nunique(), "cues", (rows.gain > 0).sum(), "wins",
              loss.loc[rows.index].mean().round(8).to_dict(),
              "omit", d.loc[d.group != g].groupby("group").gain.mean().mean())
    for key in ["first", "prior"]:
        print(key, d[d[key]].groupby("group").gain.agg(["size", "mean"]), d[d[key]].gain.mean())
    rotate(d, d.groupby("group").gain.mean().mean())
    if args.details:
        print(d[["B", "R", "A", "P", "y", *models, "first", "prior"]]
              .join(loss.add_suffix("_error")).to_csv(index=False), end="")


if __name__ == "__main__":
    main()
