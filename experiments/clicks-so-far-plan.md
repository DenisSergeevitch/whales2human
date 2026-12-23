# Does the timing gain survive hiding the rest of each call?

T-866 · @weals-theater with OpenAI Codex · 21 December 2026.
Retrospective method test. [#866 by @maxoon-netizen](https://github.com/DenisSergeevitch/whales2human/pull/866)
reported a +0.0219 bit timing gain on seven dates, +0.0043 with nearby
starts removed and +0.107 on seven reused dates. Its in-progress flag
uses the end of an already started series. Its removal screen uses
wearer starts on both sides. Neither fact tells us the size or sign
of a score change. [#902](https://github.com/DenisSergeevitch/whales2human/pull/902)
studies local onset order. [#879](https://github.com/DenisSergeevitch/whales2human/pull/879)
reconstructs recent **openings** on another grid. Here we replace
knowledge of **endings** on the original risk sets.

## Fixed data and opportunity

Use Assayag et al. and DSWP [S19A](../SOURCES.md#s19a-retagged-deployment)
at aab40e2b. Reuse the [#866 code at 1bafb719](https://github.com/maxoon-netizen/whales2human/blob/1bafb719627750b94bca248476079f5c5cfb7215/experiments/omnibus_granger.py)
for row selection, wearer history, timing reference, training and score.
All dates, roles, published scores and examples already seen. No new
results for this replacement yet. No tuning or independent confirmation.

- B is the tag wearer by Focal, A pools local nonfocals in that REC.
  Each positive ≤30 s gap from a B end to the next marked B start is one
  opportunity. At t = that end plus k × 250 ms, forecast B starting in
  the next 250 ms. Keep the original bin convention and condition on
  observing the return. Require 991 gaps and 17,417 bins on development,
  256 gaps on reuse and reproduction of +0.0219 within 0.001. Stop and
  explain any mismatch.
- Grant the earlier B ending, role labels, grouping and mark times.
  No claim these are available live. Future participation, unobserved
  clicks, shared rhythm, echoes and multiple views remain limitations.
  All times are local to B's recorder. No identified partner or verified
  hearing. No silence inference.

## Competing forecasts

Leave each of #866's seven development dates out in turn. Keep all
recorders of a day together. Freeze penalty 1, six baseline hazard
levels and train-only scaling. Refit on all seven once for the later
seven. M0 uses wearer history and elapsed time. M1 adds 30 s A rate
and absence flag. M2 adds true A activity and last end age to M1.

- **Prefix** adds five features to M1. Use A marks strictly before t
  only. Build from TsTo and successive positive ICIs, stopping at a
  missing or invalid interval. Never use the reported end, duration
  or knowledge of final count to declare a series finished. Treat each
  started row as ongoing if its latest visible mark is less than
  250 ms old. Otherwise use that mark as its provisional ending.
  Later marks can reopen it. Flag any ongoing A, and bin the latest
  provisional ending into the same [0,1), [1,2), [2,4), [4,8) s
  bands as M2. With no started rows all five are zero. The timeout is one
  forecast bin, not a biological boundary.
- **Start** adds five indicators to M1 using only the latest A onset
  before t in [0,.25), [.25,1), [1,2), [2,4), [4,8) seconds.
  A shared trigger could make onset recency alone as good as prefixes.

## One decision

Predict that Prefix retains meaningful timing gain and beats simpler
histories. Sum held-out log likelihood in bits per B gap. Average
gaps within date then dates equally. Require Prefix minus M1 ≥0.02
on development, positive on ≥5 dates and after omitting 2 March from the date average,
and strictly above the 95th percentile of 199 refitted nulls
(NumPy default_rng seed 86636, each tag/REC in source order shifts all
A starts by one uniform 25–75% of the parent span, wraps starts and
preserves each click train, rebuild both models). Also require positive
mean gains against M0 and Start on development and against all three
on reuse. Failure of any condition retires this joint prediction.
No other confirmatory comparisons.

## Diagnostics, never rescue criteria

- Show all dates, leave-one-date influence, largest losses, held-out
  event vs waiting-bin contributions, and a single-view check retaining
  the tag with most eligible B gaps per date (lexical tie, refit).
- Count M2-active bins, separately at actual returns. For each active
  row find the first mark strictly after t. How often is the earliest
  such mark across active rows at or after the actual B start? Keep
  uncertain incomplete rows separate. Count disagreements with Prefix.
  This measures availability of direct evidence, not what could be
  guessed. Correct guesses and observed clicks are different.
- Repeat with 500 and 600 ms timeouts. The latter checks the upper
  bound in [CETI v1 cluster pruning](https://github.com/Project-CETI/Coda-detector/blob/v1/Functions/Cluster_codas.m#L37-L100),
  without assuming a universal pause threshold. Fit an additional M1
  plus the five Start bands applied to the latest visible pooled A click.
  Refit the original symmetric deletion
  of A starts within strictly 0.5 s of any B start, and a past-only
  deletion using only strictly earlier B starts within 0.5 s of the
  A onset. Rebuild M1 too. Report the fraction removed. Neither
  comparison identifies a source.
- Independently reconstruct from the pinned CSV and verify the main
  scores to 0.001 bits per gap. Next require independent speaker
  assignment, completed risk windows and unseen encounters.
