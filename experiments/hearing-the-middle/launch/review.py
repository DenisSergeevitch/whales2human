"""Reconcile and compress aggregate tables. No data downloads."""

from pathlib import Path
import csv
import sys


def load(d, name):
    with (d / (name + ".tsv")).open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def put(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def num(x):
    return float("nan") if x == "NA" else float(x)


def margin(r, cmp, back=False):
    a, b = cmp
    t = "b" if back else "f"
    return num(r[a + t]) if b == "0" else num(r[t + a + b])


def review(base):
    policies = []
    tests = []
    for name in ("transfer", "portable", "within", "wave", "adapt"):
        d = base / name
        coverage = load(d, "coverage")
        assert len(coverage) == 60
        assert sum(int(r["all_n"]) for r in coverage) == 668180
        assert sum(int(r["chain_n"]) for r in coverage) == 44009
        assert sum(int(r["chain_rows"]) for r in coverage) == 318
        assert sum(int(r["all_rows"]) for r in coverage) == 1475
        assert sum(int(r["rows"]) for r in coverage) == 1618
        alarms = load(d, "alarms")
        pressure = load(d, "pressure")
        omissions = load(d, "omissions")
        modes = list(dict.fromkeys(r["mode"] for r in alarms))
        for mode in modes:
            scores = {
                r["group"]: r for r in pressure if r["mode"] == mode and r["subset"] == "full"
            }
            om = [r for r in omissions if r["mode"] == mode]
            assert len(om) == len([s for s in scores if s.startswith("CETI")])
            detection = True
            for panel in ("May", "Remote"):
                record = next(r for r in alarms if r["mode"] == mode and r["group"] == panel)
                head = dict(method=name, mode=mode)
                ranges = [
                    r
                    for r in alarms
                    if r["group"].startswith("2018" if panel == "May" else "CETI")
                    and r["mode"] == mode
                ]
                assert sum(int(r["matched"]) for r in ranges) == int(record["matched"])
                assert sum(int(r["issued"]) for r in ranges) == int(record["issued"])
                assert int(record["issued"]) == sum(
                    int(record[k]) for k in ("full", "tail", "early")
                )
                assert int(record["full"]) == int(scores[panel]["n"])
                if mode in ("cap", "wide"):
                    assert (
                        int(record["issued"]) / num(record["hours"])
                        <= dict(cap=223.496, wide=450)[mode]
                    )
                assert int(record["raw_before4"]) <= int(record["before4"]) <= int(record["has4"])
                assert int(record["has4"]) <= int(record["matched"]) <= int(record["issued"])
                detection &= num(record["recall"]) >= 0.25 and num(record["unmatched_h"]) <= 223.496
                policies.append(
                    dict(
                        **head,
                        panel=panel,
                        **{
                            k: record[k]
                            for k in (
                                "issued",
                                "matched",
                                "recall",
                                "precision",
                                "unmatched_h",
                                "raw",
                                "raw_before4",
                                "clean_raw_before4",
                                "full",
                            )
                        },
                        **{
                            k: scores[panel][k]
                            for k in ("Ofhit", "Of", "Mf", "Rf", "fOM", "fOR", "netOM", "netOR")
                        },
                    )
                )
            for cmp in ("O0", "M0", "R0", "OM", "OR"):
                values = [
                    margin(scores[g], cmp) for g in ("May", "Remote", "2018-05-20", "2018-05-23")
                ]
                nets = [
                    margin(scores[g], cmp) - margin(scores[g], cmp, True) for g in ("May", "Remote")
                ]
                omit = [margin(r, cmp) for r in om]
                good = all(x >= 0.05 for x in values[:2]) and all(
                    x > 0 for x in values[2:] + nets + omit
                )
                tests.append(
                    dict(
                        **head,
                        cmp=cmp,
                        alarm_target=int(detection),
                        pressure_pass=int(good),
                        **dict(
                            zip(
                                (
                                    "May",
                                    "Remote",
                                    "May20",
                                    "May23",
                                    "May_net",
                                    "Remote_net",
                                    "min_remote_omit",
                                ),
                                [
                                    round(x, 6)
                                    for x in values
                                    + nets
                                    + [min(omit) if all(x == x for x in omit) else float("nan")]
                                ],
                            )
                        ),
                    )
                )
    put(base / "policies.tsv", policies)
    put(base / "tests.tsv", tests)
    print(len(policies), "panel-policy rows verified,", len(tests), "comparisons checked")


if __name__ == "__main__":
    review(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("."))
