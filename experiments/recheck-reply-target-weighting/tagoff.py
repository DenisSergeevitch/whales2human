"""Post hoc sw106a tag-release sensitivity for T-269. Prints aggregates only."""

import argparse
from math import fsum
from pathlib import Path
import runpy

TAG = "sw106a"
CUTOFF = 30625
HERE = Path(__file__).parent


def truncate(scorer, path, original):
    kept = []
    late = 0
    for rec, marks in scorer["read"](path).items():
        if rec[:6] != TAG:
            continue
        prefix = [mark for mark in marks if max(mark.start, mark.end) < CUTOFF]
        late += len(marks) - len(prefix)
        for cue in prefix:
            _, case = scorer["select"](prefix, cue)
            if case is not None:
                kept.append(case)
    if not set(kept).issubset(original[TAG]):
        raise ValueError("Cutoff changed an original pairing or its predictors")
    original_replies = len({case.reply for case in original[TAG]})
    kept_replies = len({case.reply for case in kept})
    observed = (late, len(original[TAG]), original_replies, len(kept), kept_replies)
    if observed != (59, 26, 22, 14, 11):
        raise ValueError(f"Unexpected sw106a counts: {observed}")
    print(f"sw106a: 59 marks removed; {len(original[TAG])}/{original_replies} "
          f"-> {len(kept)}/{kept_replies} cues/replies")
    return {**original, TAG: kept}


def recount(checker, path, keep):
    records, _, pointers = checker["roster"](path)
    keep_pairs = {(row.cue, row.reply) for row in keep[TAG]}
    found = set()
    cases = iter(records[TAG])
    selected = []
    for rec, calls in checker["load"](path).items():
        if rec[:6] != TAG:
            continue
        safe = {line for start, line, _, end, _ in calls if max(start, end) < CUTOFF}
        for _, line, _, _, _ in calls:
            gate, reply = pointers[TAG, line]
            if gate != 5:
                continue
            row = next(cases)
            if row[0] != reply:
                raise ValueError("Independent row order disagrees")
            if line in safe and reply in safe:
                found.add((line, reply))
                selected.append(row)
    if found != keep_pairs or next(cases, None) is not None:
        raise ValueError("Independent cutoff roster disagrees")
    return {**records, TAG: selected}


def evaluate(path):
    scorer = runpy.run_path(str(HERE / "score.py"))
    checker = runpy.run_path(str(HERE / "check.py"))
    original, _ = scorer["build"](path, [])
    trimmed = truncate(scorer, path, original)
    independent = recount(checker, path, trimmed)

    max_error = 0.0
    for label, shared in [("Primary", False), ("Shared history", True)]:
        before = scorer["trial"](original, scorer["DEV"], shared, label, [])
        after = scorer["trial"](trimmed, scorer["DEV"], shared, label, [])
        separate = checker["estimate"](independent, checker["DEVELOPMENT"], shared)
        for tag, results in separate.items():
            for metric in ("cue_losses", "reply_losses"):
                for actual, expected in zip(results[metric], after[tag][metric]):
                    max_error = max(max_error, abs(actual - expected))
        for panel, tags in (("development", scorer["DEV"]), ("later", scorer["LATER"])):
            def gains(scores):
                return [fsum(scorer["gain"](scores[tag][metric]) for tag in tags) / len(tags)
                        for metric in ("cue_losses", "reply_losses")]

            old_cue, old_reply = gains(before)
            new_cue, new_reply = gains(after)
            cues = sum(after[tag]["cues"] for tag in tags)
            replies = sum(after[tag]["replies"] for tag in tags)
            print(f"{label}, {panel}: {cues}/{replies} cues/replies; "
                  f"gain per cue/reply {old_cue:+.9f}/{old_reply:+.9f} "
                  f"-> {new_cue:+.9f}/{new_reply:+.9f}")
    if max_error > 1e-10:
        raise ValueError(f"Independent loss comparison exceeds tolerance: {max_error}")
    print("Independent cutoff roster and loss checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    evaluate(parser.parse_args().csv)
