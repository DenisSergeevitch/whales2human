"""Audit shared minute records in #160 and #163. No fitted models."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from pathlib import Path

import rdata


HASH = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
MIN = 60000  # exact milliseconds on these clocks


@dataclass(frozen=True)
class Bin:
    tag: str
    ms: int
    position: int  # one-based position in mtab, used by #160
    label: int     # original R row name, used by #163
    depth: float
    buzz: int

    @property
    def key(self):
        return self.tag, self.ms


def load(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected the pinned Wensveen et al. supplement")
    raw = rdata.read_rda(path)
    m, mask = raw["mtab"], raw["fitBool_baseline"]
    fields = ["ind", "datetime", "depth_first", "BUZZ_pres", "fluken", "DW_2h", "UPAS_2h", "TS"]
    if len(m) != 17710 or not m.index.is_unique or mask.dtype.kind != "b":
        raise ValueError("Unexpected rows or baseline mask")
    series = {tag: {} for pair in PAIRS.values() for tag in pair}
    last = {}
    for pos, (row, use) in enumerate(zip(m[fields].itertuples(), mask, strict=True), 1):
        tag = row.ind.removeprefix("sw19_")
        if tag not in series:
            continue
        t = round(row.datetime * 1000)
        if t != row.datetime * 1000 or (tag in last and t-last[tag] != MIN):
            raise ValueError(f"Check clock on {tag} at position {pos}")
        last[tag] = t
        if use:
            # On this exact release every selected baseline field is complete.
            if not all(map(isfinite, row[3:])) or row.BUZZ_pres not in (0, 1):
                raise ValueError(f"Missing baseline measurement at {pos}")
            series[tag][t] = Bin(tag, t, pos, int(row.Index), row.depth_first, int(row.BUZZ_pres))
    if not all(series.values()):
        raise ValueError("Missing deployment")
    return series


def covered(series, start, end):
    return all(t in series for t in range(start, end+1, MIN))


def select(a, b):
    # Map each B decision to the exact donor bins used in each paper.
    delayed, layer = {}, {}
    phase = min(a) % MIN
    for t, target in b.items():
        end = t - (t-phase) % MIN   # latest completed A minute ends here
        late = end - 12*MIN        # last delayed cue starts here
        if (covered(b, t-10*MIN, t)
                and covered(a, late-11*MIN, end-MIN)):
            delayed[target] = (a[late-MIN], a[late])
        recent = end - 2*MIN       # one full minute between cue end and decision
        if (covered(b, t-5*MIN, t+MIN)
                and covered(a, recent-5*MIN, recent+MIN)):
            depth = (a[recent].depth + a[recent+MIN].depth)/2
            if min(depth, target.depth) >= 100 and abs(depth-target.depth) >= 50:
                layer[target] = (a[recent],)
    return delayed, layer


def summarize(label, delayed, layer, both_directions=None):
    d, l = [{b.key for b in study} for study in (delayed, layer)]
    cues, recent = [{a.key for window in study.values() for a in window}
                    for study in (delayed, layer)]
    positive = {a.key for window in layer.values() for a in window if a.buzz}
    # A at one decision is B at a different decision in the reverse direction.
    outcomes = d if both_directions is None else {b.key for b in both_directions}
    shared = len(d & l)
    pct = lambda n: f"{100*shared/n:.2f}" if n else "NA"
    print(label, len(d), len(l), shared, len(d | l), pct(len(d)), pct(len(l)),
          len(cues), len(recent), len(cues & recent), len(cues & positive),
          len(outcomes & recent), len(outcomes & positive), len(positive),
          len(cues & outcomes & positive))


def main(path, details):
    series = load(path)
    studies = [{}, {}]
    print("B/group D L both union %D %L A_D A_L common_A common_A+ L_A_as_D_B L_A+_as_D_B L_A+ triple+")
    for group, pair in PAIRS.items():
        by_group = [{}, {}]
        directions = {b: select(series[a], series[b]) for b, a in (pair, pair[::-1])}
        for rows in directions.values():
            for dest, sample in zip(by_group, rows):
                dest.update(sample)
        for b, rows in directions.items():
            summarize(b, *rows, both_directions=by_group[0])
        summarize(f"group:{group}", *by_group)
        for dest, sample in zip(studies, by_group):
            dest.update(sample)
    summarize("all", *studies)
    for group, pair in PAIRS.items():
        summarize(f"omit:{group}", *({b: w for b, w in study.items() if b.tag not in pair}
                                     for study in studies))
    if details:
        for pr, study in zip((160, 163), studies):
            for b, window in study.items():
                print("case", pr, b.tag, b.ms, b.position, b.label, b.buzz,
                      *(f"{a.tag}:{a.ms}:{a.position}:{a.label}:{a.buzz}" for a in window))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.supplement, args.details)
