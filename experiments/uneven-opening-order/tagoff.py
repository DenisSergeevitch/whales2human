"""Post hoc tag-release sensitivity for the T-1887 opening-order follow-up."""
import argparse
import runpy
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

CUTOFF = 30625


def affected(case, focal_only=False, include_prefix=False):
    return case.rec.startswith("sw106a") and any(
        (mark.third if include_prefix else mark.time) >= CUTOFF
        and (mark.role == 1 or not focal_only)
        for mark in case.marks
    )


def earlier_a_losses(case, trace, counts):
    first, second, cue, target = case.marks
    earlier = [
        abs(mark.shape) for mark in trace
        if mark.role == cue.role and mark.gaps and mark.third < cue.time
        and counts[mark.time] == 1
    ]
    if not earlier:
        return None
    history = (abs(first.shape) + abs(second.shape)) / 2
    predictors = (abs(cue.shape), median(earlier), earlier[-1], history)
    return tuple(abs((3 * history + value) / 4 - abs(target.shape)) for value in predictors)


def main(source):
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    traces, credits = score["read_input"](source)
    cases, issued, _ = score["collect"](traces)
    assert (len(issued), len(cases)) == (140, 90)
    format_values = score["format_values"]
    column_mean = score["column_mean"]
    sorted_traces = {
        rec: sorted(trace, key=lambda mark: (mark.time, mark.line))
        for rec, trace in traces.items()
    }
    counts = {rec: Counter(mark.time for mark in trace) for rec, trace in traces.items()}

    assert all(affected(case) == affected(case, include_prefix=True) for case in issued + cases)
    assert not any(
        case.rec.startswith("sw106a") and case.marks[-1].third < CUTOFF <= case.marks[-1].third + 5
        for case in issued
    )

    for name, remove in (
        ("Original", lambda case: False),
        ("Role 1 only", lambda case: affected(case, focal_only=True)),
        ("All late roles", affected),
    ):
        kept = [case for case in cases if not remove(case)]
        primary = [case for case in kept if score["primary"](case)]
        guarded = [case for case in primary if score["guarded"](case, credits)]
        print(f"{name}: issued {sum(not remove(case) for case in issued)}, scored {len(kept)}")
        for label, sample in (
            ("Primary", primary), ("Conflicts", [case for case in primary if score["conflict"](case)]),
            ("Guard", guarded),
        ):
            losses = column_mean(score["daily_loss"](sample).values())
            print(f"{label}: {len(sample)} returns; actual / own-order MAE",
                  format_values((losses[2], losses[4])))
        unsigned = column_mean(score["daily_loss"](kept, unsigned=True).values())
        print("Unsigned history / actual / recent MAE", format_values(unsigned))
        earlier = defaultdict(list)
        for case in kept:
            losses = earlier_a_losses(case, sorted_traces[case.rec], counts[case.rec])
            if losses is not None:
                earlier[case.date].append(losses)
        earlier_mean = column_mean(column_mean(rows) for rows in earlier.values())
        print(f"Earlier A: {sum(map(len, earlier.values()))} returns; "
              "current / earlier median / latest / history MAE", format_values(earlier_mean))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    main(parser.parse_args().csv)
