"""T-1470. Run with the parent directory of Remote as the argument."""
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
import xlrd

MS = 96
RULES = "level timing shape joint earlier alwaysA"


def verified(root):
    paths = defaultdict(dict)
    for line in Path(__file__).with_name("paired-opening.sha256").read_text().splitlines():
        digest, rel = line.split()
        if not rel.startswith("Remote/"):
            continue
        path = root / rel
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(path)
        paths[path.stem][path.suffix.lower()] = path
    assert len(paths) == 33 and all(set(v) == {".xls", ".wav"} for v in paths.values())
    return paths


def number(name):
    return int(name[7:10])


def groups(names):
    blocks = {n: {n} for n in names}
    def join(a, b):
        union = blocks[a] | blocks[b]
        for n in union:
            blocks[n] = union
    for a, b in combinations(names, 2):
        together = any({number(a), number(b)} <= g for g in
                       ({109, 116}, {184, 192}, {205, 221, 225}))
        if a[:6] == b[:6] and (abs(number(a)-number(b)) <= 5 or together):
            join(a, b)
    return blocks, join


def pulse(x, t):
    cuts = x[t[:, None]+np.arange(-192, 193)]
    deviation = abs(cuts-cuts.mean(axis=1, keepdims=True))
    center = t+deviation.argmax(axis=1)-192
    height = deviation.max(axis=1)
    shape = x[center[:, None]+np.arange(-96, 97)]
    shape -= shape.mean(axis=1, keepdims=True)
    norm = np.linalg.norm(shape, axis=1)
    if min(height) == 0 or min(norm) == 0:
        return None
    return height, shape/norm[:, None]


def choose(t, past, current, early):
    peak, shapes = current
    def similarity(w):
        return np.array([abs(np.correlate(row, w[4], "full")[168:217]).max()
                         for row in w[:4]])
    values = np.column_stack((-abs(np.log(peak[:4]/peak[4])),
                              similarity(shapes), similarity(early[1])))
    scores = []
    means = []
    for row in past[:2]:
        idx = np.flatnonzero(np.array(past) == row)
        a, b = idx
        level, shape, earlier = values[idx].mean(axis=0)
        timing = -abs(np.log((t[4]-t[b])/(t[b]-t[a])))
        scores.append((level, timing, shape, earlier))
        means.append(np.mean(20*np.log10(peak[idx])))
    level, timing, shape, earlier = [
        "-" if abs(v) <= 1e-9 else "A" if v > 0 else "B"
        for v in np.subtract(*scores)]
    def combine(tiebreak):
        if "-" in (level, timing):
            return "-"
        return level if level == timing else tiebreak
    return [level, timing, shape, combine(shape), combine(earlier), "A"], abs(means[1]-means[0])


def trials(name, x, rows, counts):
    marks = sorted((t, i, j) for i, row in rows.items() for j, t in enumerate(row))
    counts.update(rows=len(rows), marks=len(marks))
    duplicates = {t for t, n in Counter(t for row in rows.values() for t in set(row)).items() if n > 1}
    counts["shared"] += len(duplicates)
    used = set()
    for k in range(4, len(marks)):
        times, labels, _ = zip(*marks[k-4:k+1])
        a, b, c, d = labels[:4]
        t = np.array(times)
        if a == b or {a,b} != {c,d} or t[3]-t[0] > 57600 or t[4]-t[3] > 57600:
            continue
        if min(np.diff(t)) <= 576 or used.intersection((a,b)):
            continue
        counts["eligible"] += 1
        if t[0] < 33*MS or t[4]+288 >= len(x):
            counts["edge"] += 1
            continue
        cur, early = pulse(x, t), pulse(x, t-30*MS)
        if cur is None or early is None:
            counts["zero"] += 1
            continue
        used.update((a,b))
        pred, db = choose(t, labels[:4], cur, early)
        target = {a:"A", b:"B"}.get(labels[4], "other")
        windows = x[t[:, None]+np.arange(-288, 289)]
        clipped = abs(windows).max() >= .999
        weak = any(v < 5*x[u-1920:u-480].std() for u, v in zip(t, cur[0]))
        yield dict(file=name, mark=k, target=target, hit=np.array(pred) == target,
                   shared=bool(duplicates.intersection(times)), gap=np.diff(t), contrast=db, clean=not (clipped or weak),
                   clip=clipped, weak=weak, ties="-" in pred,
                   conflict=set(pred[:2]) == {"A","B"}, pcm=sha256(windows).digest())


def report(label, rows, blocks):
    hits = np.array([e["hit"] for e in rows])
    grouped = defaultdict(list)
    for e in rows:
        grouped[min(blocks[e["file"]])].append(e["hit"])
    if not rows:
        print(label, 0)
        return
    avg = np.array([np.mean(v, axis=0) for v in grouped.values()])
    print(label, len(rows), hits.sum(0), len(grouped), np.round(avg.mean(0), 5))
    if label == "primary":
        for key, block in sorted(grouped.items()):
            others = [np.mean(v, axis=0) for n,v in grouped.items() if n != key]
            diff = np.mean(others, axis=0)
            print("group", sorted(blocks[key]), len(block), np.sum(block, axis=0),
                  "omit", round(diff[0]-diff[1], 6))


def main(root):
    paths = verified(root)
    blocks, join = groups(paths)
    samples = [[], []]
    counts = [Counter(), Counter()]
    seen = [{}, {}]
    audio = {}
    for name, pair in sorted(paths.items()):
        s = xlrd.open_workbook(str(pair[".xls"])).sheet_by_index(0)
        raw = {i+1: tuple(round(v*96000) for v in s.row_values(i) if v != "")
               for i in range(s.nrows)}
        unique = {v:k for k,v in reversed(list(raw.items()))}
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == 96000
        x = np.ascontiguousarray(x[:,0])
        key = sha256(x).digest()
        if key in audio:
            print("same audio", name, audio[key])
            join(name, audio[key])
        audio[key] = name
        for mode, rows in enumerate(({k:v for v,k in unique.items()}, raw)):
            for event in trials(name, x, rows, counts[mode]):
                sig = event["pcm"]
                if sig in seen[mode]:
                    print("same cuts", mode, name, seen[mode][sig])
                    join(name, seen[mode][sig])
                    continue
                seen[mode][sig] = name
                samples[mode].append(event)
    print("counts", counts, "audio", len(audio), RULES)
    primary, original = samples
    print("targets", Counter(t["target"] for t in primary))
    print("flags", {k:sum(int(t[k]) for t in primary) for k in ("clip","weak","ties")})
    for n in sorted(paths):
        v = [e for e in primary if e["file"] == n]
        print(n, len(v), np.sum([e["hit"] for e in v], axis=0) if v else "-")
    flagged = set()
    sibling = 0
    for (i,a),(j,b) in combinations(enumerate(primary),2):
        if a["file"] != b["file"] and max(abs(a["gap"]-b["gap"])) <= 192:
            flagged.update([i,j])
            sibling += a["file"][:10] == b["file"][:10]
            print("history match", a["file"], a["mark"], b["file"], b["mark"])
    print("flagged", len(flagged), "sibling matches", sibling)
    print("shared trials", Counter(t["file"] for t in primary if t["shared"]))
    report("primary", primary, blocks)
    report("post hoc unshared", [t for t in primary if not t["shared"]], blocks)
    report("original", original, blocks)
    report("omit 037,224", [t for t in primary if number(t["file"]) not in (37,224)], blocks)
    report("clean", [t for t in primary if t["clean"]], blocks)
    report("different histories", [t for i,t in enumerate(primary) if i not in flagged], blocks)
    report("close", [t for t in primary if t["contrast"] <= 6], blocks)
    report("far", [t for t in primary if t["contrast"] > 6], blocks)
    report("disagree", [t for t in primary if t["conflict"]], blocks)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
