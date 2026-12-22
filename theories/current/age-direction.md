# Did younger whales pick up an adult's rhythm?

[T-324 · #324](https://github.com/DenisSergeevitch/whales2human/pull/324)
· @Waland2 with OpenAI Codex · exploratory, inconclusive

**One day changes the answer.** On seven test dates, adding an adult's
latest calls reduced the error in predicting a younger whale's use of
a particular five-click rhythm from .14937 to .14409. The same update
in reverse made predictions worse. Leave out 4 May 2008 and the
younger whales lose the apparent benefit. On that day one young whale
kept the broad rhythm but changed its pace.

[Plan and decisions](../../experiments/age-direction-plan.md) ·
[Reproduce every pair and miss](../../experiments/README.md#age-and-rhythm) ·
[Independent recount](../../experiments/age_recount.py)

## What changed on 4 May?

A coda is a short group of clicks. A [split five](../../discoveries/paired-starts.md#how-often-did-both-change)
has two long gaps followed by two short ones. Each opening gap must be
200–320 ms, each closing gap 100–200 ms, and the opening pair must last
at least 1.4 times as long as the closing pair.

On 3 May, 16 of Oedipus's 18 codas in files shared with three adults
passed this test. None of the adults' 2, 3 and 14 calls did. Updating
from each adult separately reduced all three forecasts for Oedipus.
The next day, **0 of 13 distinct shared codas** qualified. Counting
the three comparisons as independent would count 11 of those calls
three times.

| Oedipus, 4 May | Split five | Five clicks and ratio alone | Archive label 1+1+3 |
| --- | ---: | ---: | ---: |
| Shared files, keys 1974–75, 2004–12, 2016–17 | 0/13 | 13/13 | 13/13 |
| Other file, keys 2031–36 | 6/6 | 6/6 | 6/6 |

Even the shortest of the 26 opening gaps in the first row lasted
382.5 ms. The drop to zero tells us about an absolute timing limit
and which recordings were sampled. The archive classification stayed
the same. Keys refer to [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
and [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
The other file, `2008-MAY4-017-OED-LAI`, even names Laius. It lacks
a qualifying attributed adult coda with Oedipus. That cannot tell
us whether Laius was present or silent. File order is unknown.

There were misses in both directions. On 3 May 2008, the forecast
using Jocasta's earlier calls had moved from .479 to .410 for
Oedipus, who actually produced 16/18. On 4 May his previous 16/18
pushed the forecast for Laius from .448 to .537. She produced 0/4.

## Compare the same dates in both directions

At day's end, predict the fraction of B's codas that will be split
fives on the next date A and B both have attributed calls in a
common recording. Pool only those shared files for the target.
Swap A and B on the same two dates. This differs from
[T-82](../failed/later-repertoire.md), which predicted the next
observation of B regardless of partner, and
[#196](https://github.com/DenisSergeevitch/whales2human/pull/196),
which tested companion sex and click count.

History combines B's earlier and current calls, the social unit's past,
other identified callers in the shared files and A's earlier rate.
The cue updates only A's rate from its shared calls today. A has
one-quarter weight in both forecasts. The [fixed formulas](../../experiments/age-direction-plan.md#forecast)
use no future observations or fitted parameters. Square the error on
fractions, average pairs within target date, then weight dates equally.
Lower is better.

| Recipient | Transitions / dates | Repeat | B alone | B + context | History | With cue | Improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Young, F | 7 / 4 | .08910 | .09516 | .06489 | .05617 | .03918 | 6/7 |
| Adult, F | 7 / 4 | .00585 | .00770 | .00725 | .02066 | .01364 | 5/7 |
| Young, J + U | 14 / 7 | .27442 | .17432 | .15106 | .14937 | .14409 | 7/14 |
| Adult, J + U | 14 / 7 | .10832 | .11314 | .10118 | .09132 | .11065 | 7/14 |

The [first scorer](https://github.com/Waland2/whales2human/commit/27cf0547519d4a3c67169cd2bf2be18797e54f93)
used F. We [froze the additional checks](https://github.com/Waland2/whales2human/commit/708166e8630a50b0fbab098aa3fa39fdf918f3f8)
before scoring J and U. The planned young savings and advantage over
the reverse direction both exceeded .002 in each sample. The rule
escaped retirement but failed the stability and rotation requirements.

## How fragile is the gain?

Positive numbers are reductions in squared error from the cue. The
last column subtracts the adult saving from the young saving.

| Check | Young | Adult | Difference |
| --- | ---: | ---: | ---: |
| F, development | +.01699 | +.00702 | +.00997 |
| J + U, test | +.00527 | −.01933 | +.02461 |
| J alone, one young whale | +.00957 | −.03430 | +.04387 |
| U alone, two young whales | −.00045 | +.00063 | −.00108 |
| Test without 4 May 2008 | −.00327 | −.01360 | +.01033 |
| Test within 30 days, six transitions | +.01819 | −.01641 | +.03461 |
| Test, next observation of both, 11 transitions | +.00558 | −.03232 | +.03789 |
| Test, exclude near copies within 2 ms | +.00531 | −.01933 | +.02464 |

- **Timing.** Rotate the sender's split and total counts together
  through that pair's issue dates, keeping histories and outcomes fixed.
  Including the real ordering, 6/8 arrangements in F and **34/144**
  in J and U did at least as well for young recipients. The planned
  transfer limit was 5%. Rotations can use future calls and disrupt
  trends. These are alignment checks, not independent trials.
- **Influence.** Omitting each test target date gave young savings
  from −.00327 to +.00996. Omitting each issue date gave −.00327 to
  +.00711. Keeping one pair per target date gave positive young
  savings in 60/96 choices, though the difference favored the young
  in all 96. In F, dropping Scar left just one comparison and zero
  difference. Restricting Scar to 2005 and Oedipus through 2008 left
  young savings of .03180 and .00989 respectively on two and five dates.
- **Rarity.** In F the cue beat history but treating every adult call
  as a non-split gave still lower error (.03762). In J and U that
  control lost (.15787), as did substituting the context rate (.14574).
  Even allowing any fraction of the planned update in hindsight,
  the best fraction for young was 1 in both sets and for adults
  was 1 in F and 0 in J and U.

### After seeing the test scores

Change one assumption at a time. The first two checks rebuild
histories too. The last changes only the target. No new dates.

| Saving with alternative definition | F young | F adult | J + U young | J + U adult |
| --- | ---: | ---: | ---: | ---: |
| Five clicks and ratio alone | +.00067 | +.01733 | +.00694 | +.01089 |
| S01 label 1+1+3 | +.00175 | +.01856 | +.00301 | +.00050 |
| All B's calls that target day | +.01708 | +.00702 | −.00236 | −.01955 |

Removing the absolute timing limits reverses the age comparison in
**both** samples. Scoring all of B's recordings reverses the young
gain on transfer. Neither version replaces the planned result.

## What the archive allows

The Dominica Sperm Whale Project's historical recordings in S01 and
S82R are two releases of the same observations. The [field roster](../../experiments/age-direction-plan.md#what-is-known-before-scoring)
uses [Gero](../../SOURCES.md#s27g-gero-thesis) and
[Konrad](../../SOURCES.md#s27k-konrad-thesis) following
[#27](https://github.com/DenisSergeevitch/whales2human/pull/27).
Five calves or juveniles and ten adult females enter the histories.
These are broad cohorts. Sex, identity, age and family roles overlap.

Of 4,930 codas (26,369 clicks, 83 dates), exclude 3,291 anonymous,
20 nonstandard IDs, two identical cross-ID credits (3381 and 3386)
and 82 outside the roster. Of 1,535 remaining codas, 976 (5,300
clicks) appear in a young–adult pairing. Count each call once here.

| Unit | Shared files / dates | Pair-days issued | No later match | Scored | Distinct target codas / with reuse |
| --- | ---: | ---: | ---: | ---: | ---: |
| F | 12 / 6 | 14 | 7 | 7 | 347 / 414 |
| J | 9 / 5 | 12 | 3 | 9 | 217 / 278 |
| U | 8 / 5 | 8 | 3 | 5 | 169 / 169 |

Nine of 13 pairs recurred. The lag was 4–1,855 days in F (median 15)
and 1–700 days in J and U (median 272). No scoring dates or files
crossed samples. Three F history dates overlapped U dates in different
files. Dropping them post hoc left F gains of .016990 and .007045.
A second calculation using workbook gaps and exact fractions matched
all 42 directional forecasts and both young rotation counts.

[Gero, Whitehead and Rendell](../../SOURCES.md#s82r-recording-identifiers)
describe attribution using photos and pulse spacing *within* clicks,
distinct from the gaps *between* clicks here. We cannot audit each
assignment, exclude echoes, recover direct paths or determine hearing.
A shared file gives no turn order or measure of prior movement. Missing
observations say nothing about silence. Shared activity or recording
selection could account for the difference. No evidence here establishes
copying, learning or a causal effect of age.

**Next test.** Follow new age-known pairs with independent locations
on consecutive dates. Record both animals' activity and all codas
throughout fixed observation windows, even when the partner does
not call again. Test pace within the same rhythm separately from
switching rhythms, reversing direction on the same dates.
