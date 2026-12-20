"""T01 / #333. Transfer the #100 buzz-depth choice to the Norwegian 2019 trio."""
import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np
import rdata

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
TRAIN = "241a 241b 243a 244a 245a 248b 250a 259a 259b".split()
TRIO = ("255b", "255c", "255d")
CONTROL = "254a"
M = 60_000  # integer milliseconds


class Minute(NamedTuple):
    tag: str
    row: int
    t: int
    depth: float
    buzz: float
    strokes: float


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S160W release at 0a36e4c")
    raw = rdata.read_rda(path)
    frame = raw["mtab"]
    base = np.asarray(raw["fitBool_baseline"])
    assert base.shape == (len(frame),) and base.dtype.kind == "b"
    tracks = {}
    fields = ["datetime", "depth_first", "BUZZ_pres", "fluken"]
    for key in [*TRAIN, *TRIO, CONTROL]:
        idx = np.flatnonzero(frame.ind == "sw19_" + key)
        values = frame.iloc[idx][fields].to_numpy(dtype=float, na_value=np.nan)
        times = np.rint(values[:, 0] * 1000).astype(np.int64)
        assert np.all(np.diff(times) == M)
        track = {}
        for i, t, (_, z, mark, strokes) in zip(idx, times.tolist(), values.tolist()):
            if base[i] and np.isfinite(z):
                track[t] = Minute(key, int(i) + 1, t, z, mark, strokes)
        print("input", key, "all / baseline / finite depth", len(idx), base[idx].sum(), len(track))
        tracks[key] = track

    def dates(keys):
        return {t // (1440 * M) for k in keys for t in tracks[k]}

    assert dates(TRAIN).isdisjoint(dates((*TRIO, CONTROL)))
    return tracks


def boundary(track, t):
    """Last scheduled boundary by t. Missing data never trigger a search farther back."""
    return t - (t - next(iter(track))) % M


def move(z, layer):
    return min(z + 10, max(z - 10, layer))


class Trial(NamedTuple):
    b: Minute
    donors: tuple
    layers: tuple
    prior: bool
    forecast: tuple  # Motion, Shared, Buzz, Swap
    target: Minute

    @property
    def marked(self):
        return int(self.donors[1].buzz)

    @property
    def informative(self):
        return abs(self.forecast[2] - self.forecast[3]) >= 10

    @property
    def errors(self):
        return tuple(abs(p - self.target.depth) for p in self.forecast)


def trial(tracks, who, t, pair, shift=0):
    """Return one trial or the first failed eligibility gate. Shift is added to A clocks."""
    track = tracks[who]
    b = track.get(t)
    if b is None:
        return "missing B"
    if b.depth < 50:
        return "shallow"
    if t - M not in track or t - 2*M not in track:
        return "history"
    if t + M not in track or t + 2*M not in track:
        return "follow-up"

    donors, layers = [], []
    for key in pair:
        a = tracks[key]
        s = boundary(a, t - 2*M - shift)
        if s not in a or s + M not in a or a[s].buzz not in (0, 1):
            return "donor"
        assert M <= t - (s + M + shift) < 2*M
        donors.append(a[s])
        layers.append((a[s].depth + a[s + M].depth) / 2)
    if donors[0].buzz == donors[1].buzz:
        return "both" if donors[0].buzz else "neither"

    pos = int(donors[1].buzz)
    change = b.depth - track[t - 2*M].depth
    motion = max(0., b.depth + change / 2)
    choices = [move(motion, z) for z in layers]
    guesses = (motion, mean(choices), choices[pos], choices[1 - pos])
    prior = change * (layers[pos] - b.depth) > 0
    return Trial(b, tuple(donors), tuple(layers), prior, guesses, track[t + 2*M])


def select(tracks, shift):
    rows = []
    for key in TRIO:
        pair = [k for k in TRIO if k != key]
        gates = Counter()
        for t in tracks[key]:
            r = trial(tracks, key, t, pair, shift)
            if isinstance(r, str):
                gates[r] += 1
            else:
                gates["informative" if r.informative else "low contrast"] += 1
                rows.append(r)
        print("gate", shift // 1000, key, sum(gates.values()), dict(gates))
    return rows


def numbers(values):
    return " ".join(f"{x:.8f}" for x in values)


def report(label, rows):
    if not rows:
        print(label, "empty")
        return
    losses = np.array([r.errors for r in rows])
    # Over all offsets each B sees each donor label once per trial.
    groups = defaultdict(list)
    for r in rows:
        groups[r.b.tag, tuple(m.tag for m in r.donors)].append(r)
    rotated = []
    for group in groups.values():
        freq = Counter(r.marked for r in group)
        for r in group:
            p = freq[r.marked] / len(group)
            rotated.append(p*r.errors[2] + (1-p)*r.errors[3])
    gains = losses[:, 1] - losses[:, 2]
    print(label, len(rows), numbers([*losses.mean(axis=0), mean(rotated), gains.mean()]),
          "W/T/L", *(int(f.sum()) for f in (gains > 0, gains == 0, gains < 0)))


def details(label, r):
    print("case", label, r.b.tag, r.b.row, *(a.row for a in r.donors), r.target.row,
          r.marked, int(r.informative), int(r.prior),
          numbers([*r.layers, r.b.depth, r.target.depth, *r.forecast, *r.errors]),
          r.b.t % (1440*M), *(r.b.t - a.t - M for a in r.donors))


def remote_check(tracks, rows, show):
    local, remote = [], []
    counts = Counter()
    for r in rows:
        t = boundary(tracks[CONTROL], r.b.t)
        c = trial(tracks, CONTROL, t, [a.tag for a in r.donors])
        if isinstance(c, str):
            counts[c] += 1
        elif [a.row for a in c.donors] != [a.row for a in r.donors]:
            counts["different bins"] += 1
        elif not c.informative:
            counts["low contrast"] += 1
        else:
            local.append(r)
            remote.append(c)
            if show:
                details("remote-for-" + str(r.b.row), c)
    print("remote exclusions", dict(counts), "distinct B minutes", len({c.b.row for c in remote}))
    report("matched local", local)
    report("matched remote", remote)


def features(track, t):
    if any(t - k*M not in track for k in range(6)):
        return None
    recent = [track[t - k*M] for k in (1, 2)]
    if not all(np.isfinite(x.strokes) and x.buzz in (0, 1) for x in recent):
        return None
    z = track[t].depth
    return [z / 200, (z - recent[0].depth) / 50, (z - recent[1].depth) / 100,
            (z - track[t - 5*M].depth) / 200, mean(x.strokes for x in recent) / 5,
            mean(x.buzz for x in recent)]


def train(tracks):
    samples = []
    for key in TRAIN:
        a = tracks[key]
        for t, m in a.items():
            x = features(a, t)
            if x is not None and m.buzz in (0, 1) and t + M in a and t + 2*M in a:
                samples.append((x, a[t + 2*M].depth - m.depth, m.buzz))
    print("complete training minutes", len(samples))
    assert len(samples) >= 50
    return tuple(map(np.array, zip(*samples)))


def history_check(tracks, rows, model, show):
    """Estimate B's displacement and each donor's prior odds on other dates."""
    x, moves, flags = model
    errors = []
    for r in rows:
        states = [features(tracks[m.tag], m.t) for m in (r.b, *r.donors)]
        if None in states:
            continue
        b, a1, a2 = [np.argsort(((x - state)**2).sum(axis=1), kind="stable")[:50]
                     for state in states]
        own = max(0., r.b.depth + np.median(moves[b]))
        choices = [move(own, layer) for layer in r.layers]
        n = np.array([flags[a1].sum(), flags[a2].sum()])
        odds = (n + 1) / (51 - n)
        context = np.average(choices, weights=odds)
        guesses = np.array([own, context, choices[r.marked]])
        errors.append(abs(guesses - r.target.depth))
        if show:
            print("history", r.b.row, numbers([*n, *guesses, *errors[-1]]))
    print("history scored / missing", len(errors), len(rows) - len(errors))
    if errors:
        print("history MAE own / context / buzz", numbers(np.mean(errors, axis=0)))


def disjoint(rows):
    used, until = set(), {}
    for r in sorted(rows, key=lambda x: (x.b.t, x.b.tag)):
        mark = r.donors[r.marked].row
        if mark not in used and r.b.t >= until.get(r.b.tag, 0):
            yield r
            used.add(mark)
            until[r.b.tag] = r.target.t


def rotation_count(rows):
    totals = []
    for k in TRIO:
        group = [r for r in rows if r.b.tag == k]
        if group:
            totals.append([sum(r.errors[2 if r.marked == group[i-j].marked else 3]
                               for i, r in enumerate(group)) for j in range(len(group))])
    observed = sum(x[0] for x in totals)
    count = sum(sum(x) <= observed + 1e-9 for x in product(*totals))
    print("rotations tying or beating Buzz", count, "of", np.prod(list(map(len, totals))))


def checks(tracks, rows):
    print("distinct marked bins", len({r.donors[r.marked].row for r in rows}))
    for k in TRIO:
        report("recipient " + k, [r for r in rows if r.b.tag == k])
        report("omit " + k, [r for r in rows if r.b.tag != k])
    for h in sorted({r.b.t // (60*M) for r in rows}):
        report(f"omit {h % 24} UTC", [r for r in rows if r.b.t // (60*M) != h])
    report("no prior approach", [r for r in rows if not r.prior])
    before, missing = [], 0
    for r in rows:
        t, b = r.b.t, tracks[r.b.tag]
        if any(t - k*M not in b for k in range(3, 6)):
            missing += 1
            continue
        z = b[t - 3*M].depth
        if (z - b[t - 5*M].depth) * (r.layers[r.marked] - z) <= 0:
            before.append(r)
    print("earlier history missing", missing)
    report("no approach before cue minute", before)
    report("disjoint", list(disjoint(rows)))
    cutoff = max(tracks["255d"]) - 30*M
    trimmed = [r for r in rows if (r.b.tag != "255d" or r.target.t <= cutoff)
               and all(a.t + M <= cutoff for a in r.donors if a.tag == "255d")]
    report("trim 255d", trimmed)
    if rows:
        rotation_count(rows)
        for q in sorted({r.b.t // (15*M) for r in rows}):
            report(f"omit {q % 96} UTC quarter", [r for r in rows if r.b.t // (15*M) != q])
        # Absolute loss is linear between residual zero crossings.
        shared, buzz, target = np.array([(r.forecast[1], r.forecast[2], r.target.depth)
                                        for r in rows]).T
        w = np.clip((target - shared) / (buzz - shared), 0, 1)
        best, weight = min((np.mean(abs(target - shared - a*(buzz - shared))), a)
                           for a in [0., 1., *w])
        print("best hindsight blend weight / MAE / gain",
              numbers([weight, best, np.mean(abs(target - shared)) - best]))


def main(path, show, training_only):
    tracks = load(path)
    model = train(tracks)
    if training_only:
        return
    c, d = tracks["255c"], tracks["255d"]
    same = [t for t in c.keys() & d.keys() if c[t].buzz in (0, 1) and d[t].buzz in (0, 1)]
    print("c/d aligned / unequal marks / median depth gap", len(same),
          sum(c[t].buzz != d[t].buzz for t in same),
          median(abs(c[t].depth - d[t].depth) for t in same) if same else "NA")
    print("n Motion Shared Buzz Swap mean-rotation saving (metres), wins / ties / losses")
    for shift in (0, -M, M):
        rows = select(tracks, shift)
        info = [r for r in rows if r.informative]
        report(f"all {shift // 1000}", rows)
        report(f"informative {shift // 1000}", info)
        if show:
            for r in rows:
                details(shift // 1000, r)
        if shift == 0:
            checks(tracks, info)
            remote_check(tracks, info, show)
            history_check(tracks, info, model, show)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--training-only", action="store_true")
    args = parser.parse_args()
    main(args.archive, args.details, args.training_only)
