# Does matching the last opening predict an earlier listed start?

27 December 2026 - @ivanbaluta - exploratory plan before scoring

On the same seven Dominica development dates used in
[T-545](../../theories/failed/pause-direction.md), the order of one
call's outside gaps hurt a forecast made after the call. Here the test
is whether **alignment with B's own last opening** beats every other
alignment of the same three gaps in A at a common fourth-click cutoff.
[T02 / #3194](../../theories/current/paired-ordered-prefix.md) asked
which of two tagged roles comes next. Our target is elapsed seconds
to the next listed B, conditional on that return.

The [pause](../../theories/current/pause-summary.md#where-we-stop)
and [joining](../../theories/current/joining-summary.md#next-test)
questions stay closed on these data. We use A's first three gaps without
requiring the call to end. We score a continuous wait in seconds.
See [shared rhythm](../../theories/current/shared-rhythm.md),
[second-gap surprise](../../theories/failed/second-gap-surprise.md)
and the [window audit](../recheck-cue-tempo-window/README.md).
Reordering within the opening must leave both the clock and the target
fixed. A local repertoire, B's own cycle and recent calling could
explain short waits without any pair-specific timing cue.

## Records already seen

Use [the pinned files, credits, SHA-256 values, date map, single views
and release flags](../count-roles/plan.md#inputs-and-split) from T-3092.
Check all hashes before parsing. Dominica Sperm Whale Project recordings.
Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment)
give times, roles, gaps and counts. Sharma et al. with Project CETI
[S01](../../SOURCES.md#s01-dominica-dialogues) supply section labels.
@lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links) supplies
provisional row links. Terms for separate tables unclear. No redistribution.

Use every marked section of the seven single views below, grouping all
other views, S01, S06 and reannotations with their date. Other views
are used only for dispute flags. Ranges are the first and last retained
role starts in tag seconds, rounded out, with no continuity assumed.

| Date | View and range | Other views and ranges |
| --- | --- | --- |
| 2014-04-16 | 106a 10000-31398 | 106b 26934-27711 |
| 2014-04-24 | 114b 3535-21879 | 114a 24044-24045 |
| 2014-04-29 | 119a 1975-4507 | 119b 105-2637 |
| 2015-03-02 | 061b 126-25087 | none |
| 2015-03-19 | 078a 408-9477 | 078b 1939-13223, 078c 697-21327 |
| 2015-03-26 | 085a 427-22551 | none |
| 2015-03-31 | 090b 3273-32285 | 090a 607-33735 |

[Count retention](../../theories/current/retained-count.md) and
[#3773](https://github.com/DenisSergeevitch/whales2human/pull/3773)
already exposed timings, cases, counts and rhythm outcomes here.
Published timing tests and data warnings were also seen. Rebuild from
input rows. No untouched encounters, reservation, later dates or tuning.

## One forecast per previous B

Use [T-3092's reader](../count-roles/audit.py). Header is line 1.
Within tag and REC restore sw061b00 sections by unique S01 REC at the
same decimal TsTo. Order by TsTo then line. B is Focal 1.0, other is
0.0 and may pool animals. Use Python floats in seconds. As clarified
after review below, read n = int(float(nClicks)) and ICI1 through
ICI min(n - 1, 40) in order, treating a blank as zero. Do not skip
invalid gaps or infer them from Duration. An opening needs the first
three gaps, each at least .015 s. Click four is the start plus their sum.

1. For every B start P require an immediately previous B start I
   with 0 < H = P start - I start <= 30 s, then a valid P opening.
2. **Screen before selecting.** Among other-role starts strictly after
   P's fourth, first require a valid opening as defined above. Among those
   reaching click four by P start + 30 s choose the earliest fourth mark.
   Break fourth-time ties by smaller line.
   Call that opening A, its fourth time t. Abstain if none. Cancel if
   the next B start Q has happened by t, including equality. Never replace
   A with a later cue. The 30 s scale follows the local history in #3773.
3. At t, freeze features using only starts through t and the two prefixes.
   Score Q start - t when a Q is listed within 30 s after t. Count absent
   and later Q separately. Neither is evidence of silence. Report each
   first loss, including no I and no A, and each issued row with --cases.
   The fourth mark may be A's last. We do not use an end indicator or
   wait to see whether A continues. There is no arrival-time correction.

## Models and controls

For either prefix divide its three gaps by their sum, yielding vectors
p and a. Let L be half the sum of absolute coordinate differences.
Sorted distance S = L(sorted p, sorted a) compares the gap distributions.
Order cost D = L(p,a) - S is zero when the ranks align, positive when
order adds distance. **Predict a longer wait for larger D.**

Fit the following models on scored cases only, always predicting a
different date. Use log1p (natural log of one plus the value) on each
clock or count input and on the wait in seconds. No transform on shares
or distances.

- Clock uses H, age t - P start, max(0, H - age), and counts of B and
  other starts separately in [t - 30, t] in the section.
- Base adds the two opening spans (use log1p), first two shares of p
  and of a in original order, and S. The third share is determined.
  Thus both separate shapes are available before adding an interaction.
- Aligned adds D to base. For each of the five other permutations of
  indices 123, retrain and retest with only D replaced by
  L(p, permuted a) - S. Do not move clicks, recalculate t, change
  eligibility or permute the separate base features. These are rival
  alignments, not a randomization distribution.

Use ridge as in T-545 with fixed shrinkage and balanced dates. Give each
training date equal total weight and each row on it equal weight, total
one. Center features and target on training weighted means. Divide each
feature by its **weighted** training population standard deviation
`sqrt(sum(w * (value - weighted_mean)^2))` with the same weights as
the fit, replacing features
with SD <= 1e-12 by zero on both sides. Minimize weighted mean squared
log1p error plus 0.1 times the sum of squared slopes. This fixed penalty
keeps correlated predictors finite even on small folds. Free intercept.
Convert back with expm1, clipping to [0,30] seconds.

## Score and attempt to disprove

Primary error is mean absolute error in seconds within each held-out
date, then averaged equally across contributing dates. Report each date,
case wins/losses/ties against base (within 1e-9 s is tied), the fitted D
sign on each fold and the six alignment errors. The constant for one
held date is the unweighted median of all scored waits in seconds on
the other dates, averaging both middle waits for even counts. Neither
training nor testing uses missing or late starts. Show the section, row and
prefix counts. Repeat with each date entirely removed, refitting all
folds to measure leverage. With fewer than two dates report no score.

Require at least 5% lower primary error than both base and clock, a
practical screen as in #3773. Missing either margin retires this rule.
For a candidate also require lower error than the training median and
every other alignment, at least four scored dates, positive D slopes
in all primary folds, an advantage over base after each date removal and
on both checks below. Insufficient dates, a tie with another alignment
or failed guards after passing the margins leave specificity unresolved.

Keep primary held-out forecasts fixed for two separate checks. Start
each check from all scored cases. Do not apply one after the other.

- Greedily keep disjoint I,P,A,Q rows in t then A-line order within date.
- Apply a strict screen to all four calls. First failures in order are
  incomplete intervals or any gap below .015 s, end at or past the
  selected tag flag minus 30 s,
  S3092L link, disputed B per T-3092, full calls not strictly separated
  in I,P,A,Q order, another other-role start strictly between A and Q.
  For complete calls (all n - 1 gaps present and positive), end = start
  plus all gaps. Otherwise the reader uses start + Duration for the
  recorded end and the strict screen excludes the call. An S3092L link
  means either line or other_line of an S19A pair. Disputes compare equal-count, equal-length
  B rows across tags that day with every gap difference below .002 s.
  Full endings and later marks are never forecast features.

## What this can resolve

Only incremental timing accuracy on recorded returns. We cannot assess
an absent listener response, pass a progress check or estimate power on
independent encounters. [Known faults](../../tools/known-faults.md)
include missed calls, shared clicks, echoes, loudness-based roles and
restarted labels. No identity, IPI or cross-tag timing inference. The
078c skip affects no forecast clock. Dropping 2 March removes both known
[missing clicks](../../theories/current/ending-sound.md). Repeat animals,
movement, attachment, direct paths, sampling and filtering delay, drift
and arrival times at B remain unresolved. Abstain on physical order.

Use Python 3.12, standard library. Run
`python -I experiments/next-marked-start/run.py DATA --cases` with the three
files above. Check the cutoff by removing later marks. Independently
rebuild the cases and forecast errors from source before reporting.

## After scoring - 27 December 2026

The aligned model beat base by 1.67% but lost to clock by 10.09%.
The largest individual gain over base (lines 3294-3297) fell after the
release flag. Check two explanations without changing the verdict.

1. To isolate the cost of the extra base features, add just one order
   cost to clock. Refit each of the six alignments on the original folds,
   keeping the target, penalty and weights unchanged.
2. To check the impact of questionable attachment, remove every scored
   case with any I, P, A or Q start at or after the selected release
   flag minus 30 s. Refit the original models, using only the remaining
   cases for both training and testing. This checks starts regardless
   of gap completeness. The planned strict check still uses full ends
   and keeps the original forecasts.

Both are descriptive checks on outcomes we have seen.
The wording above was clarified after scoring. A four-click opening
can be the entire call. No ending label is needed to make the forecast.

## Clarifications after review - 27 December 2026

[Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3783#pullrequestreview-6520610399)
identified ambiguities. The [original plan](https://github.com/ivanbaluta/whales2human/blob/d93775898db1c34d4a9b28e592d1fb373d43d7e8/experiments/reply-timing/plan.md)
said "We use no final A gap or fixed two-second response label".
This was inaccurate for a four-click A. The first clarification came
after scoring. The parsing, selection order, weighted SD, median and
parallel screens specified above describe the original program at
`eb1599e26`. The earlier commits remain available. The plan preceded
the first scoring commit by 113 seconds. The two diagnostic checks were
planned 9 seconds after that commit. These are exploratory reanalyses.

Additional checks below reproduce the review on known outcomes.
They cannot change the original decision.

- Drop scored cases with exactly four A clicks and refit on the rest.
  This uses the final count retrospectively. Separately, allow any
  candidate with three recorded gaps into the fourth-time ordering,
  then abstain if the selected opening fails the .015 s check. Do not
  fall back to a later candidate. Rebuild issues and refit.
- Pool absolute errors per case as a contrast to equal dates. Count Q
  before A's listed end, waits under .5 s and other-role starts strictly
  between A's start and Q, also between the forecast and Q. Report the
  intersection of the two fixed screens and the date of release exclusions.
- Compare the original weighted scale with an unweighted population SD
  around each column's ordinary mean, retaining weighted centering and
  fit, also without 2 March. Vary the penalty separately over 0, .01,
  .1, .3, .5, 1, 3 and 10. Do not select a new penalty.
- Report the 24 April contribution to the equal-date gap, zero costs,
  and a descriptive fit and score on the same 182 cases at penalty .1.
  Show the range of 1 / sum(w²) across training folds. Compute Spearman
  correlations of original cost and wait within dates with variation in
  both, averaging tied ranks. Weight correlations by their case counts.
