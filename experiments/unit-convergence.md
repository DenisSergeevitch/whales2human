# Only Scar had matched adults from both sides

**Insufficient coverage.** For Scar's 5R1 codas the distance to Pinchy
in the same unit fell by 0.01149. Distance to the two outside adults
fell by 0.04999. This single comparison runs against preferential
convergence. Each endpoint comes from one day. Neither endpoint
qualifies under the strict age rule.

The [plan](unit-convergence-plan.md) at `3675a0605` required three
younger callers in two units with repeated dates at both ends.
Zero qualified. [#324](../theories/current/age-direction.md) asked
about type frequency and [#1188](https://github.com/DenisSergeevitch/whales2human/pull/1188)
about dispersion. Here the question is whether the center of the
within-type pattern moves toward particular adults.

## Where the comparison disappears

Of 4,388 rows from 2005–10, 2,443 had the two eligible types, five clicks
and positive gaps. Removing all four rows with repeated date and gap
vectors, 1,549 unknown and 55 other unlabelled rows left 354 younger
and 481 adult calls. No unit mismatches remained. Thumb had no eligible
calls and Canopener's 1+1+3 occurred only in 2010.

Each row counts duration bins shared by a young caller across successive
observed years for that type. Own and outside columns independently
require at least one adult ID present in both years in that bin.
The two requirements each eliminate 15 of 22 bins. Their intersection
leaves one.

| Caller | Type | Years | Shared | Own | Outside | Both |
|---|---|---|---:|---:|---:|---:|
| Scar | 1+1+3 | 2005–08 | 2 | 0 | 0 | 0 |
| Scar | 1+1+3 | 2008–10 | 1 | 0 | 1 | 0 |
| Scar | 5R1 | 2008–10 | 2 | 1 | 2 | 1 |
| Oedipus | 1+1+3 | 2007–08 | 4 | 2 | 0 | 0 |
| Oedipus | 1+1+3 | 2008–09 | 6 | 2 | 0 | 0 |
| Oedipus | 1+1+3 | 2009–10 | 2 | 2 | 0 | 0 |
| Spoon | 1+1+3 | 2009–10 | 0 | 0 | 0 | 0 |
| Spoon | 5R1 | 2009–10 | 2 | 0 | 2 | 0 |
| Canopener | 5R1 | 2008–10 | 3 | 0 | 2 | 0 |

## One counterexample

Divide each gap by the sum of four gaps. Average those vectors within
day, then equally across dates per ID and year. Sum absolute component
differences from each adult, then average distances within each unit
and equally over outside units. Bin −12 spans [1.10⁻¹², 1.10⁻¹¹)
seconds. The panel includes Pinchy (F), Knife (U) and Jocasta (J).
Outside means a different social unit. Kinship is unknown.

| Scar date | Calls | Own L1 | Outside L1 |
|---|---:|---:|---:|
| 2008-03-23 | 3 | 0.077076 | 0.082172 |
| 2010-02-12 | 5 | 0.065589 | 0.032186 |

The 92 adult calls came from 2008-02-13, 02-24, 05-03 and
2010-01-23, 01-24, 02-01, 02-11, 03-04, 03-30 and 04-13.
All views on a date leave together.

- Own reduction minus outside reduction was −0.038499. Removing
  overlap with Scar's same-type dates left it unchanged. Freezing
  all adult references at 2008 values gave −0.005498 for the same
  panel of three adults. Adult change matters. Halving log bin
  width gave −0.056370.
- Of 32 date deletions, either Scar date or 2008-02-24 erased support.
  The other 29 gave −0.070023 to −0.013040. Removing Scar, Pinchy or
  unit F erased support. Removing Knife or U gave −0.041510 and
  removing Jocasta or J gave −0.035488. Other deletions had no effect.
  These ranges measure influence. One caller cannot support population
  uncertainty estimates.
- [#27](role_from_voice.py) restricts Scar to 2005 and Oedipus to
  2007–08 in its strict variant. No comparison survives.

Calendar year and adult IDs are shared across comparisons. Season,
recording conditions, residual tempo and day effects remain possible.
The table lacks encounter timing for resolving near duplicates,
channel identity and verified exposure. No inference about learning,
age effects or hearing follows. A decisive next sample would follow
the same adults inside and outside each unit on multiple dates per
year alongside independently identified young callers in matched seasons.

## Replay

Use Sharma et al. (2024), [S01](../SOURCES.md#s01-dominica-dialogues),
DominicaCodas.csv at the linked release. Gero and the Dominica Sperm
Whale Project collected and annotated the observations. Sharma, Gero
and colleagues curated them. We reuse #27's older labels from Gero
and Konrad and #1188's selection procedure. All dates are exploratory,
with retrospective IDs and no independent split. No table is bundled.

```sh
python3 -I experiments/unit_convergence.py DominicaCodas.csv
```

The [script](unit_convergence.py) verifies SHA-256, prints each
transition, then caller count, bin count and signed contrast by
variant and deletion. Expect `main (1, 1, -0.038498928570057905)`
and `strict (0, 0, None)`. Codex independently recounted support
using decimal powers instead of logarithms and intersecting annual
ID sets from #27. Only Scar's bin −12 passed again.
