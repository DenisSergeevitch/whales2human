"""Small offline verification of delivered results. For raw replay see README."""

import sys
from collections import Counter
from pathlib import Path

from independent import check
from inventory import HERE, read_rows


def validate(d):
    data = read_rows(d / "decisions.csv")
    files = read_rows(HERE / "files.csv")
    spent = read_rows(HERE / "spent.csv")
    assert len(files) == len({r["md5"] for r in files}) == 127
    assert len({r["date"] for r in spent}) == 31
    assert not {r["date"] for r in files}.intersection(r["date"] for r in spent)
    ids = {Path(r["path"]).name for r in files}
    assert {s.split()[1] for s in (HERE / "audio.sha256").read_text().splitlines()} == ids
    tr = {r["group"] for r in files if r["split"] == "train"}
    te = {r["group"] for r in files if r["split"] == "test"}
    assert not tr & te and (len(tr), len(te)) == (34, 48)
    assert len(read_rows(d / "days.csv")) == 96
    for s in ["train", "test"]:
        clips = read_rows(d / (s + "-clips.csv"))
        assert {r["file"] for r in clips} == {
            Path(r["path"]).name for r in files if r["split"] == s
        }
        assert all(
            int(v["active_pairs"])
            == sum(
                int(v[k])
                for k in [
                    "unstable_B",
                    "old_or_locked",
                    "close",
                    "echo_risk",
                    "leading_copy",
                    "exposed",
                ]
            )
            for v in clips
        )
        assert sum(int(v["opportunities"]) for v in clips if v["calibrated"] == "1") == sum(
            r["split"] == s for r in data
        )
        j = [r for r in data if r["split"] == s]
        print(s, Counter((r["cue"], r["y"]) for r in j))
        print(
            "unique positive B events",
            len({(r["file"], r["B"], r["end"]) for r in j if r["y"] == "1"}),
        )
        known = [r for r in j if r["y"] != "?"]
        shared = [
            (a, b)
            for a in known
            for b in known
            if a["cue"] == "1"
            and b["cue"] == "0"
            and a["file"] == b["file"]
            and a["B"] == b["B"]
            and abs(float(a["t"]) - float(b["t"])) < 13
        ]
        print("known cross-class overlaps", len(shared))
    result = check(data)
    assert (
        result["n_train"] == 98
        and result["n_test"] == 19
        and abs(result["gain"] + 0.00056638928) < 1e-7
    )
    for r in read_rows(d / "influence.csv"):
        calc = result["omit_" + r["split"]][r["omit"]]["gain"]
        assert abs(calc - float(r["gain"])) < 1e-7
    test = [r for r in data if r["split"] == "test" and r["y"] != "?"]
    exposed = [r for r in test if r["cue"] == "1"]
    gates = [
        (len({r["group"] for r in exposed}), 8),
        (len(exposed), 40),
        (len(test) - len(exposed), 40),
        (sum(r["y"] == "1" for r in test), 10),
        (sum(r["split"] == "train" and r["y"] == "1" for r in data), 5),
    ]
    print(
        "known exposure groups, exposed, ordinary, test hits, train hits (observed, minimum)", gates
    )
    assert gates == [(2, 8), (2, 40), (17, 40), (5, 10), (15, 5)]
    p = read_rows(d / "power.csv")
    assert int(p[2]["interval_pass"]) == 0 and int(p[2]["runs"]) == 400
    print("INSUFFICIENT DATA")


if __name__ == "__main__":
    validate(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results")
