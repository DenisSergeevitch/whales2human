"""Read only pinned click lists, select disjoint histories, then impose labeled changes."""
import hashlib
from array import array
from collections import defaultdict
from pathlib import Path

import numpy as np

DATA = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
}
DEVELOP = {"sw03_253", "sw18_140", "sw19_241", "sw19_255", "sw19_259", "sw21_215"}
TRANSFER = {"01", "02", "05", "08", "09", "10", "13", "14", "15", "16", "20"}
METHODS = ("grid", "gap", "span", "pair")
KINDS = ("step", "untouched", "mark", "slower", "missing")
POSITIONS = (4, 1, 8, 0)  # 0 denotes scanning marks 1-8


def source(folder, name):
    path = Path(folder) / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DATA[name]:
            raise ValueError("Unexpected input " + name)
    return path


def records(folder, panel):
    if panel == "outside":
        from scipy.io import loadmat
        mat = loadmat(source(folder, "sw17_196a_data.mat"), squeeze_me=True)
        assert len(mat["whale"]) == 27
        for n, dive in enumerate(mat["whale"], 1):
            yield "sw17_196a", f"dive{n:02}", np.asarray(dive["CLclean"], float).reshape(-1)
        return
    rows = defaultdict(lambda: array("d"))
    with source(folder, "clall.txt").open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for line in f:
            _, t, label, _ = line.split()
            if panel == "dev":
                keep = label[1:9] in DATES
            else:
                keep = label[3:5] in YEARS and label != b'"sw16_134ad"' and label[1:9] != b"sw15_078"
            if keep:
                rows[label].append(float(t))
    for key in sorted(rows):
        tag = key[1:-1].decode("ascii")
        yield tag[:8] if panel == "dev" else "20"+tag[2:4], tag, np.asarray(rows.pop(key))


DATES = {d.encode() for d in DEVELOP}
YEARS = {d.encode() for d in TRANSFER}


def windows(raw):
    t = np.unique(raw[np.isfinite(raw)])
    g = np.diff(t)
    h = np.lib.stride_tricks.sliding_window_view(g, 5)
    use = (h.min(1) >= .25) & (h.max(1) <= 2)
    i = np.flatnonzero(use)
    m = np.median(h[i], axis=1)
    candidates = i[(np.abs(h[i] - m[:, None]) <= .15*m[:, None]).all(1)] + 5
    selected = []
    for k in candidates:
        if not selected or k >= selected[-1]+16:
            selected.append(k)
    anchors = np.asarray(selected, int)
    # The descriptive forecast is made on all histories with two observable marks.
    short = anchors[anchors+2 < len(t)]
    natural = g[short[:, None] + np.arange(-5, 2)]
    full = anchors[anchors+10 < len(t)]
    blocks = g[full[:, None] + np.arange(-5, 10)]
    p = np.median(blocks[:, :5], axis=1)[:, None]
    stable = ((blocks[:, 5:] >= .5*p) & (blocks[:, 5:] <= 1.5*p)).all(1)
    counts = [len(raw), len(t), len(candidates), len(anchors), len(short), len(full), int(stable.sum())]
    return counts, blocks, stable, natural


def collect(folder, panel, verbose):
    groups = defaultdict(list)
    for group, label, raw in records(folder, panel):
        chunk = windows(raw)
        if verbose:
            print("view", group, label, *chunk[0])
        groups[group].append(chunk)
    if panel == "dev":
        assert set(groups) == DEVELOP
    elif panel == "transfer":
        assert set(groups) == {"20"+k for k in TRANSFER}
    out = {}
    for group, values in sorted(groups.items()):
        counts, blocks, keep, natural = zip(*values)
        print("counts", group, len(values), *np.sum(counts, axis=0))
        out[group] = (np.vstack(blocks), np.concatenate(keep), np.vstack(natural))
    return out


def change(blocks, j, kind, amount=.25):
    """Operate in gaps. Shifting one mark changes two gaps, shifting the tail changes one."""
    a = j + 4
    added = amount * np.median(blocks[:, a-5:a], axis=1)
    g = blocks.copy()
    if kind == "step":
        g[:, a] += added
    elif kind == "slower":
        g[:, a:] += added[:, None]
    elif kind == "mark":
        g[:, a] += added
        g[:, a+1] -= added
        cross = g[:, a+1] < 0
        if cross.any():
            t = np.cumsum(np.column_stack((np.zeros(cross.sum()), g[cross])), axis=1)
            g[cross] = np.diff(np.sort(t, axis=1), axis=1)
    elif kind == "missing":
        g[:, a] += g[:, a+1]
        g = np.delete(g, a+1, axis=1)
    elif kind != "untouched":
        raise ValueError(kind)
    return g[:, :14]


def costs(g):
    """Rows x four detectors x eight possible onset indices. Low cost is a better match."""
    prior = np.lib.stride_tricks.sliding_window_view(g[:, :12], 5, axis=1)
    period = np.median(prior, axis=2)
    if np.any(period <= 0):
        raise ValueError("A nonpositive period cannot be scored")
    x, y = g[:, 5:13] / period, g[:, 6:14] / period
    phase = np.cumsum(g[:, 5:14], axis=1) / period[:, :1]
    miss = np.abs(phase - np.rint(phase))
    grid = .5 - (miss[:, :-1] + miss[:, 1:])/2
    gap = np.abs(x - 1.25)
    span = np.abs(x + y - 2.25)
    pair = np.maximum(gap, np.abs(y - 1))
    return np.round(np.stack([grid, gap, span, pair], axis=1), 9)


def calibrate(groups):
    blocks = [g[stable] for g, stable, _ in groups.values()]
    w = np.concatenate([np.full(len(g), 1 / (len(g)*len(blocks))) for g in blocks])
    costs0 = costs(np.vstack(blocks))
    cut = []
    for pos in POSITIONS:
        values = costs0[:, :, pos-1] if pos else costs0.min(axis=2)
        order = values.argsort(axis=0)
        rank = (w[order].cumsum(axis=0) >= .05 - 1e-12).argmax(axis=0)
        cut.append(values[order[rank, np.arange(4)], np.arange(4)])
    return np.array(cut)
