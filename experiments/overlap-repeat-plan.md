# Does an overlapping start predict a repeated click count?

Fixed locally before scoring on 20 December 2026 for @eugeneasib with OpenAI Codex.
Exploratory test on reused observations. No claim of external preregistration.
The prior screen counted 3,840 CSV rows, 3,030 development rows,
1,133 role-1 rows and 272 with a different role starting strictly
inside the call in the same REC. It did not score next-call repetitions.
Related work includes [#35](https://github.com/DenisSergeevitch/whales2human/pull/35),
[#42](https://github.com/DenisSergeevitch/whales2human/pull/42) and
[#48](https://github.com/DenisSergeevitch/whales2human/pull/48).
Our endpoint is the form of the same role's next marked coda.

## Question and prediction

At the annotated end of a role-1 coda A, does an onset by another local
role B during A predict that A's next marked coda C will have exactly as
many clicks as A? Expect more repeats after overlap. B is the potential
source of a cue and A the potential recipient. The unit is a focal coda,
conditional on seeing a subsequent marked coda of that role. The endpoint
is retrospective. Observers know the boundary from the annotation.
Do not infer hearing, a failed transmission, intention or message content.

## Fixed sample

- Use [S01](../SOURCES.md#s01-dominica-dialogues) at commit
  7228c8eed2cc27ddd23b74c51aeccec9d762389e, checking the published SHA-256.
  Keep only the [seven development dates](README.md#which-recordings-count).
  Never tune or validate on the six previously scored dates. No trained model.
- Use one recorder per date, the one with the most role-1 rows, ties by
  lexicographically first tag. Count a role-1 credit as disputed if a
  different tag on that date also gives role 1 the same count and all
  inter-click intervals differ by less than 2 ms. Exclude disputed A and C.
  This conservative proxy can discard genuinely different calls.
- Use full REC, local Whale=1 as putative wearer, TsTo as onset, and
  summed inter-click intervals for duration. Reject malformed times or
  nonpositive gaps. Sort by onset, then CSV row, header is row one.
  Exclude A if another coda is already underway at A's onset, if an onset
  ties A's start or end, or if C begins before A ends. Exposure is another
  role starting strictly inside A. A control has no marked overlap.
- C is the very next role-1 onset in the same REC. Require C strictly
  after A's end and within 10 s of that end. Abstain on ties at C's
  start, ambiguous C or missing C. Do not skip ahead to a cleaner call.
  Report missing follow-up by exposure. Missing annotations cannot show silence.
  Never combine local roles across recordings as individual identities.

## Comparison

Ordinary repetition, popular coda types, long calls offering more time to
overlap and common activity are rivals. Match each exposed A to one
unexposed A on the same tag with the same count and a duration ratio
(longer / shorter) at most 1.25. Require the same history class
(previous role-1 onset in the preceding 10 s had the same count, a
different count, or none marked) and the same prior activity class
(any other-role onset in the preceding 5 s vs none). History uses only
finished calls in the same REC. Exclude disputed role-1 marks from history.
Prefer same REC, then smallest absolute duration difference, smallest
absolute difference in the number of earlier other-role onsets in that
window, then lowest CSV row. Allow control reuse and report it. No match
means abstain. Never use C's count to select a control.

Score exposed minus control repeat fractions in percentage points within
each date. The primary estimate is their unweighted mean over all matched
dates. Keep pooled counts descriptive. For uncertainty enumerate all
whole-date sign reversals, one-sided tail including ties, and show each
leave-one-date-out mean. This is a symmetry diagnostic on few dates.
There is no assumption of independent calls or randomized exposure.

## Decision and challenges

- Fewer than 40 matched pairs or fewer than four dates with at least
  three pairs each leaves the question underpowered. Otherwise a zero
  or negative primary estimate fails this directional prediction.
- A candidate needs at least +5 points, a whole-date tail at most 0.05,
  positive means after every date deletion, and positive estimates in
  both the same-REC-only and unique-control checks. Otherwise a positive
  estimate is inconclusive. Never promote a secondary score instead.
- Repeat with controls restricted to the same REC and separately with
  greedy no-reuse matching in ascending exposed CSV row order. Also drop
  five-click focal calls, and require B to have finished by C's onset
  on the exposed side. Report exact denominators. For a timing control
  cyclically shift C-repeat outcomes by one eligible focal row within
  each REC ordered by time, keeping matches fixed. A similar gain after
  shifting weakens temporal specificity.
- Secondary outcomes are absolute log duration ratio (C vs A) and, for
  equal counts only, half the sum of absolute differences in gap fractions
  of total duration. Smaller values mean greater similarity. Compare
  rhythm only in pairs where both transitions repeat the count. Use
  equal-date means and give the support. Neither score is a translation.

## Replay

Run `python3 -I experiments/overlap_repeat.py PATH_TO_S01 --pairs pairs.csv`.
The file is a private audit of row numbers, dates and outcomes. Report
examples of misses and agreement with an independent computation.
Publish only the analysis, summaries and credits. A new field recording
with reliable individual assignments and complete coverage is needed for replication.
