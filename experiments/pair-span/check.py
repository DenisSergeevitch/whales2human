"""Cross-check both sweeps and certify one-visit minima by counting distinct rows."""
import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import panel, parent, selected, SEC


def read(out, f):
    with (out/(f+".csv")).open() as stream:
        return list(csv.DictReader(stream))


def upper(entries, rec, length):
    # In one window per deployment, each pair consumes two distinct rows
    # and a local pair also consumes two rows of the same REC.
    by_day = defaultdict(int)
    for edge, _ in entries:
        start = edge.start
        seen = {v for e, end in entries if e.tag == edge.tag and start <= e.start
                and end <= start+length for v in e.key}
        sizes = Counter(rec[i] for i in seen)
        by_day[edge.tag] = max(by_day[edge.tag], sum(n//2 for n in sizes.values()))
    return dict(sorted(by_day.items()))


def main(src, root, out):
    pairs = panel(src, root)
    _, trusted, _ = src.sources(root)
    for row in read(out, "floors"):
        local, trim, proof = [int(row[k]) for k in ("local", "trim", "proof")]
        data = selected(pairs, local, trim, proof)
        by_key = {e.key: (e, end) for e, end in data}
        if row["min_seconds"] == "NA":
            assert local and trim and row["pairs"] == "9"
            continue
        length = int(Decimal(row["min_seconds"])*SEC)
        w = json.loads(row["witness"])
        assert len([a for a in w.values() if a]) >= 3
        assert sum(map(len, w.values())) >= 10
        for d, keys in w.items():
            assert len(keys)*2 == len({i for key in keys for i in key})
            x = [by_key[tuple(key)] for key in keys]
            assert all(e.tag == d and r-e.start <= length for e, r in x)
            if x and row["window"] == "one_per_tag":
                assert max(r for _, r in x)-min(e.start for e, _ in x) <= length
        if row["window"] == "one_per_tag":
            bound = upper(data, {i: x.rec if local else "" for i, x in trusted.items()}, length-1)
            print("distinct-row upper", local, trim, proof, bound)
            assert sum(bound.values()) <= 9

    def key(row):
        return tuple(row[k] for k in ("local", "trim", "proof", "hours", "setup_min", "rule"))

    export = {key(r): r for r in read(out, "fractions")}
    assert len(export) == 144
    for r in read(out, "contrasts"):
        p = F(export[key(r)]["p_count_"+r["origins"]])
        assert round(float(p), 9) == float(r["p_support"])
        if r["local"] == "1":
            assert float(r["p_support_and_above"]) == 0
    for h in ("1", "2", "4"):
        edges = [r for r in read(out, "edge-frequencies") if r["hours"] == h]
        assert len(edges) == 129
        for rule in ("rematch", "frozen"):
            rates = [float(r["rematched"]) if rule == "rematch"
                     else int(r["frozen"])*float(r["contained"]) for r in edges]
            expected = export["0", "0", "0", h, "0", rule]
            assert abs(sum(rates)-float(F(expected["mean"]))) <= len(edges)*.51e-9
    print("all cross-checks passed")


if __name__ == "__main__":
    main(parent(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
