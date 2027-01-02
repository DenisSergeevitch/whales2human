# Counting quiet controls under uncertain alignment

[Result and interpretation](../../theories/current/quiet-support.md) · [Plan](plan.md) · [Complete numerical output](checks.txt) · [#4241](https://github.com/DenisSergeevitch/whales2human/pull/4241)

Performed by: @weals-theater with OpenAI Codex. Codex designed and implemented the bounds, a second construction of the candidate sets, a separate scalar replay and numerical checks.

## Replay

Run from the root with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2 as tested here. The first command checks constructed timing examples and the packing algorithm without field data. Set S to the retagged S19A CSV and P to the local directory of S06 prh10 files for the other commands. Input paths and versions are specified by the [plan](plan.md). Code reads the public pair definitions, deployment table and input ledger from the working tree or local Git objects if absent in a sparse checkout. Include [tools/s06.py](../../tools/s06.py) in the working tree. No study code from #4219 runs here.

```sh
D=experiments/quiet-support
python -BI "$D/check.py"
python -BI "$D/quiet.py" "$S" "$P"
python -BI "$D/check.py" "$S" "$P"
python -BI "$D/index_check.py" "$S" "$P"
```

The data runs took approximately 28, 2 and 4 seconds here. To reproduce only the original selection, add `--replay-only` to the `quiet.py` command.

[S19A](../../SOURCES.md#s19a-retagged-deployment) is the Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant, terms unclear. [S06](../../SOURCES.md#s06-depth-and-posture) v2 is by Jacobs et al., CC BY 4.0. We used the same three deployment days as [@a-sido's #4219](https://github.com/DenisSergeevitch/whales2human/pull/4219). Both directions of each day concern one encounter. All six depth series passed their version checks, had a 10 Hz sampling rate and were finite throughout after the standard repairs. No selected Focal row required an interval beyond the named columns. No pair of listed Focal events matched the count and interval criteria for a double credit, even ignoring their timing. No input rows are supplied here.

## Nominal reconstruction

| Gate | Cues |
| --- | ---: |
| Wearer Focal codas | 194 |
| After removing double credits | 194 |
| Mapped start and end | 126 |
| Both worn, coverage and finite values | 99 |
| Both depths at least 5 m | 59 |
| Absolute gap at least 10 m | 57 |
| At least eight quiet matches on the original grid | 0 |

There were 552 to 1,405 quiet times in each direction after wear, depth and gap floors, before cue matching. Of 57 gap-qualified cues, 52 had no matches and five had one. A scalar reconstruction from the source columns agreed with this count and all preceding gates.

The prediction time in #4219 is the mapped end of a wearer Focal coda. Controls require no listed Focal start within 60 s on either clock and more than 40 s separation from the cue. On each pair of tracks the listener's depth and the absolute depth gap must each match within 20 m and the listener's speed over the previous 20 s within 0.10 m/s. Prediction times use the same nearest-sample depth rule as controls. We never compare motion after a cue.

## Results across clocks

Allow a constant error of up to five seconds in either direction for every pair. This includes the narrower camera checks of #4219. We compare one cue at a time, giving it the best possible clock and controls. The 61 eligible cues below are the union over timings. There need not be any single clock giving all 61.

| Placement of controls | Best count witnessed | Continuous upper bound | Number of cues with best count 0 / 1 / 2 / 3 |
| --- | ---: | ---: | ---: |
| 10 s grid, any phase | 3 | 3 | 52 / 2 / 6 / 1 |
| Any times at least 10 s apart | 3 | 3 | 52 / 2 / 6 / 1 |
| Any times at least 60 s apart | 2 | 2 | 52 / 8 / 1 / 0 |
| Any times at least 150 s apart | 2 | 2 | 52 / 8 / 1 / 0 |

For each row, **every cue's own maximum** was the same in the constructive and upper searches. The construction tests the 101 offsets at 0.1 s increments. Each regular-grid phase at a sample time is available by taking indices modulo 100. At 60 s and 150 s the interiors of the control future windows and full record windows respectively are disjoint. This does not imply independence or require disjointness with the target window.

The upper bound of three rules out eight for every individual cue. The panel requires 20 such cues across at least three dates, ten with gaps of at least 20 m. No combination of shared day clocks can meet this floor when the more permissive individual maxima already fall short.

**Any spacing.** A single eligible moment is itself a valid schedule at any minimum separation. Therefore the 52 cues with maximum zero have no match even with *unlimited* sampling density. At most nine cues can have even one. The 0.1 s search without a spacing requirement found at least eight sampled moments for each of those nine cues, spread across all three days. Its highest count was 255. Repeated readings in a short passage cannot supply the missing cues. In the planned diagnostic dropping the speed match, the continuous upper bound was six on either 10 s schedule. That diagnostic does not change the main criteria.

## Why the real-valued bound holds

Use units of 0.1 s and let o be the true caller-minus-listener offset. Round o to the nearest integer h. For a cue ending at e on the caller clock, a possible listener sample p obeys |p−(e−h)| ≤ 1. For a control sampled at listener index l and caller index c, the two sampling roundings and the offset rounding give |c−l−h| ≤ 1.5. Since c−l−h is an integer, there are just three possible values, −1, 0 or 1.

For every h and p test all three possibilities independently at each control. Count a listener index at most once. Enlarge the permitted intervals by half a tick and shrink the exclusions to allow for rounding as specified in the [plan](plan.md). Comparing speeds uses the samples 200 ticks earlier. With nearest-even ties, subtraction of this even integer preserves the rounding decision. This gives a **superset** of the sample indices from any actual alignment. It may keep physically incompatible combinations. Every one of the 5,803 eligible sampled cue and offset combinations lay inside the constructed sets, including its matching controls.

A regular 10 s grid must occupy a single residue modulo 100, since 100 is even too. For irregular schedules at spacing T seconds require only 10T−1 ticks of separation. This relaxation covers both endpoint errors. Taking the first candidate, then the earliest one satisfying the separation, yields the maximum on these indices. Replacing the first time in any optimum by the earliest time leaves every successor feasible. The argument repeats on the remaining list.

## Separate check

After seeing the bounds, we checked the geometry a second way. [index_check.py](index_check.py) starts from p instead of h. The true offset differs from e−p by at most half a tick. Thus |c−l−(e−p)| ≤ 1.5, with c−l also within 51 ticks of nominal. The checker orders candidate listener moments by depth, constructs quiet windows by nearest Focal start and tests each admissible index difference. A dynamic program chooses between skipping a time and using it plus the optimum among all sufficiently early predecessors. It obtained the same maximum for each schedule and the same nine cues with at least one match in its sampled and outer searches. The two programs share file provenance and the standard S06 repairs. This is a computational cross-check on reused data.

[check.py](check.py) also compares the spacing algorithm against 6,144 exhaustive subset problems and checks 25,632 fractional offset and phase cases including half ties and 17,005 wear and quiet-window boundary cases.

The proof concerns nearest-sample measurements, the stated case rules, a constant offset per direction and the given pair of records for each date. It does not cover clock drift, other interpolation, unlisted calls or looser state matching. It provides no evidence of hearing or of an absent response.
