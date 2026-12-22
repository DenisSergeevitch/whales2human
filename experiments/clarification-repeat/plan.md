# Does a short reply invite a repeat, and a matching reply end it?

Exploratory T02 follow-up by @ildarshidullin-png with OpenAI Codex.
These annotations have been used many times. This plan precedes the new
scores. [#302](https://github.com/DenisSergeevitch/whales2human/pull/302)
already found little support for a slowdown after a brief absolute duration.
[#257](https://github.com/DenisSergeevitch/whales2human/pull/257) tested
type repetition. Here the cue is a **click deficit relative to the preceding
call** and the prediction has two necessary parts. This does not tell us
whether anything was cut short or understood.

## What to count

Use consecutive annotated starts, ordered by time then source row in
one segment, A0 B0 A1, optionally B1 A2. A is the same local role
throughout, B another role, the same label at both B positions. Require
each pause from the last marked click to the next start to be 100 ms
through 10 s inclusive. No skipping a start. The prediction clock is
the annotated last click of B0 or B1, conditional on a complete boundary
and an observed next A. Boundaries, attribution and follow-up are
retrospective. No online end detector, silence or audibility assumption.

1. Does B0 with fewer clicks than A0 predict **more slow repeats** at
   A1 than B0 with the same count? Keep longer B0 as a specificity
   check only. A repeat has the same count as A0 and total variation
   (half the sum of absolute differences) between the two vectors of
   gaps divided by their respective durations ≤0.10. Require ≥10% longer
   duration and no shorter minimum gap. This measures spacing only.
   Also count symmetric fast repeats (≤90% duration and no longer minimum
   gap) and repeats irrespective of speed. Do not select on B1 or A2.
2. After a shorter B0 and a slow repeat A1 only, does B1 matching A1
   in count and normalized shape predict **more switches** at A2 than
   a nonmatch? A switch means A2 fails the count or shape test against
   A1, whatever its speed. Missing A2 never counts. Show the funnel
   through the fifth start and all observed switches and continuations.
   Also show five-start coverage after any first slow repeat, descriptively.

## Data and assignment

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), one view per
development date (106a, 114b, 119b, 061b, 078a, 085a, 090b), then
replay separately on remaining dates (first tag alphabetically).
Define dates by year and tag day. Use REC, A as wearer (Whale 1,
Focal 1), B with Whale other than 1 and Focal 0. Check B for a possible
other-tag wearer match. As a separate stress test use the 17 Recording
segments of [S05](../../SOURCES.md#s05-birth-encounter), each SegmentWhale
as A in turn. One birth, one encounter. Never link its labels between
segments. The same label can pool animals.

Require ≥3 clicks and positive complete intervals on each scored series,
using the last nonzero interval in S05. Exclude series ending at or
after 30 s before suspected release where [flags](../listener.py) exist,
A with disputed wearer credit (same day, different tag, same count and
each gap within 2 ms), any pulse within 2 ms of another row on the
same recording clock, and possible cross-role copies within the window
(same count, each gap within 2 ms). This screen may remove close matches.
Keep a record of every exclusion and the rows behind every score.

## Rival and decision

Fast openings can slow down naturally. Ordinary repetition and common
repertoire could explain both steps. Match each exposed case (shorter
B0 at step one, matching B1 at step two) in chronological order to
the nearest unused comparison by B end time, breaking ties by source
row. Require the same segment, A role and preceding A count, A durations
within a factor of 1.20, decisions within 60 s and no shared rows
within the pair. Report raw counts and paired risk differences, first
within dates then averaged equally over contributing dates. No fitting.
Check leave-one-date-out, segment omissions for S05, ≥250 ms lead
at each scored return, and greedy disjoint windows by first start.
Rotate exposure labels by one case within segment, A role and prior
A count, then rematch as a falsification check only. Check faster
repeats and longer B0 against equal B0 on the first step.

For each step require ≥20 development pairs across ≥4 dates with
≥5 discordant outcome pairs. With that support a nonpositive primary
difference retires that step. To keep the joint prediction as a
candidate both steps must clear +5 percentage points, beat their
rotations, remain positive on all date omissions, lead and disjoint
checks and on later S19A, with a larger first gain than for speedup
or longer B0. Otherwise inconclusive. The birth cannot rescue a step.
Report the earliest miss and hit where possible. New independently
localized encounters are required for confirmation.

Run Python 3 standard library from the root with the pinned CSVs
outside the tree. Print selection counts, both denominators, outcomes
and source row numbers including the header. Check the scoring separately.

```sh
F=experiments/clarification-repeat
python3 -I "$F/repair.py" "$S19" "$S05" --details
python3 -I "$F/check.py" "$S19" "$S05"
```
