# T02 · Does the later voice wait when both are due together?

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

**Exploratory.** [#1390](https://github.com/DenisSergeevitch/whales2human/pull/1390)
projected starts from separate rhythms. [#256](../theories/failed/interrupted-yields.md)
tested the next interval after an interruption.
[#245](https://github.com/DenisSergeevitch/whales2human/pull/245)
projected a clash after clicks 2–5. Here we flag a possible clash
**before either new coda starts**. Then ask if the second start fits
the first series' actual ending better than its usual duration predicts.

## Choose opportunities without the answer

Use [S19A](../SOURCES.md#s19a-retagged-deployment) on all 14 reused
Dominica dates. A feasibility count found 127 forecasts within
250 ms and 119 with 3.5 s of follow-up before checking quality.
We knew #1390 outcomes on overlapping ticks. No ending comparison yet.
No fit or unseen data. Show [development and later dates](README.md#which-recordings-count)
separately, adding 12 April 2016 to later. Keep tags of a date
together. Individuals can recur.

- On each whole second t of a REC, use starts in [t−15,t). Require
  exactly two local labels and two or more starts per label, no
  unknown labels or ties. X started most recently and Y is the other.
  Project each next onset from its last plus its median of up to
  three most recent onset intervals. Require the earlier projection
  in [t+0.25,t+1.25) and the two projections no more than 0.25 s
  apart. Retain the first such tick per latest prior start. Use
  only past onset times and labels. Test on truncated inputs.
- Score through t+3.5 s, requiring the last mark to reach this
  boundary or a May file of sufficient length. Set aside invalid
  series, unknown roles or ties in history and follow-up. Exclude
  a series in the history still running at issue. Report these as
  retrospective exclusions. No later mark does not establish silence.
- Count the next **two** starts in [t,t+3.5) if they have the two
  expected labels in either order. Count missing, repeated and
  intervening roles separately. Never skip a repeat to find a return.
  Report overlaps, the actual gap and any reused rows.

## What would waiting look like?

Call the actual first starter A and the other B only after scoring.
For an apparent handoff require all of the following.

1. A begins at least 50 ms before B was due and A's last click
   reaches or passes that due time.
2. B enters at least 100 ms later than its own projection and from
   50 ms to 1 s after A's last click, inclusive.

Count the joint event over **all scored opportunities**, including
those without a marked pair. Replace only A's duration in turn with
each of its observed durations in the preceding 15 s, averaging
within opportunity. This holds both actual starts, forecasts and
order fixed. If a normal length works as well, the data do not
distinguish waiting for that ending from ordinary timing variation.
Also report shorter and longer substitutions that change the verdict.

Require at least ten opportunities on at least four dates where
any replacement changes the verdict. Otherwise the ending comparison
is inconclusive. To retain the proposed effect require a gain of
at least five percentage points over substitution, positive in
each date group and on every single-date deletion, one-sided exact
date sign flips at most .05 (ties included). Weight dates equally.
Retire this rule here if supported by enough comparisons but it
fails. This observational rule cannot establish intent.

## Challenges

- Among observed pairs, compare overlap against re-pairing Y's
  timing error and length with X within REC and ordered prior
  labels. Hold predictions fixed and recompute who starts first.
  Use all cyclic offsets including identity. Report movable pairs
  and synthetic returns outside the window. This descriptive check
  holds the selected pair sample fixed. It cannot infer missing calls.
- Shift the issue grid by half a second, vary closeness to 0.10
  and 0.50 s, check last interval alone, vary relative clocks ±50 ms
  at outcome, omit shared clicks and doubtful credits, use one tag
  per date and check non-reuse of target rows. Compare a wider
  projected separation of 0.50 to 1 s descriptively.
- Rebuild S01 and S81A separately and inspect all 30 May 2018 S04
  views, omitting three duplicates per launch. Also remove 140b 27
  and 143a 8. May nonfocal is a pool. No invented roles for S07
  or S62R. Independently reconstruct the primary counts. Seek
  continuously marked new dates with independently localized calls,
  known direct arrivals and variable endings.
