"""Off-diagonal covariance recount of the two catalogue panels. Python 3.10+."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path
from statistics import covariance, fmean

DIGESTS = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}


def rows(path, key):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != DIGESTS[key]:
        raise ValueError("Input version mismatch: " + key)
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            yield {k.lower(): v.strip() for k,v in row.items()}


def estimate(values):
    # Work directly on the covariance matrix. Do not centre rows.
    cols = list(zip(*values))
    m = len(cols)
    terms = []
    for i,j in combinations(range(m), 2):
        numerator = (m-2)*(j == i+1) - (i > 0) - (j < m-1)
        terms.append(numerator * covariance(cols[i], cols[j]))
    return math.fsum(terms) / ((m-2)*(m-3))


def group(path, key, skip):
    groups = defaultdict(list)
    for line, r in enumerate(rows(path, key), 2):
        try:
            ymd = r["date"].replace("/", "-").split("-")
            if len(ymd) != 3:
                continue
            if key == "S01":
                ymd.reverse()
            stamp = date(*map(int, ymd)).isoformat()
            m = int(float(r["nclicks"]))-1
            if m < 4:
                continue
            clan = r.get("grpvar", r.get("unit"))
            kind = r.get("coda_type", r.get("codatype"))
            if any(v.upper() in {"", "NA", "#N/A", "NAN", "NONE"} for v in (clan, kind)):
                continue
            gaps = [float(r["ici"+str(i)]) for i in range(1, m+1)]
            if not all(x > 0 and math.isfinite(x) for x in gaps):
                continue
        except (KeyError, ValueError):
            continue
        panels = ["base", "four" if m==4 else "longer", "pooled"]
        if min(gaps) > .05:
            panels.append("floor")
        if key == "S01" and line not in skip:
            panels.append("unpaired")
        loggaps = tuple(map(math.log, gaps))
        for panel in panels:
            groups[panel, stamp, clan, "*" if panel=="pooled" else kind, m].append(loggaps)
    return groups


if __name__ == "__main__":
    args = [p for p in sys.argv[1:] if p != "--cells"]
    if len(args) != 2:
        sys.exit("check.py [--cells] PacificCodas.csv DominicaCodas.csv")
    skip = {int(r[col]) for r in rows("tools/coda-pairs.csv", "pairs")
            if r["table"]=="DominicaCodas" for col in ("line","other_line")}
    for key, path in zip(("S02", "S01"), args):
        days = defaultdict(lambda: defaultdict(list))
        for cell, obs in sorted(group(path, key, skip).items()):
            if len(obs) < 10:
                continue
            value = estimate(obs)
            if "--cells" in sys.argv:
                print(key, *cell, len(obs), f"{value:.15g}", sep="\t")
            else:
                days[cell[0]][cell[1]].append(value)
        for panel, block in days.items():
            values = defaultdict(list)
            for day, scores in block.items():
                if key == "S01" and day == "2015-04-01":
                    day = "2015-03-31"
                values[day].append(fmean(scores))
            units = list(map(fmean, values.values()))
            print(key, panel, len(units), sum(x>0 for x in units), fmean(units))
