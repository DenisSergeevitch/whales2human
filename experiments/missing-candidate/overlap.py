"""Post-score checks on the original queries. See checks.md."""
import csv
import gzip
import runpy
from collections import Counter
from hashlib import sha256
from pathlib import Path

run = runpy.run_path(str(Path(__file__).with_name("run.py")))
data = run["data"]
integer = data["as_int"]
DIGESTS = {"A": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
           "B": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33"}


def index():
    """Reject ambiguous links, even if the duplicate was excluded in the original."""
    def key(r):
        return integer(r["time"], 1), r["site"], integer(r["way"])

    keys = Counter(map(key, data["read"]("voices")))
    tracks, bad = {}, set()
    for site, digest in DIGESTS.items():
        path = data["BASE"] / f"decisive-{site}.csv.gz"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        with gzip.open(path, "rt", encoding="ascii") as stream:
            for row in csv.DictReader(stream):
                tag, channel = key(row), row["hydrophone"]
                assert tag[1] == site
                by_sensor = tracks.setdefault(tag, {})
                if channel in by_sensor or keys[tag] != 1:
                    bad.add(tag)
                by_sensor[channel] = [integer(t, 10) for t in row["clicks"].split()]
    return {tag: x for tag, x in tracks.items() if tag not in bad}


def overlap(trains):
    """Fewest interior clicks from any train. None means no joint coverage."""
    if not all(trains):
        return None
    lo, hi = max(map(min, trains)), min(map(max, trains))
    return min(sum(lo < t < hi for t in train) for train in trains)


def enough(refs, tracks):
    groups = [tracks.get((r["time"], r["site"], r["way"]), {}) for r in refs]
    return [overlap([g.get(refs[0]["site"]+n) for g in groups]) for n in "123"]


def bounds(label, rows):
    if not rows:
        print(label, 0)
        return
    n = len(rows)
    wins = sorted(i for i, j, _ in (r["pulse"] for r in rows) if i < j)
    need = (3*n+3)//4
    reverse = None
    if len(wins) >= need:
        cut = wins[need-1]
        reverse = (cut, *run["scores"](rows, radius=cut)[1:3])
    limit, rates = run["limit"](rows, "pulse")
    values = {-1} | {x for r in rows for x in r["pulse"]}
    sweep = [run["scores"](rows, radius=t) for t in sorted(values)]
    assert max(s[1] for s in sweep if s[2]*10 <= n) == rates[1]
    assert min((s[2] for s in sweep if s[1] >= need), default=None) == (
        reverse[2] if reverse else None)
    print(label, "N", n, "fixed", *run["scores"](rows), "below", limit,
          "correct/false", *rates[1:3], "for 75% radius/correct/false", reverse,
          "identical I and K", sum(r["same"] for r in rows))


def audit(rows, voices, tracks):
    # Describe both decisions for each query at the original radius.
    joint = Counter()
    for r in rows:
        i, j, k = r["pulse"]
        present = "reject" if min(i, j) > 100 else "I" if i < j else "J" if j < i else "tie"
        missing = "reject" if min(j, k) > 100 else "K" if k < j else "J" if j < k else "tie"
        joint[present, missing] += 1
    print("offered I/J then K/J", dict(sorted(joint.items())))
    covered, concurrent, both = [], [], []
    for r in rows:
        q, channel, *idx = r["key"]
        refs = [voices[line] for line in idx]
        suffix = "" if channel == "pooled" else refs[0]["site"]
        r["same"] = refs[0][suffix] == refs[2][suffix]
        low = enough(refs, tracks)
        if low.count(None) > 1:
            continue
        covered.append(r)
        if sum(v is not None and v >= 5 for v in low) >= 2:
            concurrent.append(r)
            if r["separate"]:
                both.append(r)
                if min(r["pulse"][1:]) <= 100:
                    print("false", *r["key"], "distances", *r["pulse"],
                          "bearings", *(x["way"] for x in refs), "overlap", *low)
    print("covered", len(covered), "overlap", len(concurrent),
          "and delay screen", len(both), "nights", dict(Counter(r["night"] for r in both)))
    bounds("all", rows)
    bounds("intersection", both)


if __name__ == "__main__":
    groups = data["table"]()
    voices = {r["line"]: r for seq in groups.values() for r in seq}
    tracks = index()
    for panel in ("later", "far"):
        print(panel)
        audit(run["collect"](groups, panel == "far")[0], voices, tracks)
