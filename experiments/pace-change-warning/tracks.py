"""Build anonymous directional tracks. No whole-file labels decide eligibility."""
import csv
import datetime as dt
import gzip
import hashlib
import math
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
TABLES = ("https://raw.githubusercontent.com/lemonleks/whales2human/"
          "ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes/")


def inputs(folder):
    """Download only missing files and verify every digest before reading data."""
    folder.mkdir(parents=True, exist_ok=True)
    recorders = []
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if name.endswith(".parquet"):
            recorders.append(name[:-8])
            url = BASE + name
        else:
            url = TABLES + name.replace("inventory-", "recordings/")
        path = folder / name
        if not path.exists():
            with urllib.request.urlopen(url, timeout=180) as response:
                data = response.read()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("download differs: " + name)
            path.write_bytes(data)
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("local input differs: " + name)
    return recorders


def read_clicks(path):
    """Stream in source order. One file may straddle two Parquet batches."""
    fields = "second bearing height loud alike khz x y up whale echo".split()
    last, tail = None, None
    for batch in pq.ParquetFile(path).iter_batches(columns=["recording", *fields]):
        names = batch.column(0).to_numpy(zero_copy_only=False)
        x = np.column_stack([batch.column(i).to_numpy(zero_copy_only=False)
                             for i in range(1, len(fields)+1)]).astype(float)
        ends = np.r_[0, np.flatnonzero(names[:-1] != names[1:]) + 1, len(x)]
        for i, j in zip(ends, ends[1:]):
            if names[i] == last:
                tail = np.vstack((tail, x[i:j]))
            else:
                if last is not None:
                    yield last, tail
                last, tail = names[i], x[i:j]
    if last is not None:
        yield last, tail


def cos(angle):
    return round(math.cos(math.radians(angle)), 12)


@dataclass(eq=False)
class Cone:
    i: int
    u: np.ndarray
    k: int
    x: float
    j: float
    loud: float
    label: int  # only for a post-issue sensitivity check

    @property
    def bearing(self):
        return math.degrees(math.atan2(self.u[1], self.u[0]))

    @property
    def height(self):
        return math.degrees(math.asin(np.clip(self.u[2], -1, 1)))

    def az(self, other):
        return round(abs((self.bearing - other.bearing + 180) % 360 - 180), 10)

    def dot(self, other):
        return round(float(self.u @ other.u), 12)

    def angle(self, other):
        return math.degrees(math.acos(np.clip(self.dot(other), -1, 1)))


def measure(c, centre, index, totals):
    if len(c) < 12:
        totals["short_or_unsteady"] += 1
        return None
    c = c[np.r_[True, np.diff(c[:, 0]) > .12]]
    d = np.diff(c[:, 0])
    p, g = d[:-1], d[1:]
    steady = (p > .35) & (p < 2) & (g > .35) & (g < 2) & (abs(g-p) < .2*g)
    k = int(steady.sum())
    if len(c) < 12 or k < 10:
        totals["short_or_unsteady"] += 1
        return None
    pace = np.median(g[steady])
    ok = (d > .7*pace) & (d < 1.3*pace)
    pairs = ok[1:] & ok[:-1]
    if pairs.sum() < 10:
        totals["few_jitter_pairs"] += 1
        return None
    jitter = 100 * np.median(abs(g-p)[pairs]) / pace
    if not .5 <= jitter < 10:
        totals["outside_jitter_range"] += 1
        return None
    labels = c[(c[:, 9] >= 0) & (c[:, 10] == 0), 9]
    label = next((int(w) for w, n in Counter(labels).items() if 5*n >= 4*len(c)), -1)
    return Cone(index, centre, k, math.log(pace), jitter, np.median(c[:, 3]), label)


def cones(c, totals):
    """Pick dense directions first. Neither the next minute nor its spacing enters."""
    if len(c) < 12:
        return []
    b, h = np.radians(c[:, 1:3]).T
    u = np.column_stack([np.cos(h)*np.cos(b), np.cos(h)*np.sin(b), np.sin(h)])
    found = []
    index = 0
    while len(u) >= 12:
        # Count in chunks to bound memory on busy minutes.
        counts = np.concatenate([(np.round(chunk @ u.T, 12) > cos(3)).sum(axis=1)
                                 for chunk in np.array_split(u, (len(u)+511)//512)])
        seed = counts.argmax()
        if counts[seed] < 12:
            break
        centre = np.median(u[np.round(u @ u[seed], 12) > cos(3)], axis=0)
        centre /= np.linalg.norm(centre)
        dots = np.round(u @ centre, 12)
        v = measure(c[dots > cos(3)], centre, index, totals)
        if v is not None:
            found.append(v)
        keep = dots <= cos(6)
        keep[seed] = False
        u, c = u[keep], c[keep]
        index += 1
    totals["seeds"] += index
    kept = []
    for v in sorted(found, key=lambda z: (-z.k, -z.loud, z.i)):
        if all(v.az(w) > 12 for w in kept):
            kept.append(v)
        else:
            totals["same_bearing"] += 1
    totals["kept"] += len(kept)
    return kept


def minutes(c, length, totals):
    totals["input_clicks"] += len(c)
    c = c[(c[:, 3] > 11.8) & (c[:, 4] > .4) & (c[:, 5] < 4.6)
          & (abs(np.linalg.norm(c[:, 6:9], axis=1)-1) < .12)]
    c = c[np.lexsort((c[:, 2], c[:, 1], c[:, 0]))]
    totals["quality_clicks"] += len(c)
    result = []
    for start in range(0, length - 59, 60):
        i, j = np.searchsorted(c[:, 0], [start+1, start+59])
        totals["guarded_clicks"] += j-i
        result.append(cones(c[i:j], totals))
    totals["minutes"] += len(result)
    return result


def links(left, right):
    edges = [(a, b) for a in left for b in right if a.dot(b) >= cos(6)]
    out = Counter(a for a, b in edges)
    inc = Counter(b for a, b in edges)
    return {a: b for a, b in edges if out[a] == inc[b] == 1}


def apart(a, b):
    return a.az(b) >= 20 and a.dot(b) <= cos(20)


def issue(previous, current, totals):
    history = links(previous, current)
    totals["B_opportunities"] += len(current)
    totals["no_past_link"] += len(current)-len(history)
    for p, q in history.items():
        donors = [(a, z) for a, z in history.items() if apart(p, a) and apart(q, z)]
        if not donors:
            totals["no_partner"] += 1
            continue
        a, z = max(donors, key=lambda pair: (min(pair[0].k, pair[1].k),
                                              pair[1].loud, -pair[1].i))
        totals["issued"] += 1
        past = dict(ai=z.i, bi=q.i, a0=a.x, a1=z.x, b0=p.x, b1=q.x,
                    jb0=p.j, jb1=q.j, ja1=z.j, kb0=p.k, kb1=q.k, ka1=z.k,
                    lb1=q.loud, la1=z.loud, height=q.height, step=p.angle(q),
                    n=len(current), angle=q.angle(z))
        yield a, z, p, q, past


def observations(windows, totals):
    for t in range(1, len(windows)-1):
        issued = list(issue(windows[t-1], windows[t], totals))
        if not issued:
            continue
        # Only after issue, look up the outcome, forward control and label agreement.
        f, g, h = [links(windows[j], windows[j+1]) if j+1 < len(windows) else {}
                   for j in range(t, t+3)]
        for a, z, p, q, past in issued:
            r = f.get(q)
            later = g.get(r)
            after = g.get(f.get(z))
            last = h.get(after)
            status = "scored" if r else "missing"
            totals[status] += 1
            good = (r is not None and a.label == z.label >= 0 and
                    p.label == q.label == r.label >= 0 and p.label != a.label)
            yield dict(t=t, **past, status=status, agree=int(good),
                       b2=r and r.x, b3=later and later.x,
                       a2=after and after.x, a3=last and last.x, ja3=last and last.j)


def extract(folder):
    recorders = inputs(folder)
    with (folder / "days.csv").open(encoding="utf-8") as f:
        days = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(f)}
    rows, counts = [], []
    for rec in recorders:
        totals = Counter()
        with gzip.open(folder / f"inventory-{rec}.csv.gz", "rt", encoding="utf-8") as f:
            records = list(csv.DictReader(f))
        lengths = {r["recording"]: int(r["seconds"]) for r in records}
        expected = {r["recording"]: int(r["clicks"]) for r in records}
        totals["files"] = len(lengths)
        wanted = {}
        for key, secs in lengths.items():
            stamp = dt.datetime.strptime(key, "%Y%m%dT%H%M%SZ")
            if ((rec == "BLE2018-384" and key[:8] >= "20191028") or
                    (rec == "BLE2019-705" and key[:8] < "20191028")):
                totals["second_view_cut"] += 1
            elif (stamp + dt.timedelta(seconds=secs, microseconds=-1)).date() != stamp.date():
                totals["cross_midnight"] += 1
            else:
                wanted[key] = stamp
                totals["scheduled_minutes"] += secs // 60
                totals["decision_minutes"] += max(0, secs // 60 - 2)
        site = "BLE" if rec.startswith("BLE") else "NEC"
        seen = set()
        for key, data in read_clicks(folder / (rec + ".parquet")):
            if key in seen or len(data) != expected.get(key):
                raise ValueError(f"recording or count mismatch {rec} {key}")
            seen.add(key)
            if key not in wanted:
                continue
            windows = minutes(data, lengths[key], totals)
            for row in observations(windows, totals):
                rows.append(dict(site=site, recorder=rec, recording=key,
                                 day=wanted[key].date().isoformat(),
                                 sperm=int(days.get((rec, key[:8])) == "sperm"), **row))
        if any(expected[key] for key in wanted.keys() - seen):
            raise ValueError("a recording with detections is absent")
        totals["no_detections"] = len(wanted.keys() - seen)
        assert totals["B_opportunities"] == totals["no_past_link"] + totals["no_partner"] + totals["issued"]
        assert totals["issued"] == totals["scored"] + totals["missing"]
        counts.append(dict(recorder=rec, **totals))
        print(rec, totals["scored"], "scored of", totals["issued"], "issued", flush=True)
    return rows, counts
