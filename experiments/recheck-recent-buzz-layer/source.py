"""Read the pinned S160W measurement data. No R code or network access."""
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))
MINUTE = 60_000
CLASSES = ("shallower", "deeper", "elsewhere", "no-start")


@dataclass(frozen=True)
class Mark:
    time: int
    depth: float
    flag: float
    covered: bool
    row: int


def load(path):
    import rdata

    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("S160W digest mismatch")
    decoded = rdata.read_rda(path)
    table = decoded["mtab"]
    mask = decoded["fitBool_baseline"]
    if len(mask) != len(table):
        raise ValueError("Baseline mask length mismatch")
    tags = {tag: [] for pair in PAIRS for tag in pair}

    def numeric(value):
        import pandas

        return float("nan") if pandas.isna(value) else float(value)

    for row, (mark, covered) in enumerate(
        zip(table[["ind", "datetime", "depth_first", "BUZZ_pres"]].itertuples(index=False, name=None), mask),
        1,
    ):
        ind, stamp, depth, flag = mark
        tag = str(ind).removeprefix("sw19_")
        if tag in tags:
            tags[tag].append(Mark(round(float(stamp) * 1000), numeric(depth), numeric(flag),
                                  numeric(covered) == 1, row))
    for tag, marks in tags.items():
        marks.sort(key=lambda mark: mark.time)
        if not marks or any(right.time - left.time != MINUTE for left, right in zip(marks, marks[1:])):
            raise ValueError(f"Unexpected minute grid for {tag}")
    return tags


def valid(mark):
    return mark.covered and isfinite(mark.depth)
