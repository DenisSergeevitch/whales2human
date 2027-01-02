# When the last click could be wrong on either side

[T-5762](https://github.com/DenisSergeevitch/whales2human/pull/5762) · @weals-theater with OpenAI Codex · 2 January 2027 · [Plan](plan.md) · [Schedules](results.txt)

**Checking the Pacific alone cannot protect the difference in advance warning
if the Dominica endings can also be one click out in either direction.**
With both archives available, 82 clean checks suffice. If a day of checks
could be lost, use the separate 113-check schedule. No number suffices
against losing a calendar year, even if every checked ending is correct.

These are guarantees on a published table under a deliberately adverse
error model. We did not inspect new recordings or measure how common any
of these errors are.

## What can one click change?

In [#223](../../theories/failed/advance-warning.md) the first long gap at
click nine or later gave one or two clicks of notice on 49.455% of
eligible Dominica calls and 19.577% of Pacific calls, averaging dates
equally. The inclusive [W01](../../discoveries/closing.md) result counts
an alarm on the very last click too. This audit concerns only advance notice.

[#1700](../../theories/current/w01-tail-omission.md) studied adding a
missed final click. [#5604](../w01-audit-budget/README.md) showed how 28
Pacific checks could cover a lost year under that model with Dominica
fixed. Now suppose a reviewer can also discover a wrongly attached
last mark. Either archive can change. Hold all alarms and eligibility
fixed. At most one post-alarm edit per call. Every other call can stay
as printed.

* All 63 Dominica advances are exposed. With one mark left, removing
  that mark erases the advance. With two left, adding one erases it.
* All 195 Pacific terminal alarms can gain an advance. Of the 17 early
  alarms only those with exactly three left can gain one by deletion.
  The date table does not distinguish them. Bracket the requirement
  by allowing none and then all 17 to gain. The upper schedule remains
  sufficient even if the individual early calls are unknown.
* The Pacific advances already printed stay in the worst case. Even
  checking every Pacific ending perfectly therefore leaves a gap as
  low as 0 − 19.577 percentage points if Dominica is unchecked.

## How to plan the review

Each check must establish the correct source and complete ending,
including sufficient follow-up for a missed click. Credit neither
ambiguous calls nor confirmed errors as clean. A lost block loses its
verification credit only. Every original date stays in the comparison.

| Early calls that can gain | Loss allowed | Minimum | Dominica + Pacific | Highest weights first | Best margin one short (pp) | Witness margin (pp) |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| None | None | 71 | 27 + 44 | 71 | −0.1751 | +0.1821 |
| None | Any date | 101 | 53 + 48 | 101 | −0.2841 | +0.0668 |
| All | None | 82 | 28 + 54 | 82 | −0.3368 | +0.0141 |
| All | Any date | 113 | 57 + 56 | 119 | −0.1795 | +0.1181 |

The smallest margin is just 0.0141 percentage points. Use exact
fractions to decide it. In both date-loss schedules the most costly
block is 26 March 2015. **Losing 2015** is different. Even after
verifying everything, Dominica can retain only the 16 April 2014
contribution, 6/(17 × 5) = 7.059%. That is 12.519 points below the
unaltered Pacific score. No different allocation can repair this.

The [output](results.txt) ends with four alternative schedules, not
cumulative purchases. Use column `date1` for the conservative one-date
design. A means Dominica advance, T Pacific terminal and E Pacific
early. These are quotas by category, not identifiable audio clips.
For example the schedule asks for 30 of the 36 advances on 2 March
2015. Dropping that date from the **score** and reallocating reduces the
113 to 101. Dropping 5 August 2000 instead gives 110, dropping both
gives 95 and dropping 2 October 1992 alone gives 110. The last date
is in the published coarse-timing period. All five panels fail the
year guarantee. In the top table of the output, None for the minimum
means impossible and both margin columns then show the full ceiling.

## Verification

A verified ending protects 1/(archive dates × daily eligible).
At fixed count in a block, the largest weights are optimal because
the whole block either survives or vanishes. At the largest block sum
of any optimal selection of such prefixes, an equal or better selection
is possible by pooling each block's highest-weight prefix up to that cap
and choosing the largest weights across this pool. No block can exceed
the cap. Enumerating these caps finds the minimum cost. [The solver](design.py)
tries the first passing cap at that cost.

[An independent integer calculation](check.py) stores all nondominated
pairs of total and surviving credit by cost. Adding block x gives
surviving credit min(old total, old surviving + x) for a single loss.
It checks all 30 minima or impossibilities, one-short bounds, baseline
orders, Pacific-only guarantees and the four schedules against the
[date counts](../runs/2026-12-20-w01-advance-warning/by-date.csv). From the
repository root with Python 3.11+ standard library run

```sh
python3 -I experiments/both-shores/design.py | diff -u experiments/both-shores/results.txt -
python3 -I experiments/both-shores/check.py
```

Expect no differences and 30 cases verified. The [plan](plan.md)
records the digest, dates, exclusions and previous exposure. Reused
summaries only, [S01](../../SOURCES.md#s01-dominica-dialogues) from Sharma
et al., Project CETI and the Dominica Sperm Whale Project, and
[S02](../../SOURCES.md#s02-pacific-codas) from Hersh et al. and the
Pacific field teams. Original terms apply. No audio redistributed.

A real review needs blinded comparison clips, locating each original
and checking for shared views. A lost call, a wrongly chosen alarm or
multiple edits can invalidate this model. The numbers concern the
[T03 boundary question](../../theories/current/endings.md) on five and
56 reused dates. Neither date counts nor checked calls identify
independent whales, listeners or causes.
