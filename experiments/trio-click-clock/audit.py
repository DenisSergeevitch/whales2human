"""Two-way clock transfer on the Norwegian trio. Python 3.11+."""
from pathlib import Path
import sys
import gzip
import struct
from hashlib import file_digest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "transit-dive-boundaries"))
import score

TAGS = ["sw05_199" + x for x in "abc"]


# Primitive vector reader from @gulldan, #2648 intervals.py.
OSF = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"


def audit_columns(path):
    with open(path, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != OSF:
            raise ValueError("Need OSF g698z experiment_clean.RData v1")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            yield data[pos : pos + size] if size >= 0 else b""
            pos += max(size, 0)

    n = 53567

    def vector(start, dtype):
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    names = list(strings(534988661 - base + 8, 17))
    assert names[:5] == [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]
    assert names[8] == b"label_orig"
    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = list(strings(levels + 8, 44))
    assert tags[:4] == [b"sw05_196a", b"sw05_199a", b"sw05_199b", b"sw05_199c"]
    assert tags[28:30] == [b"sw19_241a", b"sw19_241b"]
    ids = vector(527381907, ">i4")
    t, utc, dur = [vector(start, ">f8") for start in (527596981, 528025525, 528454145)]
    labels = np.array(list(strings(528882689 - base + 8, n)))
    raw = np.array(list(strings(531172005 - base + 8, n)))
    return ids, t, utc, dur, labels, raw


def endpoint(path):
    ids, time, utc, duration, lab, _ = audit_columns(path)
    origins = [np.median((utc-time)[ids == i]) for i in (3, 4)]
    cue = sorted(time[(ids == 3) & (lab == b"SC")])[6] + round(origins[0]-origins[1], 3)
    runs = []
    for t, d in sorted(zip(time[(ids == 4) & (lab == b"RC")],
                           duration[(ids == 4) & (lab == b"RC")])):
        if not np.isfinite(d) or d <= 0:
            continue
        if runs and round(t, 3) <= runs[-1][1]:
            runs[-1][1] = max(runs[-1][1], round(t+d, 3))
        else:
            runs.append([round(t, 3), round(t+d, 3)])
    start, end = runs[152]
    assert start < cue < end and abs(end-cue-.5) < 1e-5
    print("199c interval age and remaining seconds", round(cue-start, 3), round(end-cue, 3))
    return end


def residuals(records, minutes, shifts):
    t, z = records.T
    a = minutes[:, 0] - np.asarray(shifts)[:, None]
    j = np.searchsorted(t, a)
    l, r = np.maximum(j-1, 0), np.minimum(j, len(t)-1)
    idx = np.where(abs(t[l]-a) <= abs(t[r]-a), l, r)
    return np.where(abs(t[idx]-a) <= 1, z[idx]-minutes[:, 1], np.nan)


def errors(records, minutes, shift):
    x = residuals(records, minutes, [shift])[0]
    return x[np.isfinite(x)]


def summary(x):
    if not len(x):
        return "0/0 - - -"
    return "%d/%d %.4f %.4f %+.4f" % (sum(abs(x) <= 3), len(x), np.median(abs(x)),
                                       np.percentile(abs(x), 90), np.median(x))


def fit(records, minutes):
    # Shortlist by the primary count, then break ties with median error.
    grid = np.arange(-7200, 7201)
    counts = np.concatenate([(abs(residuals(records, minutes, batch)) <= 3).sum(axis=1)
                             for batch in np.array_split(grid, 60)])

    def winner(keep):
        top = max(counts[keep])
        def key(s):
            x = errors(records, minutes, s)
            return np.median(abs(x)) if len(x) else np.inf, abs(s), s
        return int(min(grid[keep & (counts == top)], key=key))
    best = winner(np.ones(len(grid), bool))
    return best, winner(abs(grid-best) >= 5)


def local(t, end, shift):
    x = np.unique(np.round(t+shift-end, 7))
    x = x[abs(x) <= 15]
    runs = []
    for v in x:
        if not runs or not .3 <= round(v-runs[-1][-1], 7) <= 2:
            runs.append([])
        runs[-1].append(v)
    good = [r for r in runs if len(r) >= 4]
    print("local", shift, "marks", len(x), "regular", len(good),
          "span", sum(r[0] <= 0 <= r[-1] for r in good),
          "finish", sum(abs(r[-1]) <= 1 for r in good))


def main(clall, archive):
    end = endpoint(archive)
    tables = score.tables(archive)
    depths = {}
    for tag in TAGS:
        m = tables[tag][1]
        mid = (m[0, 0]+m[-1, 0])/2
        if tag == TAGS[2]:
            m = m[abs(m[:, 0]-end) > 600]
        depths[tag] = (m[m[:, 0] < mid], m[m[:, 0] >= mid])
    print("within3m/time_hits median_abs p90_abs signed_median (m)")
    for tag, raw in score.clicks(clall, TAGS):
        m = tables[tag][1]
        print(tag, len(raw), "original", *[round(x, 4) for x in score.clock(*raw.T, m)], flush=True)
        data = raw[abs(raw[:, 0]-end) > 600] if tag == TAGS[2] else raw
        if tag == TAGS[2]:
            print("excluded", len(raw)-len(data), len(m)-sum(map(len, depths[tag])))
        for other in TAGS:
            train, test = depths[other]
            best, second = fit(data, train)
            print("fit", tag, other, best, summary(errors(data, train, best)), "|",
                  summary(errors(data, test, best)), flush=True)
            if tag != other:
                continue
            rev, _ = fit(data, test)
            for name, delta in (("zero", 0), ("runner", second), ("reverse", rev)):
                print(name, delta, summary(errors(data, train, delta)), "|",
                      summary(errors(data, test, delta)))
            bias = np.median(errors(data, train, 0))
            print("bias-only", round(bias, 4), summary(errors(data, train, 0)-bias), "|",
                  summary(errors(data, test, 0)-bias))
            for k, quarter in enumerate(np.array_split(m, 4), 1):
                if tag == TAGS[2]:
                    quarter = quarter[abs(quarter[:, 0]-end) > 600]
                print("quarter", k, "zero", summary(errors(data, quarter, 0)),
                      "fit", summary(errors(data, quarter, best)))
            if tag == TAGS[2]:
                for d in sorted({s+j for s in (best, 0) for j in [-1, 0, 1]}):
                    local(raw[:, 0], end, d)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
