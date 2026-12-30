"""T-4418. Sensitivity to exclusion of both roles after suspected tag loss."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anchors
import inventory


def check(path):
    panel = anchors.Sample(path)
    marks, logs, links, late = inventory.initialize(path)
    tag, = {panel.rows[i].tag for i in panel.late}
    dropped = {r.line for r in panel.rows.values() if r.tag == tag and r.t >= 30625}
    key, = {k for k, lines in logs.items() if set(lines) & late}
    direct = {i for i in logs[key] if marks[i]["start"] >= 30625}
    assert direct == dropped and len(direct) == 59
    assert panel.late == late and len(late) == 25

    print("late rows / panel / intervals / double claims / repeats / extra edits / dates")
    for skip, omitted in ((panel.late, late), (dropped, direct)):
        panel.late = skip
        for mode in ("main", "no_conflict"):
            a = panel.runs(mode)[0]
            b = inventory.recover((marks, logs, links, omitted), mode)[0]
            assert a == b
            stats, curve = anchors.summary([r for runs in a.values() for r in runs])
            days = sum(sum(len(r.gaps) for r in runs) >= 2 for runs in a.values())
            assert min(k for k, v in curve.items() if v == 0)-stats[4] == stats[7]
            print(len(skip), mode, stats[1], stats[4], stats[5], stats[7], days)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
