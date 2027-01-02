"""A separate short filter per receiver. Early and late are from the same mono channel."""

import csv
import sys
from hashlib import file_digest
from itertools import permutations
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from numpy.lib.stride_tricks import sliding_window_view

DEV = ("a15", "b19")
PRIMARY = np.array([1, 2, 3])
TOL = 1e-10


def table(path, rows):
    with path.open("w") as f:
        out = csv.DictWriter(
            f, fieldnames=rows[0].keys(), delimiter="\t", lineterminator="\n"
        )
        out.writeheader()
        out.writerows(rows)


def read(folder):
    files = {}
    for pair in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = pair.split()
        path = folder / name
        with path.open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == digest
        files[name[5] + path.stem.split("_")[-1], path.suffix] = path
    for dev in DEV:
        p = xlrd.open_workbook(str(files[dev, ".xls"])).sheet_by_index(0)
        t = np.array(
            [round(v * 60000) for v in p.row_values(6, 4) if isinstance(v, float)]
        )
        info = sf.info(str(files[dev, ".flac"]))
        assert (len(t), info.channels, info.samplerate, info.subtype) == (
            7,
            1,
            60000,
            "PCM_16",
        )
        yield dev, t, sf.read(str(files[dev, ".flac"]), dtype="int16")[0]


def extract(z, t, r):
    return z[t[:, None] + np.arange(-r, r + 1)].astype(float)


class OutOfBuffer(Exception):
    pass


def gather(blocks, center, r):
    if min(center) < r or max(center) + r >= blocks.shape[1]:
        raise OutOfBuffer
    return blocks[
        np.arange(len(center))[:, None], center[:, None] + np.arange(-r, r + 1)
    ]


def pick(x, width):
    w = sliding_window_view(x, width, axis=1)
    power = width * (w * w).sum(-1) - w.sum(-1) ** 2
    return np.argmax(power, axis=1) - w.shape[1] // 2


def early(z, t, width=43):
    return t + pick(extract(z, t, 90 + width // 2), width)


def locate(t, buff, train, width=43):
    """Late buffer center is early +3150, independent searches on the prefix."""
    r = width // 2
    idx = np.array(train)
    later = np.arange(idx[-1] + 1, len(t))
    d = np.zeros(len(t), int)
    rails = np.zeros(len(t), int)
    pref = np.arange(idx[-1] + 1)
    raw = gather(buff[pref], np.full(len(pref), 600), 240 + r)
    d[pref] = pick(raw, width)
    rails[pref] = abs(raw).max(1) >= 32767
    line = np.polyfit(t[idx] - t[idx[0]], d[idx], 1)
    forecast = np.rint(np.polyval(line, t - t[idx[0]])).astype(int)
    if len(later):
        raw = gather(buff[later], 600 + forecast[later], 90 + r)
        d[later] = forecast[later] + pick(raw, width)
        rails[later] = abs(raw).max(1) >= 32767
    return d, forecast, rails


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-30)


def frames(src, buff, d, radius=30, locked=False):
    x = sliding_window_view(src[:, 60 - radius : 241 + radius], 2 * radius + 1, axis=1)[
        :, :, ::-1
    ]
    x = x - x.mean(1, keepdims=True)
    x = x / np.linalg.norm(x[:, :, radius], axis=1)[:, None, None]
    y = sliding_window_view(gather(buff, 600 + d, 120), 181, axis=1)
    if locked:
        y = y[:, 30:31]
    return x, unit(y - y.mean(2, keepdims=True))


def align(pred, y):
    # Batch over initial filters, pulses, and late window shifts.
    corr = np.einsum("bnt,nst->bns", unit(pred), y)
    j = np.argmax(abs(corr), axis=2)
    chosen = y[np.arange(len(y)), j]
    val = np.take_along_axis(corr, j[:, :, None], axis=2)[:, :, 0]
    return np.where(val[:, :, None] < 0, -chosen, chosen), abs(val)


def ridge(x):
    a = x.reshape(-1, x.shape[-1])
    g = a.T @ a
    penalty = 0.1 * np.trace(g) / len(g)
    return np.linalg.solve(g + penalty * np.eye(len(g)), a.T)


def fit(x, y):
    mid = x.shape[2] // 2
    seeds = [np.eye(x.shape[2])[mid]]
    for a, b in zip(x, y):
        seeds.append(ridge(a) @ b[len(b) // 2])
    coeff = np.stack(seeds)
    fitmap = ridge(x)
    for _ in range(8):
        aligned, _ = align(np.einsum("bp,ntp->bnt", coeff, x), y)
        coeff = aligned.reshape(len(coeff), -1) @ fitmap.T
    chosen, s = align(np.einsum("bp,ntp->bnt", coeff, x), y)
    best = s.sum(1).argmax()
    return coeff[best], unit(chosen[best].mean(0)), s[best].mean()


def evaluate(x, y, train, perm=None):
    if perm is None:
        perm = train
    coeff, template, train_score = fit(x[train], y[perm])
    test = np.arange(train[-1] + 1, len(x))
    pred = unit(x[test] @ coeff)
    late = y[test]

    def corr(z):
        return abs(np.einsum("ip,jkp->jik", z, late)).max(2)

    score = corr(pred)
    raw = corr(x[test, :, x.shape[2] // 2])
    common = corr(template[None, :])[:, 0]
    return score, raw, common, train_score, coeff


def metrics(s, base, common, prefix, rails=False):
    n = len(s)
    identity = np.arange(n)
    orders = np.array(list(permutations(identity)))
    scores = s[identity, orders].mean(1)
    cycle = [s[identity, np.roll(identity, j)].mean() for j in range(1, n)]
    diag = s.diagonal().mean()
    strict = s.diagonal() > np.where(np.eye(n, dtype=bool), -np.inf, s).max(1) + TOL
    rank = int((scores >= diag - TOL).sum())
    return {
        "training": round(float(prefix), 7),
        "own": round(float(diag), 7),
        "unfiltered": round(float(np.diag(base).mean()), 7),
        "common": round(float(common.mean()), 7),
        "best_other": round(float(max(scores[1:])), 7),
        "best_cycle": round(float(max(cycle)), 7),
        "rank": rank,
        "orders": len(orders),
        "wins": int(strict.sum()),
        "rail": int(rails),
        "gate": int(
            not rails and rank == 1 and strict.all() and diag > common.mean() + TOL
        ),
    }


def average(results):
    return [np.mean([r[i] for r in results], axis=0) for i in range(4)]


def measured(data, dest):
    reports, grid, centers, shuffles = [], [], [], []
    for label, idx, r, locked in [
        ("primary", PRIMARY, 30, False),
        ("narrow", PRIMARY, 10, False),
        ("wide", PRIMARY, 60, False),
        ("locked", PRIMARY, 30, True),
        ("short", np.arange(3), 30, False),
        ("clipped", np.arange(4), 30, False),
    ]:
        group = []
        hasrail = False
        for dev, t, z in data:
            tr = idx[1:] if label == "short" and dev == "b19" else idx
            start = early(z, t)
            src = extract(z, start, 150)
            buff = extract(z, start + 3150, 600)
            d, forecast, rails = locate(start, buff, tr)
            late = gather(buff, 600 + d, 120)
            flags = (
                rails
                | (abs(late).max(1) >= 32767)
                | (abs(src).max(1) >= 32767)
                | (abs(extract(z, t, 111)).max(1) >= 32767)
            )
            rail = bool(flags[tr[0] :].any())
            hasrail |= rail
            x, y = frames(src, buff, d, r, locked)
            ev = evaluate(x, y, tr)
            group.append(ev)
            reports.append(dict(mode=label, device=dev, **metrics(*ev[:4], rail)))
            if label in ("primary", "short", "clipped"):
                for j in range(len(t)):
                    centers.append(
                        {
                            "mode": label,
                            "device": dev,
                            "click": j + 1,
                            "used": int(j >= tr[0]),
                            "train": int(j in tr),
                            "rail": int(flags[j]),
                            "delay": 3150 + d[j],
                            "predicted": 3150 + forecast[j],
                            "residual": d[j] - forecast[j],
                        }
                    )
            if label == "primary":
                for order in permutations(tr):
                    e = evaluate(x, y, tr, np.array(order))
                    shuffles.append(
                        dict(
                            device=dev,
                            fit_order="".join(str(j + 1) for j in order),
                            **metrics(*e[:4], rail),
                        )
                    )
            for j in range(len(ev[0])):
                for k in range(len(ev[0])):
                    grid.append(
                        {
                            "mode": label,
                            "device": dev,
                            "target": j + tr[-1] + 2,
                            "donor": k + tr[-1] + 2,
                            "filtered": round(float(ev[0][j, k]), 7),
                            "raw": round(float(ev[1][j, k]), 7),
                            "common": round(float(ev[2][j]), 7),
                        }
                    )
        reports.append(
            dict(mode=label, device="mean", **metrics(*average(group), hasrail))
        )
    table(dest / "real.tsv", reports)
    table(dest / "matrix.tsv", grid)
    table(dest / "centers.tsv", centers)
    table(dest / "training.tsv", shuffles)


if __name__ == "__main__":
    folder, dest = map(Path, sys.argv[1:])
    dest.mkdir(exist_ok=True, parents=True)
    measured(list(read(folder)), dest)
