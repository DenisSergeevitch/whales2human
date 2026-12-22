"""Second analyst's recount of the score, written from plan.md alone without seeing same_call.py or its output.

  check.py D     D holds the same inputs

Plain on purpose: every window is sliced and averaged.
"""

import json
import sys
from math import floor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

DATES = {
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31", "091": "2015-04-01",
    "097": "2015-04-07", "100": "2015-04-10", "103": "2016-04-12", "106": "2014-04-16", "114": "2014-04-24",
    "115": "2016-04-24", "119": "2014-04-29", "133": "2016-05-12", "134": "2016-05-13",
}  # fmt: skip
MEASURES = ["vertical speed", "nose up", "belly down", "activity", "turn"]
ICI = [f"ICI{k}" for k in range(1, 41)]
BIG_DATE = "2015-03-02"
ROTATIONS, SEED = 5000, 20150302


def load_codas(data):
    table = pd.read_csv(f"{data}/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", low_memory=False)
    assert len(table) == 3933 and table[ICI].notna().all(axis=None)
    table["own"] = (table.Whale.astype(float) == 1) | (table.Focal.astype(float) == 1)
    table["date"] = table.Tag.str[2:5].map(DATES)
    parts = []
    for _, rows in table.groupby("Tag"):
        rows = rows.sort_values("TsTo", kind="stable")  # equal starts keep the order of the file
        rows = rows[~(rows.TsTo.diff().round(6) < 0.010)].copy()  # rounded: a gap of exactly 10 ms is not less than 10 ms
        rows["end"] = rows.TsTo + rows[ICI].sum(axis=1)
        rows["exchange"] = (rows.TsTo.diff() > 60).cumsum()
        rows["opened"] = rows.groupby("exchange").TsTo.transform("min")
        parts.append(rows)
    table = pd.concat(parts)
    assert len(table) == 3933 - 17, "seven equal starts and ten gaps between 0 and 10 ms"
    return table


class Track:
    """The movement record of one tag."""

    def __init__(self, data, tag):
        [path] = Path(data, "S06").glob(f"sw??_{tag[2:]}prh*.mat")
        mat = loadmat(path)
        self.fs = float(mat["fs"].item())
        self.depth, self.pitch, self.roll, head = (mat[k].ravel().astype(float) for k in ("p", "pitch", "roll", "head"))
        force = mat["A"] if mat["A"].shape[1] == 3 else mat["A"].T
        assert force.shape == (self.depth.size, 3)
        width = int(2 * self.fs + 1)  # 21 samples at 10 Hz, 26 at 12.5 Hz
        smooth = np.column_stack([np.convolve(force[:, k], np.ones(width) / width, mode="same") for k in range(3)])
        self.jolt = ((force - smooth) ** 2).sum(axis=1)
        self.nose = np.column_stack([np.cos(self.pitch) * np.cos(head), np.cos(self.pitch) * np.sin(head), np.sin(self.pitch)])
        self.finite = np.isfinite(self.depth + self.pitch + self.roll + head + self.jolt)
        self.last = (np.flatnonzero(self.depth > 5)[-1] + 1) / self.fs

    def cut(self, a, b):
        return slice(floor(a * self.fs), floor(b * self.fs))

    def measures(self, a, b):
        here, before = self.cut(a, b), self.cut(2 * a - b, a)
        sink = np.median(self.depth[self.cut(b - 1, b)]) - np.median(self.depth[self.cut(a, a + 1)])
        belly = np.cos(self.pitch[here]) * np.cos(self.roll[here])
        one, two = self.nose[here].mean(axis=0), self.nose[before].mean(axis=0)
        turn = np.arccos(np.clip(one @ two / np.linalg.norm(one) / np.linalg.norm(two), -1, 1))
        activity = np.log10(self.jolt[here].mean()) / 2
        return np.array([sink / (b - a - 1), np.sin(self.pitch[here]).mean(), belly.mean(), activity, turn])


def forecast(track, codas, u, opened):
    """The 17 numbers known at u and the five outcomes over [u, u + 5); None when any window is incomplete."""
    every = track.cut(u - 10, u + 5)
    if every.start < 0 or u + 5 > track.last or not track.finite[every].all():
        return None
    now, recent, earlier, after = (track.measures(a, b) for a, b in [(u - 3, u), (u - 5, u), (u - 10, u - 5), (u, u + 5)])
    lately = (codas.end > u - 60) & (codas.end <= u)
    # The control can stand before the exchange's first start, where "seconds since" has no logarithm: zero there.
    known = [track.depth[floor(u * track.fs)], (lately & codas.own).sum(), (lately & ~codas.own).sum(), max(u - opened, 0)]
    past = np.concatenate([now[:4], recent, earlier[:4], np.log1p(known)])
    return past, np.append(after[:4] - now[:4], after[4])


def collect(data):
    """Every scored coda in order of (date, start), one tag per date."""
    found = []
    for tag, codas in load_codas(data).groupby("Tag"):
        track = Track(data, tag)
        for _, coda in codas[~codas.own].iterrows():
            after = forecast(track, codas, coda.end, coda.opened)
            before = forecast(track, codas, coda.TsTo - 5, coda.opened)
            if after and before:
                found.append([coda.date, tag, coda.Name, coda.exchange, coda.TsTo, coda[ICI].to_list(), after, before])
    usable = pd.DataFrame(found, columns=["date", "tag", "listener", "exchange", "start", "rhythm", "after", "before"])
    usable = usable[usable.groupby(["tag", "exchange"]).start.transform("size") >= 5]
    count = usable.groupby(["date", "tag"]).size().reset_index(name="n")
    best = count[count.n == count.groupby("date").n.transform("max")]
    assert best.date.is_unique and len(best) == 14, "one clear winner on each of the 14 dates"
    scored = usable[usable.tag.isin(best.tag)].sort_values(["date", "start"]).reset_index(drop=True)
    scored["exchange"] = scored.groupby(["date", "exchange"]).ngroup()
    assert scored.exchange.is_monotonic_increasing and scored.groupby("tag").listener.nunique().eq(1).all()
    counts = (len(scored), *(scored[k].nunique() for k in ("exchange", "date", "listener")), sum(scored.date == BIG_DATE))
    assert counts == (2071, 76, 14, 11, 852), f"the plan announces other counts than {counts}"
    return scored


def leftovers(past, outcome, listener):
    """Own-past forecast learned on the other listeners; the miss in units of their spread, limited to 4."""
    assert past.shape == (len(listener), 17) and outcome.shape == (len(listener), 5)
    result = np.full(outcome.shape, np.nan)
    for who in np.unique(listener):
        held, train = listener == who, listener != who
        weight = np.array([1 / np.sum(listener == other) for other in listener[train]])
        assert np.isclose(weight.sum(), len(np.unique(listener)) - 1)
        centre = np.average(past[train], axis=0, weights=weight)
        scale = np.sqrt(np.average((past[train] - centre) ** 2, axis=0, weights=weight))
        design = np.column_stack([np.ones(len(past)), (past - centre) / scale])
        root = np.sqrt(weight)[:, None]
        penalty = np.eye(18)[1:]  # one extra row per slope, none for the intercept
        slopes = np.linalg.lstsq(np.vstack([root * design[train], penalty]), np.vstack([root * outcome[train], np.zeros((17, 5))]))[0]
        miss = outcome - design @ slopes
        spread = np.sqrt(np.average(miss[train] ** 2, axis=0, weights=weight))
        result[held] = np.clip(miss[held] / spread, -4, 4)
    assert np.isfinite(result).all()
    return result


def remove_drift(values, start, exchange):
    result = values.copy()
    for e in np.unique(exchange):
        rows = exchange == e
        line = np.column_stack([np.ones(rows.sum()), start[rows] - start[rows].mean()])
        result[rows] -= line @ np.linalg.lstsq(line, values[rows])[0]
        assert np.allclose(result[rows].mean(axis=0), 0)
    return result


def pair_weights(rhythm, exchange, listener):
    """Likeness with both exchanges' means removed, over the root of both listeners' coda counts; zero for the same listener."""
    alike = np.array([np.exp(-((rhythm - one) ** 2).sum(axis=1) / 0.02) for one in rhythm])
    assert np.allclose(alike, alike.T) and np.allclose(np.diag(alike), 1)
    for e in np.unique(exchange):
        alike[exchange == e] -= alike[exchange == e].mean(axis=0)
        alike[:, exchange == e] -= alike[:, exchange == e].mean(axis=1, keepdims=True)
    codas = np.array([np.sum(listener == who) for who in listener])
    return np.where(listener[:, None] != listener[None, :], alike / np.sqrt(np.outer(codas, codas)), 0)


def score(weights, values):
    return (values * (weights @ values)).sum(axis=0)


def rotation_test(weights, values, exchange, rng):
    """Real sums, and the z of the real pairing and of every rotation, for all columns of `values` turned together."""
    blocks = [values[exchange == e] for e in np.unique(exchange)]
    real = score(weights, values)
    assert np.allclose(score(weights, np.vstack([np.roll(b, 0, axis=0) for b in blocks])), real)
    spun = np.array([score(weights, np.vstack([np.roll(b, rng.integers(len(b)), axis=0) for b in blocks])) for _ in range(ROTATIONS)])
    centre, spread = spun.mean(axis=0), spun.std(axis=0)
    return real, (real - centre) / spread, (spun - centre) / spread


def p_value(spun, real):
    return (1 + np.sum(spun >= real)) / (1 + len(spun))


def main(data):
    scored = collect(data)
    start, exchange, listener, date = (scored[k].to_numpy() for k in ("start", "exchange", "listener", "date"))
    rhythm = np.array(scored.rhythm.to_list())
    values = remove_drift(np.hstack([leftovers(*map(np.array, zip(*scored[side])), listener) for side in ("after", "before")]), start, exchange)
    rng = np.random.default_rng(SEED)
    real, z, spun = rotation_test(pair_weights(rhythm, exchange, listener), values, exchange, rng)
    lead = int(np.argmax(z[:5]))
    p_after, p_before = (p_value(spun[:, half].max(axis=1), z[half].max()) for half in (slice(5), slice(5, 10)))
    p_excess = [p_value(spun[:, m] - spun[:, m + 5], z[m] - z[m + 5]) for m in range(5)]
    keep = date != BIG_DATE
    _, z_rest, spun_rest = rotation_test(pair_weights(rhythm[keep], exchange[keep], listener[keep]), values[keep], exchange[keep], rng)
    p_rest = p_value(spun_rest[:, lead], z_rest[lead])
    steps = [bool(p_after <= 0.01), bool(p_excess[lead] <= 0.05), bool(p_rest <= 0.05)]
    verdict = "Supported on reused recordings" if all(steps) else "Not supported" if p_after > 0.05 else "Inconclusive"
    per_date = scored.groupby(["date", "tag", "listener"]).agg(codas=("start", "size"), exchanges=("exchange", "nunique"))
    by_measure = {"sum_after": real[:5], "sum_before": real[5:], "z_after": z[:5], "z_before": z[5:], "p_excess": p_excess, "z_after_without_2015_03_02": z_rest[:5]}
    report = {
        "codas": len(scored), **{k + "s": scored[k].nunique() for k in ("exchange", "date", "listener")},
        "per_date": per_date.reset_index().to_dict("records"), **{k: dict(zip(MEASURES, v)) for k, v in by_measure.items()},
        "p_largest_after": p_after, "p_largest_before": p_before, "leading": MEASURES[lead], "codas_without_2015_03_02": int(keep.sum()),
        "p_leading_alone_without_2015_03_02": p_rest, "steps_hold": steps, "verdict": verdict, "rotations": ROTATIONS, "seed": SEED,
    }  # fmt: skip
    print(json.dumps(report, indent=1, default=lambda v: round(float(v), 4)))


if __name__ == "__main__":
    main(sys.argv[1])
