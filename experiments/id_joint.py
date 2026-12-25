"""T-1519. Four supplied marks to a partition and two catalogue IDs."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from itertools import permutations
import io
import json
from pathlib import Path
import runpy
import sys
import wave

import numpy as np

HERE = Path(__file__).resolve().parent


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def export(root):
    sys.argv = ["replay", str(root), str(HERE / "id_waveform.py")]
    with redirect_stdout(io.StringIO()):
        p = pinned(HERE / "id_pulse.py",
                   "fc08fe9500aa6a4cb396340703cd7e09c65844794589035b309c1663a47b5e5e")
    g = p["g"]
    assert len(g["idx"]) == 231
    data = {}
    for i, lag in zip(g["idx"], p["peak"]):
        line = g["links"][i][0]
        data[i] = [g["day"][i], g["labels"][i], g["dc"][line]["n"],
                   list(p["peaks"](i)), int(lag)]
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__" and sys.argv[1] == "export":
    export(Path(sys.argv[2]))
    sys.exit(0)


def recordings(root):
    digest = sha256()
    audio = {}
    for i in range(1, 363):
        path = root / "S07" / f"{i}.wav"
        digest.update(sha256(path.read_bytes()).digest())
        with wave.open(str(path)) as f:
            assert f.getframerate() == 44100 and f.getnchannels() == 1
            assert f.getsampwidth() == 2
            audio[i] = np.frombuffer(f.readframes(f.getnframes()), "<i2").astype(np.int64)
    assert digest.hexdigest() == "3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3"
    return audio


def exact_links(audio):
    # Check aligned blocks in either direction, including unlabelled crops.
    blocks, shifts = defaultdict(list), defaultdict(set)
    w = 1102
    for i, x in audio.items():
        for k in range(0, len(x)-w+1, w):
            b = x[k:k+w]
            if np.ptp(b):
                blocks[b @ b].append((i, k))
    keys = np.array(sorted(blocks))
    for i, x in audio.items():
        cs = np.r_[0, np.cumsum(x*x)]
        energy = cs[w:]-cs[:-w]
        index = np.searchsorted(keys, energy)
        for k in np.flatnonzero(np.r_[keys, -1][index] == energy):
            for j, h in blocks[energy[k]]:
                if i != j and np.array_equal(x[k:k+w], audio[j][h:h+w]):
                    shifts[min(i, j), max(i, j)].add(int(k-h if i < j else h-k))
    for (i, j), offsets in sorted(shifts.items()):
        if len(offsets) != 1:
            continue
        d, = offsets
        lo, hi = max(0, d), min(len(audio[i]), d+len(audio[j]))
        if hi-lo >= 2205 and np.array_equal(audio[i][lo:hi], audio[j][lo-d:hi-d]):
            yield i, j, d


def select(audio, info):
    links = list(exact_links(audio))
    adj = defaultdict(list)
    for i, j, d in links:
        adj[i].append((j, d))
        adj[j].append((i, -d))
    group, offset = {}, {}
    for root in audio:
        if root in group:
            continue
        stack = [(root, 0)]
        while stack:
            i, a = stack.pop()
            if i in group:
                assert group[i] == root and offset[i] == a
                continue
            group[i], offset[i] = root, a
            stack.extend((j, a+d) for j, d in adj[i])

    times = {i: np.array(row[3])+offset[i] for i, row in info.items()}

    def span(i):
        if i in times:
            return times[i][0], times[i][-1]
        return offset[i]+22050, offset[i]+len(audio[i])-22050

    stats = Counter()
    for i, j, _ in links:
        if i not in info or j not in info or info[i][1] == info[j][1]:
            continue
        a, b = span(i)
        c, d = span(j)
        if max(a, c) >= min(b, d):
            continue
        assert info[i][0] == info[j][0]
        stats["overlap"] += 1
        if any(len(set(times[k])) != info[k][2] or len(times[k]) != info[k][2]
               for k in (i, j)):
            stats["incomplete"] += 1
            continue
        distance = abs(times[i][:, None]-times[j]).min()
        if distance <= 264.6:
            stats["collision"] += 1
            continue
        if any(max(min(a, c), span(k)[0]) < min(max(b, d), span(k)[1])
               for k in adj if group[k] == group[i] and k not in (i, j)):
            stats["third"] += 1
            continue
        stats["kept"] += 1
        start = min(offset[i], offset[j])
        x = np.empty(max(offset[k]+len(audio[k]) for k in (i, j))-start)
        marks = []
        for k in (i, j):
            left = offset[k]-start
            x[left:left+len(audio[k])] = audio[k]
            marks.extend((v-start, info[k][1]) for v in times[k])
        yield (i, j), info[i][0], distance > 441, x, sorted(marks)
    print("selection", stats)
    assert stats["overlap"] == 40 and stats["kept"] == 23


def native(x, t, h):
    # T-1484 native grid, including the 30 ms earlier quality check.
    if min(t) < 1323+132 or max(t)+132 >= len(x):
        return None
    cur, early = [[h["pulse"](x, k-shift, 44) for k in t] for shift in (0, 1323)]
    if None in cur+early:
        return None

    def shapes(v):
        return [abs(np.correlate(v[i][1], v[j][1], "full")[77:100]).max()
                for i, j in h["PAIRS"]]

    return np.r_[np.log(np.diff(t)/44100),
                 [abs(cur[i][0]-cur[j][0]) for i, j in h["PAIRS"]],
                 shapes(cur), shapes(early)]


def curve(x, k):
    w = x[k-88:k+353]
    assert len(w) == 441
    v = w-w.mean()
    c = np.correlate(v, v, "full")[440:]
    return abs(c[89:221])/c[0] if c[0] else np.zeros(132)


def assign(curves, pattern, gallery):
    # Predicted first track always contains the first supplied mark.
    if not pattern:
        return None
    a, b = (2, 3) if pattern == 1 else (3, 2)
    peaks = [89+int((curves[u]+curves[v]).argmax()) for u, v in [(0, a), (1, b)]]
    options = []
    for i, j in permutations(gallery, 2):
        distances = abs(peaks[0]-gallery[i]), abs(peaks[1]-gallery[j])
        options.append((sum(distances), max(distances), i, j))
    options.sort()
    if not options or options[0][0] == options[1][0] or options[0][1] > 4.41:
        return None
    return options[0][2:]


def trials(info, h, audio):
    for pair, day, strict, x, marks in select(audio, info):
        ref = defaultdict(list)
        for date, label, _, _, peak in info.values():
            if date != day:
                ref[label].append(peak)
        gallery = {k: np.median(v) for k, v in ref.items()}
        for k in range(len(marks)-3):
            t, owners = zip(*marks[k:k+4])
            if t[-1]-t[0] > 26460 or min(np.diff(t)) <= 264.6:
                continue
            yield dict(pair=pair, day=day, strict=strict, y=h["label"](owners),
                       names=owners[:2], x=native(x, t, h), gallery=gallery,
                       curves=[curve(x, q) for q in t])


def outcome(row, pred):
    actual, names, gallery = row["y"], row["names"], row["gallery"]
    choice = assign(row["curves"], pred, gallery)
    masked = 0
    if actual and pred:
        for missing in names:
            ref = {k: v for k, v in gallery.items() if k != missing}
            masked += int(assign(row["curves"], pred, ref) is not None)
    return dict(day=row["day"], pair=row["pair"], strict=row["strict"],
                pos=int(actual > 0), grouped=int(pred > 0),
                right=int(pred > 0 and pred == actual),
                on_pos=int(actual > 0 and pred > 0), masked=masked,
                issued=int(choice is not None),
                exact=int(pred == actual and choice == names),
                wrong_group=int(choice is not None and pred != actual),
                wrong_names=int(choice is not None and pred == actual and choice != names))


def report(tag, data):
    def total(field):
        return sum(r[field] for r in data)

    def ratio(a, b):
        return round(a/b, 5) if b else None

    emitted, hits = total("issued"), total("exact")
    fields = "pos grouped right on_pos issued exact wrong_group wrong_names masked".split()
    print(tag, [len(data)]+[total(k) for k in fields],
          "days", len({r["day"] for r in data if r["issued"]}),
          "pairs", len({r["pair"] for r in data if r["exact"]}),
          "group P/R", ratio(total("right"), total("grouped")),
          ratio(total("right"), total("pos")),
          "joint P/R", ratio(hits, emitted), ratio(hits, total("pos")),
          "masked all/conditional", ratio(total("masked"), 2*total("pos")),
          ratio(total("masked"), 2*total("on_pos")))


def transport(root, info, h, train, test):
    """Post hoc training-source comparison and single-row control."""
    audio = recordings(root)
    linked = {u for a, b, _ in exact_links(audio) for u in (a, b)}
    controls = []
    for i, (day, name, n, ticks, _) in info.items():
        if i in linked or len(ticks) != n:
            continue
        refs = defaultdict(list)
        for date, label, _, _, peak in info.values():
            if date != day:
                refs[label].append(peak)
        gallery = {k: np.median(v) for k, v in refs.items()}
        for k in range(n-3):
            t = ticks[k:k+4]
            if t[-1]-t[0] > 26460 or min(np.diff(t)) <= 264.6:
                continue
            controls.append(dict(pair=(i, i), day=day, strict=True, y=0,
                                 names=(name, name), x=native(audio[i], t, h),
                                 gallery=gallery, curves=[curve(audio[i], q) for q in t]))
    print("single rows", len(controls), len({r["pair"] for r in controls}),
          Counter(r["day"] for r in controls))
    remote = h["load"](root, True)[0]
    assert len(remote) == 2564 and len(controls) == 220
    samples = test + controls
    assert all(r["x"] is not None for r in samples)
    for label, rows in [("S04", train), ("Remote", remote), ("both", train+remote)]:
        pred = h["predict"](rows, samples)[:, 2]
        data = [outcome(r, int(q)) for r, q in zip(samples, pred)]
        for scope, sub in [("main", data[:len(test)]), ("single", data[len(test):])]:
            report(label+scope, sub)
            for day in sorted({v["day"] for v in sub}):
                report(label+scope+" omit "+day, [v for v in sub if v["day"] != day])


def score(root, bootstrap):
    h = pinned(bootstrap, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    raw = sys.stdin.buffer.read()
    assert sha256(raw).hexdigest() == "2b33bc70fe09ec8eae86a959bc237f808f9e0706e5fef1c768d69ad0b2989e8c"
    info = {int(i): v for i, v in json.loads(raw).items()}
    test = list(trials(info, h, recordings(root)))
    assert Counter(r["y"] for r in test) == {0: 65, 1: 62, 2: 15}
    assert Counter(r["y"] for r in test if r["strict"]) == {0: 63, 1: 57, 2: 15}
    train = h["load"](root, False)[0]
    assert len(train) == 2062
    if sys.argv[1] == "transport":
        return transport(root, info, h, train, test)
    valid = np.array([r["x"] is not None for r in test])
    print("missing features", sum(~valid))
    pred = np.zeros((len(test), 2), int)
    pred[valid] = h["predict"](train, [dict(x=r["x"]) for r in test
                                      if r["x"] is not None])[:, 1:3]
    for name, decisions in [("TL", pred[:, 0]), ("TLS", pred[:, 1]),
                            ("oracle", [r["y"] for r in test])]:
        data = [outcome(r, int(q)) for r, q in zip(test, decisions)
                if name != "oracle" or r["y"]]
        report(name, data)
        report(name+" strict", [r for r in data if r["strict"]])
        for day in sorted({r["day"] for r in data}):
            report(name+" "+day, [r for r in data if r["day"] == day])
            report(name+" omit "+day, [r for r in data if r["day"] != day])


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("score", "transport"):
        raise SystemExit("Use export INPUTS or {score,transport} INPUTS BOOTSTRAP")
    score(Path(sys.argv[2]), Path(sys.argv[3]))
