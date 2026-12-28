"""Reconcile the computational variants and the external R recounts."""

import csv
import json
import math
from pathlib import Path
import sys


def audit(directory):
    def read(key):
        return json.loads((directory / (key + ".json")).read_text())

    original = read("endpoint")
    extra = read("archives")["domains"]
    errs = []
    endpoint_rows = 0
    with (directory / "rjoint.csv").open() as f:
        for r in csv.DictReader(f):
            if r["domain"] in original[r["scenario"]]:
                stats = original[r["scenario"]][r["domain"]]
            elif r["scenario"] == "main":
                stats = extra[r["domain"]]
            else:
                continue
            endpoint_rows += 1
            assert stats["rows"] == int(float(r["n"]))
            for i, k in enumerate(("count", "pooled", "hard", "oracle")):
                errs.append(abs(stats[k] - float(r[k])))
                if i < 3:
                    errs.extend(
                        abs(t - float(r[k + "_" + e]))
                        for e, t in zip(("early", "late"), stats["components_ms"][i])
                    )
    assert len(errs) == 250 and max(errs) < 1e-8 and endpoint_rows == 25
    chronological = read("lengths")
    reference = {
        (domain, u["day"]): u for domain, v in chronological.items() for u in v["daily"]
    }
    terr = []
    with (directory / "rlength.csv").open() as f:
        for r in csv.DictReader(f):
            x = reference.pop((r["domain"], r["day"]))
            assert x["n"] == int(r["n"])
            terr.extend(
                abs(x[k] - float(r[k]))
                for k in ("source", "lengths", "local", "own_oracle")
            )
    assert len(terr) == 1096 and not reference and max(terr) < 1e-8
    stats = read("transfer")
    src = {}
    for line in (directory / "replayed.txt").read_text().splitlines():
        col = line.split()
        if (
            len(col) == 9
            and col[0] in ("all", "omit")
            and col[1] in ("both", "shift")
            and col[2] != "all"
        ):
            fit, arm, day = col[:3]
            vals = stats[fit]["results"]["hard"][day]
            assert int(col[3]) == vals["n"]
            assert (
                abs(vals["gain" if arm == "both" else "shift"] - float(col[6])) < 1e-9
            )
            src[fit, day, "base"] = float(col[4])
            src[fit, day, arm] = float(col[5])
    bfgs = []
    for line in (directory / "recheck.txt").read_text().splitlines():
        omitted, _, end, day, count, val = line.split()
        row = (
            "all" if omitted == "None" else "omit",
            day,
            {"4": "base", "8": "both", "12": "shift"}[end],
        )
        bfgs.append(abs(src.pop(row) - float(val)))
    assert len(bfgs) == 12 and not src and max(bfgs) < 1e-7
    # A control with equal instantaneous end fractions at two different ranks.
    # Reallocating predictions by rank cannot improve the pooled Bayes rule.
    for e, c in ((1, 1), (2, 4), (3, 0)):
        p = e / (e + c)
        floor = e * (1 - p) ** 2 + c * p**2
        for i in range(11):
            u = i / 10
            assert e * (1 - u) ** 2 + c * u * u >= floor - 1e-14
            assert math.isclose(
                e * (1 - u) ** 2 + c * u * u - floor,
                (e + c) * (p - u) ** 2,
                abs_tol=1e-14,
            )
    box = read("box")
    assert min(box["lower"].values()) > 0 and len(box["boxes"]) == 16
    assert read("checked_box")["all_intervals_covered"]
    assert read("algebra")["negative_signature_rejected"]
    assert read("verified")["over_shift_flip"]
    assert read("grid")["all"]["grid"]["all"]["wins"] == 0
    assert read("overlap")["failures"] == 93
    assert read("interior")["failures"] == 41
    w = read("witness")["scores"]
    assert (
        abs(
            w["interior"]["comparisons"]["shift"]
            - read("interior")["minima"]["shift"][0]
        )
        < 1e-11
    )
    assert not stats["omit"]["criteria"]["2018-05-23"]["pass"]
    assert all(x["pass"] for x in stats["all"]["criteria"].values())
    fixed = read("fixed")
    assert all(
        s["days"]["2018-05-20"]["pass_all"] and not s["days"]["2018-05-23"]["pass_all"]
        for s in fixed.values()
    )
    return dict(
        endpoint_r_values=len(errs),
        endpoint_r_error=max(errs),
        calendar_r_values=len(terr),
        calendar_r_error=max(terr),
        reference_values=len(bfgs),
        reference_error=max(bfgs),
        equal_fraction_checks=33,
        validated=True,
    )


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
