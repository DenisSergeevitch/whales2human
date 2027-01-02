"""Recount the short-delay trials without audio or scientific Python packages."""

import argparse
import csv
import hashlib
from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
LOCK = "6d8c73aeb4f1b854941421d5bb3f4bfbcd4c127da030d419f215db55123529dc"
SHIFTS = (0, -300, 300, -600, 600, -1600, 1600)


def extract(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != LOCK:
        raise ValueError("unlocked forecasts")
    print("region\tp1\tp2\tp3\tp4\tdelay")
    for line in data.decode().splitlines()[2:]:
        v = line.split()
        if v[0] != "series" or v[8] == "no-future" or v[9] != "1":
            continue
        assert v[6] == "0" and v[14] == "short"
        t = list(map(int, v[2:6]))
        assert [x - t[0] for x in t] == list(map(int, v[10:14]))
        if v[15] != "-":
            print(v[1], *t, v[15], sep="\t")


def grade(value):
    if value == "x":
        return None
    if value == "-":
        return 0
    offset, db, error, like, _, _ = value.split("/")
    assert abs(int(offset)) <= 80
    db, error, like = map(float, (db, error, like))
    # Never infer the side of a cut from a value printed on the boundary.
    if db in (-20, 9) or abs(error) == 6 or like == 0.55:
        raise ValueError("rounded edge, use the unrounded waveform replay")
    return int(-20 <= db <= 9 and abs(error) <= 6 and like >= 0.55)


def subdivision(gaps, d, maximum, radius):
    return [any(abs(g - n * d) <= n * radius for n in range(2, maximum + 1)) for g in gaps]


@dataclass(frozen=True)
class Trial:
    ocean: str
    week: str
    station: str
    gaps: tuple
    delay: int
    hit: dict

    def eligible(self, j):
        return self.delay >= {300: 0, 600: 1600, 1600: 2600}[j] and self.delay - 80 - j >= 800


def load(folder):
    for name, digest in {
        "timing.tsv": "15d02d61d2721d24e38d508276c0ca8ee8bbc994b566423a824984c3087f05af",
        "outcome.txt": "2d7d5cb4bae63d9955f90ebf0b45ce25d2501fe07143697aabd90ab6c8d35ae0",
        "roster.txt": "a7271032f8a6ee949aad2b7da0f253e4e130fc7dfff3230d931d3e379b193feb",
        "blocks.txt": "0615e323b398f061306e39f848db2394f1b3b7feacd23403b46789109f0dc55d",
    }.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} changed")
    roster = {}
    for line in (folder / "roster.txt").read_text().splitlines()[3:]:
        region, ocean, week, _, station, *_ = line.split()
        assert int(region) == len(roster)
        roster[int(region)] = (ocean, week, station)
    assert len({(o, w) for o, w, _ in roster.values()}) == len(roster)
    bounds = {}
    for line in (folder / "blocks.txt").read_text().splitlines()[1:]:
        week, i, _, _, start, stop, *_ = line.split()
        assert roster[int(i)][1] == week and int(i) == len(bounds)
        assert line.count("(") == 1  # Exactly one continuous region per selected block here.
        bounds[int(i)] = int(stop) - int(start)
    assert bounds.keys() == roster.keys()
    schedules = {}
    with (folder / "timing.tsv").open() as f:
        for record in csv.DictReader(f, delimiter="\t"):
            i = int(record["region"])
            t = tuple(int(record["p" + str(j)]) for j in range(1, 5))
            delay = int(record["delay"])
            gaps = tuple(v - u for u, v in pairwise(t))
            assert t[0] >= 300000 and t[-1] + 102000 <= bounds[i]
            assert all(7000 <= g <= 300000 for g in gaps) and 1200 <= delay < 6000
            assert (i, t[-1]) not in schedules
            schedules[i, t[-1]] = gaps, delay
    trials = []
    for line in (folder / "outcome.txt").read_text().splitlines():
        v = line.split()
        if not v or v[0] != "trial" or v[3] != "short":
            continue
        i = int(v[1])
        gaps, delay = schedules.pop((i, int(v[2])))
        hit = dict(zip(SHIFTS, map(grade, v[7:14]), strict=True))
        assert v[4] == "0" and int(v[5]) == hit[0]
        trials.append(Trial(*roster[i], gaps, delay, hit))
    if schedules:
        raise ValueError("unscored forecast")
    return roster, trials


def tally(seq, j):
    groups = defaultdict(list)
    for row in seq:
        if row.eligible(j):
            scores = [row.hit[n] for n in (0, -j, j)]
            if None in scores:
                raise ValueError("invalid exposure")
            groups[row.ocean, row.week].append(scores)
    counts = [sum(z[k] for a in groups.values() for z in a) for k in range(3)]
    weights = [mean(mean(z[k] for z in a) for a in groups.values()) for k in range(3)] if groups else []
    return sum(map(len, groups.values())), len(groups), *counts, *weights


def report(folder):
    roster, rows = load(folder)
    sites = sorted({x.station for x in rows})
    print(
        "ocean-weeks",
        len(roster),
        "ISO weeks",
        len({w for _, w, _ in roster.values()}),
        "represented deployments",
        len(sites),
    )
    print("screen shift_ms ocean N units hits early late equal-unit rates (hit early late)")
    for name, subset in [
        ("base", rows),
        ("post", rows),
        ("variable", [x for x in rows if not all(subdivision(x.gaps, x.delay, 8, 160))]),
        ("extreme", [x for x in rows if not any(subdivision(x.gaps, x.delay, 12, 300))]),
    ]:
        for j in (300, 600, 1600):
            for ocean in ("both", "Atlantic", "Pacific"):
                sample = [q for q in subset if ocean == "both" or q.ocean == ocean]
                if name == "post":
                    sample = [q for q in sample if q.delay - j - 80 >= 600 + 800 + 230]
                z = tally(sample, j)
                print(name, j / 200, ocean, *z[:5], *[f"{v:.6f}" for v in z[5:]])
    gains = []
    for station in sites:
        n, _, hit, early, late, *_ = tally([q for q in rows if q.station != station], 300)
        gains.append(((hit - max(early, late)) / n, station))
    gain, omitted = min(gains)
    print("smallest pooled gain after one omission", omitted, f"{gain:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--extract", type=Path, help="print timing.tsv from the sealed detector transcript instead"
    )
    parser.add_argument("--folder", type=Path, default=HERE)
    args = parser.parse_args()
    if args.extract:
        extract(args.extract)
    else:
        report(args.folder)
