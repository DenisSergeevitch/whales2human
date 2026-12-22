# Do early entries predict extra codas over ten seconds?

22 December 2026 · @storozhukkk with OpenAI Codex · exploratory plan

Another voice starts a coda (a series of clicks) on a tag. The wearer
is between codas. I predict **at least 0.20 more marked wearer starts
over the next ten seconds** than at a matched moment on the same tag.
One additional start per five cues is the minimum I would pursue. A whale
could simply bring a scheduled start forward, or both voices could be
active together. I am testing a prediction about annotations. The clock
starts at the marked arrival, without knowledge of a coda's future form.

I saw [#737](../../theories/current/wearer-join.md)'s first-second excess,
[#865](../../theories/current/lead-placebo.md)'s lead control,
[#929](../../theories/current/catch-up.md) and
[#949](../../theories/current/catch-up-forecast.md) on timing from the end,
[#1027](../../theories/current/voice-dependence.md)'s lag histogram and
timing-only rival, and [#1138](../../theories/current/matched-join-witness.md)'s
attribution limit. Count **all** B starts per cue, including returns.
Before this plan I checked metadata and support. A loose scan of the
unsplit table gave 743 possible A starts and 185 spaced by 20 s within
tag and REC, 77 on day 061. It needed a B start in the previous 10 s
and A marks spanning ±10 s. No ten-second outcome contrast inspected.

## Reused inputs

* Main analysis: [S19A](../../SOURCES.md#s19a-retagged-deployment),
  date from tag day and table year. Take the tag with most labelled
  rows per date (alphabetical ties). April 2014 days 16, 24, 29
  (106a, 114b, 119a), March 2015 days 2, 19, 26, 31 (061b, 078a,
  085a, 090a), April 2015 days 1, 7, 10 (091b, 097a, 100b), April
  2016 days 12, 24 (103a, 115b), May 2016 days 12, 13 (133a, 134a).
  Keep each REC separate. Correct sw061b00 with the unique
  [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue REC by
  tag and exact decimal start as in [#417](../../theories/current/quiet-recruit.md).
* Separate check using [S04](../../SOURCES.md#s04-may-recordings),
  20 and 23 May 2018. Use each of the 27 launch sheets separately.
  Skip sheets with missing roles and sw140b/27 and sw143a/8 for
  disputed assignments. Additional overlapping 140b views 19, 21, 26
  screen credits only. Verify all releases against the repository
  manifests. No audio analysis or source redistribution.
* Keep every copy and reannotation of each encounter on the same date.
  Both panels are spent, including [later dates](../README.md#which-recordings-count).
  No fit, tuning or new independent sample. Freeze both panels here.
  Treat the same day's different intervals as dependent. Individuals
  and social units can recur across dates.

## Rules

Use integer microseconds rounded to nearest, ties to even. Take first
and last marks (S19A TsTo plus positive intervals, S04 sheet 1 times).
Focal 0 = A (any other voice), 1 = B (wearer). Flag missing roles,
incomplete trains (including over 40 clicks on S19A), nonpositive
gaps, ties at onset, and conflicting wearer claims on different tags
of a date (equal click count, all gaps within 2 ms inclusive). These
quality checks use retrospective labels. Split each recording at gaps
**over 15 s** between starts. Require [t−10,t+11] inside the first
to last onset span of one piece. This censoring proxy can select on
future activity. Recheck with an A mark at or beyond t+11 in the piece.
A zero means no marked B start within the retained window.

1. At an A onset t require no A onset in [t−1,t), a B start in
   [t−10,t), and all B codas started in that history finished strictly
   before t. Reject any B start at t. Skip flagged onsets in [t−10,t].
2. Within that recording make a control u from each other completed
   B ending plus exactly the cue's time since the last B ended.
   Require that ending to be the most recent B's, the same history,
   span and silence rules, no A onset in [u−1,u], and |u−t| ≥ 11 s.
   Count A and B starts separately in the preceding ten seconds,
   excluding the anchor. Require each count within one of its match.
   Minimize summed absolute count differences, then absolute difference
   of last B durations, then time separation, then earlier u. Reuse
   allowed. This is a matched retrospective comparison. The features
   at each anchor use its own past, even if the control is later.
3. After matching, exclude a pair if either side has a flagged start
   in (0,11] relative to its anchor. Never rematch on future B.
   Report censoring for each side. Count every B start in (0,1],
   (1,10] and (10,11]. Report (−1,0) and [−10,0) as pre-cue checks.
   Compare pair differences, average within date, then average dates
   equally. Show totals, positive/tied/negative pairs, individual
   counterexamples and source locators for every comparison.
4. Challenge the ten-second difference with a timing-only control.
   Move the control's first B start in (1,11], if no B started in
   (0,1], to +0.5 s when the cue had an early start. Keep all others.
   This generous hindsight imitation adds no events. Also credit
   **every** control start through 11 s against the cue's ten, an
   upper bound for advancing starts by up to one second. This bound
   does not cover larger shifts. Verify on artificial shifts and
   insertions. Drop the first 200 ms on both sides as an order stress,
   omit 2 March 2015 and each date in turn, and thin greedily to pairs
   with disjoint ten-second follow-ups within recording (earliest t first).
   Check pre-cue imbalance against the observed gain.

## Decision

Primary = equal-date mean paired difference at ten seconds in S19A.
Report the middle 95% of 10,000 whole-date bootstrap draws (Python
Random seed 73710, sorted dates). A descriptive interval on reused
dates. Require ≥30 matched pairs over ≥5 dates for the main decision.
Below that report insufficient coverage. With support, retire the
proposed minimum if the mean is below +0.20. If the interval still
includes +0.20 say so. A candidate needs a positive lower endpoint,
positive first-second difference, ten-second gain exceeding the
absolute ten-second pre-gap, positive gains under both timing controls,
all omissions and other stresses above, and positive pooled and
per-date ten-second differences on both May dates with ≥5 pairs each.
Otherwise inconclusive. A failed minimum cannot establish equivalence.

Run `python3 -I experiments/ten-second-total/score.py D --details`
with checked inputs outside the checkout. Independently recount the
matched time windows. Mutate later marks with labels and coverage fixed
to test history isolation. On one receiver there is no inter-tag
clock correction. We cannot separate direct paths, echoes, masking,
attachment changes, true producers, motion or hearing from these tables.
No causal or identified-listener claim even if the rule passes.
