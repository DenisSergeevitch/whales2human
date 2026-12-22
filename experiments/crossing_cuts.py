"""T-628 operator only. Match the pinned clips and anonymize cuts before scoring."""
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys
import wave

RATE = 120000
MS = RATE // 1000
BLOCK = 50*MS


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected {path.name}")
    return path


def table(path, digest, sep=","):
    with checked(path, digest).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter=sep)


def clock(row):
    out = [D(row["TsTo"])]
    for j in range(1, min(int(row["nClicks"]), 40)):
        gap = D(row[f"ICI{j}"] or 0)
        if gap <= 0:
            break
        out.append(out[-1]+gap)
    return out


def read(file, start, n):
    with wave.open(str(file), "rb") as w:
        w.setpos(start)
        data = w.readframes(n)
    if len(data) != 4*n:
        raise ValueError("Incomplete stereo coverage")
    return data


def overlap(left, right, sa, sb, marks):
    a, na = left
    b, nb = right
    predicted = round((sa-sb)*RATE)
    pos = []
    for k in range(max(0, -predicted)+BLOCK, min(na, nb-predicted)-BLOCK-13, BLOCK):
        t = sa + D(k)/RATE
        if not any(t-D(".051") < z < t+D(".101") for z in marks):
            pos.append(k)
    if len(pos) < 2:
        raise ValueError("Insufficient reference audio")
    spans = [pos[0], pos[-1]]
    keys = [read(a, k, BLOCK) for k in spans]
    if keys[0] == keys[1] or bytes(4*BLOCK) in keys:
        raise ValueError("Uninformative overlap")
    matches = [q for q in range(-12, 13)
               if all(read(b, k+predicted+q, BLOCK) == value for k, value in zip(spans, keys))]
    correction, = matches
    return predicted + correction, correction


def select(root, details, index):
    pairs = [x for x in table(details, "00ad1dbe5e2982d508e17610fa6aa5ee2da9cc6d92fa4fd9fba513ff380bef5e", "\t")
             if x["shift"] == "0"]
    rows = dict(enumerate(table(root/"S19A/retag.csv",
                               "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"), 2))
    starts = {k: clock(r) for k, r in rows.items()}
    files = []
    for entry in checked(index, "16dd0636f179672581261743da1467e4d50fbd73b7ac1e902bf4d6f0f42b94c7").read_text().splitlines():
        digest, rel = entry.split()
        path = checked(root/rel, digest)
        with wave.open(str(path), "rb") as w:
            if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (RATE, 2, 2):
                raise ValueError("Unexpected format")
            files.append((path, w.getnframes()))

    def candidates(k):
        t = starts[k]
        if len(t) < 2 or len(t) != int(rows[k]["nClicks"]):
            return []
        duration = (t[-1]-t[0]+1)*RATE
        return [(f, n) for f, n in files if abs(n-duration) <= 2]

    for p in pairs:
        i = int(p["line"])
        marks = [(t, k) for k, r in rows.items() if r["Tag"] == p["tag"] for t in starts[k]]
        close, isolated = [starts[i][int(p[name+"_index"])-1] for name in ("close", "isolated")]
        gap, j, rival = min((abs(t-close), k, t) for t, k in marks if rows[k]["Focal"] == "1.0")
        if gap*1000 != D(p["gap_ms"]):
            raise ValueError("Gap mismatch")
        hit = abs(D(p["close"])-gap*1000) <= D(".10")
        x, y = candidates(i), candidates(j)
        if not (x or y):
            yield [i, int(hit), "no pair"], []
            continue
        a, = x
        b, = y
        sa, sb = [starts[k][0]-D(".5") for k in (i, j)]
        offset, delta = overlap(a, b, sa, sb, [t for t, k in marks])
        jobs = []
        for arm, when in (("close", close), ("isolated", isolated)):
            frame = round((when-sa)*RATE)
            info = [i, int(hit), arm, p[arm], str(1000*(rival-close)), a[0].name, b[0].name]
            jobs.append((info, a[0], b[0], frame, offset))
        yield [i, int(hit), "aligned", delta], jobs


def prepare(root, details, output, seed, index):
    output.mkdir(parents=True, exist_ok=False)
    masked = output/"masked"
    masked.mkdir()
    keys, counts, jobs = [], [], []
    for row, work in select(root, details, index):
        counts.append(row)
        jobs.extend(work)
    if len(jobs) != 26 or len(counts) != 70:
        raise ValueError("Unexpected sampling frame")

    def code(job):
        (i, _, arm, *_), *_ = job
        return sha256(f"{seed}/{i}/{arm}".encode()).hexdigest()

    for n, job in enumerate(sorted(jobs, key=code), 1):
        info, a, b, frame, offset = job
        target = 40*MS + int(code(job)[-12:], 16) % 1081 - 540
        start = frame-target
        data = read(a, start, 80*MS)
        if data != read(b, start+offset, 80*MS):
            raise ValueError("Second crop disagrees inside the analysis window")
        label = f"M{n:02d}"
        with wave.open(str(masked/(label+".wav")), "wb") as w:
            w.setparams((2, 2, RATE, 0, "NONE", ""))
            w.writeframes(data)
        keys.append([label, target, *info, start, offset])
    for filename, fields, rows in [
            ("coverage", "line hit state adjustment_frames", counts),
            ("key", "id target line hit arm ipi signed_gap file copy start offset", keys)]:
        with (output/(filename+".tsv")).open("w", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(fields.split())
            writer.writerows(rows)
    print("pairs, excerpt pairs, identical windows", len(counts), len(jobs)//2, len(keys))


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:4]), sys.argv[4],
            Path(__file__).with_name("lead-runs")/"clips.sha256")
