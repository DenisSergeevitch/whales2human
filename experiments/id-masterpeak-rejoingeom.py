"""Pair two array geometries at identical source motions and clock errors."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
from hashlib import sha256
import inspect
import runpy
import sys
import numpy as np


def compress(generator):
    # The shared loader verifies the timing script digest before this substitution.
    source = inspect.getsource(generator["source"])
    old = "depth = np.array([90.,30.,110.,70.])"
    assert source.count(old) == 1
    modified = source.replace(old, "depth = np.array([90.,60.,100.,80.])")
    namespace = {"np": np}
    exec(compile(modified, "<compressed array>", "exec"), namespace)
    return dict(generator, source=namespace["source"])


def changes(before, after):
    out = {}
    for key in ("turn_errors", "departed_issued", "correct", "intact_wrong", "entrant_links"):
        for direction, check in (("lower", after[key] < before[key]), ("same", after[key] == before[key]),
                                 ("higher", after[key] > before[key])):
            out[key+"_"+direction] = int(check)
    return out


def evaluate(directory, driver):
    if sha256(driver.read_bytes()).hexdigest() != "548e84480a1e5d6905bd827fc970cb47beddac94d64e1eb4abeac40529a7d427":
        raise ValueError("Expected #3398 id-centre-rejoinnoise.py")
    noise = runpy.run_path(str(driver))
    turn, generator, midpoint = noise["load"](directory)
    cuts = noise["cutoffs"](turn, generator, midpoint)
    compact = compress(generator)
    records = defaultdict(Counter)
    paired = defaultdict(Counter)
    original = noise["scenes"](generator, noisy=True)
    compressed = noise["scenes"](compact, noisy=True)
    seen = set()
    for (run, index, pre, post), (r, i, pre2, post2) in zip(original, compressed):
        assert (r, i) == (run, index) and (r, i) not in seen
        seen.add((run, index))
        for x, y in ((pre, pre2), (post, post2)):
            assert x.keys() == y.keys()
            for side in x:
                assert np.array_equal(x[side][:, 0], y[side][:, 0])
                assert not np.array_equal(x[side][:, 1:], y[side][:, 1:])
        scene = {}
        for layout, left, right in (("original", pre, post), ("compressed", pre2, post2)):
            for method, matrix in midpoint["costs"](turn, left, right).items():
                stats = turn["evaluate"](matrix, cuts[method])["both"]
                stats["turn_errors"] = stats["wrong"] + stats["departed_issued"]
                scene[layout, method] = stats
                for scope in (run, "all"):
                    records[scope, layout, method].update(stats)
        for scope in (run, "all"):
            for layout in ("original", "compressed"):
                paired[scope, layout, "mid_vs_late"].update(changes(scene[layout, "late"], scene[layout, "mid"]))
            for method in ("late", "mid"):
                paired[scope, "compressed", method+"_vs_original"].update(
                    changes(scene["original", method], scene["compressed", method]))
    assert seen == {(r, i) for r in range(4, 7) for i in range(31)}
    for (scope, layout, method), c in records.items():
        assert c["scenes"] == (93 if scope == "all" else 31)
        yield dict(run=scope, layout=layout, contrast=method, cutoff_s=format(cuts[method],".9g"), **c)
    for (scope, layout, contrast), c in paired.items():
        assert sum(c.values()) == 5*(93 if scope == "all" else 31)
        yield dict(run=scope, layout=layout, contrast=contrast, **c)


if __name__ == "__main__":
    here = Path(__file__)
    directory = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else here.with_name("id-centre-rejoinnoise.py")
    rows = list(evaluate(directory, driver))
    with here.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
