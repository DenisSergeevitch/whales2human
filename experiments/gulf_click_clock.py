"""T-180. Check tag bars against deployment clocks before testing bout ends."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from io import BytesIO
import logging
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader

H = "2ac583b3daf12801f219753bdebdc572f39524a7354894a5c5e0f49c2aa64669"
M = "3a0621d8abd590db467b40229a243eba8f4c9ee70bb5c5c414ccc4322e15b016"
# Nonempty bars, top to bottom. Omit blank 206a (no green coverage).
TAGS = """207a 206c 202a 201b 197b 197a 173b 167a 165b 165a 164a 163a 162a
156a 254c 254b 254a 253a 249a 248a 240c 240a 239b 239a 238b 238a 237a 235c
209c 208b 204 200""".split()
# Miller Table 1, local minutes extended past midnight.
FIELD = {"254a": (613, 1305), "254b": (628, 1372), "254c": (634, 1376),
         "165a": (815, 1819), "165b": (818, 1805)}
WARD = {"254a": 669, "254b": 628, "254c": 634, "165a": 966}
PHASE = {"254": (736, 860), "165": (1021, 1141)}
STEP = 23*60/(909-201)  # 09 through next 08


def time(x):
    return 540+(x-201)*STEP


def read(path, expected, page, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check release {expected}")
    obj = PdfReader(path).pages[page-1]["/Resources"]["/XObject"][key]
    return Image.open(BytesIO(obj.get_data()))


def runs(mask):
    change = np.diff(np.r_[0, mask, 0].astype(int))
    return list(zip(np.where(change == 1)[0], np.where(change == -1)[0]-1))


@dataclass
class Bar:
    lo: int
    hi: int
    on: list

    def cue(self):
        flag = np.zeros(self.hi-self.lo+1)
        for start, end in self.on:
            if end-start >= 2 and end < self.hi:
                flag[end+1-self.lo] = 1
        return flag


def extract(path, cutoff=80):
    im = read(path, H, 10, "/Im9")
    r, g, b = np.array(im, int).transpose(2, 0, 1)
    green = (g-r > 80) & (g-b > 80)
    ink = np.asarray(im.convert("L")) < cutoff
    rows = runs(green[:, 175:925].sum(axis=1) > 5)
    bars = {}
    for key, (u, v) in zip(TAGS, rows, strict=True):
        x = np.where(green[u:v+1, 175:925])[1]+175
        lo, hi = x.min(), x.max()
        # Choose the scanline with most ink inside each band.
        j = u+np.argmax(ink[u:v+1, lo:hi+1].sum(axis=1))
        on = runs(ink[j] & (np.arange(im.width) >= lo) & (np.arange(im.width) <= hi))
        bars[key] = Bar(lo, hi, on)
    return bars


def clock_gate(bars, path):
    good = []
    for key, (start, end) in FIELD.items():
        tag = bars[key]
        dates = np.array([time(tag.lo), time(tag.hi)])
        error = dates - [start, end]
        print(key, "limits, field residuals, Ward start residual, first ink, periods",
              *dates.round(1), *error.round(1),
              round(dates[0]-WARD[key], 1) if key in WARD else "NA",
              round(time(tag.on[0][0]), 1), len(tag.on))
        if max(abs(error)) <= 15:
            good.append(key)
    # Miller Figure 1. Merge tiny red interruptions at green buzz markers.
    r, g, b = np.array(read(path, M, 6, "/Im0"), int).transpose(2, 0, 1)
    red = (r > 140) & (r > g+80) & (r > b+80)
    spans = []
    for left, right in runs(red[100:440].any(0)):
        if spans and left-spans[-1][1] <= 4:
            spans[-1][1] = right
        else:
            spans.append([left, right])
    assert len(spans) == 5
    ref = 960+(np.array(spans)-126)*240/(714-126)
    on = time(np.array(bars["165b"].on))
    # Compare complete bar sequences starting at each possible bout.
    for delta in [0, -30, 30]:
        errors = [on[i:i+5]+delta-ref for i in range(len(on)-4)]
        best = min(errors, key=lambda a: abs(a).max())
        print("165b offset, max absolute error, edges within 10 min",
              delta, round(abs(best).max(), 2), (abs(best) <= 10).sum())
        if delta == 0:
            print("edge residuals", best.round(1).tolist())
            if abs(best).max() > 10 and "165b" in good:
                good.remove("165b")
    for key in ["165a", "165b"]:
        blocks = time(np.array(bars[key].on))
        print(key, "overlaps with exposure before/after 17:31",
              *[int(np.sum((blocks[:, 0] < end) & (blocks[:, 1] > start)))
                for start, end in [(1021, 1051), (1051, 1141)]])
    print("compatible boundaries and checks", *good)
    return good


def decisions(tag, rejected):
    for start, end in tag.on:
        if start == tag.lo:
            rejected["censored runs"] += 1
            continue
        for t in range(start+4, end+1, 5):
            if t+5 > tag.hi:
                rejected["short follow-up"] += 1
                continue
            yield t, int(t-start+1), int(end < t+5)


def train(bars, verbose):
    counts = defaultdict(list)
    rejected = Counter()
    for key, tag in bars.items():
        if key not in FIELD:
            for _, age, y in decisions(tag, rejected):
                counts[age].append(y)
    if verbose:
        print("training bars", len(bars)-len(FIELD), dict(rejected))
        for age, obs in sorted(counts.items()):
            print("age, exits, n", age, sum(obs), len(obs))
    return {k: (sum(v)+1)/(len(v)+2) for k, v in counts.items() if len(v) >= 10}


def restrict(tag, key):
    a, b = FIELD[key]
    lo = max(tag.lo, int(np.ceil(201+(a-540)/STEP)))
    hi = min(tag.hi, int(np.floor(201+(b-540)/STEP)))
    bouts = [(max(x, lo), min(y, hi)) for x, y in tag.on if y >= lo and x <= hi]
    return Bar(lo, hi, bouts)


def evaluate(label, bars, probs, keys, details=False, move=0, drop=False,
             translate=False, primary=False, verbose=False, clock=0):
    rng = np.random.default_rng(165)
    groups = []
    for date, (start, end) in PHASE.items():
        tags = {k: restrict(bars[k], k) if primary else bars[k]
                for k in keys if k[:3] == date}
        if len(tags) < 2:
            continue
        offsets = {k: round((FIELD[k][0]-WARD.get(k, FIELD[k][0]))/STEP)
                   if translate else 0 for k in tags}
        if clock:
            offsets["254c"] += clock
        # One rotation per tag in each draw. First row keeps observed alignment.
        shifts = {}
        for k, tag in tags.items():
            f = tag.cue()
            indices = np.r_[0, rng.integers(1, len(f), 999)]
            shifts[k] = f[(np.arange(len(f))[None, :]-indices[:, None]) % len(f)]
        per_tag = []
        for b, tag in tags.items():
            rejected = Counter()
            rows = []
            shared = 0
            for t, age, y in decisions(tag, rejected):
                if age not in probs:
                    rejected["sparse age"] += 1
                    continue
                if drop and start-15 <= time(t+offsets[b]) <= end+15:
                    rejected["phase"] += 1
                    continue
                cues, names = [], []
                together = False
                for a, other in tags.items():
                    if a == b:
                        continue
                    u = t+offsets[b]-offsets[a]-move
                    if u-9 < other.lo or u > other.hi:
                        continue
                    i = u-other.lo
                    f = shifts[a][:, i-6:i-1].max(axis=1)
                    # A's first blank j follows three inked columns.
                    # Did B's current bout already cover all three?
                    for j in np.flatnonzero(shifts[a][0, i-6:i-1])+t-6:
                        together |= j-3 >= t-age+1
                    names.append(f"{a}={int(f[0])}")
                    cues.append(f)
                if not cues:
                    rejected["no donor"] += 1
                    continue
                shared += int(together)
                p = probs[age]
                high = min(.99, p+.15)
                q = p+(high-p)*np.mean(cues, axis=0)
                if details:
                    print("case", label, b, t, age, ",".join(names), y,
                          f"{p:.8f}", f"{q[0]:.8f}")
                rows.append([y, q[0] > p, int(p >= .5) != y, int(q[0] >= .5) != y,
                             (y-p)**2, (y-high)**2, *((y-q)**2)])
            if not rows:
                print(label, b, "no cases", dict(rejected))
                continue
            block = np.array(rows)
            means = block[:, 4:].mean(0)
            if verbose:
                print(label, b, "n exits cues cued_exits errors0 errors1",
                      len(rows), int(block[:, 0].sum()), int(block[:, 1].sum()),
                      int(block[:, 0]@block[:, 1]), *block[:, 2:4].sum(0).astype(int),
                      "base always cue", *means[:3].round(6), dict(rejected))
            if label.startswith("clock"):
                print(label, b, "n cues together exits_after_cue", len(rows),
                      int(block[:, 1].sum()), shared, int(block[:, 0]@block[:, 1]))
            per_tag.append(means)
        if per_tag:
            groups.append(np.mean(per_tag, axis=0))
            report(label, date, groups[-1])
    if len(groups) > 1:
        report(label, "equal-date", np.mean(groups, axis=0))


def report(label, group, losses):
    tail = (1+np.sum(losses[3:] <= losses[2]+1e-14))/1000
    print(label, group, "base always cue gain tail", *losses[:3].round(7),
          round(losses[0]-losses[2], 7), tail)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hildebrand", type=Path)
    parser.add_argument("miller", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    bars = extract(args.hildebrand)
    good = clock_gate(bars, args.miller)
    probs = train(bars, True)
    evaluate("field", bars, probs, good, args.details, primary=True, verbose=True)
    for shift in (-1, 1):
        evaluate(f"donor{shift:+d}", bars, probs, good, move=shift, primary=True)
    evaluate("outside", bars, probs, good, drop=True, primary=True)
    for cutoff in (64, 100):
        alt = extract(args.hildebrand, cutoff)
        evaluate(f"ink{cutoff}", alt, train(alt, False), good, primary=True)
    for delta in range(-3, 4):
        evaluate(f"clock{delta:+d}", bars, probs, good, primary=True, clock=delta)
    evaluate("plotted", bars, probs, FIELD, args.details, verbose=True)
    evaluate("translated", bars, probs, FIELD, args.details, translate=True, verbose=True)


if __name__ == "__main__":
    main()
