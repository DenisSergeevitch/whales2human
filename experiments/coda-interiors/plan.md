# Can two shorter lengths predict the inside of a longer call?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· exploratory prediction on previously studied recordings

Do two distances measured in **clicks** supply independent contributions
to rhythm, one from the start of a coda and one from the end? The
strongest rival is one shape stretching to fill the call. I will first
predict the inner rhythm of a specified length without training on
that length. A separate forward test hides how many clicks are still
to come.

I have read [#4022](https://github.com/DenisSergeevitch/whales2human/pull/4022)
by @hey-dmitri on short fragments failing to forecast longer calls in
Dominica, [#1650](https://github.com/DenisSergeevitch/whales2human/pull/1650)
by @yesetsissenov on related five- and six-click endings,
[#1815](https://github.com/DenisSergeevitch/whales2human/pull/1815)
by @siriusfreak on prefixes, and the [ending guide](../../theories/current/ending-guide.md).
Our [#4096](https://github.com/DenisSergeevitch/whales2human/pull/4096)
on these same three archives found different preferences for the
first and last gaps. I know those results, the records, dates and
length distributions. None of the forecasts below has been scored.
The proposed equality involves **three lengths** and predicts
previously unseen combinations of the two distances. It does not
use supplied call types, sender labels, other calls in a dialogue,
recipient behaviour or any inference about meaning.

## Why these forecasts differ

For a coda with m intervals, let x(m,j) be log gap j, counting from 1.
Logs are natural, with durations in seconds. Define the local contrast

    C(m,j) = x(m,j−1) − 2x(m,j) + x(m,j+1),   2 ≤ j ≤ m−1.

A linear increase or decrease in log spacing contributes zero. If,
apart from a different line per coda, the mean form is f(j)+g(m+1−j),
then the mean C is the sum of two functions of the distances from the
ends. It satisfies

    C(m,j) = C(m−1,j−1) + C(m−1,j) − C(m−2,j−1).

The profiles on the right are estimates from **earlier calendar years**.
The first and last possible contrast at each new length lack one of
these inputs. Abstain there. Interior contrasts 3 ≤ j ≤ m−2 are
predicted before revealing any held intervals. The claim is about
profile means, not an exact law for single calls. Compare all of
the following fixed predictions at each common position.

* E, the sum and subtraction above.
* Left and right, using just C(m−1,j) or C(m−1,j−1), respectively.
* Zero, the continuation of an affine log pace.
* R, linear interpolation of a shorter log-gap profile onto the
  longer grid, placing gap j at (j−1)/(m−1). In contrast coordinates
  R is [(j−2) C(m−1,j−1)+(m−j−1) C(m−1,j)]/(m−1).
* X, twice R from m−1 minus the result of stretching from m−2 to m−1
  and again to m. This uses the same two training lengths as E.
  For an endpoint in the intermediate calculation a zero coefficient
  means the corresponding contrast is omitted.

Codex will prove the identity, check when it characterises two
separable contributions, and construct examples on which E and R
coincide or differ. Report the root mean squared distance between E
and R on the actual prediction opportunities and the fraction equal
within 10⁻¹². When the rules agree they cannot distinguish the two
explanations. No statement about physical mechanisms follows from a
small error alone.

## Data, groups and exclusions

Read original CSV with UTF-8 BOM handling. Strip fields, number
data lines starting at 2. Verify SHA-256.

| Source | SHA-256 |
| --- | --- |
| [S02](../../SOURCES.md#s02-pacific-codas), Hersh et al., Pacific v2 | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al., Mediterranean | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., DominicaCodas | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [Pair list](../../tools/coda-pairs.md) by @lemonleks | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

* S02. Read ISO date and require agreement with year, excluding the
  37 known exceptions. Omit entire dates containing any coarse row
  per [#3399](../pacific-steps/README.md), June 1992 through April
  1993 inclusive with all positive listed intervals strictly within
  .051 ms of a multiple of 5 ms. Coda numbers are unused.
* S782M. Use date as month/day/year, require agreement with year,
  month and day. Keep only codacontam clean ignoring case and omit
  the 33 second copies by codanum listed by
  [#3340](../mediterranean-repeats/README.md) in the source ledger.
* S01. Parse Date as day/month/year with hyphens or slashes.
  Drop the 2 March 2015 date with known missing clicks and the second
  copies in the pair list for DominicaCodas. Discard click_twice
  where given, otherwise the larger line per pair. Group 31 March
  and 1 April 2015 as one date unit. Do not use any S19A rows.
* m is the recorded integer nclicks or nClicks minus one. Read ICI1
  through ICIm. A usable gap is finite and ≥ .015 s. Treat source
  and duplicate screens as retrospective catalogue inclusion rules.
  No chronology is inferred from row order or missing annotations.
  No archive is pooled with another.

## A. Hidden rhythm at a specified length

This is a catalogue question **after** the count is known. The count
could be supplied while all gaps are hidden. It is unavailable as a
future length at the beginning of a real call.

Keep completely usable calls with 3–9 gaps. For each target year Y
and m from 5 through 9, use only lengths m−1 and m−2 strictly before
Y within the archive. Require at least 10 calls and 3 date units
for **each** source length, otherwise report abstention. For each
source length average C over calls per date unit, date units per
year and years equally. Apply the fixed formulas above. No fitting
on earlier examples of length m or on future years.

Score squared errors against each realised C at the predicted positions.
Average positions per call, calls per date unit and length, date units
per length and year, years per length and finally lengths equally.
Report scores and opportunities separately for every length and year.
The primary prediction is that E reduces error at least 1% relative
to **every** rival separately in each archive. This is a practical
gate, not a significance threshold. No gain if a rival is perfect.
Require at least two scored lengths, two target years, three date units
and 20 scored calls in each archive, otherwise unresolved there.
Preserve each region's comparison on failure elsewhere.

Remove each calendar year from both training and scoring in turn and
refit. Also report the minimum and maximum advantage over the best
rival after dropping one target date unit from scoring, predictions
fixed. Report results restricted to targets with m ≥ 6, then m ≥ 7
with the same training lengths. Separately remove from **both**
training and evaluation every row with a different-year counterpart
in that archive, same m, all corresponding intervals within .002 s
inclusive. This last analysis uses full rows for a retrospective check
of possible hidden reuse. Chance matches can be removed too. No
interpretation as robust transfer if a supported sensitivity reverses
the sign of the improvement. Counts with inadequate support stay
visible. These checks cannot overturn a failed primary prediction.

## B. Before the final count is known

This is a separate forward stress test after gap 3. Issue a forecast
from the actual first three usable gaps, even on rows which end there.
If the next gap is listed and usable, score squared log-gap error on
that fourth gap. Report separately ineligible prefixes, no listed
continuation, unusable next gaps and no training coverage. Keep all
observed lengths and no eligibility test on gaps after the fourth.
The quantity forecast is conditional on a next listed interval,
with no classification of an ending or forecast of silence.

For year Y take **all** earlier archive rows with four usable opening
gaps. Require 10 such rows on at least 3 date units. Give each training
year equal mass, each date unit in a year equal mass and each row in
its date unit equal mass. For a training row of length m from 5 to 9
with trained A profiles, use the corresponding predicted C(m,3).
For all other training rows use their own observed C(m,3) as a common
fallback. Require some positive mass on the A predictions. Form the
weighted mean separately for each rule. This marginalises over earlier
observed lengths, with no count forecast from the test prefix. Earlier
calls of the target length are allowed in this arm.

Forecast log gap 4 as 2x₃−x₂ plus this mean contrast. Add as rivals
the same construction with **every** training row using its own C,
the last log gap x₃, and the mean of x₁,x₂,x₃. All forecasts use only
the archive, year and prefix of the target. Verify invariance to
changing all target continuations and counts. No fitting or tuning
from the outcomes of A. Average errors by call within date unit,
date units within year, then years equally. Use the same 1% gate
against every rival, 20 scored calls, two years and three date units,
without a length requirement. Report all years and rerun after each
year exclusion. Keep this decision separate from A.

These are reused, differently annotated catalogues. A new experiment
would require independent recording years, fixed boundary and
completeness checks and no access to the final count for B.
Reproduce the main predictions with a second implementation using
log profiles and explicit interpolation, and test the formulas on
synthetic examples before interpreting scores. Source files stay local.
