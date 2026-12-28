"""Count run eligibility under four policies. Cache the two public periods outside Git."""
from collections import Counter, defaultdict
import csv
from datetime import date
import hashlib
import io
from pathlib import Path
import sys
import urllib.request

import h5py
import numpy as np
from scipy.io import loadmat


FILES = {
    1: (206690, "6e110349f0a0ce8eca73e4308e66727e64bc61897ef103efc47e24e39901d103",
        206689, 3920562979, "baa922d0a2e4a2f7c0047c0819b048bd616569119664a9595ee8e3cf0985810a"),
    2: (206691, "e3ad2577a39c042d3c12631f96d3029937bd0582cdc97acac6064afd6ce8b4ac",
        206688, 5373364323, "0b924a4d4e5eb0cc1315e0750e29dd619952f96d9578b4dd22a9630d85ab995e"),
}


class DataRange(io.RawIOBase):
    """Serve small verified HTTP ranges to h5py without downloading a TPWS file."""

    def __init__(self, file_id, length):
        self.url = "https://dataverse.no/api/access/datafile/" + str(file_id)
        self.length = length
        self.off = 0
        self.blocks = []
        self.total = 0

    def tell(self):
        return self.off

    def seek(self, offset, whence=0):
        self.off = (0, self.off, self.length)[whence] + offset
        return self.off

    def readinto(self, buffer):
        pos = self.off
        n = min(len(buffer), self.length - pos)
        if n <= 0:
            return 0
        for start, block in reversed(self.blocks):
            if start <= pos and pos + n <= start + len(block):
                buffer[:n] = block[pos - start:pos - start + n]
                self.off += n
                return n
        k = min(max(n, 32768), self.length - pos)
        self.total += k
        if self.total > 24_000_000 or len(self.blocks) > 32:
            raise OSError("read cap exceeded")
        end = pos + k - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={pos}-{end}"})
        with urllib.request.urlopen(req, timeout=40) as response:
            expected = f"bytes {pos}-{end}/{self.length}"
            if response.status != 206 or response.headers.get("Content-Range") != expected:
                raise OSError(f"Unexpected byte range for {expected}")
            blob = response.read(k)
            if len(blob) != k:
                raise OSError("incomplete response")
        self.blocks.append((pos, blob))
        buffer[:n] = blob[:n]
        self.off += n
        return n


def get_mtt(id_, length):
    stream = DataRange(id_, length)
    with h5py.File(stream, "r") as f:
        t = f["MTT"]
        blocks = [t.id.get_chunk_info(i) for i in range(t.id.get_num_chunks())]
        ranges = []
        for meta in sorted(blocks, key=lambda x: x.byte_offset):
            start, end = meta.byte_offset, meta.byte_offset + meta.size
            if ranges and start - ranges[-1][1] < 32768:
                ranges[-1][1] = end
            else:
                ranges.append([start, end])
        for start, end in ranges:
            start, end = max(0, start-1024), min(length, end+1024)
            stream.seek(start)
            stream.readinto(bytearray(end-start))
        detector = t[...].ravel()
    return detector.astype("<f8").tobytes()


def cached(path, digest, get):
    data = path.read_bytes() if path.exists() else get()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Digest mismatch: " + path.name)
    if not path.exists():
        path.write_bytes(data)
    return data


def inputs(root, period):
    ann, a_sha, tpws, size, t_sha = FILES[period]

    def get_labels():
        url = "https://dataverse.no/api/access/datafile/" + str(ann)
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.read(500_000)

    a = cached(root / f"annot{period:02}.mat", a_sha, get_labels)
    t = cached(root / f"raw{period:02}.f64", t_sha, lambda: get_mtt(tpws, size))
    return np.frombuffer(t, "<f8"), loadmat(io.BytesIO(a))[f"ADRIA_JD_{period:02}_annot"]


def verify_join(raw, ann, period):
    order = np.argsort(raw)
    t = raw[order]
    if not (np.isfinite(t).all() and np.all(np.diff(t) > 0)
            and np.isfinite(ann).all() and set(ann[:, 1]) == {1, 3}):
        raise ValueError("invalid times or codes")
    ts, freq = np.unique(ann[:, 0], return_counts=True)
    if freq.max() > 2 or np.intersect1d(t, ts+1).size:
        raise ValueError("unexpected multiplicity or shifted match")
    ix = np.searchsorted(t, ann[:, 0])
    np.testing.assert_array_equal(t[ix], ann[:, 0])
    # With multiplicity <=2, sums identify singleton (1,3), mixed (4) and 3+3 (6).
    y = np.zeros(t.size, dtype=np.uint8)
    np.add.at(y, ix, ann[:, 1].astype(int))
    n1, n3, both, twice = [int((y == c).sum()) for c in [1, 3, 4, 6]]
    counts = [len(t), len(ann), len(ts), n1, n3, both, twice]
    expected = {1: [1396087, 51540, 51498, 6388, 45068, 42, 0],
                2: [1908268, 36665, 36422, 11915, 24264, 98, 145]}
    if counts != expected[period]:
        raise ValueError("event checks failed")
    print(period, "MTT rows times single-1 single-3 both double-3", *counts)
    return t, order, y, np.array([n1, n3+twice, n1+n3])


def classify(n, one, three):
    required = np.maximum(3, (4*n + 4)//5)
    return np.where((one >= required) & (three == 0), 1,
                    np.where((three >= required) & (one == 0), 3, 0))


def recount(t, ann, gap, runs):
    # Independently reconstruct every run touching a repeated timestamp,
    # even those too short for the denominator. No vectorized boundary indices.
    marks = defaultdict(list)
    for stamp, code in ann:
        marks[stamp].append(int(code))
    checked = {}
    for stamp, codes in marks.items():
        if len(codes) < 2:
            continue
        i = int(t.searchsorted(stamp))
        j = i+1
        while i and (t[i]-t[i-1])*86400 <= gap:
            i -= 1
        if i in checked:
            continue
        while j < len(t) and (t[j]-t[j-1])*86400 <= gap:
            j += 1
        if j-i < 3:
            if i in runs:
                raise ValueError("short run counted")
            continue
        votes = [Counter() for _ in range(4)]
        for time in t[i:j]:
            v = marks.get(time, ())
            if len(v) == 1:
                for counter in votes:
                    counter.update(v)
            elif len(v) == 2:
                if v[0] == v[1]:
                    for k in [0, 2, 3]:
                        votes[k][v[0]] += 1
                else:
                    votes[2][1] += 1
                    votes[3][3] += 1
        choices = []
        for counter in votes:
            votes_cast = sum(counter.values())
            eligible = len(counter) == 1 and votes_cast >= 3 and votes_cast/(j-i) >= .8
            choices.append(next(iter(counter)) if eligible else 0)
        if runs.get(i) != (j, *choices):
            raise ValueError("independent run check")
        checked[i] = len(set(choices)) > 1
    if sum(checked.values()) != sum(len(set(row[1:])) > 1 for row in runs.values()):
        raise ValueError("change outside checked runs")
    return len(checked)


def day(d):
    return date.fromordinal(int(d)-366).isoformat()


def fraction(k, n):
    return f"{k/n:.7f}" if n else "NA"


def panel(root, period, t, y, ann, gap):
    # Link days whenever a run crosses midnight, even if it is ineligible.
    split = np.diff(t)*86400 > gap
    days = np.floor(t).astype(int)
    date_start = np.r_[0, np.flatnonzero(np.diff(days))+1]
    group_start = np.r_[0, np.flatnonzero(np.diff(days).astype(bool) & split)+1]
    groups = days[group_start[np.searchsorted(group_start, date_start, side="right")-1]]
    starts = np.r_[0, np.flatnonzero(split)+1]
    stops = np.r_[starts[1:], len(t)]
    n = stops-starts
    one, three, conflict, duplicate = [np.add.reduceat(y == k, starts) for k in (1, 3, 4, 6)]
    has = (one+three+conflict+duplicate) > 0
    keep = (n >= 3) & has
    print("period", period, "all short long-unlabelled denominator",
          len(n), (n < 3).sum(), ((n >= 3) & ~has).sum(), keep.sum())
    for label, marks, c in (("double-3", duplicate, 6), ("both", conflict, 4)):
        print(label, "all runs, eligible-length runs, event days", (marks > 0).sum(),
              ((marks > 0) & keep).sum(), len(set(days[y == c])))
    decisions = np.column_stack([
        classify(n, one, three + duplicate),
        classify(n, one, three),
        classify(n, one + conflict, three + duplicate),
        classify(n, one, three + duplicate + conflict)])[keep]
    a, b = starts[keep], stops[keep]
    source = {i: (j, *r) for i, j, r in zip(a, b, decisions)}
    print("independent checked long runs touching repeats", recount(t, ann, gap, source))
    changed = (decisions != decisions[:, :1]).any(axis=1)
    stable = np.where(changed, 0, decisions[:, 0])
    first = days[a]
    group = dict(zip(days[date_start], groups))
    if gap == 1.5:
        with (root/f"runs{period:02}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow("start stop day group main strict as1 as3 stable".split())
            for i, j, r, s, d in zip(a, b, decisions, stable, first):
                w.writerow([i, j, day(d), day(group[d]), *r, s])
    event_days = [Counter(days[y == c]) for c in (6, 4)]
    by_day = []
    for d, g in group.items():
        select = first == d
        by_day.append([period, day(d), day(g), int(select.sum()), int(changed[select].sum()),
                       *(int((stable[select] == k).sum()) for k in (1, 3)),
                       *(v[d] for v in event_days)])
    return decisions, by_day


def report(label, choices):
    changed = (choices != choices[:, :1]).any(axis=1)
    print(label, "changed / runs", changed.sum(), len(changed), fraction(changed.sum(), len(changed)),
          "stable-1 stable-3", *[(choices == code).all(axis=1).sum() for code in (1, 3)])
    print("opposite labels under as1 and as3", ((choices[:, 2] == 1) & (choices[:, 3] == 3)).sum())
    for name, policy in zip(["main", "strict", "as1", "as3"], choices.T):
        print(name, "outcomes 0 1 3", *[(policy == c).sum() for c in (0, 1, 3)],
              "changes", *(f"{i}>{j}={v}" for (i, j), v in
                            sorted(Counter(zip(choices[:, 0], policy)).items()) if i != j))


def by_day(root, daily, gap):
    held = defaultdict(lambda: [0, 0])
    for period, _, group, n, k, *_ in daily:
        held[period, group][0] += n
        held[period, group][1] += k
    total, changed = map(sum, zip(*held.values()))
    with (root/f"days-{gap}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow("period day group runs changed stable1 stable3 double3 conflicts fraction omit_n omit_k omit_fraction".split())
        for row in daily:
            period, _, group, n, k, *_ = row
            nn, kk = held[period, group]
            w.writerow(row + [fraction(k, n), total-nn, changed-kk, fraction(changed-kk, total-nn)])
    rates = [(changed-k)/(total-n) for n, k in held.values() if total > n]
    print("days, supported, affected, linked groups, leave-group-out min max",
          len(daily), sum(r[3] > 0 for r in daily), sum(r[4] > 0 for r in daily), len(held),
          f"{min(rates):.7f} {max(rates):.7f}" if rates else "NA")
    if gap == 1.5:
        print("period first-day group n changes fraction stable-1 stable-3 "
              "event-day double-3 conflicts omit-n omit-changes omit-fraction")
        for row in daily:
            period, d, group, n, k, *tail = row
            if n or sum(tail):
                nn, kk = held[period, group]
                print(period, d, group, n, k, fraction(k, n), *tail,
                      total-nn, changed-kk, fraction(changed-kk, total-nn))


def main(root):
    root.mkdir(parents=True, exist_ok=True)
    data, checks = {}, []
    for period in FILES:
        raw, ann = inputs(root, period)
        t, order, y, counts = verify_join(raw, ann, period)
        data[period] = t, y, ann
        checks.append(counts)
        for name, x in zip(["mtt", "rows", "labels"], [t, order, y]):
            np.save(root / f"{name}{period:02}.npy", x, allow_pickle=False)
    np.testing.assert_array_equal(np.sum(checks, axis=0), [18303, 69477, 87635])
    for gap in [1.5, 0.5, 3.0]:
        print("gap seconds", gap)
        panels, daily = [], []
        for period in FILES:
            choices, rows = panel(root, period, *data[period], gap)
            panels.append(choices)
            daily.extend(rows)
            report(period, choices)
        report("pooled", np.vstack(panels))
        by_day(root, daily, gap)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
