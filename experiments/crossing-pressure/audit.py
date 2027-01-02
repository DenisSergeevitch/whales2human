"""Stress-test only H-without-D outcomes of T-2863. Keep stdout private."""

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / "dive-risk"), str(EXP.parent / "tools")]
import reissue as parent
import s06
from risk import issue

CLOCK = {
    "119a": 0,
    "119b": 1870.17,
    "061b": 0,
    "061c": 3833.84,
    "078a": 0,
    "078b": 1224.22,
    "078c": 2466.84,
    "090a": 0,
    "090b": 1449.72,
    "091a": 0,
    "091b": 2011.47,
    "133a": 0,
    "133b": 109.28,
}
SHIFTS = [0, -1, 1, -60, 60]
STAYS = EXP / "nose-axis/stays.csv"


def records(root, items):
    parent.check(STAYS, "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82")
    result, repaired = {}, []
    wear = pd.read_csv(parent.DEPLOY, index_col="tag")
    for tag in sorted({i[0] for i in items} | {"sw15_061c"}):
        name = tag + ("prh13.mat" if tag[-4:] in ("133b", "134a") else "prh10.mat")
        m = loadmat(root / "S06" / name, variable_names=["fs", "p"])
        fs, p = m["fs"].item(), m["p"].ravel().astype(float)
        faults = s06.FAULTS.get(tag, [])
        clean = s06.mend(p, fs, faults)
        bad = np.zeros(len(p), bool)
        for a, b in faults:
            bad[max(0, round(a * fs) - round(fs)) : round(b * fs) + round(fs) + 1] = True
        on, off = wear.loc[tag, ["on_whale_s", "off_whale_s"]]
        if tag.endswith("078c"):
            off = 16346
        sec = np.arange(int((len(p) - 1) / fs))
        ix = np.rint(sec * fs).astype(int)
        clock = sec + CLOCK.get(tag[-4:], 0)
        if tag.endswith("091a"):
            clock = clock + (sec > 6432) * 11.23
        valid = (sec >= on) & (sec < off) & ~bad[ix]
        z = np.where(valid, p[ix], np.nan)
        result[tag] = (clock, z)
        for k, lo, v, group, date, panel in items:
            if k == tag:
                assert np.array_equal(v, p[ix[lo : lo + len(v)]])
                repaired.append((k, lo, clean[ix[lo : lo + len(v)]], group, date, panel))
    return result, repaired


def crossings(z, t):
    for c in range(t, t + 10):
        if z[c - 1] < 10 <= z[c]:
            j = c + 1
            while j < t + 10 and z[j] >= 10:
                j += 1
            yield c, j


def residuals(records, tag, t, shift):
    """Residual pressure traces for eligible simultaneous references."""
    clock, z = records[tag]
    span = slice(t - 1, t + 10)
    if tag[-4:] not in CLOCK or not np.isfinite(z[span]).all():
        return
    for other, (times, pressure) in records.items():
        if other == tag or other[:8] != tag[:8] or other[-4:] not in CLOCK:
            continue
        want = clock[span] + shift
        right = times.searchsorted(want).clip(1, len(times) - 1)
        ix = right - (want - times[right - 1] <= times[right] - want)
        if np.max(abs(times[ix] - want)) > 0.5 or not np.all(np.diff(ix) == 1):
            continue
        r = pressure[ix]
        if r[0] < 10 and r.max() < 20:
            yield other, z[span][1:] - np.maximum(0, r[1:] - r[0])


def sensors(root, tag, stays):
    (file,) = (root / "S06").glob(tag + "prh*.mat")
    m = loadmat(file, variable_names=["A", "fs", "p"])
    fs = m["fs"].item()
    a = m["A"].astype(float)
    native = np.arange(len(a)) / fs
    accel = a / np.linalg.norm(a, axis=1, keepdims=True)
    p = s06.mend(m["p"].ravel(), fs, s06.FAULTS.get(tag, []))
    n = min(int(len(p) / fs), s06.END.get(tag, len(p)))
    sec = (np.arange(len(p)) / fs).astype(int)
    mean = (np.bincount(sec, p) / np.bincount(sec))[:n]

    def pitch(end, length=3):
        start = end - length
        if tag.endswith("115b") or (tag.endswith("091a") and start < 6433 < end):
            return np.nan
        for row in stays[stays.tag == tag].itertuples():
            if row.from_s <= start and end <= row.to_s:
                axis = [row.forward_x, row.forward_y, row.forward_z]
                i = native.searchsorted(range(start, end + 1))
                if end > len(accel) / fs or not np.all(np.diff(i) > 0):
                    return np.nan
                value = np.degrees(np.arcsin(np.clip(accel[i[0] : i[-1]] @ axis, -1, 1)))
                return np.max([np.median(part) for part in np.split(value, i[1:-1] - i[0])])
        return np.nan

    return pitch, mean


def overlap(mean, tag, t, calls, on):
    if tag.endswith("133b"):
        return []
    hits = []
    for c in range(t, t + 10):
        if not mean[c - 1] <= 10 < mean[c]:
            continue
        j = c
        while j < len(mean) and 10 < mean[j] < 50:
            j += 1
        if j == len(mean) or mean[j] < 50:
            continue
        s = c - 1
        while s >= 10 and mean[s] < 50 and not (mean[s] <= 10 and mean[s] - mean[s - 10] < 1):
            s -= 1
        if s >= on + 10 and mean[s] <= 10:
            end = calls.TsTo + calls.Duration.fillna(0)
            hits.append(
                (s, bool(((calls.Focal.astype(float) == 0) & (end >= max(on, s - 120)) & (end < s)).any()))
            )
        else:
            hits.append(None)
    return hits


def verdict(tilt, pressure):
    if tilt == 0 or pressure == 0:
        return 0
    return 1 if tilt == pressure == 1 else -1  # -1 unknown


def combine(values):
    return 1 if 1 in values else (-1 if -1 in values else 0)


def inspect(root, calls, items, records, q):
    stays = pd.read_csv(STAYS)
    wear = pd.read_csv(parent.DEPLOY, index_col="tag")
    events = []

    @lru_cache(maxsize=3)
    def device(tag):
        return sensors(root, tag, stays)

    def reference_check(ref, ref_time, offset, length, z):
        # Post hoc. Remove local linear trends before challenging B's rise.
        clock, pressure = records[ref]
        r = int(np.argmin(abs(clock - ref_time)))
        angle = device(ref)[0](r + offset)
        values = pressure[r - 16 : r + 25]
        if len(values) != 41 or not np.isfinite(values).all() or clock[r + 24] - clock[r - 16] > 40.01:
            return angle, np.nan
        high = values[15:-15] - np.convolve(values, np.ones(31) / 31, "valid")
        corrected = z - np.maximum(0, high[1:] - high[0])
        return angle, max(corrected[offset : offset + length])

    for tag, ticks in q[(q.H == 1) & (q.D == 0)].groupby("tag"):
        tilt, mean = device(tag)
        local = calls[calls.Tag == "sw" + tag[-4:]]
        for x in ticks.itertuples():
            t = x.t
            _, lo, part, *_ = next(i for i in items if i[0] == tag and i[1] <= t < i[1] + len(i[2]))
            z = records[tag][1]
            b = next(v[2] + lo for v in issue(part) if v[0] + lo == t)
            end = (local.TsTo - lo) + local.Duration
            recent = local[(t - lo - 61 < end) & (end <= t - lo - 1)]
            assert bool(len(recent)) == x.cue
            exclusive = x.cue and (recent.Focal.astype(float) == 0).all()

            def underway(cut, tilt=tilt, z=z, lo=lo):
                s = int(np.ceil(cut)) - 1
                angle = tilt(s, 1)
                if s - 5 < lo or not np.isfinite([z[s], z[s - 5], angle]).all():
                    return -1
                return int(z[s] - z[s - 5] >= 1 or angle <= -5)

            pre = [underway(recent.TsTo.min() + i) for i in (0, -1, 1)] if x.cue else []
            if x.cue:
                s = int(np.ceil(recent.TsTo.min())) - 1
                print("prior pressure change", tag, t, z[s] - z[s - 5], z[t - 1] - z[t - 6])
            hits = overlap(mean, tag, t, local, wear.loc[tag, "on_whale_s"])
            refs = {d: dict(residuals(records, tag, t, d)) for d in SHIFTS}
            for start, stop in crossings(part, t - lo):
                c, j = start + lo, stop + lo
                angle, before = tilt(c), tilt(c - 30) if c - 33 >= lo else np.nan
                down = int(angle <= -5) if np.isfinite(angle) else -1
                row = {
                    "tag": tag,
                    "t": t,
                    "b": b,
                    "c": c,
                    "cue": x.cue,
                    "exclusive": exclusive,
                    "strict": x.other and x.clear,
                    "tilt": down,
                    "earlier": int(before <= -5) if np.isfinite(before) else -1,
                    "pre": pre,
                    "moving": underway(t),
                    "hits": hits,
                }
                for d, ref in refs.items():
                    residual = min((v[c - t : j - t].max() for v in ref.values()), default=np.nan)
                    pressure = int(residual >= 10) if ref else -1
                    row[f"p{d}"] = pressure
                    row[f"joint{d}"] = verdict(down, pressure)
                    if d == 0:
                        row.update(angle=angle, residual=residual, reference=",".join(ref))
                        for k in ref:
                            print(
                                "reference tilt and detrended peak",
                                tag,
                                t,
                                k,
                                reference_check(k, records[tag][0][t], c - t, j - c, z[t : t + 10]),
                            )
                events.append(row)
    return pd.DataFrame(events)


def sensitivity(x, cue, bins):
    q = parent.scores(parent.predict(x, parent.FEATURES, cue)).dropna(subset=["D"]).copy()
    assert q.joint.notna().all()
    q = q.join(bins, on=["tag", "t"])
    delta = np.log2((1 - q.h1) / (1 - q.h0)) - q.joint
    q["pressure"] = q.joint + delta.where(q.p0 == 0, 0)
    print("pressure failures alone", 1000 * parent.grouped(q, ["pressure"]).mean())
    q["fixed"] = q.joint + delta.where(q.joint0 == 0, 0)
    extra = delta.where(q.joint0 == -1, 0)
    q["low"], q["high"] = q.fixed + extra.clip(upper=0), q.fixed + extra.clip(lower=0)
    scores = 1000 * parent.grouped(q, ["binary", "joint", "fixed", "low", "high"])
    print(cue, "scored", len(q), "positive", q[cue].sum(), "components", scores, scores.mean())
    print(q[q.joint0.notna()].groupby([cue, "joint0"]).size())
    print(
        "drop each positive component",
        [scores.drop(k).mean().round(6).to_list() for k in ("sw15_061", "sw15_078")],
    )
    return q, scores.mean()


def run(root):
    calls, items, *_ = parent.dominica(root, root / "retag.csv")
    q = parent.local_ticks(calls, items)
    print("issued", len(q), q.groupby(["cue", "H", "D"], dropna=False).size())
    assert q.D.count() == 8269 and list(q.dropna().groupby(["cue", "H", "D"]).size()) == [
        7889,
        21,
        100,
        250,
        9,
    ]
    records_by_tag, repaired = records(root, items)
    cols = ["tag", "t", "H", "D"]
    corrected = parent.local_ticks(calls, repaired)
    print(
        "repair symmetric difference",
        len(q[cols].merge(corrected[cols], how="outer", indicator=True).query('_merge != "both"')),
    )
    reduced = parent.local_ticks(calls.drop(index=[50, 127]), items)
    print("changed cue ticks", (reduced.cue != q.cue).sum())
    events = inspect(root, calls, items, records_by_tag, q)
    print(events.round(3).to_string(index=False))
    bins = events.groupby(["tag", "t"])[
        ["tilt", "earlier"] + [f"{name}{shift}" for name in ("p", "joint") for shift in SHIFTS]
    ].agg(lambda a: combine(list(a)))
    summary = (
        events.drop_duplicates(["tag", "t"]).set_index(["tag", "t"])[["cue", "exclusive", "b"]].join(bins)
    )
    print("bin checks", summary.groupby(["cue", "tilt", "p0", "joint0"]).size())
    print(
        "by date", pd.crosstab([summary.index.get_level_values("tag").str[:8], summary.cue], summary.joint0)
    )
    print("strict issued", q.clear.sum(), "strict missing", (q.clear & q.D.isna()).sum())
    print(
        "periods",
        summary.groupby(["cue", "joint0"]).apply(
            lambda r: len(set(zip(r.index.get_level_values("tag"), r.b))), include_groups=False
        ),
    )
    full = sensitivity(q, "cue", bins[["joint0", "p0"]])
    assert abs(full[1].joint - 0.327353) < 1e-6
    strict = sensitivity(q[q.clear], "other", bins[["joint0", "p0"]])
    return events, bins, q, full, strict


if __name__ == "__main__":
    run(Path(sys.argv[1]))
