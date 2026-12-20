"""T03: search May audio without supplying suffix marks to the pulse detector."""
import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).parent
FS = 60000
MS = FS // 1000
BAND = butter(4, [2000, 20000], fs=FS, btype="bandpass", output="sos")


@dataclass
class Call:
    day: str
    file: Path
    row: int
    times: list
    gaps: list
    pace: float
    trigger: int | None


def sheets(root):
    paths = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            sha, name = line.split()
            if name.startswith("S04/"):
                path = root / name
                with path.open("rb") as stream:
                    if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
                        raise ValueError(f"Check {name}")
                paths[path.name] = path
    for name in sorted(paths):
        file = paths[name]
        if file.suffix == ".xls":
            sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
            rows = {i+1: [float(t) for t in sheet.row_values(i)[4:] if t != ""]
                    for i in range(1, sheet.nrows)}
            yield paths[file.stem+".flac"], rows


def inventory(root):
    """W01 opening and cross-tag rules. Index k counts gaps through the forecast."""
    seen, marks, eligible = defaultdict(list), {}, []
    for file, rows in sheets(root):
        day = "May23" if file.stem.startswith("sw143") else "May20"
        marks[file] = rows
        for row, ts in rows.items():
            if len(ts) < 9:
                continue
            g = [b-a for a, b in zip(ts, ts[1:])]
            others = seen[day, len(ts)]
            tag = file.stem[:6]
            if any(t != tag and max(abs(x-y) for x, y in zip(g, old)) < .002
                   for t, old in others):
                continue
            others.append((tag, g))
            if min(g[:8]) < .015-1e-8 or max(g[:2]) > .23+1e-10:
                continue
            g = [round(x, 7) for x in g]
            i = int(g[1] > g[0])
            pace = median(g[i+1:i+7] if g[i] >= .1 else g[:6])
            if .030 <= pace <= .060:
                k = next((k for k in range(8, len(g)+1) if g[k-1] >= .1), None)
                eligible.append(Call(day, file, row, ts, g, pace, k))
    print(len(marks), "clips", sum(map(len, marks.values())), "calls",
          sum(len(t) for r in marks.values() for t in r.values()), "clicks")
    return eligible, marks


def matched(calls, ref):
    k = ref.trigger
    peers = []
    for c in calls:
        if c.day != ref.day or len(c.gaps) < k or max(c.gaps[7:k]) >= .1:
            continue
        dt = abs(sum(c.gaps[:k])-sum(ref.gaps[:k]))
        dp = abs(c.pace-ref.pace)
        if dt <= .1 and dp <= .01:
            peers.append((dt+4*dp, c))
    return [c for _, c in sorted(peers, key=lambda pair: pair[0])[:3]]


def search(file, prefix):
    """Only prefix times and the original audio enter. Return relative peak times (ms)."""
    zero = round(FS*prefix[-1])
    start = max(0, round(FS*prefix[0])-20*MS)
    with sf.SoundFile(file) as src:
        if src.samplerate != FS or src.channels != 1:
            raise ValueError(file.name)
        src.seek(start)
        x = src.read(zero-start+2620*MS)
    x = sosfiltfilt(BAND, x)
    centers = []
    for t in prefix:
        i = round(t*FS)-start
        if i < 2*MS or i+2*MS >= len(x):
            return {}
        centers.append(i-MS+abs(x[i-MS:i+MS+1]).argmax())
    templates = np.stack([x[i-MS:i+MS+1] for i in centers])
    floor = .2*np.median(abs(x[centers]))
    templates /= np.linalg.norm(templates, axis=1, keepdims=True)
    results = {}
    for label, lo, hi in (("after", 15, 600), ("decoy", 2000, 2600)):
        a, b = zero-start+lo*MS, zero-start+hi*MS
        if b+MS >= len(x):
            continue
        # Compare every possible center using a sliding local energy.
        window = x[a-MS:b+MS+1]
        norms = np.sqrt(np.convolve(window**2, np.ones(2*MS+1), "valid"))
        dots = np.stack([np.correlate(window, t, "valid") for t in templates])
        scores = np.partition(abs(dots), -2, axis=0)[-2]/np.maximum(norms, 1e-15)
        peaks = abs(x[a:b+1])
        valid = np.flatnonzero((scores >= .60) & (peaks >= floor))
        found = []
        for j in valid[np.argsort(-scores[valid], kind="stable")]:
            ms = lo+j/MS
            if all(abs(ms-t) >= 15-1e-9 for t, _ in found):
                found.append((ms, scores[j]))
        results[label] = sorted(found)
    return results


def audit(calls, marks):
    jobs = defaultdict(list)
    for c in calls:
        if c.trigger is not None:
            jobs[c.file, c.row, c.trigger].append("trigger")
            for peer in matched(calls, c):
                jobs[peer.file, peer.row, c.trigger].append("peer")
        if c.gaps[7] < .1:
            jobs[c.file, c.row, 8].append("broad")
    print("eligible", len(calls), "no forecast", sum(c.trigger is None for c in calls))
    counts = defaultdict(Counter)
    for (file, row, k), kinds in jobs.items():
        ts = marks[file][row]
        results = search(file, ts[k-4:k+1])
        # Only here reveal the suffix and other annotations.
        suffix = [(t-ts[k])*1000 for t in ts[k+1:] if t-ts[k] <= .6]
        other = [(t-ts[k])*1000 for n, seq in marks[file].items() if n != row for t in seq]
        day = "May23" if file.stem.startswith("sw143") else "May20"
        print(file.stem, row, "click", k+1, kinds, "marked left", len(ts)-k-1,
              "within 600 ms", [round(v, 2) for v in suffix])
        for label, hits in results.items():
            print(label, "ms/score (* other mark)", *(
                f"{ms:.2f}/{score:.3f}" + ("*" if any(abs(ms-v) <= 2 for v in other) else "")
                for ms, score in hits))
        for cut in (.60, .70, .80):
            hits = [t for t, s in results.get("after", []) if s >= cut]
            decoy = [t for t, s in results.get("decoy", []) if s >= cut]
            for kind in kinds:
                n = counts[cut, day, kind]
                n["windows"] += 1
                n["W01_hit"] += len(ts)-k-1 <= 2
                n["covered"] += "after" in results
                n["triple"] += len(hits) >= 3
                n["shifted"] += "decoy" in results
                n["shift_triple"] += len(decoy) >= 3
                if len(suffix) >= 3 and "after" in results:
                    n["positive"] += 1
                    n["recover"] += all(any(abs(v-t) <= 2 for t in hits) for v in suffix[:3])
    for key in sorted(counts):
        print(*key, dict(counts[key]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(*inventory(parser.parse_args().root))
