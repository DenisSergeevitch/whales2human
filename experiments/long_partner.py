"""T-1133. Measure only the March 2019 GOPR4048 panels in the pinned PDF."""
from dataclasses import dataclass
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np
import pymupdf
from scipy.ndimage import convolve, maximum_filter

SHA = "d7d72431665fa01f52a395cb43787cb6db12732157dc3e6286a035a2f331a9ee"
# Left tick is x=80. Each horizontal axis covers 31 s in 1900 px.
# The lower panel is 140 px for 0.4 s. Each point starts an interval.
PX = 31 / 1900
PY = .4 / 140
DT = max(.050, 2*PX)
RGB = {"E": (148, 103, 189), "C": (214, 39, 40),
       "D": (31, 119, 180), "?": (255, 127, 14)}
# Manual audit of candidate group numbers on slides 13–14, including
# disqualified groups. ? denotes an explicit unknown. The middle pair
# at 416/417 is not ordered. No missing label gets a name.
UNKNOWN = {408, 414, 426}
SHARED = {411, 412, 413, 416, 417, 418, 419, 425, 429, 430}
# X slices on each native lower strip. Include both sides of close
# boundaries and the possible response 429 even though it ends in overlap.
# (group, provisional source, left, right)
WINDOWS = [
    [(406, "E", 760, 880), (407, "E", 1240, 1340),
     (409, "D", 1720, 1820), (410, "C", 1780, 1880)],
    [(415, "E", 690, 790), (420, "E", 1710, 1820)],
    [(421, "C", 160, 260), (422, "E", 400, 520), (423, "E", 710, 800),
     (424, "C", 780, 860), (427, "E", 1460, 1560), (428, "C", 1555, 1660),
     (429, "E", 1720, 1830)],
]


def dots(strip, role):
    # Local maxima of coloured disk coverage separate the dots from lines.
    mask = np.max(np.abs(strip.astype(int) - RGB[role]), axis=2) < 24
    i, j = np.ogrid[-5:6, -5:6]
    score = convolve(mask.astype("int16"), (i*i+j*j <= 22).astype("int16"),
                     mode="constant")
    peaks = np.argwhere((score == maximum_filter(score, 5)) & (score >= 43))
    kept = []
    for y, x in sorted(peaks, key=lambda p: -score[tuple(p)]):
        if all((u-x)**2 + (v-y)**2 > 20 for u, v in kept):
            kept.append((int(x), int(y)))
    return sorted(kept)


@dataclass(frozen=True)
class Mark:
    number: int
    role: str
    start: float
    end: float
    gaps: tuple  # heights in pixels, ratios cancel the scale


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the archived Giraudet and Besnehard slides")
    result = {}
    with pymupdf.open(path) as pdf:
        for j, (xref, windows) in enumerate(zip((105, 116, 117), WINDOWS)):
            panel = pymupdf.Pixmap(pdf, xref)
            rgb = np.frombuffer(panel.samples, np.uint8).reshape(500, 2000, 3)
            strip = rgb[310:450]
            blue = dots(strip, "D")
            if (j == 0 and not all(1720 < x < 1820 for x, _ in blue)) or (j and blue):
                raise ValueError("Recheck third-source assignment")
            for number, role, left, right in windows:
                pts = dots(strip[:, left:right], role)
                times = [30*j + (left+x-80)*PX for x, _ in pts]
                h = tuple(140-y for _, y in pts)
                # Each measured interval except the last has two visible x values.
                if len(h) < 4 or any(abs(b-a-g*PY) > 2*PX for a, b, g in
                                     zip(times, times[1:], h)):
                    raise ValueError(f"Review interval markers for {number}")
                result[number] = Mark(number, role, times[0], times[-1]+h[-1]*PY, h)
    return result


def clean_marks(marks):
    blocked = SHARED | UNKNOWN
    for a, b in [(409, 410), (423, 424)]:
        x, y = marks[a], marks[b]
        margin = y.start - x.end
        alternate = y.start - (x.start + sum(x.gaps)*PY)
        uncertainty = 2*DT + 2*PY
        print(f"{a}/{b} start minus end {margin:.4f} s, summed {alternate:.4f} s, "
              f"stress [{margin-uncertainty:.4f}, {margin+uncertainty:.4f}]")
        if margin <= uncertainty:
            blocked = blocked | {a, b}
    isolated = [x for i, x in marks.items() if i not in blocked]
    assert blocked | {x.number for x in isolated} == set(range(406, 431))
    print("isolated (group, clicks)", [(x.number, len(x.gaps)+1) for x in isolated])
    return isolated


def distance(a, b, extended):
    pairs = list(zip(a.gaps[:4], b.gaps[:4]))
    if extended:
        k = min(4, len(a.gaps)-4)
        pairs.extend(zip(a.gaps[-k:], b.gaps[-k:]))
    total = low = high = 0.
    for x, y in pairs:
        total += abs(log(x/y))
        l, r = log((x-2)/(y+2)), log((x+2)/(y-2))
        low += max(0., l, -r)
        high += max(abs(l), abs(r))
    return total, low, high


def predict(a, history):
    # At cue onset only, two different earlier voices, latest first.
    refs = {}
    for b in sorted(history, key=lambda x: -x.end):
        if b.role != a.role and 2*DT+2*PY < a.start-b.end < 60-2*DT-2*PY:
            refs.setdefault(b.role, b)
    if len(refs) != 2:
        return None
    pair = list(refs.values())
    picks = [pair[0].role, min(pair, key=lambda b: abs(len(b.gaps)-len(a.gaps))).role]
    stable = []
    for extended in (False, True):
        scores = [distance(a, b, extended) for b in pair]
        best = int(scores[1][0] < scores[0][0])
        picks.append(pair[best].role)
        stable.append(scores[best][2] < scores[1-best][1])
    return [b.number for b in pair], picks, stable


def next_source(a, marks):
    # Require every intervening group to be accounted for. The first
    # well-labelled other start can be used even if it ends in overlap.
    for i in range(a.number+1, 431):
        if i not in marks:
            return None
        b = marks[i]
        if b.role != a.role:
            lag = b.start-a.end
            if 2*DT+2*PY < lag < 5-2*DT-2*PY:
                return b.role
            return None
    return None


def reversal_check(a, recent, other):
    """Post-score witnesses inside the two-pixel box. Absence is not a stability proof."""
    rng = np.random.default_rng(20190326 + a.number)

    def perturb(mark):
        g = np.array(mark.gaps)
        return np.log(g + rng.choice([-2, 2], (16384, len(g))))

    x, y, z = map(perturb, (a, recent, other))

    def advantage(sl):
        return (np.abs(x[:, sl]-z[:, sl]) - np.abs(x[:, sl]-y[:, sl])).sum(axis=1)

    opening = advantage(slice(4))
    extended = opening + advantage(slice(-min(len(a.gaps)-4, 4), None))
    return [bool(v.min() < 0 < v.max()) for v in (opening, extended)]


def test(marks, cues, history):
    decisions = {}
    for a in cues:
        if len(a.gaps) < 5:
            continue
        past = [b for b in history if b.end < a.start]
        forecast = predict(a, past)
        assert forecast == predict(a, history)
        if forecast:
            decisions[a] = forecast
    print("eligible before outcomes", len(decisions))
    if not decisions:
        print("No accuracy denominator")
        return
    hits = [0]*4
    rescues = harms = scored = 0
    for a, (refs, picks, stable) in decisions.items():
        b = next_source(a, marks)
        print(a.number, "refs", refs, "picks", "".join(picks), "stable", stable,
              "next", b or "unresolved")
        print("both choices witnessed under perturbation",
              reversal_check(a, marks[refs[0]], marks[refs[1]]))
        if b is not None:
            scored += 1
            hits = [n+(k == b) for n, k in zip(hits, picks)]
            rescues += picks[2] != b and picks[3] == b
            harms += picks[2] == b and picks[3] != b
    print("scored", scored, "hits: recent, length, prefix, extended", hits,
          "rescues", rescues, "harms", harms)


def main(path):
    marks = read(path)
    clean = clean_marks(marks)
    print("Strict")
    test(marks, clean, clean)
    print("Exploratory only: allow overlapping 409 as a reference")
    test(marks, clean, clean+[marks[409]])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
