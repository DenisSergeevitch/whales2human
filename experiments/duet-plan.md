# Does the difference between two callers travel with them?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory, before scoring

A familiar rhythm might simply identify the social unit, recording conditions
or tempo that day. Compare **the same two individuals sharing a recording
on each of two dates**, always within one unit and one rhythm. Then ask if
a cue resembling a particular recipient predicts that recipient calling next.
[Gero et al.](../SOURCES.md#s24g-identity-cues) motivate separating 5R1 from
1+1+3. [#486](https://github.com/DenisSergeevitch/whales2human/pull/486)
compared individual calls against other dates and recent wearer examples.
[#592](https://github.com/DenisSergeevitch/whales2human/pull/592) tested
unfamiliar callers. Here the main test swaps the mapping of two entire
sets of calls. Both alternatives have identical dates, recordings and types.

I've read those reports and [#82](../theories/failed/later-repertoire.md),
[#158](../theories/current/partner-switch.md), [#166](../theories/failed/remote-voice.md)
and [#366](../theories/failed/local-turn.md). I've seen catalogue headers,
IDs, type frequencies, pair eligibility counts, prior aggregate results
and the available sensor files. I haven't compared these profiles, joined
the cues to next starts or scored the rules. These archives have been
studied already. This cannot be prospective biological replication.

## Cross-recording assignment

Use keys 1–4930 in [S82R](../SOURCES.md#s82r-recording-identifiers)
(allcodas at 3c0fe9d). Keep four-digit IDs unique to one unit, five clicks,
four positive gaps and ELKI2name ending in 1+1+3 (primary) or 5R1 (separate
comparison). Remove both sides of same-date different-ID matches on all
four gaps within 2 ms. Keep one copy of exact repeats within ID and day.
Profile = mean of four log gaps after subtracting each call's mean log gap.
Alternative = mean log duration. No learned scaling.

For each pair, type and date with a shared REC, take the REC with most
calls for the less represented of the two, then largest total, then
smallest catalogue key. Use the most recent strictly earlier such date
as reference. At the close of the new recording, given two separately
grouped but unnamed sets and a known roster, choose the mapping minimizing
the sum of squared profile distances. Score one point if correct, zero
for swapped, half for a tie (absolute cost difference ≤1e-12). This is
conditional on correct grouping. It cannot recognize strangers.

Average pairs within target date then dates equally. Require ≥6 dates
and ≥3 pairs for a verdict. Require ≥65% correct, ≥10 percentage points
above duration and above half after every target-date omission. Challenge
the result by randomly renaming the IDs together within each date/unit
and identical shared REC roster, keeping the original trials fixed.
Use the same relabelling when a block serves again as reference.
For a two-ID roster this is just a swap. Use 9,999 draws, seed 913,
plus-one upper tail ≤.05 against chance required. Report deletion of
each ID and each source date on either side, and repeat with exact-only
duplicate veto. Small or untestable samples are inconclusive. Missing
a performance target with enough support retires the specified rule.

## Does the distinction help on later tags?

Use [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2 and
[S06](../SOURCES.md#s06-depth-and-posture) v2. One view per date.
Development 106a, 114b, 119b, 061b, 078a, 085a, 090a.
Wearer B must have historical paired 1+1+3 profiles. Expect 114b and
090a, then 100b, 133a and 134a as separate [spent-date](README.md#which-recordings-count)
replay. Others train the baseline only. Use S19A clock, trim 30 s before
[dive.py](dive.py) release flags. Do not treat a repeated tag name as
the caller. Check Focal against role 1 and wearer ID. Screen all tag
views for conflicting focal credits (≥4 clicks, equal count, all gaps
within 2 ms). One recording of an event counts once.

For each past companion of B take the most recent shared profile pair.
The cue is +1 if a single call is closer to B, −1 if closer to the
companion, 0 on a tie. Average votes across companions. As a check,
classify wearer versus nonwearer by the sign on valid five-click 1+1+3
marks (guy label). Give half for zero. Compare balanced accuracy to
duration and .50, weighting each date equally. Require ≥.60 and a .05
lead over duration on ≥3 dates with both classes for a useful screen.
A nonwearer need not be the historical companion. Never assign it that name.

**Turn forecast.** For nonwearer A, 400 ms after its fifth click,
conditional on an annotated five-click 1+1+3, predict B rather than
any nonwearer making the very next marked start within six more seconds
in that REC. Use no later information as a predictor. Require no call
under way at A's start and no other onset through decision. Reject
competing marks within 2 ms of cue clicks or next onset, possible copies
of a preceding five-click call within 1 s, invalid or disputed cue,
12 s onset history or next credit, tied starts and missing follow-up.
Never skip a disqualified next start. Require pressure coverage from
two seconds before decision through the next start. Nothing here
establishes silence, direct paths, hearing or an intentional answer.

Use ridge logistic regression (sum loss, penalty 10 on standardized
slopes only) on other development dates, excluding B's other deployments.
Include recent 12 s counts, time since last start and last inter-start
gap for both roles (12 s if absent), last role, four ordered gaps,
pressure and 2 s change at or before decision. No new fit on spent dates.
Increase B's log odds by log(1.5) times the shape vote. Compare no
update, duration vote and reversed vote. Require mean Brier saving
(baseline minus updated squared error, same date weighting) ≥.005,
positive in both periods and above duration. Require ≥30 cases on
≥3 dates spanning both periods. Rotate votes within REC in onset order
(9,999 draws, seed 914, same tail criterion). Report date omissions,
a longer 1 s guard after click five on the original forecasts, and
all errors. Activity shared within a bout and attribution mistakes
remain rivals even if successful. Assess the three tests separately.

## Replay

Run `python3 -I experiments/duet.py "$D" --details` with Results.xlsx,
retag.csv and S06/ files from the pinned links and the two hash lists
[here](inputs.sha256) and [here](recipient-pace.sha256). Print source
counts, decisions, misses, denominators and controls. Freeze code before
scoring, recount from source independently and preserve any revisions.
No further fitting on these results. Next seek new synchronized encounters
with two known returners and separately localized calls.

### Implementation decisions before scoring

The training view 061b has 838 rows with a truncated REC. Follow
[#366](../theories/failed/local-turn.md) and recover each such REC from
[S01](../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv,
unique section within 0.1 ms. That CSV contributes no targets. Use
the S19A seconds directly, including [133a](../theories/failed/recipient-pace.md#may-12-clock-check).
Use integer nanoseconds throughout. For the historical veto check all
eligible named fives before type selection. In each type, synchronize
permutations across recordings with identical retained rosters on the
same day in the same unit. Use the smallest key among the pair for ties.
The three-pair floor means distinct unordered pairs.

Score single marks without needing a next start. Exclude cue collisions,
echo candidates and release failures there too. For turns use separate
last-role indicators, recencies at A onset, and decision-time depth
and trailing change. Keep earlier and later scores separate and report
the combined equal-date summary as specified. Challenge any turn gain
with the best common nonnegative multiplier in hindsight (diagnostic
only). Also enumerate the historical null if small enough.

### After the frozen run at a7ece7a7

Shape matched 8/14 vs duration 11/14 (45.83% vs 75% by date).
On tags the balanced scores were .54633 vs .38180. The 79 next
turns gave a .001510 Brier saving for shape vs .005625 for duration.
One early start reversed the shape gain when removed. These results
already retire the planned 1+1+3 rule. No parameter changes.

Check the unexpectedly good duration comparator **post hoc**. Enumerate
the roster shuffles for both measurements using integer date weights.
Count wins when all four profiles have at least three calls. In tags,
compare both updates to every possible rotation within each REC,
including recordings with only one distinct vote. Compare the average
rotated saving to the actual saving. Check whether a recording-wide
inclination to vote for B suffices. Recheck the leverage of individual
turns and inspect support for the nonwearer credit on other tags.
These are diagnostics on spent data. None can establish a new rule.

## 5R1 follow-up before scoring · 2026-12-21

The first study at [9fa1f59](https://github.com/Waland2/whales2human/commit/9fa1f597430d4911ac2d703107bf018398122e1d)
stands. Its 3/3 on 5R1 came from one pair in 2008 and 2010.
[Gero et al., field methods](../SOURCES.md#s24g-identity-cues)
describe the same recording setup in those two seasons. Does an
individual difference survive the move from historical recordings to
animal tags years later? Similarity within a social unit, individual
growth and changes in recording conditions are serious alternatives.

This is exploratory. I saw the previous results, including
[#486](https://github.com/DenisSergeevitch/whales2human/pull/486)
on second-gap transfers, and counted IDs, types, years, available
spectra and disputed fives. One unfamiliar tagged ID loses all three
calls to the veto. No distances, transfer choices or combined acoustic
scores examined. Launch dates remain spent. The previous paired
eligibility rule does **not** acquire new qualifying pairs here.
This tests verification against a library given a known unit.

**Primary test.** Use the original S82R 5R1 filter including the 2 ms
veto. Enroll each four-digit code with ≥3 calls across 2005–2010.
Average the original vectors within day then equally over days. At
the end of each later deployment, average all eligible 5R1s and
compare to every enrolled code in its unit by Euclidean distance.
Hold out the entire tag period. No change to historical features.
Run centered log gaps and log duration separately.

Use historical data to decide when to say unknown. For every enrolled
ID with ≥2 dates compare each date mean to its own mean on all other
dates. Take the 75th percentile (nearest rank) of those distances,
pooling one value per ID-day. Accept the nearest name only at or
inside that radius. Reject ties within 1e-12. Also force a choice,
then withhold each true name (same radius). Check if **any** single
distance cutoff could satisfy the count rules even in hindsight.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) five-click focal
5R1s with valid gaps and matching role 1, named ID, no competing
focal credit on another tag within 2 ms on all four gaps. Respect
the release flags in dive.py with its 30 s buffer. Require unique
matching focal name and 5R1 in [S58B](../SOURCES.md#s58b-spectral-labels)
codamd.csv by coda number and duration within 1 ms. These catalogues
share recordings. Require ≥3 eligible calls and ≥2 reference names in
the tag's unit. Skip mixed-ID tags. Count a deployment once, repeat
using one vote per returning ID and omit one date at a time. On
simultaneous qualifying tags keep the larger eligible sample, then
the first tag alphabetically. For actual missing names, distinguish
no eligible library from rejection. Never infer a reply from an ID.

With ≥3 returning IDs from ≥2 units require ≥75% of known deployments
named correctly, no real stranger accepted and ≤25% false names after
withholding. Require a ≥.10 advantage over duration in the mean of
known correct rate and real stranger rejection rate. Compare every
permutation of whole historical names within unit, keeping the same
permutation across years. A miss retires this rule. Even success
cannot validate rejection on just one real stranger. Without the
returner floor report a coverage gap. Show individual call choices
as a sensitivity on the same dates, using the same radius.

**Receiver check.** Match the eligible 5R1 calls to nonwearer copies
on another tag that day by [#166](../theories/failed/remote-voice.md)
timing rules (unique both ways, complete 4–41 click trains, 2 ms per
gap, offset within 1 s of ≥3 other links for the directed tag pair).
Use one copy per focal event. Compare the two profiles on the identical
subset of ≥3 matched calls. Check .2 ms and 50 ms tolerances separately.
Require three dates and two callers for transfer evidence.

**Additional channels.** S82R has no historical click spectra for
this comparison. In a separate tag-only check keep the credited
deployments with ≥3 complete 5R1s. For each returning deployment
compare to each identity's latest strictly earlier deployment, any
unit, with ≥2 candidates. Compare rhythm alone to median within-click
pulse spacing (five valid IPIs, 0 < x < 65535) and log spectra
([S182C](../SOURCES.md#s182c-click-spectra), mean-centered within
each of the five clicks over 1–<10 kHz then averaged). Use mean call
features per deployment and Euclidean distance. Combine three ranks
equally, abstain on a tie. Require ≥3 returning IDs on ≥3 later dates
and more correct choices than every channel. Otherwise the benefit
is unresolved. Pulse spacing may enter attribution and is never an
independent check. Report time spans, including same-year returns.

Run `python3 -I experiments/duet_5r1.py "$D" --details` on the
[duet inputs](README.md#t-785-returning-callers) plus the two pinned
CSVs above. Freeze the scorer first. Cross-check the choices separately.
Only test the original next-turn rule on 5R1 if ≥3 dates have incoming
5R1s and the required historical same-REC wearer profiles. Otherwise
report that support limit before any turn scores.

### After the 5R1 run at eeaa8363

Spacing named 2/4 returns (3/4 forced), rejected 1/1 real outsider
and gave 2/4 false names after removal. Duration gave 1/4, 0/1
and 3/4. Both tags chose 5560 across 13 matched calls. Two tag-only
returns favored both combined ranks and pulses alone. No next-turn
date passed the prerequisite. Preserve these results.

**Post hoc challenge.** Matching receivers on gaps might guarantee
the same label. Holding the historical library fixed, can any gaps
inside the matching tolerance reverse the focal decision? Check the
whole allowed box of mean log gaps, for the 13 links and the seven
tighter ones. Also drop each historical date in turn and rebuild the
library and radius. Count lost support separately. Check the effect
of weighting each excerpt equally on the five tag queries. These
checks cannot turn one deployment into independent evidence.

### Field checks after the first sensitivity analysis

The seven tight links force agreement within their tolerance. Five
of 16 corners on the wider 13-link comparison switch the winner.
Both correct returns survive all 24 historical date omissions. The two
misses concern one individual. Keep those results and the cutoffs.

Two source checks suggest targeted challenges. These are **post hoc**.
The ID-day counts and all previous results are known.

- The [field supplement](../SOURCES.md#s24g-identity-cues) separates
  2005, 2007/09 and 2008/10 recording systems. Only one same-unit
  pair has ≥3 eligible 5R1s per ID on two such systems and later tags.
  Repeat the original two-way assignment between each pair of systems
  including tags, averaging equally over dates as above. Allow
  different recording dates within each system. A reversal challenges
  portability. This loses the same-recording control. Group by year
  as a proxy for equipment, never infer a specific serial number.
- [Beslin's 2015 photo-ID roster](../SOURCES.md#s785b-dominica-roster)
  pools units F and U. Check these two 2015 F deployments again with
  all historical F and U candidates together. Keep the same radii.
  Also measure how much the actual differences between receiver
  copies could change the result. Use each linked call's largest
  absolute gap difference as its bound in all four coordinates.

These are diagnostics of the failed rule. Do not select a new one.

The H4 comparisons reversed the J labels under spacing. Duration kept
all three assignments. With all F and U candidates, the outsider 6070
is now named 6035. The latter ID is missing from Beslin's Table C.1.
As a final comparison intersect the historical FU library with that
table (5560, 5562, 6058). This uses a retrospective season roster,
not event-level presence. Report both rosters regardless of outcome.
On the actual magnitude of each of the 13 receiver differences, none
of the 16 corner assignments changed.

## A different test of identity using pulses inside clicks · 2026-12-21

The [earlier analysis](https://github.com/Waland2/whales2human/commit/e9c740d45849687d247a81407eab346ca12c4193)
left two tag-only returns where pulse spacing alone matched the
combined rule. Do independently assigned whales retain the same
spacing when the recorder or year changes? Use the **inter-pulse
interval (IPI)** within each echolocation click. It is distinct from
the inter-click gaps used for 5R1. Large differences in body size
could separate distant alternatives even if similar individuals
are interchangeable. Growth and recording aspect can shift IPI.

**Exposure.** Exploratory. I read the papers' methods, conclusions,
captions and some example values, including Bøttcher et al.'s first
few towed entries, variation of order .2 ms, a large discrepancy
on synchronized clicks, and the growth of whale 2. The published
summaries are public and the Dominica animals could overlap previous
work. I have not scored these comparisons or inspected the tag
columns, the full year plot or Miller's individual rows. Related
[#166](../theories/failed/remote-voice.md), [#249](https://github.com/DenisSergeevitch/whales2human/pull/249),
[#609](https://github.com/DenisSergeevitch/whales2human/pull/609),
[#634](https://github.com/DenisSergeevitch/whales2human/pull/634)
and [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
address missing callers, juvenile growth or tag labels. Here we
test **same versus different** using photo-ID links, including a
second population. No receiver behavior is available from the
summaries. No change to either turn analysis.

**At comparison time**, given a reference IPI and a candidate IPI
with both IDs hidden, say same when their absolute difference is
≤.20 ms (a round tolerance motivated by the published variation).
Otherwise say different. Use every true pair and every possible
different-ID pairing within each test. No fitting. Keep ties at
the cutoff. Score sensitivity and specificity with equal weight.
The constant alternative gets 50% balanced accuracy. Require at
least 75% for **each** rate, above half balanced after omitting
any ID from both sides and a whole-label upper tail ≤.05. Count
IDs, never the clicks or all cross-pairs, as the units. Permute
the second list exactly for n≤9, else use 99,999 draws (Python
Random seed 785, plus-one). No pooling across tests.

1. **Dominica, both years and equipment.** From
   [Bøttcher et al.](https://doi.org/10.1121/1.5047657) Fig. 4 take
   each whale's latest strictly pre-2014 towed annual envelope median
   (line endpoints, not median of dots). Compare with Table II tag
   envelope medians (2014–15). Require ≥4 whales. Check all nine
   Table II pooled towed vs tag summaries separately. Those years
   can overlap. Check Table III same-click comparisons separately
   to challenge an explanation by growth alone.
2. **Dominica, towed only.** Compare first and last annual medians
   in Fig. 4 among all returning IDs. Do not assume unchanged gear.
3. **Kaikōura, New Zealand.** From [Miller's thesis](https://hdl.handle.net/10523/2173)
   Table 2.1, first vs last IPI for every photo-ID with repeated
   recordings. Use every reported span. Also restrict to spans
   ≥1 year. These are retrospective comparisons. Dates can overlap
   between whales. Do not infer a chronological deployment forecast.

**Challenges.** Pair each whale with the other whale closest to
its **reference** IPI, sharing weight across ties. Recompute
specificity on these difficult negatives. Require ≥75% there too
before recommending identification among similar alternatives.
Give nearest-name credit split across exact ties. Sweep all common
absolute cutoffs solely to bound performance, including whether any
could meet both 75% requirements. Allow for half the last printed
unit either way per table value and at least .01 ms per graph read.
Give a favorable bound if rounding might rescue the rule. Verify
the sources, plot geometry, decisive cases and scores separately.

Code will run as `python3 -I experiments/duet_pulse.py "$D"` with
external PDFs only. Stop if the source cannot support a comparison
and report why. Retain a failed rule even if one population passes.
Keep any code and findings in [#785](https://github.com/DenisSergeevitch/whales2human/pull/785).

The first extraction at a64ea712 stopped before scoring. The PDF
reader interleaved right-column text between rows of Table III.
Crop that table to the left column. No rule or cutoff changed.

### Pulse challenges after 291c1092

The fixed rule got 5/6 same and 19/30 different from earlier towed
recordings to tags. It rejected only 1/6 closest rivals. All six
queries accepted at least one wrong name. Pooled 7/9 and 47/72.
Towed repeats 5/6 and 20/30. Kaikōura 12/32 and 849/992, dropping
to 9/29 and 704/812 for spans of at least one year. Keep all misses.
The 46 synchronized clicks differed by .92 ms between receivers.

**Post hoc checks.** A distance tolerance near a graph point can be
misleading. Derive an optimistic bound on rejection of close rivals
at 75% true acceptance. Let each earlier and later estimate shift by
its full reading allowance. Even let each whale change to whichever
plausible nearest alternative favors the test. Also count how often
accepting only a unique match would give a correct name.

All published New Zealand endpoint changes are nonnegative. Could
growth alone explain the failures? Give the rule every advantage in
hindsight. For each query, grant its true span in years (even though
the name is hidden), apply the **same** elapsed time to all its
candidates and subtract a common nonnegative rate times that span.
On the printed measurements, bound the best possible rejection of
all alternatives and of the fixed closest rivals at ≥75% true hits,
over all such rates and all thresholds. Do this on all 32 whales and
the ≥1 year subset. Include ties as matches. This is a mathematical
diagnostic on spent outcomes, never a fitted deployment forecast.
It cannot rule out different growth rates by size or individual.

Use a separate PDF reader and rendered figure to check the data.
Recount the decisions and challenge any sharp numerical bound with
a second calculation. Check the influence of a whole animal, not
a single click. No new threshold or population selected by results.

On the printed New Zealand values the best counts allowing common
growth were 700/992 and 574/812 different pairs. An independent
interval sweep agreed. A raster check of the Caribbean lines differed
by 1 µs on whale 7 in two years. No calls changed. We also counted
the New Zealand permutation tails exactly as a check on simulation.

Two final ways to favor the rule, after seeing these results.

1. Let New Zealand readings shift by half their final digit,
   including the spans. Each residual may change by 1 µs plus the
   change from .005 year at the candidate rate. Maximize rejections
   again, allowing each pair to move separately in its favor.
2. If the recorder adds a common offset, both a tolerance and the
   center of the accepted interval can change. Try **every** interval
   of signed tag minus reference differences with ≥75% same hits.
   Report the best possible rejection of all and of close alternatives,
   separately. Check how much graph uncertainty could change it.
   No fitted threshold, new prediction or change of pass conditions.

### Can a recent confirmed measurement keep a returning whale?

The equipment and rounding challenges still miss the requirements.
Giving both measurements and elapsed years their rounding allowances
raised the New Zealand ceiling to 702/992 at 24 hits. A shared tag
offset with reading allowances can reject at most 4/6 close rivals.

**Exploratory timing check.** Table 2.1 jumps from the first visit
to the last. Miller Fig. 2.3 plots six-month means between them for
nine longer histories. I saw the ID labels, counts and relative times
and know both endpoints. I have not extracted or viewed the interior
IPI values. Keep the .20 ms threshold. On each interior point from
the third onward, compare to the most recent confirmed mean vs the
first. The second has identical references so tabulate separately.
Show the already exposed last points separately too. Average first
over opportunities within a whale, then over whales. Require ≥75%
accepted, ≥.10 gain, and a positive gain after each ID deletion.
Show sensitivity at ±.01 ms on each reading, and how acceptance
varies for adjacent gaps of ≤1, >1 through 3 and >3 years. No
adjustment of growth. A whale has to be reidentified independently
before its reference can update. These are genuine comparisons only.
No negatives fabricated by aligning relative years across animals.

Read the vertices of the mean lines, ignoring crosses and fitted
growth curves. Check label order and agreement with Table 2.1.
Report missing or inconsistent observations. Another thesis by
Growcott plots overlapping New Zealand histories. Check for calendar
dates before considering any between-whale calendar comparisons.
Never count duplicate records as new evidence.

At 6db9783f the graph check stopped on MLS100, whose first averaged
point is .032 year from the origin. The initial .02-year check
assumed exact alignment at zero. Check the plotted range and order
instead. Gaps between successive points need no origin assumption.

### Calendar support for the short comparisons

Updating on a confirmed sighting gave 12/18 intermediate hits vs
1/18 with the original profile but missed 75% by whale. Adjacent
comparisons within a plotted year gave 8/8. Are nearby reference
measurements also close for different whales?

**Post hoc feasibility and falsification.** Growcott (2010), Fig. 4.3
plots overlapping records on a calendar axis. The IDs have distinct
marker shapes and tones. I saw that figure and Miller's periods.
The caption and recording years may disagree. Use recording marks,
never the fitted lines. Use shape, tone and horizontal position only
to align the nine IDs with Miller's elapsed time. Require matching
style at the first and last period and coverage of each intervening
period within .25 year of one time shift, or exclude the ID. Record
how this was checked. Treat an ambiguous style or shift as missing.
Retain this as a check of the same data, never a replication.

If alignment is supported, use each genuine adjacent comparison of
≤1 year and every other supported ID with a reference at about the
same time as its earlier point (within .5 year and strictly before
the later point). Use the closest period in time for each rival.
Give one vote per query and show date uncertainty. Use Miller's IPI
values and the unchanged tolerance. Require at least four different
returning whales with alternatives before interpreting rejection.
Separately count confirmed histories with marks in both the early
(through 2002) and stereo (from 2005) equipment periods. If the plot
cannot support these comparisons, document the gap and stop.

### Calendar outcome and measurement method check

The five clearly traceable histories allow other dated references
for at most three short-return whales. Omit the four ambiguous
histories from calendar matching and stop before scoring rejection.
All nine remain in the comparison using only elapsed time.

**Last sensitivity analysis on the same recordings.** Does
verification fail just because of the envelope median? Table II
also reports modes and two other measurement methods. I have
seen these columns and some entries, as well as all envelope
results. Apply the identical .20 ms rule to all six summaries
separately on the same nine towed and tag IDs. For each, use its
own closest reference rivals, then also the original envelope
rivals to hold the alternatives fixed. Show same, different,
difficult negatives and uniquely correct IDs. Bound specificity
at 7/9 hits over all absolute cutoffs. Do not choose a winning
method from these data, combine methods, or treat this as another
test set. Annual values for the alternatives are unavailable.

## Short returns with dated alternatives · 2026-12-21

The [earlier run](https://github.com/Waland2/whales2human/commit/28f235e93f7237f40387e9d105decd728e99681c)
matched 8/8 genuine short returns. The calendar check stopped at
three qualifying whales. A match could reflect similar body size.
**Can the .20 ms pulse rule distinguish a recently measured whale
from another whale with a similarly recent measurement?**

**Exposure.** Exploratory follow-up. I read Dickson's
[2020 Otago thesis](https://hdl.handle.net/10523/10260) methods,
repeatability summaries, figure labels, x coordinates and sighting
timeline. I know the older Miller endpoints and some of the same
animals. No Fig. 4.3 pulse or length values extracted or inspected
for this test. Time alone suggests 162 marks for six photo-IDs,
21 recent returns on four IDs with perhaps 20 usable. Reuse the
Otago field series but score **only periods from 2014 onwards**,
outside Miller's record. Use all six panels. The longer histories
were selected by the author. These are foraging click measurements
with no recipient observations, not a test of hearing or behavior.

**Freeze before taking y values.**

1. Use the PDF with SHA-256
   `750fbc665793f6f5e9f8ebff0be584c84836a90bc19fed525e4eda22b191ca1c`.
   Read circles in Fig. 4.3 (PDF p. 61), excluding curves. Read
   time to .01 yr, combine all marks at that elapsed time into one
   seasonal mean, even if duplicated. Invert the chapter 2 relation
   length in metres = 7.387 + 1.056 × IPI in milliseconds. Retain
   µs precision. Check against Table 4.1 and a separate extraction.
   Stop if the reconstruction cannot support these measurements.
2. Align each timeline using only x positions and labels in
   Figs. 4.3–4.4. The black span endpoints differ in places from
   the plotted elapsed spans. Take the range of possible origins
   from the start and the end minus elapsed span (including the
   end caps), expand by .10 yr. Intersect with the photo sighting
   intervals expanded by .10 yr and shifted back by the elapsed
   time for **every** period. Keep the full outer interval. Drop
   an ID if empty. These are approximate date checks, not timestamps.
   Repeat with .05 and .20 yr photo allowances and show lost cases.
3. For every successive pair ≤1 plotted year apart, both from
   2014 onward, use the first as the confirmed reference and
   the second as an unnamed query at the end of its season.
   For each other ID use the closest period to the earlier one
   by midpoint (ties earlier), requiring ≤.5 yr separation and a
   date strictly before the query for **every** admissible alignment.
   Use post-2013 references. Abstain if none. Require at least
   four returning IDs with alternatives, as before. This matched
   comparison uses the real earlier visit to define the alternatives.
   Also test a library built from the most recent prior period per
   ID demonstrably within one year of the query, without centering
   the window on the right answer. Keep within-ID elapsed times
   exact under a shared shift.
4. Keep each reference if the pulse gap is ≤200 µs. For each
   query give one vote to correct acceptance, one to the fraction
   of rivals rejected and one to rejection of the rival closest to
   the true **earlier** value (split ties). Report unique correct
   matches, false names after removing the true one and nearest-name
   credit split on ties. Compare with 50% balanced accuracy for a
   constant rule, uniform naming among candidates and the same IDs'
   last pre-2014 values. No fitting or adapting to the new values.
5. Require ≥75% for all three verification rates, also ≥75% with
   equal weight per returning whale, and balanced accuracy above
   .5 after dropping each whale including as a rival. Separately
   require 75% unique correct before assigning names. Show results
   by whale and approximate season, plus a fixed candidate-priority
   control over all 720 name orders. This keeps candidate availability
   and a preference for particular whales. It is descriptive. Four
   returning whales cannot provide strong independent inference.
6. Show an upper bound over all common tolerances retaining ≥75%
   of returns. Allow ±10 µs per mean favorably and uncertainty in
   the closest reference. Compare omissions of whole seasons and
   check same-season reuse. Independently recount the matches from
   the source. Report missing, contradictory and ambiguous cases.

Replay as `python3 -I experiments/duet_recent.py "$D" --details`,
using the external file `dickson2020.pdf`. Keep this follow-up with
the failed rules in [#785](https://github.com/DenisSergeevitch/whales2human/pull/785).
No second PR or alteration of earlier results.

### Source check before scoring short returns

At f229f570 I extracted the twelve endpoints and counts. The circles
have lengths rounded to centimetres. A separate parser found each
table endpoint within .006 ms of at least one mark in its first or
last group. The table is not a list of seasonal averages. Counts and
spans agree except HL160 (33 plotted vs 36 listed, 18.96 vs 19.01
years) and HL250 (11 vs 10, 10.04 vs 10.03). Keep the plot as
planned, report those discrepancies and separately drop both IDs.
Do not supplement any group with a table value. Also check collapsing
equal marks within one time to one before averaging. This targets
overplotting and repeated measurements. Keep the original score.

### Challenges after the first short-return score

The matched comparison kept all 20 genuine pairs. It rejected
79.33% of alternatives with one vote per return, but only 8/20
nearest reference rivals. Exactly eight returns were unambiguous.
The closest name was right on 17/20 vs 9/20 for older references.
The one-year library gave 17/20 and 10 unique. A tighter .080 ms
cutoff found in hindsight got 15/20 same and 15/20 hard rejections
in the matched comparison. No change to the .20 ms rule.

**Open library and counterexamples.** A real query need not belong
to a whale measured within a year. On all 35 periods from 2014
onwards, use the same prior-year library. Include first appearances
and returns after gaps over one year. The true identity should then
be unavailable. Split empty lists, one choice and multiple choices.
Compare taking the nearest within .20 ms to requiring exactly one
within tolerance. Abstain on ties. Count correct, wrong, abstained
separately when the name is present and absent. Check the best
possible unique-correct count across tolerances. Separate cases
with a competing reference within .20 ms of the true reference
(known before seeing the query value) and show the errors. Check
ranking by recency alone and by pulse distance with ±10 µs error.
Also use one recording rather than a whole seasonal query, averaging
outcomes over marks within period. These are on spent histories.

**Within-season transfer.** Can even this easier retrospective
comparison hold in Dominica? [Bøttcher et al.](https://doi.org/10.1121/1.5047657)
Fig. 4 has 50 individual recording dots for the six repeat IDs.
Earlier work used the annual lines. I have seen the graph and
annual values, counts by identity and year, and know recording
quality varies. I have not extracted dot heights or scored
within-year matches. Use every towed year with ≥2 IDs. Multiple
recordings can be from one day. No inference of order or new
sample relative to this paper's earlier results.

1. Hide one dot. Average each ID's remaining recording medians
   in that field year, including other IDs with one reference.
   Use the exact same acceptance, rival, unique and ranking tests.
   Keep queries with no remaining reference for that whale as
   unknowns. Require ≥4 returning IDs and ≥3 usable field years.
   Report equal ID-year and equal year results, plus every miss.
   Apply the same 75% requirements for each verification rate and
   unique names. Show sensitivity to each year and identity.
2. As an alternative, try every choice of **one** recording per
   ID as reference, giving each choice equal weight and hiding all
   other recordings. Compare the nearest name to uniform guesses
   and to fixed name preferences. With all the remaining query
   recordings of one whale kept together, count whole-name
   permutations within years, not individual dots. Report this
   descriptive control only where the roster is fixed.
3. Account for graph reading uncertainty. Check Table I, individual
   glyphs and the score separately. Do not fit a new threshold to
   the second population. If timing, counts or labels are unresolved,
   state which comparisons are unsupported. No inference about codas
   or another whale's movement from either series.

As a stricter check, the published time axes are per whale.
Within-whale differences cancel any error in the date origin.
Across whales they do not. That asymmetry might favor finding the
true name in the library. Also require the full date intervals to
qualify even when the candidate is the same whale, never using
identity to narrow a date difference. Retain true elapsed time
only to define whether a short return actually happened. Count
any genuine return thus screened out as a loss of coverage.

At ec12d382 the Dominica reader stopped before scoring because
two background rectangles occupy identical coordinates. Require
both frames to agree. No change to the comparisons.

### Can confidence separate true returns from false names?

**Post hoc, after b03b9136.** In the one-year library a nearest
name within .20 ms gave 18/21 correct and four wrong names on
14 visits with the correct name unavailable. Requiring a single
match gave 11/21 and two wrong names. In Dominica, nearest was
correct in 27/36 returns, but all four held-out singletons were
misnamed. A separate recount recovered all rosters and decisions.

Adapt [T-634 by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/634)
to these two photo-ID series. Could **any common confidence rule**
name at least half the returns without errors? Favor a smaller
distance to the closest whale and a larger distance to its runner-up.
A rule accepting one point must accept every point no worse on
both. Give it hindsight and all thresholds. Charge one error for
each wrong name, including when the right name is in the library.
Abstain on ties or an empty library. Use infinite second distance
for a single candidate. Check each series separately. Include the
actual visits alone and then add one trial per known visit hiding
the right name, without changing the target count. Show the
maximum correct at zero errors and minimum forced errors at half
and at three quarters. Compare nearest within .20 ms, unique within
.20 ms and a twofold advantage. Report the effect of excluding
rosters with fewer than two candidates and of date uncertainty.

Test favorable rounding too. Let each distance change by up to
20 µs in its own favor. Allow ambiguous errors to disappear and
any possible correct name to count. These are optimistic bounds.
Also ask a weaker question of the known returns. If we can hand
the top two candidates to a separate observer, how often is the
true one on that list, compared with a random pair? Split boundary
ties. Exclude rosters with fewer than three candidates. No claim
of validated automatic identification or of additional encounters.

### Is a shortlist useful with only one example?

**Post hoc after 61b1b84e.** Among known returns with at least
three choices, the two nearest included the correct ID for 17/18
at Kaikōura and 35/36 in Dominica. The misses were HL250.3 and
whale 4's fourth plotted recording in 2010. This is a much easier
task than automatic identification. The groups were selected for
long histories, and averaging the profiles could explain the gain.

Keep the rosters fixed. With no distance cutoff, compare the two
nearest to a random pair and the **best** single order of names,
always taking its first two available names. Give each eligible
query one vote. Include the genuinely missing names and small
rosters separately to show what fraction of *all* queries gets
a useful list. For Kaikōura also compare the old references on
the identical roster. Check worst-case ±20 µs per distance, ties
against us, and whether another candidate was within .20 ms of
the reference before the query.

Now keep only **one** individual mark for each reference and
one for the query instead of means. Enumerate the draws exactly.
For New Zealand average within query then over queries, and also
by whale. For Dominica keep equal years then equal returning IDs
within year as in the single-reference comparison above. Split
boundary ties evenly. Show the same best fixed order under each
weighting. If using single recordings loses the advantage over
the best order in either population, set aside the shortlist too.
Even if it holds, treat this only as a way to prioritize independent
verification. No new observations or listener labels in this step.

### What if other whales actually measured there are in the way?

**Post hoc after c36adbe4.** Single-recording two-name lists kept
94.44% in New Zealand and 90.75% in Dominica (equal years then IDs),
above their best fixed orders. But the six Kaikōura histories were
selected for long follow-up. Test the existing rules on *different
animals* in the same source. I have seen some endpoint values while
checking Table 4.1, the graph and older material. I checked time
coverage for all 37 IDs, including some disagreements between table
and plot. No comparisons with these 31 other animals scored yet.

1. Read each remaining ID's two printed pulse intervals only. Require
   agreement on dates. Compute the four start estimates as before
   using the tabulated span. Exclude when their range exceeds .20 yr
   (no common start within .10 of each). Otherwise use the same
   conservative outer range and photo filter (.10 yr), now at
   the two endpoints only. Repeat with .05 and .20 yr for photos.
   No guessing intermediate dates or unreported measurements.
2. For each extra whale, query **once**, at its first tabulated
   endpoint demonstrably from 2014 onward. Compare with the six
   original histories using the same preceding one-year library.
   The correct ID is always absent. Include empty libraries in
   coverage only. Count and list every false naming by nearest
   and unique within .20 ms. Would even a unique match reject 75%
   of these outsiders? Require at least four with nonempty libraries.
   These are other photo-IDs, not evidence for a stranger to the group.
3. Reverse roles. Add every qualifying recent endpoint as a
   competitor in the one-year library for the original 35 visits,
   keeping the latest qualifying observation for each whale.
   Keep all previous eligibility rules. Count displaced names,
   changes to the two-name list on the original 18 tests, and
   changes to errors with and without the true name available.
   Show pulse differences and roster sizes with and without the
   extra candidates. Test whether at least 75% of the original
   18 still have the correct whale on the list. Repeat using the
   independent date uncertainty for the true ID. Use no hindsight
   cutoffs. These endpoint measurements can represent a single
   recording. A partial list cannot recreate field conditions.

**Final disproof attempt after a00800f0.** The original six-name
library gave false unique names to 6/13 other whales with nonempty
lists. One wrong nearest distance was just 3 µs. Another was 39 µs
with no other name within 500 µs. Repeat the **same** monotone
confidence bound on those actual outsiders together with the 35
original visits against the same six histories, without adding
outsiders to the references. Report zero-error capacity before and
after masking, including the favorable 20 µs allowance. Keep the
same date sensitivities. Count the individual wrong matches forcing
the limit. Test the half-coverage target again on this mixture.
The mixture is a stress test. Its proportions need not occur in
nature. No additional cutoffs or biological claims.

### Calendar audit after 03d2b417

The half-coverage bound with actual outsiders moved from 5/21
at zero errors to 12/21 under wider date uncertainty. The latter
has **fewer** guaranteed rivals. One original history, LNL160,
has a .41 year spread of start estimates. Unlike the others it
would fail the .20 year agreement check used for the 31 additional
IDs. The original plan kept the outer range and filtered on all
photo sightings instead. Also apply the stricter filter to all
IDs and show lost coverage, including outsider errors. Keep the
original result. Count repeated uses of measurements and how
often reference and query map to the same approximate half-year.

Stress the shortlist on the original eligible 18. Include every
additional reference that **could** be earlier and within one
year for some pair of admissible dates, including overlapping
date intervals. Give each other whale its closest possible
measurement in pulse distance, even if the newest would differ.
Hold the true latest reference fixed. This overstates competition
and is only a lower bound on retention. It cannot be used as a
forecast. Report how many are guaranteed still in the first two,
breaking ties against the correct name, first at the measured
distances then allowing ±20 µs per distance adversely. Separate
the six histories and the enlarged library. Keep the same 75%
benchmark. No more tuning on these observations.

**One consistency check after 2fddf6f7.** Thirteen of eighteen
are guaranteed in the enlarged library at measured distances.
The five other queries need not be simultaneously vulnerable.
Can a *single* calendar make all five miss? Look for a witness
using the .10 year filter and one shift per ID, requiring every
shift to lie inside the actual intersection with photo windows.
Use the latest qualifying point per ID, ties against the true
name. Try for ≥.01 year separation from either one-year boundary
for the blocking points (then .001 if needed). Check actual
eligibility of later measurements that could supersede them.
Keep the same 18 queries without using their gaps to choose who
qualifies. If successful verify the witness directly. Otherwise
report the conservative bound only. This uses outcomes to find
a counterexample and cannot reconstruct true recording dates.

### How short are the comparisons?

**Descriptive split of spent records after a91e3b27.** I have
seen the dates and outcomes, including a 1+1+3 reversal after
four days. Show what is available on a scale of days as well
as seasons. Keep all existing outcomes and criteria. Group
the original screened S82R assignment tests by elapsed days
(1–7, 8–30, over 30) for each type. In the first 30 days
together give each target date equal weight as in the primary
analysis and keep duration as competitor. Show loss of support
for the original floor of three pairs and six dates. For the
matched photo-ID comparisons split at half a plotted year.
Report true, hard, unique and nearest successes on the two
sides. Never pool assignments of social calls with the photo-ID
measurements. No fitting, new hypothesis or claim about a
specific day in an undated field season.

### Does the 30-day duration result need the answers in advance?

**Exploratory after fdc23995.** Within 30 days duration assigned
all 8 pairs of 1+1+3 groups correctly against 6 for relative spacing.
Four target dates fall short of the original six. Beyond 30 days
it got 3/6. On 5R1 within 30 days it got 0/2 against 2/2, one pair.
The matched photo comparisons gave 4/11 unique within half a year
and 4/9 later. Keep the pulse and social tests separate.

All S82R labels and original results are spent. I inspected counts,
dates and membership with no new scoring. The 1+1+3 pairs were
selected with the true roster. On May 4 one shared recording
contains a fourth whale outside the previous day's three. The
May 3 reference recording also varies by pair. A repeated order
among known speakers might fail to name any individual on its own.
The S19A focal tags show just two 1+1+3 wearers repeating inside
30 days across dates, underpowered for a separate naming test.

1. Keep the original pair choices and permutation blocks. Report
   the exact fraction of whole-block relabelings giving 8/8 by
   duration. Keep a consistent relabeling when a block is reused.
   For each target pair also try one uniformly drawn coda per
   caller jointly, using every possible draw, keeping both earlier
   profiles. Then try a single coda against the two earlier profiles
   **alone** with no target companion. Split ties. Weight callers,
   pairs within date and target dates equally. Show both rhythms
   separately. Test whether duration reaches the original single-call
   60% balanced accuracy and survives deletion of each date.
2. Remove the pair selection. Keep the original screening and
   compare only within social unit and coda type. At each REC,
   use all IDs with any eligible example on the previous 30 calendar
   days, excluding today. Average all calls on that ID's most recent
   previous eligible day. Never update from a guess. Require at
   least two candidates, giving 21 recordings for 1+1+3 and eight
   for 5R1. For every recording group by caller but hide names.
   No exact within-REC decision time or listener outcome available.
3. Compare three levels of help. (a) Give the exact set of returning
   names and remove newcomers. Match all remaining groups to the
   roster at once. Require ≥2 returners for this score. (b) Give
   only the count of returners. Choose that many matches using
   distinct names and distinct groups. Leave the rest unnamed.
   Minimize summed squared profile distance, average optimizers
   within 1e-12. (c) Let each group select its nearest candidate
   independently. No abstention here. For each show exact names
   on returners, wrong names on outsiders and entirely correct
   recordings. Show uniform expectation for a returner's name
   (1/k for k true names in a, k/(number of groups × candidates)
   in b, reciprocal candidate count in c). Also compare giving
   preference to the same names without hearing the query in c.
4. Compare duration with relative spacing. Weight recording means
   equally per target date, then dates equally within each score,
   excluding recordings with no denominator. Test the claim that
   duration can name at least 75% of returning groups on at least
   six dates and three IDs with only the count in (b), beating
   uniform by ≥10 percentage points and still above uniform after
   omitting any target date. Include all rejections and outsiders
   in the audit, separating forced decisions. Check that neither
   all-caller grouping nor ties silently confer identity. Verify
   independently from catalogue keys. Nothing here validates the
   source labels or provides a new holdout.

### Matched check after 06e9c081

I have seen the individual errors. With the returning names supplied,
duration matched 12/16 groups on seven recordings. With only the
number of returns it matched 10/27 on 21 recordings and named 4/7
unavailable groups incorrectly. The denominators changed. Recount
the latter rule on the same seven recordings and same 16 returning
groups. Separate withholding the identity set from mixing in
newcomers. First remove newcomer groups but give the full library
of candidates. Then include all groups with the correct return count.
Do the same for spacing. On the eight 1+1+3 pair tests themselves
swap only the reference to the latest day for each name to see if
the perfect duration result requires pair-specific recordings.
Keep the reference time window, profiles and target groups fixed.

For the separate nearest-group comparison (16/27 by spacing, 11/27
by duration), compare two nonacoustic choices on the exact same
returners. Take the most recently observed name and the name with
the most qualifying calls in the 30-day library, splitting ties.
Check dependence on unit and remove recordings with only one known
returner. These descriptive checks cannot recover missing names.
