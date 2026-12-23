"""T-309. Forecast a signed heading change, conditional on paired openings."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import ceil, floor
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convergence as link


def wrap(x):
    return (x + 180) % 360 - 180


@dataclass(frozen=True)
class Trial:
    day: str
    pair: str
    lines: str
    cue: bool
    clean: bool
    agrees: bool
    reliable: bool
    u: float
    v: float
    y: float

    def errors(self):
        u, v, y = self.u, self.v, self.y
        flag = int(self.cue)
        predictions = [v, 0, .75*v+.25*u, .875*v+.125*u, v-.25*flag*v,
                       v-.25*flag*(v+u), v+.25*flag*wrap(u-v), v+.25*flag*(u-v)]
        return abs(wrap(np.array(predictions)-y))


def window(trace, end):
    """Mean heading in degrees and a quality flag for a trailing second."""
    if end < 9 or end >= len(trace):
        return np.nan, False
    angle, pitch = trace[end-9:end+1].T
    z = np.mean(np.exp(1j*angle))
    good = abs(z) >= .90 and np.all(abs(pitch) < 60)
    return (np.angle(z, deg=True) if abs(z) > 1e-12 else np.nan), bool(good)


def shortening(call):
    return sum(call.ici[2:4]) < sum(call.ici[:2])


def predictors(ta, tb, ka, kb, separate):
    readings = [window(ta, ka-80), window(ta, ka-30),
                window(tb, kb-50-separate), window(tb, kb-separate)]
    if not all(ok for _, ok in readings):
        return None
    a, b, c, d = (v for v, _ in readings)
    return wrap(b-a), wrap(d-c)


def trials(pairs, tracks, earlier=0, shift=0, separate=0, validate=False):
    result, losses = [], Counter()
    for a, b, clean in pairs:
        ka, kb = link.index(a)-earlier, link.index(b)-earlier+shift
        ta, tb = tracks[a.tag], tracks[b.tag]
        uv = predictors(ta, tb, ka, kb, separate)
        if validate:
            assert uv == predictors(ta[:ka+1], tb[:kb+1], ka, kb, separate)
            shifted = predictors(ta[:ka+1] + [1.15, 0], tb[:kb+1] - [2.4, 0], ka, kb, separate)
            assert (uv is None) == (shifted is None)
            if uv is not None:
                np.testing.assert_allclose(wrap(np.subtract(uv, shifted)), 0, atol=1e-9)
        if uv is None:
            losses["prior"] += 1
            if validate:
                windows = [ta[ka-89:ka-79], ta[ka-39:ka-29],
                           tb[kb-59-separate:kb-49-separate], tb[kb-9-separate:kb+1-separate]]
                print("abstain", a.line, b.line, "peak absolute pitch",
                      max(np.max(abs(x[:, 1])) for x in windows))
            continue
        h, ok = window(tb, kb)
        future, strong = window(tb, kb+50)
        if not np.isfinite(h+future):
            losses["target"] += 1
            continue
        result.append(Trial(link.DAY[a.tag[:3]], f"{a.tag}>{b.tag}", f"{a.line}/{b.line}",
                            shortening(b), clean, shortening(a) == shortening(b),
                            ok and strong, *uv, wrap(future-h)))
    print("windows earlier, shift, separate (ticks)", earlier, shift, separate,
          "of", len(pairs), "losses", dict(losses))
    return result


def weights(rows):
    sizes = Counter(r.day for r in rows)
    return np.array([1/(len(sizes)*sizes[r.day]) for r in rows])


def score(rows):
    return weights(rows) @ np.array([r.errors() for r in rows])


def show(name, rows):
    if not rows:
        print(name, "empty")
        return
    values = score(rows)
    print(name, len(rows), sum(r.cue for r in rows), len(set(r.day for r in rows)),
          *(f"{x:.8f}" for x in [*values, values[0]-values[-1], values[4]-values[-1]]))


def rotations(rows):
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[r.day, r.pair].append(i)
    gain = weights(rows)*np.array([r.errors()[0]-r.errors()[2] for r in rows])
    options = []
    for key, ii in sorted(blocks.items()):
        flags = [rows[i].cue for i in ii]
        print("ordered pair", *key, "on, total", sum(flags), len(flags))
        options.append([gain[ii] @ np.roll(flags, k) for k in range(len(ii))])
    observed = sum(x[0] for x in options)
    null = np.array([sum(s) for s in product(*options)])
    print("rotated >= actual", sum(null >= observed-1e-10), "/", len(null),
          "ties", sum(abs(null-observed) <= 1e-10))


def bounds(rows):
    """Check the union of every zero and antipode of the wrapped residuals."""
    u, v, y, cue = np.array([(r.u, r.v, r.y, int(r.cue)) for r in rows]).T
    intercept = v-y
    slopes = [cue*(u-v), u-v, -cue*v, -v]
    knots = {0., 1.}
    for slope in slopes:
        for a, b in zip(intercept, slope):
            if b:
                low, high = sorted([a, a+b])
                for k in range(ceil(low/180), floor(high/180)+1):
                    w = (180*k-a)/b
                    if 0 < w < 1:
                        knots.add(w)
    grid = np.array(sorted(knots))
    curves = [abs(wrap(intercept + grid[:, None]*s)) @ weights(rows) for s in slopes]
    for label, loss in zip(("cue", "always", "damp", "constant damp"), curves):
        j = np.flatnonzero(loss <= loss.min()+1e-10)[0]
        print("oracle", label, f"weight {grid[j]:.9f} loss {loss[j]:.9f}")
    for label, control in [("damp", curves[2]), ("always", curves[1])]:
        gain = control - curves[0]
        j = np.flatnonzero(gain >= gain.max()-1e-10)[0]
        print("max gain vs", label, f"at same weight {grid[j]:.9f} gain {gain[j]:.9f}")


def challenge(rows, use, tracks, root):
    """Post hoc sensitivity to intermediate pitch, one recording and weighting."""
    with (root / "S01/sperm-whale-dialogues.csv").open(newline="") as stream:
        rec = {i: x["REC"] for i, x in enumerate(csv.DictReader(stream), 2)}
    lookup = {f"{a.line}/{b.line}": (a, b) for a, b, _ in use}
    stable, other_rec = [], []
    for r in rows:
        a, b = lookup[r.lines]
        ka, kb = link.index(a), link.index(b)
        before = tracks[a.tag][ka-89:ka-29]
        recent = tracks[b.tag][kb-59:kb+1]
        if all(np.all(abs(t[:, 1]) < 60) for t in (before, recent)):
            stable.append(r)
        else:
            print("intermediate pitch screen excludes", r.lines)
        if rec[3510] not in (rec[a.line], rec[b.line]):
            other_rec.append(r)
        if a.line == 3510:
            step = abs(wrap(np.degrees(np.diff(before[:, 0]))))
            pitch = before[:, 1]
            print("3510 max step, starting tick", max(step), ka-89+np.argmax(step))
            print("absolute pitch maxima at ends, full pitch range",
                  max(abs(pitch[:10])), max(abs(pitch[-10:])), min(pitch), max(pitch))
        if not r.cue:
            print("cue off", r.lines, "U minus V", r.u-r.v,
                  "always minus cue", r.errors()[2]-r.errors()[-1])
    gains = [r.errors()[2]-r.errors()[-1] for r in rows]
    print("always minus cue, by event and by date", np.mean(gains), weights(rows) @ gains)
    for name, sample in [("prior-pitch", stable), ("omit-record", other_rec)]:
        show(name, sample)
        bounds(sample)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--check", action="store_true", help="also mask future traces and rotate sensor axes")
    args = parser.parse_args()
    assert wrap(-179-179) == 2 and wrap(179+179) == -2
    files, calls, labels = link.read(args.root)
    traces, spaced = link.select(link.links(calls), calls, labels, files)
    tracks = {}
    for tag, trace in traces.items():
        head = loadmat(files[tag], variable_names=["head"], squeeze_me=True)["head"]
        tracks[tag] = np.column_stack((head[:len(trace)], trace[:, 1]))
    pairs, dropped = [], Counter()
    for x, y, overlap, agreed in spaced:
        if not agreed:
            dropped["disputed"] += 1
        elif (x.role == 1) == (y.role == 1):
            dropped["both" if x.role == 1 else "neither"] += 1
        else:
            a, b = (x, y) if x.role == 1 else (y, x)
            pairs.append((a, b, not overlap))
    use = [p for p in pairs if not {p[0].line, p[1].line}.intersection({2100, 2152})]
    print("spaced", len(spaced), "losses", dict(dropped), "agreed one focal", len(pairs),
          "after #71", len(use))
    rows = trials(use, tracks, validate=args.check)
    print("sample N cue dates repeat hold always25 always12.5 damp mirror arc cue25 repeat-cue damp-cue")
    show("all", rows)
    for day in sorted(set(r.day for r in rows)):
        show(day, [r for r in rows if r.day == day])
        show("omit-"+day, [r for r in rows if r.day != day])
    for attr in ("cue", "clean", "reliable", "agrees"):
        show(attr, [r for r in rows if getattr(r, attr)])
    show("opposite", [r for r in rows if r.u*r.v < 0])
    show("restored", trials(pairs, tracks))
    for shift in (-2, 2):
        show(f"shift B {shift}", trials(use, tracks, shift=shift))
    show("separate", trials(use, tracks, separate=10))
    early = trials(use, tracks, earlier=100)
    common = {r.lines for r in rows} & {r.lines for r in early}
    show("matched", [r for r in rows if r.lines in common])
    show("earlier", [r for r in early if r.lines in common])
    for i, name in [(0, "repeat"), (1, "hold"), (4, "damp")]:
        g = np.array([r.errors()[i]-r.errors()[-1] for r in rows if r.cue])
        print("cue on vs", name, "wins ties losses", sum(g>1e-10), sum(abs(g)<=1e-10), sum(g< -1e-10))
        omit = []
        for j, r in enumerate(rows):
            s = score(rows[:j]+rows[j+1:])
            omit.append((float(s[i]-s[-1]), r.lines))
        print("gain omit one", name, min(omit), max(omit))
    rotations(rows)
    bounds(rows)
    print("post hoc")
    challenge(rows, use, tracks, args.root)
    if args.details:
        print("case pair lines cue clean agrees reliable U V Y | errors in score order")
        for r in rows:
            print("case", r.pair, r.lines, int(r.cue), int(r.clean), int(r.agrees), int(r.reliable),
                  *(f"{x:.9f}" for x in (r.u, r.v, r.y, *r.errors())))


if __name__ == "__main__":
    main()
