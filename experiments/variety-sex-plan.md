# Can coda variety stand in for the caller's sex?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

Test one chain. Higher variety might mark a male in these families.
If female callers give a steadier model for the next voice, **following
a less varied caller more** should help predict the second click of
another whale. Local repetition, life stage and family repertoire could
produce the entire pattern. No prediction of sex for unidentified whales.

I read [#27](https://github.com/DenisSergeevitch/whales2human/pull/27)
on life stage (including some individual variety scores), [T-82](../theories/failed/later-repertoire.md),
[#196](https://github.com/DenisSergeevitch/whales2human/pull/196) and
[#535](https://github.com/DenisSergeevitch/whales2human/pull/535) on sex,
and [#546](https://github.com/DenisSergeevitch/whales2human/pull/546)
on four recent calls. I saw examples, field records, ID and date counts,
the type vocabulary, crosswalk disagreements and the weak 2010 peak
checks. I have not calculated either score below. These are reused
encounters. Codex chose the tests and will implement and recount them.

## Marker

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
DominicaCodas keys 1–4930. As in #196, take the two families with
traceable sex and stage throughout. F adult females 5130, 5560, 5561,
5563, 5722 and young males 5703, 5727. U adult females 5151, 5562,
young female 6058 and young male 6035. See [Gero](../SOURCES.md#s27g-gero-thesis)
pp. 24, 27, 44, 80 and 84 and [Konrad](https://dal.scholaris.ca/handle/10222/73515)
pp. 58 and 70. Hold calf and juvenile together even across years.
Remove both sides of same-day, same-length calls of ≥4 clicks credited
to different roster IDs with every gap within 2 ms. No tag deployments.

* For ≥10 non-NOISE types per whale (ten **calls**, repeats allowed),
  D = fraction of unordered pairs of its calls of different types.
  This is expected richness in two draws without replacement minus one.
  Count each whale once over all historical dates. Score the share of
  male–female pairs within unit with male D higher, ties half. Also
  classify D > .5 as male and report balanced accuracy (mean recall).
  No fitted cutoff. Exhaust all sex allocations preserving counts within
  unit for the inclusive upper rank tail. Repeat within unit and stage.
* With ≥2 males, ≥4 females and both units represented by both sexes,
  retire this marker here for rank ≤.5 or balanced accuracy ≤.5.
  A candidate needs rank ≥.80, balanced accuracy ≥.75, tail ≤.05, both
  unit ranks >.5 and a same-stage advantage in at least two families.
  Otherwise inconclusive. The roster alone limits sex inference.
* Report misses and deletions of each day and whale. Challenge pooling
  by averaging D across days with ≥2 types observed (two calls suffice).
  Compare rankings within shared recordings with ≥2 typed calls each.
  Repeat with the final token of [S82R](../SOURCES.md#s82r-recording-identifiers)
  ELKI2name (uppercase, exclude NOISE and 699). Check rarefied richness
  in 10 calls. These are sensitivities, never replacement tests.

## Second click

Ask about the next click **even if the marker fails**. Use all mapped
F and U fragments in the [#486 index](https://github.com/yes-i-like-pina-coladas/whales2human/blob/db6f6ccd6aca41b9cab3af1b58c680afaa74e66e/experiments/borrow-links.csv)
(keys 1–4 and 9–11). Within each group A is the immediately preceding
start before B, different roster whales, both undisputed, no onset ties.
Require A1 within two seconds, A2 at least 100 ms before B1 and no other
series' mark within 2 ms of A1, A2 or B1 through B1. Anonymous marks
can block a pair. Require ≥10 typed A calls and ≥1 B opening on strictly
earlier dates. Use all undisputed openings regardless of type for pace.
Missing B2 is unknown. Count once per B series, conditional on linkage.

At B1 predict B2 within 180 ms, as in T-82's pace distinction.
Use B's earlier quick fraction H with one quick and one slow pseudocall.
X is 1 if A2 came within 180 ms of A1, 0 otherwise. Predict H + w(X−H),
using **w = (1−D)/2** with A's earlier dates only. Compare H alone,
fixed .25 (same recent cue and situation), the reverse D/2, and .5
only for field females or only for adults. Neither D nor the comparison
uses current coda type, clip length or later clicks as predictors.
Check a quarter step towards A's prior quick rate instead of X.

* Develop on 2005. Commit a freeze before scoring both 2010 dates
  together. No optimization. Brier error averaged first within date,
  then equally across dates. With ≥12 decisions across ≥3 dates and
  both A sexes represented, nonpositive saving over H or fixed .25
  overall retires the forecast. A candidate needs ≥.002 over both,
  positive gains in both eras and after dropping each date, superiority
  to reverse and prior, and tail ≤.05 rotating X within date and caller
  (group, onset, key order, all cyclic offsets independently, 9,999 draws,
  seed 713, add one, saving vs H). Otherwise inconclusive. Report each
  date, largest misses, leave each whale out of scoring and count fixed
  blocks. Also compare to the best constant w in [0,.5] in hindsight.
* Verify fragment clocks with [S07](../SOURCES.md#s07-wham-clips)
  shared audio samples and check click peaks against displaced times
  as in #535. Count possible competing B2 marks separately. The clips
  are selected using duration and individual attribution is uncertain.
  No claim about a call starting, missing calls, receiver motion,
  direct paths, travel time to B, perception or causality.
* Run `python3 -I experiments/variety_sex.py "$D" --details`, add
  `--all` after freezing for the full marker and timed scores. Pin
  S01 7228c8e, S82R 3c0fe9d, #486 db6f6cc and S07 a2e5d6d. Print
  exclusions, keys, outcomes, probabilities and losses. Recount from
  explicit pairs and the workbook separately. Next seek localized
  recordings of same-age callers of both sexes with the same B.

## Implementation before 2005

The ten and two minima count calls with a type, including repeats.
Use ±2 ms inclusive, all roles in the same fragment for competition
(other than the series being checked), and Laplace smoothing for both
prior rates. Delete days from marker histories but delete days or
animals from **scoring** for the forecasts. The half-second nominal
offset in #486 applies to each clip. In channel one compare peak absolute
first differences within 2 ms at each mark to 20 displacements at ±15,
30, …, 150 ms. Require >3 times the control median and strictly above
at least 19 controls. These are diagnostics only. The deposited types
and credits are retrospective. The comparison cannot validate a live
classifier. Development and full results each include a marker recount.

## After 2005, before any full scores

[Development](https://github.com/Waland2/whales2human/commit/ff725e25f9552b8c10df188910df696996b8f346)
gave 5/8 higher male scores, 7/8 averaging days. D was zero for
**both** 5727 and 5561 before 3 February. The six forecasts on two
dates gave H .089052262, fixed .185483235, variety .234645295.
One B2 had a close competitor. Rotating X changed nothing.

* Check if that tie survives changing annotation or counting clicks,
  and report D at every forecast date and caller. Challenge pooling by
  computing a decomposition into pairs within and across recording dates.
  For the full marker bound the best possible balanced accuracy in
  hindsight for D and for each common draw size from 2 to the smallest
  eligible sample. Allow all thresholds, higher values predicting male.
  Also compare field sex to simply calling every young whale male.
* Perhaps D should attenuate copying more abruptly. Give it every
  nonincreasing weight function from D to [0,.5] in hindsight. Fit
  weighted isotonic regression to (Y−H)/(X−H) with weights proportional
  to (X−H)² times each turn's date weight. This is a bound only. Check
  it against exhaustive adjacent blocks at the observed D levels.
  Summarize both sexes, also results without B2 clashes, with A1, A2,
  B1 peaks supported, and with all four peaks supported. Check how
  many distinct X placements the rotations actually allow. None of
  these challenges changes the plan, cutoff, or primary forecast.

## Freeze for the remaining dates

[Early check](https://github.com/Waland2/whales2human/commit/2c5731ae94d910e0f83dcf7a0f643245b357e9f6)
recovered all six turns. Four passed all peaks, all on 3 February
(H .165020271, variety .404286983). Prior D was zero on 24 and
28 typed calls, also zero under alternative labels. Click counts
including untyped calls broke that tie. Best monotone error equalled H,
also by enumeration. Run the unchanged scorer on the full sample and
the separate checker including its enumeration. No revisions to gates.

## After both scores

[Locked run](https://github.com/Waland2/whales2human/commit/579ee24ffc373eb167e174df15f05b77af41dac4)
gave rank 9/13 (21/84 allocations), balanced accuracy .6875. The marker
is inconclusive. Retire the forecast. Across 42 turns on four dates,
H .074867805, fixed .128857203, variety .149464669. The independent
recount agreed on 11 whales, 42 turns and a best decreasing-weight
score equal to H. Only four turns had all four peaks. None from 2010
did. All work below is post hoc, with no change to the original scores.

* Check the weight bound by prefix sums of the derivative at zero and
  repeat it omitting one date at a time. Enumerate the 144 distinct
  rotations. Check sensitivity to equal turns, to keeping only the
  first decision in each fragment and to the alternative type release.
* The only same-stage mixed pair shared one recording with ≥2 typed
  calls each. Check the influence of one typed call there and of one
  recording on their overall order. Audit individual changes in the
  .5 classification as dates accumulate, without using future dates.
* Does one common audio offset explain the missing peaks? For each
  recording with decisions, choose a time shift on **other fragments**
  only, maximizing channel-one support at annotated first and second
  clicks over ±300 ms in 1 ms steps. Use the same 20 displaced controls,
  breaking ties by least absolute shift then earlier. Compare on the
  scored fragments with zero and the full grid. Check crop length against
  annotated duration + 1 s to within one sample plus .1 ms. An offset
  chosen on the test fragments cannot validate the clock. Do not change
  a forecast or use absence of peaks as evidence of silence.

## Additional check of the unchanged marker

[Post hoc audits](https://github.com/Waland2/whales2human/commit/9dbdfafc5e794de6a670e7e7aa4d025de98b6f63)
gave eight positive prefix derivatives, exact tail 45/144, and no
further four-peak cases at any scanned shift. The first clock diagnostic
could not summarize a recording with no qualifying shift. Reporting
that maximum as zero fixed it. The young pair kept its ordering after
dropping each recording. There is still just one such comparison.

Apply the same D, minimum ten, and >.5 rule to a different young male.
This is a sensitivity on two reused T-210 development dates, not an
unseen test. I have seen #27's later R20 results, T-210 and counts by
ID and tag, including a mismatch in totals across releases, but have
not scored these D values. Use 19 March 2015 Tweak (6070, F, juvenile
male) versus Fork (5151, U, adult female), and 31 March Pinchy (5560,
F, adult female) versus Fork. This covers the T-210 development dates
with wearers in F or U, no spent dates. Compare Tweak also to his mother
Pinchy across dates. Report Fork twice by date, never as two animals.

Use S01 types. Remove both sides of near copies across all distinct
nonzero IDs on each date, same 2 ms rule. Require [S19A](../SOURCES.md#s19a-retagged-deployment)
at aab40e2 on the same coda number with matching wearer ID, name, tag,
count and gaps within 1 ms, focal flag and role 1. Drop nonmatches.
Check n and D by counting pairs directly. A misclassified case rules
out perfect separation here. No new fitted value or change in verdict.

## After the two tag dates

[Run](https://github.com/Waland2/whales2human/commit/4214978b23403c7ebf725f804f7dfbe0053659ee)
gave D .647 for Tweak and .269 for Fork on 19 March. Pinchy .386,
Fork .673 on 31 March. I checked the type totals for Fork. Challenge
this same-female switch post hoc. Bound D on any 32 of 61 early typed
calls and bound both days even returning every excluded catalogue row
for Fork with arbitrary labels. Check all three of her [T-26](../theories/failed/listener-tempo.md)
development dates, adding 26 March 085a with the same gates. Require
agreement with S01 dialogue wearer by tag, start and gaps within 1 ms
and censor after the repository's [release cutoffs](dive.py). Report
losses. Keep the original scores. These are alternative readings of
the same records. No new threshold, male or test of biological transfer.

## Final checks

[Three-date check](https://github.com/Waland2/whales2human/commit/49a93d64f642042608a4dae0332409f91bdb0bb6)
gave .269, .379, .673 for Fork with all typed counts retained under
the additional screens. A separate dialogue-first match against S01
by date, wearer and all gaps within 1 ms after removing disputed rows
also gave 61, 189 and 32. Enumerating all 72 count profiles of size
32 on March 19 gave maximum .468. Adding all exclusions to the leading
March 31 type gave .616. This bounds the catalogue comparison only.
[Full results and next test](../theories/failed/variety-sex.md).

## Type definition after the clean replay

Fork's March 31 sample has 13 each of two five-click types. Check the
dependence on that distinction. On the same retained calls, collapse
everything to click count. Then split **only five-click calls** by the
already fixed quick opening (≤180 ms). Report both outcomes. Check
the historical rank and forecast using these two definitions as
sensitivities on the same typed histories, retaining NOISE exclusions.
The published categories may depend on corpus-wide clustering.
No tuning or new claim of transfer.

[Recode](https://github.com/Waland2/whales2human/commit/36817ab420fcc41bc1feacf43720c6a5283123bd)
gave .268 → .333 for Fork using count alone on the outer dates.
Splitting five-click openings gave .268 → .673. Historical ranks
were 7/13 and 10/13, Brier .189008 and .154079. One remaining concern
is using the catalogue's NOISE exclusion. Repeat the same split on
**all** undisputed historical calls including those labels, keeping
the 42 opportunities fixed, and on the tag rows that pass credit and
matching even when untyped. This removes type labels from D entirely.
The historical panel still conditions on the original eligibility.

Including untyped histories gave 10/13 and .146712. Fork scored .420,
.413 and .673 on the three dates with this label-free distinction.
The verdicts stand.

## Follow-up after the F and U results

[The submitted analysis](https://github.com/Waland2/whales2human/commit/e91a82dd2109330c17d238d51564601f0fd3e64b)
had one young female. Can the cutoff and forecast fail even in a
family where the scored callers share a sex? I checked ID/date counts,
the [#486](https://github.com/DenisSergeevitch/whales2human/pull/486)
coverage (79 more mapped clips), earlier work and field evidence. No
new D or turn scores computed yet. This is an exploratory extension on
reused data. Keep the F/U panel and all its scores separate.

* Add historical A (5719 Soursop and 5720 Fruit Salad) and J (5978
  Oedipus, 5987 Jocasta, 5979 Sophocles and 5981 Laius) as female
  controls. See S27G pp. 22, 25, 43 and 83, S27K Fig. 2.3, §3.2.3
  and Table 3.1, [Beslin Table C.1](https://dalspaceb.library.dal.ca/server/api/core/bitstreams/c7fba7d2-0250-4926-a171-5425d6d3a358/content#page=128)
  for 5719 over the conflicting 5710 in Gero, and the profiles for
  [Soursop](https://spermwhalesdominica.com/whales/soursop-2005/) and
  [Laius](https://spermwhalesdominica.com/whales/laius/). Oedipus is
  inferred female because she has assigned maternity in S27K and all
  sampled J offspring there are female. Also report without 5978.
* Repeat the original historical gates within this added panel. Score
  one D per whale, exclude <10 typed. Count false male calls at >.5.
  Compare offspring minus mother D for 5719–5720 and 5978–5987 with
  sons 5703–5722, 5727–5560 and 6035–5151. A strictly larger gap for
  each son than each daughter would fit specificity. Any reversal
  defeats that ordering. Repeat by averaging differences over shared
  recordings with ≥2 typed calls each and with S82R types. Check the
  same threshold on 16 April 2014 sw106a/b (Fruit Salad and Soursop)
  using the March tag rules. No claim of exact age matching.
* On J alone (keys 5–8) apply the unchanged B1 forecast through
  180 ms, including the same timing screens, priors and comparisons.
  Same-sex success could reflect local rhythm without sex differences.
  Use the original ≥12 decisions on ≥3 dates, .002 gain over both H
  and fixed, rotation, comparator and deletion checks for a possible
  within-sex improvement. No gain over either at coverage fails.
  Otherwise inconclusive. The two-era and two-sex gates cannot apply
  here. No new claim for the original rule. Report all misses, drop
  5978 in either role, check WAV clocks and peaks and recompute pairs
  and scores independently. Use both scripts with `--all --families`,
  scorer with `--details`. No tuning or pooling with original results.

## Challenge the mother and daughter counterexample

[First control run](https://github.com/Waland2/whales2human/commit/9e6c5617a532450e0a814d98aebc903a217872ff)
gave 2/6 false male calls historically, 2/5 omitting 5978. Scar's
gap (−.122) was below Soursop's (0), also on shared recordings.
Only 5978 qualified as J caller, with D and X both zero throughout.
The five turns on one day gave H .007912, fixed .048201 and variety
.126978. No four-peak turns. The checker agreed on all five and on
the 17 historical animals and gap comparisons. Insufficient dates.

In one recording in 2009, Soursop and Fruit Salad each had D zero.
In 2014 both crossed .5, even after censoring at the release screen
(32 and 25 typed calls). Check the reversal post hoc on this strict
subset. Count all equally sized subsets matching each earlier n, with
multiplicity, and all consecutive windows that size by onset. Report
the fraction above .5. Check individual REC sections with ≥10 calls
and repeat after discarding any one section. Contrast counts alone
with typed D. Confirm against direct joins in the reverse direction.
Different equipment and activities remain possible explanations.

In the five J decisions the identical cue helped against one
recipient's history and hurt against the other's. Check recent pace as
a rival in **both** panels separately. Where a B opening from the same
fragment was already complete strictly before B1, use the latest
such earlier B start with unambiguous credit and no ties. Average its
quick indicator with H. Otherwise keep H. Compare that baseline to
the same fixed and variety steps, also restricted to turns that had
such a prior B. Check date sensitivity. This cannot supply missing
motion or rule out a response already in progress. No new decision
threshold or change to any primary test.

[Matched-size check](https://github.com/Waland2/whales2human/commit/703448f21f7174d88bfe7ef9f52b17290b4e0c6e)
gave 14/14 and 18/18 overlapping April windows above .5. Removing
one section took Fruit Salad below the cutoff (.467). Soursop stayed
above it. A dialogue-first recount and independent subset enumeration
agreed. Using recent B pace where possible (6/42 and 1/5) gave
history .067437 vs variety .142415 on the original turns and .007497
vs .126874 on J. The checker matched the new probabilities and all
original scores were unchanged. [Verdict and missing comparison](../theories/failed/variety-sex.md#same-caller-different-recipients).
No further sex contrast with a common identified recipient of
age-matched callers is available in this panel.

## Credit sensitivity on the shared 2009 recording

The recording containing key 43 actually spans keys 42–71. I checked
the remaining three anonymous rows. All 30 calls fall in just two
types and each identified whale was credited exclusively with one.
How many assigned calls would have to be wrong to put either or both
animals above .5 in 2009? As a post hoc bound, let any call go to the
mother, the daughter or neither. Keep types and ≥10 calls per whale
fixed as requirements. Count a change or deletion of a published ID
as one error and place anonymous calls freely. Minimize errors over
all allocations by type. Also give the largest D with no credit errors.
This bounds sensitivity on the available calls without estimating
which credits are likely to be wrong.

The free maxima were 24/91 and 1/8. At least six named calls must
change credit for Fruit Salad, ten for Soursop and ten for both.
A separate local calculation processed the 30 rows one at a time,
retaining the least cost per pair of type counts. The 3,089 eligible
allocations agreed. With one fewer error, the maximum for the target
whale in each case was 28/57. [Worked example and scope](../theories/failed/variety-sex.md#mother-and-daughter).

## Can the scored turns distinguish caller sex from the opening itself?

Exploratory after the first two panels. I have seen the 42 forecasts,
paired counts by caller and recipient, which four have all peaks, the
earlier 2005 scores, and text and partial OCR from Schulz (2007). The
[thesis](https://dalspaceb.library.dal.ca/server/api/core/bitstreams/561cd314-253f-446a-ae6e-74026c43ed13/content)
appears to have different counts in early F. I have not tallied these
matched contrasts or scored the older figure. No new encounters.

* Hold B, date, recording and quick/slow X fixed. In the original
  42, compare the fraction of B openings matching X for each female
  vs male A within a cell. H is identical. The proposed explanation
  predicts a higher fraction for the female if her prior D is lower.
  Show all cells, their exact D order, counts, differences and keys.
  Repeat restricting to two young callers (especially Knife following
  Spoon or Canopener on 11 February) and with all four peak checks.
  If a filter removes a side, give zero **comparisons**. No effect
  estimate without both sides. Count how many independent dates,
  callers and recipients carry each sign and drop each date. Even a
  positive difference is inconclusive without age-matching, at least
  two dates and two recipients with the same direction under both
  screens. A nonpositive contrast is a counterexample only locally.
  Retain the original scoring panel and decisions.
* Check 2005 F against the earlier work. From Schulz Fig. 3.1 use
  categorical type counts, excluding unclassified calls, same ≥10
  minimum, D and cutoff. Check marginal totals and ambiguity before
  scoring. Compare with 2005 S01 on shared animals, show misses and
  sex ranks. Bound unreadable values or abstain. Check the recording
  labels behind supported contrasts against Table 6.1. Different
  inclusion or attribution rules can change counts. Do not assume
  one-to-one matching, impute missing names or change any credit.
  Recount the comparison separately from workbook and waveform
  results, check the figure by direct pairs or a second publication,
  and provide locators for the manual steps. Preserve only summaries.

## After matching, before testing the actual gaps

[Matched comparison](https://github.com/Waland2/whales2human/commit/fedd5de0bd19e4cdeba9fdb49a410190b778c077).
Five cells on three dates contain 25 turns. All tie. Knife's 12
turns all opened quickly. Only Pinchy has both sexes after requiring
four peaks. Check that cell after removing competing B2 marks too.
I had seen individual gaps for some turns. To challenge coarsening
at 180 ms, use B's median earlier-date opening interval as H in ms.
Retain X as A's actual opening interval. Predict B's gap by the same
fixed and variety steps, and the step halfway for known female callers
only. Compare mean absolute error on all 42 and on the 25 separately,
equal turns within date, equal dates, and show the two young callers
to Knife, date deletions and the four-peak subset. Include within-cell
median B gaps by A sex. Ask whether variety improves on both history
and fixed across date deletions. Treat it as a sensitivity only. No
new selection or replication claim.

Schulz Fig. 3.1 gives 10/10 higher male ranks on seven whales, 8/8
on the six in 2005 S01, vs 5/8 there. Both males were young. Table
6.1 appears to list one 5727 call for 020302. S01 has two that day.
I checked [Antunes Tables 3.1–2](https://hdl.handle.net/10023/827),
which use Schulz assignments and a different classification. Recount
both sets of type totals, check margins and document inconsistencies.
Can subsampling or returning NOISE calls explain the change for 5727?
Use the most favorable possible subsample at each older sample size,
assigning every untyped call a new type. Do not assume nested calls.

For 3 February only, I saw the earlier Antunes counts for both A
whales. If the tables agree on their dominant-type totals, use only
dated categories strictly before 3 February for D. Bound the effect
of including any of each caller's undated residual types from Table 3.1.
Keep all five S01 turns, X, Y and H fixed. Report every possible score
as a range against H and fixed. This tests sensitivity to different
annotations and selection, without identifying individual historical
calls across publications. No replacement of the original forecasts.

## Where does the third click fall?

[Timing and history check](https://github.com/Waland2/whales2human/commit/8e4e78a3441daeed4ba368011a0d99f03dc8608f).
On the 25 matched turns B's median predicted the gap to within
27.16 ms on average vs 57.09 using variety. There is no mixed-sex
comparison with four peaks and an uncontested B2. The older studies
ranked males higher in 8/8 and 6/8 common comparisons vs 5/8 in S01.
Every one of the 64 alternative histories improved the 3 February
score but lost to H. [S605H](../SOURCES.md#s605h-historical-classifications)
is a sensitivity to earlier annotations only.

The eight five-click calls credited to 5727 on 26 January 2005
appear as 5Reg in Antunes Table 3.2 and 1+1+3 in S01. The dates
and counts agree. Individual calls have no shared key. I have seen
the categories, some individual intervals and Antunes Fig. 3.1.
Check the spacing itself without choosing another cutoff. On all
retained F/U five-click calls including NOISE, take click three's
time from click one as a fraction of the full duration. An evenly
spaced train puts it at .5. Two long gaps first put it later.

* Give the range for 5727 on January 26, and compare January 23
  and all 2005. Show how many have both opening gaps strictly longer
  than both closing gaps. Inspect all other five-click calls that
  day to test whether a different selection might explain the count.
  Do not infer a match, change an ID or treat .5 as a classifier.
* On the historical roster with ≥10 such calls per whale, use the
  mean absolute difference of this fraction over call pairs to rank
  males against females as before. Report coverage and exact tails
  with and without stage. Separate comparisons within recordings by
  keeping only pairs from the same recording, averaging over all
  such pairs per whale. Recount directly. This diagnostic targets
  type assignment and pooling. It cannot validate the forecast,
  resolve sex without stage overlap or create new test dates.

## Decision after the spacing check

[Spacing plan](https://github.com/Waland2/whales2human/commit/66cfe96d20c63184fd19d5ca584d67d3e454bfd8).
For 5727 the January ranges were disjoint but all 28 five-click calls
shared a type. Across 2005 the range was .317–.757 and 35/36 had
both opening gaps longer. Nine whales qualified historically.
Males ranked higher in 7/9 pairs with either spacing measure
(7/40 allocations, 1/2 controlling stage). The marker remains
inconclusive. No threshold selected. [All checks and misses](../theories/failed/variety-sex.md#three-counts-for-one-juvenile).

Independent local calculations used explicit pairs from the two
printed distributions, then all 256 ways to include or omit eight
individual undated calls. They agreed on the rank and loss bounds.
For spacing, sort the S82R fractions within each block and sum
(2i−n−1) times the ith value for i from 1 through n. Divide summed
distances by total eligible pairs. This recovered both 7/9 results.
Recalculating from S01 intervals and the index recording keys
reproduced the workbook's matched turns, timing errors and date
deletions. The apparent gain for known sex in ms requires a date
with just one turn. [Retire the original forecast](../theories/failed/variety-sex.md#same-recipient-and-opening).
We lack an uncontested four-peak comparison across sexes, let alone
multiple dates with independent caller locations and comparable ages.
Additional scores on these turns cannot provide that evidence.
