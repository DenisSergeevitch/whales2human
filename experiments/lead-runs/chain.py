"""Recover continuous PCM components without tags, labels, or annotated order."""

import json
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import S, read

HERE = Path(__file__).resolve().parent


def inventory(folder):
    groups = defaultdict(dict)
    for file in ["clips.sha256", "more.sha256"]:
        for line in (HERE / file).read_text().splitlines():
            digest, name = line.split()
            path = folder / name
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(name)
            info = sf.info(path)
            assert info.channels in (1, 2) and info.subtype == "PCM_16"
            groups[(info.samplerate, info.channels)][int(path.stem)] = info.frames
    assert sum(map(len, groups.values())) == 1501
    return groups


def key(x):
    # Cheap index over a handful of spaced samples. Never used as evidence.
    return (
        (x[:-192, 0].astype("uint32") * 1733)
        ^ (x[97:-95, -1].astype("uint32") * 1919)
        ^ (x[192:, 0].astype("uint32") * 3907)
    ) & ((1 << 20) - 1)


def edges(files, fs):
    # A shared stretch starts at the first frame of at least one of the crops.
    # Test every possible shift, including a crop contained in another.
    n = round(fs * 0.05)
    found = defaultdict(list)
    allowed = np.zeros(1 << 20, dtype=bool)
    for i, x in files.items():
        assert len(x) > n
        k = int(key(x[:193])[0])
        found[k].append(i)
        allowed[k] = True
    for i, x in sorted(files.items()):
        v = key(x[: len(x) - n + 193])
        for a in np.flatnonzero(allowed[v]):
            a = int(a)
            for j in found[int(v[a])]:
                if i == j or (a == 0 and j < i):
                    continue
                y = files[j]
                m = min(len(y), len(x) - a)
                if not np.array_equal(x[a : a + min(m, 256)], y[: min(m, 256)]):
                    continue
                if (
                    np.array_equal(x[a : a + m], y[:m])
                    and np.ptp(y[:m].astype(np.int32)) >= 16
                ):
                    yield i, j, a


def components(files, pairs):
    graph = defaultdict(list)
    for i, j, d in pairs:
        graph[i].append((j, d))
        graph[j].append((i, -d))
    seen = set()
    for i in sorted(files):
        if i in seen:
            continue
        pos = {i: 0}
        todo = [i]
        while todo:
            j = todo.pop()
            for k, d in graph[j]:
                t = pos[j] + d
                if k in pos:
                    if pos[k] != t:
                        raise ValueError("Ambiguous repeated audio")
                else:
                    pos[k] = t
                    todo.append(k)
        seen.update(pos)
        starts = {k: t - min(pos.values()) for k, t in pos.items()}
        for (a, u), (b, v) in combinations(starts.items(), 2):
            begin = max(u, v)
            end = min(u + len(files[a]), v + len(files[b]))
            if begin < end:
                assert np.array_equal(
                    files[a][begin - u : end - u], files[b][begin - v : end - v]
                )
        yield starts


def links(files, pairs, raw, fs):
    offsets = defaultdict(list)
    for i, j, d in pairs:
        offsets[len(files[i]) - fs, len(files[j]) - fs].append((i, j, d))
    for rec, v in raw.items():
        for a, b in combinations(v, 2):
            if not (a.valid and b.valid) or b.t - a.t > 1.5 * S:
                continue
            n = round((a.end - a.t) * fs / S)
            m = round((b.end - b.t) * fs / S)
            dt = round((b.t - a.t) * fs / S)
            for u in range(n - 2, n + 3):
                for v2 in range(m - 2, m + 3):
                    for i, j, d in offsets.get((u, v2), []):
                        if abs(dt - d) <= fs * 0.00035:
                            yield rec, a.row, b.row, i, j, d - dt


def main(root, save=None):
    raw = read(root, "S19A")
    groups = inventory(Path(root))
    allspans = []
    groups8 = []
    for (fs, ch), sizes in sorted(groups.items()):
        files = {
            i: sf.read(Path(root) / "S07" / f"{i}.wav", always_2d=True, dtype="int16")[
                0
            ]
            for i in sorted(sizes)
        }
        pairs = list(edges(files, fs))
        spans = []
        for part in components(files, pairs):
            n = max(start + len(files[i]) for i, start in part.items())
            if len(part) >= 8:
                groups8.append((fs, part))
            spans.append((n, len(part), len(set(part.values())), sorted(part)))
            if (
                set(part).intersection([*range(1266, 1273), *range(1278, 1285)])
                or len(part) >= 5
            ):
                print(
                    " connected", fs, "seconds", round(n / fs, 5), "crops", sorted(part)
                )
        print(
            "format",
            fs,
            ch,
            "files",
            len(sizes),
            "edges",
            len(pairs),
            "components",
            len(spans),
            "sizes",
            dict(sorted(Counter(x[1] for x in spans).items())),
            "max different starts",
            max(x[2] for x in spans),
            "longest",
            round(max(spans)[0] / fs, 5),
            max(spans)[-1],
        )
        allspans.extend(n / fs for n, *_ in spans)
        hits = list(links(files, pairs, raw, fs))
        print(
            " compatible crops",
            len(hits),
            "by tag",
            dict(Counter(h[0][:6] for h in hits)),
        )
        for h in hits:
            if fs != 120000:
                print(" candidate", *h)
        del files
    if save:
        Path(save).write_text(json.dumps(groups8, indent=2, sort_keys=True) + "\n")
    print(
        "total components",
        len(allspans),
        "longest seconds",
        round(max(allspans), 5),
        "total seconds",
        round(sum(allspans), 3),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
