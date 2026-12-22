"""T-1096. Exhaustive adjacent PCM copy audit in the 27 S04 FLACs."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

LAGS = (64, 128, 256, 512, 1024, 2048, 4096)
MIN, MAX = -32768, 32767


def interior(v):
    return v.min() > MIN and v.max() < MAX


def scan(x, lag, raw=None):
    """A run of m equalities separated by lag yields m-lag+1 candidate boundaries."""
    same = np.equal(x[lag:], x[:-lag])
    changes = np.flatnonzero(same[1:] != same[:-1])+1
    edges = np.r_[0 if same[0] else [], changes, len(same) if same[-1] else []].astype(int)
    assert len(edges)%2 == 0
    pairs = edges.reshape(-1, 2)
    hits, counts = [], Counter(boundaries=len(x)-2*lag+1)
    for start, stop in pairs[pairs[:, 1]-pairs[:, 0] >= lag]:
        for b in range(start+lag, stop+1):
            left, right = x[b-lag:b], x[b:b+lag]
            if left.tobytes() != right.tobytes():
                raise AssertionError("Inconsistent direct comparison")
            counts["raw"] += 1
            diversity = len(np.unique(left))
            if raw is not None:
                raw.append((b, lag, diversity))
            if not interior(left) or not interior(right):
                counts["rail"] += 1
            elif diversity < 16:
                counts["low"] += 1
            else:
                hits.append(b)
    counts["eligible"] = len(hits)
    return hits, counts


def injection(x, lag):
    """Nearest jointly safe boundary. Equal distances go to earlier samples."""
    mid = len(x)//2
    for delta in range(len(x)//2):
        for b in dict.fromkeys((mid-delta, mid+delta+len(x)%2)):
            if not lag < b < len(x)-lag:
                continue
            u, v = x[b-lag:b], x[b:b+lag]
            if not interior(u) or not interior(v):
                continue
            mixed = v.astype(np.int32)+np.rint(u.astype(float)/2).astype(np.int32)
            if interior(mixed) and len(np.unique(u)) >= 16:
                return b, mixed.astype(np.int16)
    raise RuntimeError("No jointly safe control location")


def challenge(x, lag):
    b, mixed = injection(x, lag)
    duplicate = np.concatenate((x[:b], x[b-lag:b], x[b:]))
    found = b in scan(duplicate, lag)[0]
    del duplicate
    echo = x.copy()
    echo[b:b+lag] = mixed
    alarm = b in scan(echo, lag)[0]
    return b, found, alarm


def summarize(rows):
    totals = Counter()
    for counts in rows:
        totals.update(counts)
    return tuple(int(totals[k]) for k in ("boundaries", "raw", "rail", "low", "eligible",
                                           "control", "echo"))


def inspect(name, root, pin, raw):
    import xlrd

    f = root/(name+".xls")
    inputs = pin.with_name("inputs.sha256")
    hashes = {Path(path).name:digest for digest, path in
              (line.split() for line in inputs.read_text().splitlines()) if path.startswith("S04/")}
    if sha256(f.read_bytes()).hexdigest() != hashes[f.name]:
        raise ValueError("Expected pinned S04 worksheet")
    sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
    marks = sorted(round(t*60000) for i in range(1, sheet.nrows)
                   for t in sheet.row_values(i)[4:] if t != "")
    intervals = []
    for b, lag, distinct in sorted(raw, key=lambda e: e[0]-e[1]):
        lo, hi = b-lag, b+lag
        if not intervals or intervals[-1][1] <= lo:
            intervals.append([lo, hi, []])
        intervals[-1][1] = max(intervals[-1][1], hi)
        intervals[-1][2].append((b, lag, distinct))
    for start, end, hits in intervals:
        visible = [m for m in marks if start <= m < end]
        second, paired = set(), set()
        for b, lag, k in hits:
            for m in visible:
                if b <= m < b+lag:
                    second.add(m)
                    if any(abs(other-(m-lag)) <= 60 for other in marks):
                        paired.add(m)
        print("run", name, start, end, "distinct in left", sorted({k for b, lag, k in hits}),
              "lag counts", dict(sorted(Counter(lag for b, lag, k in hits).items())),
              "marks in span, second, paired", len(visible), len(second), len(paired))
    return len(intervals)


def main(root, pin):
    entries = [line.split() for line in pin.read_text().splitlines()]
    assert len(entries) == len({name for _, name in entries}) == 27
    records = defaultdict(list)
    print("lag order", *LAGS)
    print("summary columns: geometrical boundaries, raw exact, rail, low diversity, eligible, insertions found, echo alarms")
    groups = Counter()
    for digest, filename in sorted(entries, key=lambda t: t[1]):
        path = root/Path(filename).name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Wrong S04 release: "+filename)
        with sf.SoundFile(path) as stream:
            if (stream.format, stream.subtype, stream.samplerate, stream.channels) != ("FLAC", "PCM_16", 60000, 1):
                raise ValueError("Requires original S04 mono 60 kHz FLAC at 16 bits")
            wave = stream.read(dtype="int16")
            assert len(wave) == len(stream)
        centers, raw = [], []
        for lag in LAGS:
            hits, counts = scan(wave, lag, raw)
            b, found, alarm = challenge(wave, lag)
            centers.append(b)
            counts.update(control=int(found), echo=int(alarm))
            records[path.stem].append(counts)
            if hits or not found or alarm:
                print("requires review", path.stem, lag, hits, b, found, alarm)
        n = len({b for b, _, _ in raw})
        runs = inspect(path.stem, root, pin, raw) if raw else 0
        groups.update(frames=len(wave), distinct_boundaries=len(wave)-2*min(LAGS)+1, raw_boundaries=n, runs=runs)
        print("raw by lag", path.stem, *(v["raw"] for v in records[path.stem]), "distinct", n)
        print("file", path.stem, "samples", len(wave), "summary", *summarize(records[path.stem]),
              "boundaries of interventions", *centers, flush=True)
    print("distinct", dict(groups))
    for label in ("sw140a", "sw140b", "sw143a", "sw140", "sw143", "sw"):
        data = [rows for key, rows in records.items() if key.startswith(label)]
        if not data:
            continue
        print("group", label, len(data), "files")
        for lag, items in zip(LAGS, zip(*data)):
            print(lag, *summarize(items))
        print("total", *summarize(v for rows in data for v in rows))
        if len(data) >= 2:
            drop = [summarize(v for i, rows in enumerate(data) if i != j for v in rows)
                    for j in range(len(data))]
            print("omit one file min/max", *(f"{min(col)}/{max(col)}" for col in zip(*drop)))


if __name__ == "__main__":
    pin = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("may-audio.sha256")
    main(Path(sys.argv[1]), pin)
