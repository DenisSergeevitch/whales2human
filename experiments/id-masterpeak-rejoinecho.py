"""One independent entrant versus a moving bottom image on identical early queries."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def score(decision, ids, d, tie):
    targets = np.where(decision < 0, -1, ids[decision])
    assert len(set(targets[targets >= 0])) == sum(targets >= 0)
    status = tuple("held" if x < 0 else "correct" if x == i else "wrong" for i, x in enumerate(targets))
    s = (d+1) % 5
    dep = int(targets[d] >= 0)
    c = Counter(variants=1, correct=status.count("correct"), survivor_wrong=status.count("wrong")-dep,
                survivor_held=status.count("held")-(1-dep), departed_issued=dep, departed_held=1-dep,
                wrong=status.count("wrong"), held=status.count("held"), tie=int(tie),
                decoy_departed=int(targets[d] == 5), decoy_next=int(targets[s] == 5),
                decoy_other=sum(int(targets[i] == 5) for i in range(5) if i not in (d, s)),
                decoy_unused=int(5 not in targets), complete=int(status.count("correct") == 4 and not dep))
    assert c["decoy_departed"] + c["decoy_next"] + c["decoy_other"] + c["decoy_unused"] == 1
    assert c["survivor_wrong"] + c["survivor_held"] + c["correct"] == 4
    return c, status


def compare(before, after):
    c = Counter()
    for (old, a), (new, b) in zip(before, after):
        for x, y in zip(a, b):
            c[x+"_to_"+y] += 1
        for key in ("complete", "decoy_departed"):
            c[key+"_gain"] += int(old[key] < new[key])
            c[key+"_loss"] += int(old[key] > new[key])
    for key in ("wrong", "held", "complete", "decoy_departed"):
        delta = sum(b[0][key]-a[0][key] for a, b in zip(before, after))
        for sign, label in ((-1, "lower"), (0, "same"), (1, "higher")):
            c[key+"_scenes_"+label] = int(sign == np.sign(delta))
    for x in ("correct", "wrong", "held"):
        for y in ("correct", "wrong", "held"):
            c[x+"_to_"+y] += 0
    return c


def audit(folder, driver):
    partial = folder/"id-masterpeak-rejoinpartial.py"
    if sha256(partial.read_bytes()).hexdigest() != "3e78274d9071408ff42826bfe666b2fa8ee5596482019934dd434375e5ef73cb":
        raise ValueError("Expected #3398 partial assignment helper")
    assign = runpy.run_path(str(partial))["assign"]
    if sha256(driver.read_bytes()).hexdigest() != "9ad5943352a4478f42073e9cd16c745acd63b9c10a12878ade513ce21207e70b":
        raise ValueError("Expected #3398 moving image helper")
    echo = runpy.run_path(str(driver))
    noise, turn, g, mid = echo["load"](folder)
    cuts = noise["cutoffs"](turn, g, mid)
    totals = defaultdict(Counter)
    seen = set()
    for run, index, pre, post, images in echo["scenes"](g, kind="bottom_image"):
        assert (run, index) not in seen
        seen.add((run, index))
        batch = defaultdict(list)
        original = mid["costs"](turn, pre, post)
        for d in range(5):
            augmented = post.copy()
            augmented[5] = images[(d+1) % 5]
            reflected = mid["costs"](turn, pre, augmented)
            ids = np.array([i for i in range(5) if i != d]+[5])
            for method in cuts:
                assert np.array_equal(original[method][:, :5], reflected[method][:, :5])
                for arm, matrices in (("entrant", original), ("image", reflected)):
                    for rule, (decision, tie) in assign(matrices[method][:, ids], cuts[method]).items():
                        batch[method, arm, rule].append(score(decision, ids, d, tie))
        for scope in (run, "all"):
            for (method, arm, rule), outcomes in batch.items():
                assert len(outcomes) == 5
                dest = totals[scope, method, arm, rule]
                for c, status in outcomes:
                    dest.update(c)
                if rule == "partial":
                    totals[scope, method, arm, "partial_vs_forced"].update(
                        compare(batch[method, arm, "forced"], outcomes))
                if arm == "image":
                    totals[scope, method, "image_vs_entrant", rule].update(
                        compare(batch[method, "entrant", rule], outcomes))
    assert seen == {(r, i) for r in (7, 8, 9) for i in range(31)}
    for (scope, method, arm, rule), counts in totals.items():
        n = 93 if scope == "all" else 31
        if "variants" in counts:
            assert counts["variants"] == n*5
        else:
            assert sum(v for k, v in counts.items() if "_to_" in k) == n*25
        yield dict(run=scope, method=method, cutoff_s=format(cuts[method], ".9g"), arm=arm, assignment=rule, **counts)


if __name__ == "__main__":
    here = Path(__file__)
    directory = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else here.with_name("id-centre-rejoinecho.py")
    rows = list(audit(directory, helper))
    with here.with_suffix(".csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
