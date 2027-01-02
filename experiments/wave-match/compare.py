"""Compare the seven same-B timing controls with their unshifted partners."""
import argparse
from itertools import permutations
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np
from scipy.signal import sosfilt
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / d) for d in ("spectral-b", "shifted-point")]
import spectral_b
from shifted_point import raw

KEYS = ("C-9/1", "C-5/5", "C-3/3", "C+5/2", "C+10/4", "D+7/1", "D+8/8")
ORDER = np.arange(4)
SWAPS = np.array([p for p in permutations(ORDER) if np.all(p != ORDER)])
EPS = 1e-10


class Pair(NamedTuple):
    key: str
    block: int
    b: tuple
    original: tuple
    shifted: tuple

    def marks(self):
        return {("B", t) for t in self.b} | {(self.key[0], t) for t in self.original + self.shifted}


def roster():
    # Geometry decisions are frozen inputs. Reconstruct the actual peaks below.
    data = (ROOT / "shifted-point/results.txt").read_text(encoding="utf-8")
    table = data.split("run candidate joint block wrap same_B method\n")[1].split("\nset qualified")[0]
    rows = [line.split() for line in table.splitlines()]
    kept = [(run, int(i), int(block)) for run, i, joint, block, _, same, method in rows
            if joint == "F" and same == "1"]
    if len(rows) != 45 or tuple(f"{r}/{i}" for r, i, _ in kept) != KEYS:
        raise ValueError("changed #5527 roster")
    return kept


def recover(wav, audit, links):
    _, peaks = spectral_b.reset(wav, links.lead)
    original = spectral_b.search(peaks, audit, links)[2][-1]
    if len(original) != 54 or audit.digest(original) != (
            "00dab7e767d8795be3b833ebce6c51b73cf25e27db3471252c0f6400b28cfe9b"):
        raise ValueError("changed #5517 selection")
    pairs = []
    for run, i, block in roster():
        ch, shift = run[0], int(run[1:])
        k = "BCDA".index(ch)
        moved = spectral_b.shift(peaks, ch, shift, links.HZ)
        windows = spectral_b.search(moved, audit, links)[2][-1]
        event = sorted(windows, key=lambda e: e[0][-1])[i - 1]
        recovered, wrapped = raw(event, ch, shift)
        if wrapped or block != 5 + 29 * links.block(event) or not set(recovered[k]) <= set(peaks[k]):
            raise ValueError(f"changed event at {run}")
        ref, = (e for e in original if tuple(e[0]) == recovered[0])
        pairs.append(Pair(f"{run}/{i}", block, recovered[0], tuple(ref[k]), recovered[k]))
    return pairs


def features(samples, radius, filt):
    if len(samples) != 2 * radius or not np.isfinite(samples).all():
        raise ValueError("invalid cut")
    x = sosfilt(filt, samples)
    rms = np.sqrt(np.mean(x.reshape(-1, 10) ** 2, axis=1))
    z = rms - rms.mean()
    ac = np.correlate(z, z, mode="full")[len(z) - 1:][10:101]
    norm = np.linalg.norm(ac)
    if not np.isfinite(norm) or norm == 0:
        raise ValueError("undefined profile")
    return ac / norm, 10 * np.log10(np.mean(x * x))


def matrices(b, partner):
    left, right = (np.stack([v for v, _ in train]) for train in (b, partner))
    a, d = (np.array([db for _, db in train]) for train in (b, partner))
    return np.stack((left @ right.T, -np.abs((a - a.mean())[:, None] - (d - d.mean()))))


def scores(first, second):
    ref, wrong = (np.diagonal(m, axis1=1, axis2=2).mean(axis=1) for m in (first, second))
    margin = ref - wrong
    scrambled = (first - second)[:, ORDER, SWAPS].mean(axis=(1, 2))
    return np.stack((ref, wrong, margin, scrambled, margin - scrambled), axis=1)


def disjoint(pairs):
    used = set()
    for i in sorted(range(len(pairs)), key=lambda j: pairs[j].b[-1]):
        marks = pairs[i].marks()
        if used.isdisjoint(marks):
            yield i
            used.update(marks)


def report(pairs, values):
    print("case block metric original shifted margin scrambled extra")
    for pair, row in zip(pairs, values, strict=True):
        for label, v in zip(("shape", "level"), row, strict=True):
            print(pair.key, pair.block, label, *(f"{x:.8f}" for x in v))
    a = np.stack(values)
    gains, extra = a[:, :, 2], a[:, :, 4]
    signs = (gains > EPS).astype(int) - (gains < -EPS).astype(int)
    print("sign disagreements", *(p.key for p, s in zip(pairs, signs) if s[0] != s[1]))
    groups = {"all": list(range(len(pairs))), "disjoint": list(disjoint(pairs))}
    print("retained", *(pairs[i].key for i in groups["disjoint"]))
    for ch in "CD":
        groups[ch] = [i for i, p in enumerate(pairs) if p.key.startswith(ch)]
    omissions = []
    for t in sorted({p.block for p in pairs}):
        ids = [i for i, p in enumerate(pairs) if p.block != t]
        groups[f"omit_{t}"] = ids
        omissions.append(gains[ids].mean(axis=0))
    print("set n shape_W T L specific mean level_W T L specific mean")
    for name, ids in groups.items():
        line = []
        for k in range(2):
            line.extend(int(np.sum(signs[ids, k] == s)) for s in (1, 0, -1))
            line.extend([int(np.sum(extra[ids, k] > EPS)), f"{gains[ids, k].mean():.8f}"])
        print(name, len(ids), *line)
    for name, col in zip(("shape", "level"), np.array(omissions).T):
        print("omission range", name, f"{col.min():.8f}", f"{col.max():.8f}")
    passed = np.sum(signs[:, 0] > 0) >= 6
    print("shape gate", bool(passed), "position gate", bool(passed and np.sum(extra[:, 0] > EPS) >= 6))


def run(wav):
    audit, ref = spectral_b.load(ROOT)
    hashes = {name: digest for digest, name in (line.split(maxsplit=1) for line in
              (ROOT / "close-lead.sha256").read_text(encoding="utf-8").splitlines())}
    lead = ref.links.lead
    lead.verify(wav, hashes)
    pairs = recover(wav, audit, ref.links)
    marks = set.union(*(p.marks() for p in pairs))
    print("distinct B C D", *(sum(c == k for c, _ in marks) for k in "BCD"))
    with sf.SoundFile(wav) as f:
        for radius in (1200, 600):
            print("duration_ms", radius // 50)
            cuts = {}
            for c, t in sorted(marks):
                f.seek(t - radius)
                x = f.read(2 * radius, dtype="float64")[:, "ABCD".index(c)]
                try:
                    cuts[c, t] = features(x, radius, lead.FILTER)
                except ValueError as exc:
                    affected = [p.key for p in pairs if (c, t) in p.marks()]
                    raise ValueError(f"unresolved {affected}") from exc
            values = []
            for p in pairs:
                b = [cuts["B", t] for t in p.b]
                values.append(scores(*(matrices(b, [cuts[p.key[0], t] for t in ticks])
                                       for ticks in (p.original, p.shifted))))
            report(pairs, values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    run(parser.parse_args().wav)
