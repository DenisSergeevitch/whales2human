"""Public aggregate receipt. No coordinates, input rows or fitted weights."""

import json
import math
from pathlib import Path

DAYS = ("2018-05-20", "2018-05-23")


def aggregate(directory, full):
    def read(k):
        return json.loads((directory / (k + ".json")).read_text())

    result = {}
    for panel in ("all", "omit"):
        info = read("transfer")[panel]
        result[panel] = {
            m: [
                [v[d][key] for key in ("n", "base", "full", "gain", "shift", "losses")]
                for d in DAYS
            ]
            for m, v in info["results"].items()
        }
    for version, info in read("fixed").items():
        rows = []
        for day in DAYS:
            v = info["days"][day]
            row = {
                "ticks": v["n"],
                "positive": v["y"],
                "gains": v["gains"],
                "passing_deletions": sum(m["pass_all"] for m in v["remove"].values()),
                "deletions": len(v["remove"]),
            }
            rows.append(row)
        result[version] = rows
    if not full:
        return result

    result["screen"] = read("sample")["counts"] | read("archives")["input_counts"]
    result["catalogues"] = {
        d: [
            x["rows"],
            x["days"],
            x["count"],
            x["pooled"],
            x["hard"],
            x["oracle"],
            x["information"],
            x["mismatch"],
            x.get("dates_better"),
            x.get("delete_one"),
        ]
        for d, x in read("archives")["domains"].items()
    }
    result["other_end_tests"] = {
        variant: {k: s["reduction"] for k, s in v.items()}
        for variant, v in read("endpoint").items()
        if variant != "main"
    }
    result["previous_days"] = {
        name: {
            "rows": s["rows"],
            "days": s["days"],
            "age_floor": s["oracle"],
            **{
                k: [q["ms"], q["day_wins"], q["day_mean"], q["omit_range"]]
                for k, q in s["scores"].items()
            },
        }
        for name, s in read("lengths").items()
    }
    five = read("five")
    result["fifth"] = {
        "training": [five["training_rows"], five["training_five"]],
        "detail_advantage": {
            p: y["detail_over_binary"] for p, y in five["returns"].items()
        },
        "by_catalogue": {
            k: [r["five"], r["gain"], r["diagnostic_nonfive"]["reduction"]]
            for k, r in five["domains"].items()
        },
    }
    result["prevalence_at_200_ms"] = five["percent_done"]["200"]
    s = read("stability")
    influences = {}
    for day in DAYS:
        z = [v for v in s["within_clip"].values() if v["day"] == day]
        groups = [v[day] for v in s["training"].values()]
        clips = [v for v in s["remove_clip"].values() if v["day"] == day]

        def subset(v):
            return {
                "passes": sum(i["pass"] for i in v),
                "total": len(v),
                "min_gain": {
                    k: min(i[k] for i in v) for k in ("own", "shift", "hard", "pooled")
                },
            }

        influences[day] = {
            "dates": subset(groups),
            "clips": subset(clips),
            "within": sum(v["gain"] * v["n"] for v in z) / sum(v["n"] for v in z),
        }
    result["influence"] = influences
    streams = read("stream")
    result["regrouped"] = streams["refitted"]
    result["same_weights"] = streams["changed_only_at_test"]
    result["paired_omissions"] = {
        k: [v["results"][d]["own"] for d in DAYS] for k, v in streams["cross"].items()
    }
    h = read("grid")["all"]
    repaired = read("repaired")["groups"]["all"]
    result["missing"] = {
        "hard_range": h["grid"]["all"]["both"],
        "hard_wins": h["grid"]["all"]["wins"],
        "returns": h["grid"]["returns"],
        "outer": {m: v["enclosure"] for m, v in read("envelope")["summary"].items()},
        "soft_grid": {k: [v["passes"], v["states"]] for k, v in repaired.items()},
        "clean_grid": [read("overlap")["clean"][k] for k in ("passes", "states")],
        "fine_grid": [read("interior")[k] for k in ("failures", "total")],
        "example": {
            k: v["comparisons"]["shift"] for k, v in read("witness")["scores"].items()
        },
        "accepted_lower": read("box")["lower"],
    }
    return result


def compare(actual, reference, where=""):
    if (
        isinstance(reference, dict)
        and isinstance(actual, dict)
        and reference.keys() == actual.keys()
    ):
        for k, v in reference.items():
            compare(actual[k], v, where + "/" + k)
    elif (
        isinstance(reference, list)
        and isinstance(actual, list)
        and len(actual) == len(reference)
    ):
        for i, (a, b) in enumerate(zip(actual, reference)):
            compare(a, b, where + "/" + str(i))
    elif isinstance(actual, float) and isinstance(reference, float):
        if not math.isclose(actual, reference, abs_tol=1e-9, rel_tol=1e-9):
            raise ValueError("different estimate at " + where)
    elif type(actual) is not type(reference) or actual != reference:
        raise ValueError("different result at " + where)


def check_tables(summary):
    """Check the decision from the recorded estimates, without any data files."""
    if not __debug__:
        raise RuntimeError("Assertions must be on")
    for panel in ("all", "omit"):
        for i, n in enumerate((129, 105)):
            scores = summary[panel]
            for arm in ("hard", "pooled", "count"):
                count, base, full, gain, _, _ = scores[arm][i]
                assert count == n and abs(full - base - gain) < 1e-9
            _, _, full, gain, control, _ = scores["count"][i]
            passes = full > max(
                scores[a][i][2] for a in ("pooled", "hard")
            ) and gain > max(0, control)
            assert passes == (panel == "all" or i == 0)
    for clock in ("standard", "forward"):
        for i, (n, events) in enumerate(((2648, 107), (2108, 69))):
            r = summary[clock][i]
            assert r["ticks"] == n and r["positive"] == events
            assert set(r["gains"]) == {"old", "own", "hard", "pooled", "shift"}
            assert r["gains"]["old"]["brier"] * (1 - 2 * i) > 0
            assert all(v["brier"] > 0 for v in r["gains"].values()) == (i == 0)
    if "missing" in summary:
        for name, g in summary["catalogues"].items():
            n, days, p, q, h, floor, info, penalty, _, _ = g
            assert n >= days > 0 and min(info, penalty) >= 0
            assert (
                min(h, q) + 1e-8 >= floor and abs(floor - p - info + penalty) < 1e-8
            ), name
        r = summary["missing"]
        assert r["hard_wins"] == 0 and r["outer"]["all_both"][1] < 0
        assert r["outer"]["all_published"][0] > 0
        assert r["soft_grid"]["grid"] == [16714, 7**5] and r["clean_grid"] == [
            7840,
            7840,
        ]
        assert r["fine_grid"] == [41, 41**3]
        assert r["example"]["interior"] < 0 < r["example"]["without_rejected"]
        assert min(r["accepted_lower"].values()) > 0


if __name__ == "__main__":
    d = json.loads(Path(__file__).with_name("expected.json").read_text())
    check_tables(d)
    for day, counts, ticks in zip(DAYS, d["all"]["count"], d["standard"], strict=True):
        print(
            day,
            counts[0],
            "returns, gain",
            format(counts[3], "+.9f"),
            "nats,",
            ticks["ticks"],
            "ticks, gain vs #2015",
            format(ticks["gains"]["old"]["brier"], "+.9f"),
        )
    print("PASS: saved aggregates only. The fixed-clock rule failed.")
