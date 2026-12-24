# Can a recording reveal a caller missing from the last 30 days?

@Waland2 with OpenAI Codex · 2026-12-21 · exploratory follow-up to
[T-785](https://github.com/DenisSergeevitch/whales2human/pull/785).
The exposure and decisions below precede the new scores.

**Prediction.** A short social click sequence (a coda) with both
unusual relative gaps and unusual total duration can flag at least
one caller outside the recent local list. This removes two hints from
T-785. No speaker grouping and no number of returning whales are given
for the query. The strongest rival is a familiar whale using a type
missing from recent labeled calls. Longer recordings also have more
chances for an extreme call. The test concerns a catalog entry.
We cannot infer biological familiarity, arrival order, an unmarked
whale's absence, or a response to a particular animal.

**Exposure.** T-785 used these recordings. I know its pair scores,
the 30-day type-specific errors and some individual durations. I
inspected roster and coda-type coverage across types, including
mixed recordings, and know the new group counts approximately.
Many supposed newcomers in a single type already had a different
type. I have not scored the following alarm. No untouched test set
in this table. Related [T-166](../theories/failed/remote-voice.md),
[#592](https://github.com/DenisSergeevitch/whales2human/pull/592) and
[#634](https://github.com/DenisSergeevitch/whales2human/pull/634) ask
about a particular name, or use another tag.

## Freeze the catalog test

1. [S82R](../SOURCES.md#s82r-recording-identifiers), allcodas keys
   1–4930. Use four-digit IDs belonging to one unit only. A recent
   caller has any such label in the same unit on days 1–30 before
   this date. Count every named entry for membership even if unusable
   for timing. For timing use positive gaps, ≥4 clicks and the last
   ELKI2name token excluding noise. Before removing noise, discard
   both sides of same-day same-length different-ID matches within
   2 ms on every gap, then exact duplicates within ID and date
   (keep first). Do not update on this date. Earlier membership
   and acoustic profiles come from the catalog, never from guesses.
2. Use each date × social unit × REC with eligible labeled calls
   and ≥2 recent IDs. At its close, hide all target names. Flag
   the presence of a caller missing from the library among those
   calls. Equal weight to recordings per class within date, then
   equal dates per class. Also report raw counts, mixed vs entirely
   new, labeled groups, calls, dates, social units, exclusions and
   every error. Never treat calls as independent trials. The
   historical part has no IPI, within-record clocks or recipient.
3. Reference per ID and (type, click count) is its mean feature
   vector on the most recent eligible day for that type in the
   window. Use centered natural log gaps and log total first-to-last
   duration. Compare each query with every reference for that type.
   Squared distance = mean squared difference between centered
   log gaps + squared difference in log duration. Flag the recording
   if any query lacks that type or its nearest distance exceeds .10
   (roughly a ten percent timing change, chosen without a fit).
   With no match output unknown. Otherwise the unique nearest
   candidate gives a provisional name. Abstain on equal names.
   The alarm uses distance alone. Catalog types and social units are
   supplied context, possibly assigned retrospectively.
4. Compare against flagging only types absent from the library,
   either feature alone at .10 and a constant decision (balanced
   accuracy .5). Require ≥75% sensitivity and ≥75% specificity,
   ≥10 percentage points balanced gain over type absence alone,
   positive gain after omitting each target date, ≥6 dates with
   positives and ≥6 with negatives. Report influence of units,
   recordings containing both classes and excluding unsupported
   calls. For each mixed recording compare an absent group's alarm
   fraction with a returning group's, splitting ties and averaging
   first over pairs then recordings then dates. Show how often
   different types alone can explain it. These are descriptive.
5. Post hoc upper limit even if the cutoff knew the answers.
   Search all common cutoffs on the same distances, including
   never flagging supported calls. Keep unknown types fixed.
   Also grant a second policy ignoring unsupported calls entirely
   where at least one call remains. Report the best specificity
   retaining ≥75% sensitivity. Audit cases by an independent
   extraction and a second distance formula before drawing conclusions.

## Other evidence

The tag release S19A contains pulse information and can be linked
to spectra. I know its focal counts, prescreening coverage, 2015
repeat names and the earlier tag analyses. Check same-unit support,
cross-tag duplicate and source-label limitations before trying a
separate acoustic comparison. Record that design before scoring it.
A recipient test needs an independently attributable other caller
with and without a prior entry on multiple dates, a tracked listener,
audible time order and baselines using its own recent activity.
Check availability before claiming anything about behavior.
A separate agent is screening other archives for independent labels.

## After a5c60508 · could the timing failure be a labeling issue?

The alarm caught 16/16 recordings with a missing name and falsely
flagged 26/32 others. Type absence alone gave 11/16 and 9/32.
On the nine mixed recordings the combined within-record score was
.60 vs .725 for type. The upper limit with a hindsight cutoff on
supported calls alone was .458 specificity at .75 sensitivity.
Two very large gaps on 3 March 2010 drive the high-cutoff result.

**Source check.** I looked up the catalog codes on those keys.
One was 699, also used elsewhere. [S01](../SOURCES.md#s01-dominica-dialogues)
marks all 36 named 699 codas as 6-NOISE and 38 named S82R 1+1+3
as 5-NOISE. Other calls switch the other way. NOISE here is a
clustering label. ID, unit, n and gaps agreed on all 1619 labeled
keys in a first check. Recheck dates too. Swap only the typing to
S01 CodaType, omit its NOISE, keep membership on all named entries.
Also require both sources to retain a call and use S82R type.
Show coverage and both scores again. Preserve the first result.

**Challenge to the primary alarm, post hoc.** One unusual coda in
a long recording could make the whole recording look new.

- Measure how often flags in a mixed recording point to a returning
  caller or miss the absent caller. Compare calls without shared
  types to those with support. Count outsider labels that were
  previously recorded before the 30-day window. Reclassify the
  1+1+3 absences of [T-785](https://github.com/DenisSergeevitch/whales2human/pull/785)
  against all types, preserving the old calendar and same-unit rule.
- On the original REC outcomes, give each recording the same
  exposure by averaging over a single uniformly drawn coda. Repeat
  with three uniformly drawn without replacement, or all when fewer.
  Keep the original truth about the whole recording even if a
  draw omits its only outsider. Compare against type absence alone.
  Also score the fraction flagged as a continuous ranking across
  recordings. A balanced pair comparison weights dates equally in
  each class, then recordings within date. Ties half.
- Test removal of the entire 3 March 2010 date and inspect the role
  of repeated ID-days. Compare future-free prior type coverage and
  acoustic novelty on all three screens. Contrast an outsider with a
  returner of the *same type in the same recording*. Do not treat
  days with one class or group-level repeats as independent evidence.

## After 49fbaada · can a better timing rule save the alarm?

I have seen the fixed scores and the threshold search. In the
primary screen the 11/16 hits and 9/32 false alarms from missing
types leave only five additional recordings to catch. Two of
these have small timing distances. This is a post hoc stress test.

Allow **any common rule** that rejects a reference for a pair of
spacing and duration errors and also rejects any pair at least
as large on both. Keep the original profiles, missing-type policy
and alarm when any call has all references rejected. An oracle
can choose its rule after seeing all the answers. For each extra
hit, try every trigger call. Count the false alarms forced by
rejecting that call's entire set of reference pairs. Combine
across hits, allowing the oracle to skip any hit. Give either a
provable upper bound or the exact best date-balanced gain, showing
witness calls and checking the previous cutoffs. Repeat with the
two typing checks and with 3 March 2010 removed. The result
cannot rule out type-specific rules, other features, voting
across calls or new data. No significance tests on fitted cutoffs.

## After a5180b92 · independent population, one matched challenge

The oracle added five points, all on 3 March. The archive search
has turned up a smaller, different test. I inspected the visible
colors, identities, call counts and shapes in two Mauritius panels
before this decision. Similarity is visible. No fitted scores.
This is an exploratory counterexample search. It does **not** count
as more 30-day trials.

- Freeze enrollment at the 18 May 2023 GX011645 panel (Université
  de Toulon, Delphine and Chesna). On 20 May GX011684 (Giraudet
  and Besnehard, slides 15–16), does a call match returning
  Delphine while rejecting Caroline, the other partner absent from
  that one enrollment panel? Caroline was also recorded on 19 May.
  That graph lacks an adequate interval axis. She is new only to
  this gallery. Never use interpulse intervals for matching here.
  They were used to assign the names. The teams may have used
  timing to separate calls. No independent verification of names.
- Compare only **isolated** codas with no other overlapping
  annotated coda. Exclude both sides of overlaps, clipped panels,
  repeated edge copies and the unresolved #725. Require the same
  click count as Delphine's eight-click references and both
  speakers in the query cluster (8.7). Expect Delphine #710,
  713, 718, 719 and Caroline #723, 724. Graph cluster numbers
  need not transfer across editions. Use Delphine's isolated
  eight-click codas to build one mean reference. Show a second
  result admitting Chesna's isolated eight-click references too.
  Compare spacing, duration and both at .10, plus accepting
  every eight-click call. Success here requires all four Delphine
  decisions correct and both Caroline calls rejected. Report
  ordering too, including whether any common cutoff works.
- Extract the bottom-axis interval markers from original resolution,
  check their number and the duration against the top-axis span.
  Check ±1 and ±2 vertical pixels per interval on both dates.
  Use conservative bounds and mark uncertain outcomes. Drop
  references one at a time. Keep the source materials external.
  One encounter with a changed partner, no independent listener
  test or estimate of population performance.

## After 17da52cd · can extra measurements help on tagged animals?

The isolated Mauritius example accepted one of four returning and
one of two other calls. In the tag data I have seen membership,
type and coverage counts, T-166, T-785 and the spent later days.
No settings selected on later days. This small retrospective
check grants a group from one known source and uses its own tag.
Actual remote support must be considered separately.

- Reuse the [T-166 extraction](remote_voice.py) on all S19A dates,
  including its disputed-credit veto, S58B wearer check and
  cross-tag matching. For both names and timing keep focal
  role 1 with confirmed name. Use any such recent call for
  membership. Audit support for ≥2 prior names within unit and for
  hearing a returning and an unlisted caller on the same other tag.
  Count these over the 1–30 previous days without today's calls.
- T-785 compared returning whales. Now permit a missing whale.
  Use a deployment with ≥1 agreed S19A and S58B 1+1+3 with all
  five valid pulse estimates, duration agreement and five complete
  [S182C](../SOURCES.md#s182c-click-spectra) spectra. Keep all
  eligible deployments. Pool units for the diagnostic comparison
  with ≥2 recent profiles, one latest qualifying day per name.
  Compare to simply asking if the unit has been seen, and give
  the same-unit result with ≥1 reference separately. No abstentions
  hidden for thin enrollment. Check ≥3 calls for both sides too.
- After the deployment, compare the mean timing profile as above,
  median of per-coda median pulse spacings and mean of centered
  natural log click spectra (1 to <10 kHz, RMS difference).
  Each modality gives a distance to each candidate. For combination
  scale each by its median pairwise distance in the prior gallery,
  then take RMS across all three. No query calibration. For single
  features use the raw distance. Test the .10 timing rule and .05 ms
  pulse rule. Report nearest name and all distances to the closest
  candidate. Give the unscaled single features, combination and
  unit-only comparison equal opportunities.
- Do deployments with a missing name have a larger nearest gap than
  returns? Compare all pairs, ties half, equal days per class.
  Report whether *any* one cutoff can name every return correctly
  and reject every outsider. Show best return count without a false
  acceptance. Inspect the common date separately. No general
  success without ≥6 dates per class, ≥75% each at a prechosen
  threshold and a ten-point advantage over the stronger baseline.
  Few returns and own-tag recording conditions limit interpretation.
  Do not credit repeated calls, use a tag name to label an
  unverified remote speaker or infer the recipient's experience.

## After d8dd9216 · does an apparent pulse match predict the next turn?

A different question is testable even though the identity contrast
is confounded with the receiver. The two signs below may vary within
one individual's calls. For the 132 paired calls I checked how often
the match would be positive (10/16, 0/5, 9/13, 0/63, 9/16, 19/19 on
119a, 078c, 090a, 090b, 091a, 091b). I know aggregate results from
T-166 and the earlier turn task. I have not scored these forecasts.
Retrospective diagnostic, **no** inference about true familiarity.

- At the receiving tag use the median pulse spacing of the first
  three clicks. Enroll with T-166 on days 1–30 before, excluding
  the receiving whale. A gap ≤.05 ms to any profile is a match.
  Raise the odds of this wearer starting the next marked coda by
  1.5 for a match, divide by 1.5 otherwise. Also reverse the vote
  and check T-166's stricter runner-up veto. Hypothesis chosen
  because an apparently familiar voice might invite a turn.
  Closest rival is conversational pace and context, including tag,
  caller mix and the quality of received pulse measurements.
- Use all six receiving deployments with a verified remote copy,
  all lengths ≥4. Score only one receiving view per credited source
  series, selected by T-166 without using pulse values. Forecast
  400 ms after the final click here, given an immediate next start
  in this REC within six further seconds. Never skip a start. Use
  all raw marks for exclusions. Reject overlapping cues, near
  copies, ongoing or already started responses, conflicting credits,
  invalid recent history (12 s), ambiguous next starts and missing
  sensor coverage. Use S06 pressure, stopping 30 s before any
  reported tag release. Excerpts and matched copies are known
  retrospectively. Missing starts have no silence label.
- Hold out whole dates. Use eligible nonwearer cues on the other
  development dates of these six tags to fit a ridge logistic
  baseline, penalty 5 times squared standardized slopes as in
  T-785. Train for 1 April only on development. Include both roles'
  counts, recencies, last periods and last role in 12 s, cue click
  count, duration, first and last gap, pressure and two-second
  change. Do not use future pressure to predict. Compare Brier
  error (lower better) averaging turns within date then dates.
  Show errors, support, split, and each date's influence.
- Shift pulse votes cyclically within tag, linked speaker and
  excerpt. Keep starts, baseline, marks and target fixed. Enumerate
  shifts when possible, else 9,999 draws, seed 785. Compare the
  stricter T-166 linkage flag and a one-second minimum lead after
  decision. Require ≥.005 saving, improvement over reversed vote,
  ≤.05 upper rotation tail and positive gain omitting each date,
  ≥3 dates varying within receiver and ≥3 dates with both outcomes.
  If support fails, report the scores descriptively and stop.

## After 96974094 · what accounts for the apparent improvement?

The wearer was next on 9/28 pulse matches and 4/32 misses. Within
each receiver with both signs the proportions ran the other way.
The .00874 improvement disappears without 1 April. The within-block
tail was 86/176. The earlier catalog audit implies that the two
callers on 1 April were both absent, so their matches must be
misleading. I checked named endpoint coverage. S58B confirms the
wearer role on all 13 positives but has an empty name for three
on 119a. Of the 60 next starts, 46 have a paired view.

Post hoc diagnostic, no new performance claim.

- For every accepted match, check the nearest name against the
  other tag's linked caller. Count wearer-next outcomes after
  correct, false and no matches. Remove that caller before
  matching, holding everything else fixed, and compare the errors
  again. This deliberately uses the source answer to construct
  a control. It cannot serve as an operational forecast.
- Restrict to next starts with two linked views. Confirm positive
  labels are wearer-marked in S58B. Also report the number of
  starts reused as later cues. This is a check on linked
  annotations, not an independent ground truth.
- Record what happens to pooled and within-receiver proportions
  on stricter links. Independently reconstruct the links, filters,
  vote and held-date predictions, including a different fit method.

## After f1f8ce1f · numerical boundary in the reproduction

Removing the real caller gave error .092233 vs .092264 with
the full library. An independent Decimal implementation recovered
the same 60 opportunities but stopped at a vote difference on S19A
row 2763. The gap to Tweak is .05000015 ms in decimal, .05000000
after T-166 rounds pulse measurements to nanoseconds. Retain the
T-166 calculation and replay all decisions with full printed
decimal precision before medians. Show every changed vote, the
pooled comparison, error and shift tail. Also move the inclusive
.05 ms gate inward and outward by one nanosecond on the original
values. No outcome-based choice of tolerance.

## After 67ed6062 · replay and clock audit

This is a post hoc check of known results. The handoff reported
six correct names and three misses with no wearer turn in two
excerpts. A replay showed one further miss followed by a wearer
turn on the same receiver. Keep the original 60 forecasts, splits,
baseline, exclusions and vote rule fixed. Keep the 79 rhythm
forecasts separate.

- Recount the receiver × linked source × excerpt blocks. Within
  each block with a correct name, check the immediate next mark
  after every eligible cue, including misses. Locate the remaining
  eligible cues on that receiver. Check the vote changes when the
  true name is removed. Recompute the date scores and rotation
  count independently.
- Find the original paired channels and clock records for 31 March
  2015. Check tag seconds 21325–21425 and 29900–29940 on 090a
  against 19875–19975 and 28450–28490 on 090b. I have seen the
  near-hour difference when adding the listed tag-on times, also
  reported in [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)
  and [#979](https://github.com/DenisSergeevitch/whales2human/pull/979).
  Check the printed times, paired onsets and any independent clock
  support. Do not adjust the receiver's local forecast times.
- Without clocked recordings, leave source location unresolved.
  With them, hide the names, votes and outcomes, check alignment,
  echoes and competing paths, and localize independently before
  comparing credits. A timing match alone cannot validate a name.
  Stop here unless fresh encounters have independently assigned
  callers both on and off a prior list for the same receiver.
