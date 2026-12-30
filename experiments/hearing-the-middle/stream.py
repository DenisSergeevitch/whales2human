"""Run a fixed chronological trigger without annotations on native PCM."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clock
import forecast
import inventory
import sound


def manifest(path, suffix):
    for line in (HERE.parent / path).read_text().splitlines():
        sha, name = line.split()
        if name.endswith(suffix):
            yield Path(name).name, sha


def recordings(s01, may, remote, wham, mauritius):
    wanted = inventory.pins()
    inventory.checked(s01, wanted.pop(inventory.S01))
    files = []
    for name in sorted(wanted):
        if name.endswith((".flac", ".WAV")):
            rem = name.endswith(".WAV")
            path = inventory.checked((remote if rem else may) / name, wanted[name])
            files.append((path, *forecast.parts(path.stem), 96 if rem else 60, (0,)))
    clips = dict(manifest("stereo-caller-label.sha256", ".wav"))
    assert len(files) == 60 and set(clips) == {f"{i}.wav" for i in range(1204, 1423)}
    for name, sha in sorted(clips.items()):
        files.append((inventory.checked(wham / name, sha), "WhAM", "061", "061", 120, (0, 1)))
    for name, sha in manifest("optical-times/inputs.sha256", "UTC_V12.wav"):
        files.append(
            (
                inventory.checked(mauritius / name, sha),
                "Mauritius",
                "2023-05-04",
                "2023-05-04",
                256,
                (0, 1, 4),
            )
        )
    assert len(files) == 282
    return files


def frames(pcm, k):
    n = len(pcm) // k
    out = np.zeros(n, dtype=np.int64)
    for j in range(1, n, 2048):
        v = np.diff(pcm[j * k - 1 : min(n, j + 2048) * k].astype(np.int64))
        out[j : j + 2048] = (v * v).reshape(-1, k).sum(axis=1)
    return out


def peaks(e):
    if len(e) < 126:
        return
    m = np.lib.stride_tricks.sliding_window_view(e[117:], 9)
    q = np.flatnonzero(m.argmax(axis=1) == 4) + 121
    last = -25
    for start in range(0, len(q), 2048):
        # The background and comparison windows never reach past q+4.
        candidates = q[start : start + 2048]
        history = e[candidates[:, None] + np.arange(-120, -20)]
        noise = np.maximum(1.0, np.median(history, axis=1))
        for i in np.flatnonzero(e[candidates] >= 16 * noise):
            now = int(candidates[i])
            if now - last >= 25:
                yield now, float(noise[i])
                last = now


def triggers(e, k, counts):
    prev = []
    for q, noise in peaks(e):
        counts["peaks"] += 1
        prev = prev[-2:] + [(q, noise)]
        if len(prev) != 3:
            continue
        (a, n), (b, _), (c, _) = prev
        if max(b - a, c - b) > 500:
            counts["wide"] += 1
            continue
        level = int(min(e[a], e[b], e[c]))
        if level < 4 * n:
            counts["weak"] += 1
            continue
        counts["issued"] += 1
        yield sound.Opening(*(i * k + k // 2 for i in (a, b, c)), n, level)


def witness(e, p, k):
    a, b, c = p.x // k, p.y // k, p.z // k
    n = max(1.0, float(np.median(e[a - 120 : a - 20])))
    return sound.Opening(p.x, p.y, p.z, n, int(min(e[a], e[b], e[c])))


def measure(pcm, k, p, guesses):
    record = dict(noise=p.noise, weakest=p.weakest)
    for t, pos, direction in [("f", p.z, 1), ("b", p.x, -1)]:
        if direction == -1 and pos < 510 * k:
            continue
        lo, hi = sorted((pos + direction * 8 * k, pos + direction * 492 * k))
        e = sound.energy(pcm, k, lo, hi)[::direction]

        def hit(d):
            return int(e[(d - 20) * k : (d + 4) * k + 1].max() >= p.threshold)

        for m, (d, votes) in guesses.items():
            centre, left, right = (hit(d + s) for s in (0, -30, 30))
            record[m + t + "hit"] = centre
            record[m + t + "left"] = left
            record[m + t + "right"] = right
            record[m + t] = centre - (left + right) / 2
    return record


def check_prefixes(pcm, k, e, issued):
    cuts = {len(pcm) * 2 // 3}
    if issued:
        last = issued[len(issued) // 2].z + 9 * k // 2
        cuts.update([last, last - 1])
    for n in sorted(cuts):
        eq = frames(pcm[:n], k)
        assert np.array_equal(eq, e[: len(eq)])
        assert list(triggers(eq, k, Counter())) == [p for p in issued if p.z + 9 * k // 2 <= n]
    return len(cuts)


def run(files, dictionary, dest):
    issues, events, audit = [], [], []
    for path, panel, period, key, k, phones in files:
        base = dict(panel=panel, period=period, key=key, file=path.stem)
        info = sf.info(path)
        assert info.subtype == "PCM_16" and info.samplerate == k * 1000
        assert (
            info.channels
            == dict(May=1, Remote=1 + (path.stem == "CETI22-027"), WhAM=2, Mauritius=5)[panel]
        )
        pcm, _ = sf.read(path, dtype="int16", always_2d=True)
        counts = Counter()
        e = frames(pcm[:, 0], k)
        issued = list(triggers(e, k, counts))
        assert counts["issued"] + counts["wide"] + counts["weak"] == max(0, counts["peaks"] - 2)
        counts["prefix_checks"] = check_prefixes(pcm[:, 0], k, e, issued)
        spectra = {j: frames(pcm[:, j], k) for j in phones[1:]}
        for p in issued:
            f = dictionary.forecast(p.y - p.x, p.z - p.y, k)
            status = "tail" if len(pcm) - p.z < 510 * k else "early" if p.x < 510 * k else "full"
            counts[status] += 1
            r = dict(**base, k=k, x=p.x, y=p.y, z=p.z, issue=p.z + 9 * k // 2, status=status)
            for m, (d, count) in f.items():
                r[m + "d"] = d
                r[m + "votes"] = count
            issues.append(r)
            if status != "tail":
                for j in phones:
                    op = witness(spectra[j], p, k) if j else p
                    events.append(dict(**r, phone=j + 1, **measure(pcm[:, j], k, op, f)))
        audit.append(
            dict(
                **base,
                samples=len(pcm),
                k=k,
                **{
                    c: counts[c]
                    for c in "peaks wide weak issued tail early full prefix_checks".split()
                },
            )
        )
        del pcm, spectra, e
    assert len(issues) == sum(r["issued"] for r in audit)
    fields = sorted(set().union(*(row.keys() for row in events)))
    forecast.table(dest / "online-audit.tsv", audit)
    forecast.table(dest / "private-issued.tsv", issues)
    with (dest / "private-online.tsv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(events)
    print("Issued", len(issues), "on", len(audit), "recordings including truncated tails")
    for panel in sorted({r["panel"] for r in audit}):
        rs = [r for r in audit if r["panel"] == panel]
        print(
            panel,
            {c: sum(r[c] for r in rs) for c in "issued tail early full prefix_checks".split()},
        )


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for key in ("s01", "may", "remote", "wham", "mauritius", "dest"):
        args.add_argument(key, type=Path)
    a = args.parse_args()
    a.dest.mkdir(parents=True, exist_ok=True)
    inputs = recordings(a.s01, a.may, a.remote, a.wham, a.mauritius)
    run(inputs, clock.Dictionary(clock.read_dictionary(a.s01)[0]), a.dest)
