#!/usr/bin/env python3
"""Find codas in the click tables of T-2986, forwards and on the same clicks in reversed time.

  codas.py FOLDER NAME ... [--jobs N] [--keep]

For each deployment it downloads the table of clicks into FOLDER, checks it, looks for codas and writes
NAME-codas.csv, and NAME.npz with the clicks of the recordings that hold one. Then it removes the table (not with --keep).
A coda here is 5 to 14 clicks from one direction, evenly spaced and slowing at the end, with quiet on both sides.
Every number of the rule stands in RULE and in plan.md. Reversed time keeps the number, directions, echoes and levels
of the clicks, but a coda that slows down at its end then speeds up: what is found there is chance.
"""
import argparse, csv, gzip, hashlib, io, os, pathlib, sys, urllib.request
from multiprocessing import Pool
import numpy as np

RULE = dict(
    step_deg=6.0,                 # the next click lies at most this far from the mean direction of the run so far
    step_db=8.0,                  # and differs at most this much in level from the click before
    gap=(0.05, 0.45),             # seconds from one click to the next
    first_gap=(0.06, 0.24),
    ratio=(0.75, 1.8),            # each gap divided by the gap before it
    clicks=(5, 14),
    even=0.13,                    # SD / mean of the even part: the gaps without the last two, but at least three
    body=(0.075, 0.190),          # median of the even part, seconds
    last=(1.2, 3.2),              # last gap divided by that median. It is the longest gap of the run
    last_step=1.05,               # and at least this many times the gap before it
    spread_deg=3.0,               # no click further from the mean direction
    spread_db=4.0,                # SD of the levels
    echoes=0.35,                  # share of clicks marked as a likely echo stays below this
    quiet=(0.30, 0.50),           # seconds before and after without a like click
    loud=((8, 14.0), (7, 16.0), (5, 20.0)),  # median level over the background, dB: 14 for 8 clicks or more, 16 for 7, 20 for 5 or 6
    others=(3.0, 8, 16),          # like clicks within 3 s on either side: at most 8, or 16 if the median level is 20 dB or more
)                                 # a like click: within step_deg of the mean direction, at most 8 dB fainter than the median level
FIT = 70                          # share of loud clicks that fit the array, %, below which the authors distrust directions
FIRST = {"BLE2019-705": "20191115"}  # first day used: the days before it lie within two days of the development deployment
HERE = pathlib.Path(__file__).parent
COLUMNS = "recorder recording way second clicks bearing height loud low echoes whale spread_deg spread_db others body_ms last gaps_ms".split()
CLICKS = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
TABLES = "https://raw.githubusercontent.com/lemonleks/whales2human/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes/"


def unit(bearing, height):
    b, h = np.radians(bearing), np.radians(height)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], 1)


def shape(gaps):
    """Median of the even part and last gap over it, or None if the rhythm does not fit."""
    R = RULE; even = gaps[: max(3, len(gaps) - 2)]; body = np.median(even); r = gaps[1:] / gaps[:-1]
    if even.std() / even.mean() > R["even"] or not R["body"][0] <= body <= R["body"][1]: return None
    if r.min() < R["ratio"][0] or r.max() > R["ratio"][1] or gaps[-1] < gaps.max() or gaps[-1] < R["last_step"] * gaps[-2]: return None
    return (body, gaps[-1] / body) if R["last"][0] <= gaps[-1] / body <= R["last"][1] else None


def search(t, u, level, echo):
    """All runs that fit. No click is used twice, longer runs first, then the more even in level."""
    R = RULE; near = np.cos(np.radians(R["step_deg"])); tight = np.cos(np.radians(R["spread_deg"])); found = []; faint = min(b for _, b in R["loud"]) - 8
    lo, hi = np.searchsorted(t, t + R["gap"][0]), np.searchsorted(t, t + R["gap"][1], "right")
    lo1, hi1 = np.searchsorted(t, t + R["first_gap"][0]), np.searchsorted(t, t + R["first_gap"][1], "right")
    for i in np.flatnonzero(level >= faint):
        for j in range(lo1[i], hi1[i]):
            if u[i] @ u[j] < near or abs(level[j] - level[i]) > R["step_db"]: continue
            run = [i, j]; m = u[i] + u[j]; g = t[j] - t[i]
            while len(run) <= R["clicks"][1]:
                k = run[-1]; c = np.arange(lo[k], hi[k])
                if not len(c): break
                a = u[c] @ (m / np.linalg.norm(m)); d = t[c] - t[k]; s = np.abs(level[c] - level[k])
                ok = (a >= near) & (s <= R["step_db"]) & (d >= R["ratio"][0] * g) & (d <= R["ratio"][1] * g)
                if not ok.any(): break
                cost = np.degrees(np.arccos(np.clip(a, -1, 1))) / 3 + s / 6 + np.abs(np.log(d / g)) / 0.2; cost[~ok] = np.inf
                b = int(c[np.argmin(cost)]); g = t[b] - t[k]; run.append(b); m = m + u[b]
            if not R["clicks"][0] <= len(run) <= R["clicks"][1]: continue
            run = np.array(run); mid = np.median(level[run])
            if not any(len(run) >= a and mid >= b for a, b in R["loud"]): continue
            m = m / np.linalg.norm(m)
            if shape(np.diff(t[run])) is None or (u[run] @ m).min() < tight or level[run].std() > R["spread_db"] or echo[run].mean() >= R["echoes"]: continue
            if t[run[0]] - t[0] < R["quiet"][0] or t[-1] - t[run[-1]] < R["quiet"][1]: continue
            p, q = np.searchsorted(t, t[run[0]] - R["quiet"][0]), np.searchsorted(t, t[run[-1]] + R["quiet"][1], "right")
            side = np.r_[np.arange(p, run[0]), np.arange(run[-1] + 1, q)]
            if ((u[side] @ m >= near) & (level[side] >= mid - 8)).any(): continue
            found.append((len(run), -level[run].std(), tuple(run)))
    out, used = [], set()
    for _, _, run in sorted(found, reverse=True):
        if used.isdisjoint(run): used.update(run); out.append(np.array(run))
    return sorted(out, key=lambda r: r[0])


def one(job):
    name, t, bearing, height, level, echo, whale, low = job; rows = []; u = unit(bearing, height); wait, few, many = RULE["others"]
    for way in ("forward", "reversed"):
        order = np.arange(len(t)) if way == "forward" else np.argsort(-t, kind="stable"); T = t if way == "forward" else t[-1] - t[order]
        runs = search(T, u[order], level[order], echo[order]); member = np.zeros(len(t), bool)
        for run in runs: member[order[run]] = True
        for run in runs:
            k = order[run]; m = u[k].sum(0); m /= np.linalg.norm(m); gaps = np.diff(T[run]); body, last = shape(gaps); mid = np.median(level[k])
            like = (u @ m >= np.cos(np.radians(RULE["step_deg"]))) & (level >= mid - 8) & ~member; others = int((like & (t >= t[k].min() - wait) & (t <= t[k].max() + wait)).sum())
            if others > (many if mid >= 20 else few): continue
            rows.append([name, way, f"{t[k].min():.3f}", len(k), f"{np.degrees(np.arctan2(m[1], m[0])):.1f}", f"{np.degrees(np.arcsin(m[2])):.1f}", f"{mid:.1f}", f"{np.median(low[k]):.2f}", f"{echo[k].mean():.2f}",
                         np.bincount(whale[k] + 1).argmax() - 1, f"{np.degrees(np.arccos(np.clip(u[k] @ m, -1, 1))).max():.1f}", f"{level[k].std():.1f}", others, f"{body * 1000:.0f}", f"{last:.2f}", " ".join(f"{x * 1000:.0f}" for x in gaps)])
    return rows


def fetch(url, digest):
    with urllib.request.urlopen(url) as r: data = r.read()
    if hashlib.sha256(data).hexdigest() != digest: sys.exit(f"checksum differs: {url}")
    return data


def pins(): return {r["file"]: r["sha256"] for r in csv.DictReader(open(HERE / "inputs.csv"))}


def recordings(path, name):
    """Clicks of the recordings we use: the array fits, the day is not one of other animals, not before FIRST."""
    import duckdb
    pin = pins(); table = lambda f: csv.DictReader(io.StringIO(f.decode()))
    fit = {r["recording"] for r in table(gzip.decompress(fetch(TABLES + f"recordings/{name}.csv.gz", pin[f"recordings/{name}.csv.gz"]))) if r["fit"] and float(r["fit"]) >= FIT}
    other = {r["day"] for r in table(fetch(TABLES + "days.csv", pin["days.csv"])) if r["recorder"] == name and r["kind"] == "other"}
    d = duckdb.sql(f"select recording, second::double as second, bearing, height, loud, echo, whale::int as whale, low from '{path}' where recording >= '{FIRST.get(name, '0')}' order by recording, second").fetchnumpy()
    r = d["recording"]; cut = np.r_[0, np.flatnonzero(r[1:] != r[:-1]) + 1, len(r)]
    return [(str(r[a]), *(np.asarray(d[k][a:z]) for k in ("second", "bearing", "height", "loud", "echo", "whale", "low"))) for a, z in zip(cut[:-1], cut[1:]) if str(r[a]) in fit and str(r[a])[:8] not in other]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=pathlib.Path); p.add_argument("name", nargs="+"); p.add_argument("--jobs", type=int, default=6); p.add_argument("--keep", action="store_true")
    a = p.parse_args(); a.folder.mkdir(parents=True, exist_ok=True)
    for name in a.name:
        path = a.folder / f"{name}.parquet"
        if not path.exists(): path.write_bytes(fetch(CLICKS + path.name, pins()[path.name]))
        elif hashlib.sha256(path.read_bytes()).hexdigest() != pins()[path.name]: sys.exit(f"checksum differs: {path}")
        jobs = recordings(path, name)
        with Pool(a.jobs) as pool: rows = [[name] + r for x in pool.imap(one, jobs, chunksize=4) for r in x]
        with open(a.folder / f"{name}-codas.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(COLUMNS); w.writerows(rows)
        hold = {r[1] for r in rows if r[2] == "forward"}; keep = [j for j in jobs if j[0] in hold]
        np.savez_compressed(a.folder / f"{name}.npz", names=np.array([j[0] for j in keep]), **{f"{k}_{i}": v for i, j in enumerate(keep) for k, v in zip("second bearing height loud echo whale".split(), j[1:7])})
        if not a.keep: os.remove(path)
        way = lambda v: [r for r in rows if r[2] == v]; print(f"{name:12s} {len(jobs):5d} recordings, codas forwards {len(way('forward')):4d}, in reversed time {len(way('reversed')):3d}, days {len({r[1][:8] for r in way('forward')})}", flush=True)


if __name__ == "__main__": main()
