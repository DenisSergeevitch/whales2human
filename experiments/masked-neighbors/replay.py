"""Rebuild all held-out predictions from our own detected times. Run on CPU."""

import csv
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).parent
torch.set_num_threads(1)
areas = dict(
    tags="Dominica",
    CETI="Dominica",
    DM="Dominica",
    MU="Mauritius",
    ADEON="ADEON",
    TW="Taiwan",
    WS="WhaleSonic",
)


def windows():
    with (
        (ROOT / "detections.csv").open() as first,
        (ROOT / "bottom.csv").open() as second,
    ):
        for index, row in enumerate([*csv.DictReader(first), *csv.DictReader(second)]):
            t = (
                np.unique(np.fromstring(row["peaks_s"], sep=" "))
                if row["peaks_s"]
                else np.array([])
            )
            runs = np.split(t, np.flatnonzero(np.diff(t) > 0.5) + 1)
            offset = int(row["minute_s"]) + 30 if row["array"] else 0
            for i in range(1, len(runs) - 1):
                triple = runs[i - 1 : i + 2]
                if not all(3 <= len(x) <= 20 and np.ptp(x) <= 3 for x in triple):
                    continue
                a, b, c = triple
                if max(b[0] - a[-1], c[0] - b[-1]) > 5:
                    continue
                yield dict(
                    source=row["source"],
                    collection=areas[row["source"]],
                    file=row["file"],
                    date=row["date"],
                    array=row["array"],
                    minute_s=row["minute_s"],
                    stream=index,
                    run=i,
                    starts=[float(x[0]) + offset for x in triple],
                    ms=[np.diff(x) * 1000 for x in triple],
                )


def encode(a):
    v = np.interp(np.linspace(0, 1, 8), np.linspace(0, 1, len(a)), a)
    return np.r_[
        len(a) / 10, np.log(np.maximum(v, 1) / 150), np.log(max(np.median(a), 1) / 150)
    ]


def decode(y):
    length = int(np.clip(np.rint(y[0] * 10), 2, 19))
    return np.interp(
        np.linspace(0, 1, length),
        np.linspace(0, 1, 8),
        np.clip(150 * np.exp(y[1:9]), 1, 500),
    )


def fit(x, y):
    torch.manual_seed(709)
    net = nn.Sequential(
        nn.Linear(20, 32), nn.SiLU(), nn.Linear(32, 16), nn.SiLU(), nn.Linear(16, 10)
    )
    opt = torch.optim.AdamW(net.parameters(), lr=0.008)
    for _ in range(100):
        diff = abs(net(x) - y)
        loss = 3 * diff[:, 0].mean() + diff[:, 1:9].mean() + diff[:, 9].mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return net.eval()


def replay():
    data = list(windows())
    vectors = np.array([[encode(a) for a in r["ms"]] for r in data])
    x = torch.tensor(vectors[:, [0, 2]].reshape(len(data), -1), dtype=torch.float32)
    y = torch.tensor(vectors[:, 1], dtype=torch.float32)
    regions = np.array([r["collection"] for r in data])
    rng = np.random.default_rng(832)
    for area in sorted(set(regions)):
        test = np.flatnonzero(regions == area)
        mask = regions != area
        pred = fit(x[mask], y[mask])(x[test]).detach().numpy()
        typical = decode(np.median(vectors[mask, 1], axis=0))
        decoded = [decode(z) for z in pred]
        for k, i in enumerate(test):
            r = data[i]
            target = np.median(r["ms"][1])
            neighbors = decode((vectors[i, 0] + vectors[i, 2]) / 2)
            others = [
                j
                for j, h in enumerate(test)
                if data[h]["source"] == r["source"]
                and (
                    data[h]["stream"] != r["stream"]
                    or abs(data[h]["run"] - r["run"]) >= 3
                )
            ]
            draw = rng.choice(others, min(100, len(others)), replace=False)
            same = [j for j in others if data[test[j]]["stream"] == r["stream"]]
            losses = [
                abs(target - np.median(z)) for z in (decoded[k], neighbors, typical)
            ]
            losses.append(np.mean([abs(target - np.median(decoded[j])) for j in draw]))
            if same:
                losses.append(
                    np.mean([abs(target - np.median(decoded[j])) for j in same])
                )
            yield r, decoded[k], losses


if __name__ == "__main__":
    print("numpy", np.__version__, "torch", torch.__version__)
    with (ROOT / "losses.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for old, (r, net, losses) in zip(rows, replay(), strict=True):
        assert old["source"] == r["source"]
        assert len(losses) == 4 + bool(old["within"])
        for key, z in zip(
            ["net", "neighbors", "median", "reassigned", "within"], losses
        ):
            assert abs(float(old[key]) - z) < 1e-5, (r["file"], key, old[key], z)
        assert np.allclose(
            net, np.fromstring(old["decoded_ms"], sep=" "), rtol=0, atol=1e-5
        )
        for key in ("file", "stream", "run", "minute_s", "array", "date"):
            assert old[key] == str(r[key])
        for key, a, t in zip(("left", "hidden", "right"), r["ms"], r["starts"]):
            assert np.allclose(
                a, np.fromstring(old[key + "_ms"], sep=" "), rtol=0, atol=1e-7
            )
            assert abs(t - float(old[key + "_s"])) < 1e-8
    print("Verified", len(rows), "windows, decoded intervals and losses")
