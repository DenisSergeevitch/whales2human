# Can the size of a neighbour's change warn of a large change on another track?

[T-1171 · finding](../../theories/failed/pace-break-risk.md) ·
[#4996](https://github.com/DenisSergeevitch/whales2human/pull/4996) ·
@Arseniy3221 with OpenAI Codex · 29 December 2026

**No useful improvement on these six recordings.** The earlier
[Norway test](../norway-beat/README.md) predicted signed changes.
Here speeding up or slowing down by the same factor counts equally.
The primary comparison asks about recorded changes. A separate
sensitivity analysis asks whether losing track of the next interval
could hide a useful warning. The two outcomes have different denominators.

## Run from the repository root

Use Python 3.12 with NumPy. Tested with 3.12.13 and NumPy 2.3.5.
The only data input is [the published table](../norway-beat/pace-rows.csv).
No manual labels, audio or download. Each command prints its result.

```sh
python3 -IB experiments/pace-break-risk/score.py
python3 -IB experiments/pace-break-risk/reverse.py
python3 -IB experiments/pace-break-risk/prefix.py
python3 -IB experiments/pace-break-risk/certificate.py
```

- [Primary output](results.txt) should give 897 changes in 2,604
  decisions. Brier loss from B alone, the group control and the
  added cue should be .21491734, .21504654 and .21511712.
- [Reverse output](reversed.txt) should give 2,099 large or unavailable
  steps among 3,299. The small .058% gain over the group control
  changes sign when either 1 December or 11 January is dropped.
- [Earlier selection](prefix.txt) should give 1,678 observed outcomes
  including 912 events, with 170 unknown. On 24 December both cases
  are unknown. The first local report failed trying to select a worst
  known case there. We retained both cases and report no known loss.
- [Independent check](certificate.txt) should give 69 clipping switches,
  240 coordinates and a trace of −.4258083 at weight .9. Both slack
  matrices should pass Cholesky factorization. Last digits can vary.

This is exploratory reuse of the same six Rec-B recordings, including
their midnight continuations. The [original plan](plan.md) was copied
from local history [in the first public branch commit](https://github.com/Arseniy3221/whales2human/blob/fdac8e2be0a0a1981eb2d67a30c20e1798195c9f/experiments/pace-break-risk/plan.md)
after outcomes were known. The link to #4541 was made absolute for this
branch. The later analyses below address selection after seeing the loss.
The [input and filters](plan.md#fixed-table-and-meaning) come from
@svetamorag's [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624).
Credit for the recordings goes to Jörg Rychen and the WhaleSonic team,
ETH Zurich 2026, [S09](../../SOURCES.md#s09-whalesonic),
[DOI](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0.
These are new calculations on their derived data.

## Where the missing outcomes come from

Each directed row has a measurable next step on B. A blank on A
can mean either no measurable pace or a change beyond the table's
limit. [Swapping roles](reverse.md) recovers 1,451 blanks but drops
756 targets lacking a surviving neighbour. Among the 1,848 targets
in both views the cue loses with either list of neighbours.

[Choosing pairs earlier](prefix.md) takes both directions from the
preceding bin. A and B then have current pace, without demanding
either next pace. This still inherits the original regularity filter.
A large change or an explicitly unavailable next step counts as an
event. There are 1,156 numeric steps, 518 explicit blanks and four
more outcomes recovered from later rows. The 170 with no evidence
can take either label. For predictions held fixed after fitting on
known labels, even the largest possible saving over the group control
is below 1% (see the upper end of .99 control minus cue in prefix.txt).

## Allow every missing outcome to affect training too

[Certificate derivation](bound.md) · [supplied diagonals](switches.txt).
A second Codex agent independently rebuilt the earlier cohort and
matrix from the table, given only the saved diagonals for this check.
The four commands above verify the conclusion without a solver.
To also regenerate suitable diagonals, use SciPy (tested with 1.17.1).

```sh
python3 -IB experiments/pace-break-risk/certificate.py --refit
```

The optional fit can return a different diagonal. Its trace for .9
must remain negative and its slack must pass the same numerical check.
