"""T03. Can a different peak ordering recover the marked May continuations?"""
import argparse
from collections import Counter
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf
from scipy.signal import sosfiltfilt

HERE = Path(__file__).resolve().parent
T03 = runpy.run_path(str(HERE.parent / "boundary.py"))
FS, MS = T03["FS"], T03["MS"]
WINDOW = np.arange(-MS, MS + 1)
GRID = np.arange(900, 36001)


def samples(times):
    return np.array([round(FS * t) for t in times], dtype=int)


def valid(times):
    return all(isinstance(t, (int, float)) and np.isfinite(t) and t >= 0 for t in times) and all(
        a < b for a, b in zip(times, times[1:]))


def positive(times):
    return len(times) >= 8 and valid(times[:8]) and times[7] - times[4] <= .600


def ordered(groups):
    """Earliest possible triple. Moving any choice later cannot help its successors."""
    path = []
    for group in groups:
        valid_positions = group[group >= (path[-1] + 900 if path else 900)]
        if not len(valid_positions):
            return None
        path.append(int(valid_positions[0]))
    return tuple(path)


class Unavailable(Exception):
    """The file lacks the required window or template energy."""


def proposals(file, prefix):
    if len(prefix) != 5 or not valid(prefix):
        raise ValueError("Invalid prefix")
    try:
        return Audit(file, prefix)
    except Unavailable:
        return None


class Audit:
    """Recheck the gates before suppression, using only the five prefix times."""

    def __init__(self, file, prefix):
        marks = samples(prefix)
        start = max(0, marks[0] - 1200)
        self.zero = marks[-1] - start
        self.anchor = prefix[-1]
        self.raw, rate = sf.read(file, start=int(start), stop=int(marks[-1] + 157200))
        if rate != FS or self.raw.ndim != 1:
            raise ValueError("Expected 60 kHz mono sound")
        if marks[0] - start < 120 or self.zero + 36060 >= len(self.raw):
            raise Unavailable("Incomplete search")
        self.x = sosfiltfilt(T03["BAND"], self.raw)
        centers = [self.center(t - marks[-1]) for t in marks]
        self.floor = .2 * np.median(np.abs(self.x[centers]))
        templates = self.x[np.array(centers)[:, None] + WINDOW]
        norms = np.linalg.norm(templates, axis=1)
        if self.floor <= 0 or np.any(norms == 0):
            raise Unavailable("Empty reference")
        self.bank = templates / norms[:, None]
        after = T03["search"](file, prefix)["after"]
        self.scores = {round(ms * MS): float(score) for ms, score in after}

    def center(self, offset):
        area = self.zero + offset + WINDOW
        return int(area[np.argmax(np.abs(self.x[area]))])

    def kept(self, cut=.70):
        return np.array(sorted(p for p, s in self.scores.items() if s >= cut), dtype=int)

    def gates(self, positions):
        area = self.x[self.zero + positions[:, None] + WINDOW]
        norm = np.maximum(np.linalg.norm(area, axis=1), 1e-15)
        cos = np.sort(np.abs(area @ self.bank.T) / norm[:, None], axis=1)
        return np.abs(area[:, MS]) >= self.floor, cos[:, -2], cos[:, -1]

    def assess(self, targets, cut=.70):
        """Reveal the three times only now, using #7's unrounded annotation clock."""
        kept = self.kept(cut)
        available, found = [], []
        for t in targets:
            delay = (t - self.anchor) * 1000
            near = GRID[np.abs(GRID / MS - delay) <= 2]
            loud, second, _ = self.gates(near)
            available.append(near[loud & (second >= cut)])
            found.append(kept[np.abs(kept / MS - delay) <= 2])
        path = ordered(available)
        hit = ordered(found) is not None
        if hit and path is None:
            raise ValueError("Retained triple outside the bound")
        return hit, path, found


def blockers(audit, times, path):
    marks = samples(times[5:8]) - round(times[4] * FS)
    _, _, found = audit.assess(times[5:8])
    for index, (p, nearby, mark) in enumerate(zip(path, found, marks), 6):
        if len(nearby):
            continue
        score = float(audit.gates(np.array([p]))[1][0])
        rivals = sorted((v for v in audit.scores if abs(v-p) < 900 and audit.scores[v] >= .70),
                        key=lambda v: (-audit.scores[v], v))
        print("Target", index, "earliest feasible minus mark, score", p-mark, round(score, 6))
        for v in rivals:
            print("Retained minus mark, score, higher priority", v-mark, round(audit.scores[v], 6),
                  (-audit.scores[v], v) < (-score, p))


def controls(file, rows):
    times = rows[57]
    for k in (9, 17):
        prefix, target = times[k-5:k], times[k:k+3]
        audit = Audit(file, prefix)
        hit, path, _ = audit.assess(target)
        print("Row 57 at click", k, "recovered and possible", hit, path is not None)
        offsets = samples(target) - round(prefix[-1] * FS)
        if k == 9:
            errors = [audit.kept() - t for t in offsets]
            print("Nearest retained minus marks 10-12 in samples",
                  *[e[np.abs(e).argmin()] for e in errors])
        else:
            t = offsets[1]
            neighbor = round(rows[58][0] * FS) - round(prefix[-1] * FS)
            print("Neighbor minus target, mark and center", neighbor - t,
                  audit.center(neighbor) - audit.center(t))
            if sf.info(file).subtype != "PCM_16":
                raise ValueError("Expected 16-bit PCM")
            area = audit.raw[audit.zero+t-182:audit.zero+t+183] * 32768
            print("Negative and positive limits", (area == -32768).sum(), (area == 32767).sum())
            near = GRID[np.abs(GRID / MS - (target[1] - prefix[-1])*1000) <= 2]
            _, second, first = audit.gates(near)
            print("Best one and second", round(float(first.max()), 6), round(float(second.max()), 6))


def main(root):
    calls, labels = T03["inventory"](root)
    T03["audit"](calls, labels)
    days = {"May20": Counter(), "May23": Counter()}
    totals = {cut: Counter() for cut in (.60, .70, .80)}
    omit = Counter()
    for file, rows in labels.items():
        counts = days["May23" if file.stem.startswith("sw143") else "May20"]
        for row, times in rows.items():
            if len(times) < 5:
                continue
            counts["eligible"] += 1
            audit = proposals(file, times[:5])
            if audit is None:
                counts["uncovered"] += 1
                continue
            if not positive(times):
                continue
            for cut, total in totals.items():
                found, path, _ = audit.assess(times[5:8], cut)
                values = dict(positive=1, found=int(found), possible=int(path is not None))
                total.update(values)
                if cut == .70:
                    counts.update(values)
                    if file.stem != "sw140a_Coda_16":
                        omit.update(values)
                    if path and not found:
                        print("Recoverable by reordering", file.stem, row)
                        blockers(audit, times, path)
        if file.stem == "sw140b_Coda_28":
            controls(file, rows)
    for day, counts in days.items():
        print(day, dict(counts))
    for cut, total in totals.items():
        print("Cut", cut, dict(total))
    print("Omit a16", dict(omit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
