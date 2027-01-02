"""Post hoc S07 coverage only. Python 3.12, standard library, aggregate output."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import csv
import sys
import wave

FS = 120000
NEEDED = {2,5,8,9,12,13,16,18,19,20,21,22,23,24,29,30}  # priority.py
MANIFEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def verified(path, expected, normalize=False):
    raw = Path(path).read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"input version mismatch: {Path(path).name}")
    return raw


def intervals(rows):
    # First selected tag for 2 March, with ties and invalid credits as hard stops.
    records = sorted((F(r["TsTo"]), r["REC"], r["Focal"])
                     for r in rows if r["Tag"] == "sw061b")
    freq = Counter(t for t, _, _ in records)
    windows = []
    previous = None
    kept = 0
    for t, rec, credit in records:
        if freq[t] != 1 or not credit or F(credit) not in (0,1):
            previous = None
            continue
        kept += 1
        if previous:
            s, old_rec = previous
            if rec == old_rec and 10 < t-s <= 20:
                windows.append(((t-10)*FS, (s+10)*FS))
        previous = t, rec
    assert len(records) == 1270 and kept == 1266 and len(windows) == 32
    return windows


def read_crops(rows, folder, pins):
    # #914 and #2366. Python's stable sort keeps original line order within ties.
    block = rows[:218]
    assert all(r["Tag"] == "sw061b" for r in block)
    recs = list(dict.fromkeys(r["REC"] for r in block))
    ordered = sorted(block, key=lambda r: (recs.index(r["REC"]), F(r["Whale"])))
    ids = [i for i in range(1204,1423) if i != 1390]
    mapping = dict(zip(ids, ordered, strict=True))
    crops = []
    pcm = {}
    for i in range(1204,1423):
        raw = verified(Path(folder)/f"{i}.wav", pins[f"S07/{i}.wav"])
        with wave.open(BytesIO(raw)) as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth()) == (FS,2,2)
            assert f.getcomptype() == "NONE"
            n = f.getnframes()
            pcm[i] = f.readframes(n)
        assert len(pcm[i]) == 4*n
        if i in mapping:
            row = mapping[i]
            assert abs(n-FS*(F(row["Duration"])+1)) <= F(5,2)
            start = round((F(row["TsTo"])-F(1,2))*FS)
            crops.append((start,i,pcm[i]))
    # The unmapped second adds no new samples.
    assert len(pcm[1390]) == 4*FS
    assert pcm[1366][4*124500:4*(124500+FS)] == pcm[1390]
    return sorted(crops)


def components(crops):
    """Join overlapping samples using one growing stereo buffer per component."""
    spans = []
    shifts = Counter()
    for nominal, _, sound in crops:
        if not spans or nominal >= end:
            left, buf = nominal, sound
            spans.append(None)
        else:
            choices = []
            for j in range(nominal-10,nominal+11):
                a = max(left,j)
                b = min(end,j+len(sound)//4)
                if a < b and buf[4*(a-left):4*(b-left)] == sound[4*(a-j):4*(b-j)]:
                    choices.append(j)
            j, = choices
            shifts[j-nominal] += 1
            buf = sound[:4*max(0,left-j)] + buf + sound[4*(end-j):]
            left = min(left,j)
        end = left + len(buf)//4
        spans[-1] = left,end
    assert len(spans) == 148
    print("mapped crops, components, frame shifts", len(crops), len(spans), sorted(shifts.items()))
    return spans


def merged(spans):
    out = []
    for a,b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1],b)
        else:
            out.append((a,b))
    return out


def report(windows, spans, label, pad=0):
    # Closed feasible start intervals, half-open available PCM spans, in frame units.
    spans = merged(spans)
    for group in (NEEDED, set(range(1,33))):
        full, touched = 0, []
        need = got = F(0)
        for i in sorted(group):
            l,r = windows[i-1]
            l -= pad
            r += pad
            need += r-l
            full += any(a <= l and r < b for a,b in spans)
            if any(a <= r and b > l for a,b in spans):
                touched.append(i)
            got += sum(max(0,min(r,b)-max(l,a)) for a,b in spans)
        print(label, "windows", len(group), "full", full, "any", touched,
              "available/required s", f"{float(got/FS):.6f}/{float(need/FS):.6f}")


def main(table, folder, manifest):
    pins = {k:v for v,k in map(str.split, verified(manifest,MANIFEST,True).decode().splitlines())}
    rows = list(csv.DictReader(StringIO(verified(table,pins[TABLE]).decode("utf-8-sig"))))
    windows = intervals(rows)
    crops = read_crops(rows,folder,pins)
    spans = components(crops)
    report(windows, spans, "joined")
    report(windows, spans, "one second either side", FS)
    report(windows, [(a-10,b+10) for a,b in spans], "expand by 10 frames")
    report(windows, [(t,t+len(pcm)//4) for t,_,pcm in crops], "nominal only")
    # Different route to the approximate support, using no WAV lengths or file ordering.
    by_label = []
    for row in rows[:218]:
        t = F(row["TsTo"])
        by_label.append(((t-F(1,2))*FS, (t+F(row["Duration"])+F(1,2))*FS))
    report(windows, by_label, "annotation duration only")


if __name__ == "__main__":
    main(*sys.argv[1:])
