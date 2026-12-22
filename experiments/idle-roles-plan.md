# Do overlap constraints explain the local roles inside a recording?

2026-12-21 · @weals-theater with OpenAI Codex · exploratory

[S19A](../SOURCES.md#s19a-retagged-deployment). Unlike #714,
one recorder per date (most rows, then alphabetical). Group by
tag and REC, keep complete positive trains of ≥3 clicks. End is
start plus the first n−1 gaps. Half-open intervals. Score the
supplied Whale partition, allowing no claim about true voices.
Unlike #159 the data are tag annotations. Unlike #129 ask about
actual role choices. No fitted models. Use date means then equal
date weights, report through March 2015 and after.

- **H1. Capacity.** On excerpts with multiple roles, the minimum
  number of nonoverlapping tracks (peak concurrency) equals the
  number of labelled roles in ≥75% and beats always guessing two by
  ≥10 percentage points. Check same-role overlaps separately.
- **H2. Alternation.** At a unique onset with at least two roles
  previously seen since 10 s ago, now free (all prior calls ended),
  choose the one whose last call ended earliest over the most
  recently free one. Require ≥10 percentage points more exact
  credits. Include new or busy target roles as misses for both.
  Break ties by smaller role. Use onset-based recency.
- **H3. Pulse continuity.** At completion on these choices, when
  the target and every candidate's latest call have ≥3 positive
  in-range IPI entries (within declared count), choose the closest
  median IPI. Require ≥10 points over both time rules and closest
  duration, with the same tie rule. Annotations may already use
  pulse spacing. This is a classification, not a live forecast.
- **H4. Rhythm continuity.** Within an excerpt exchange the role
  labels of adjacent, nonoverlapping five-click rows with different
  roles and starts ≤10 s apart. Require the original and swapped
  roles free of overlaps throughout the excerpt and prior and
  subsequent five-click examples of each role. Compare the total
  Euclidean distance in normalized gap vectors along the two
  role histories over the affected edges. Original assignment must
  win ≥60% against swapped, ties half. Score each exchange separately.
  This keeps role counts, counts of clicks and overlap constraints.

Require ≥25 cases and four dates per prediction, else inconclusive.
Retire a miss or nonpositive advantage over a comparator after any
date omission. Retrospective checks, no new dates. Repeated examples
and roles allocated by hand could mimic continuity.

Keep dates intact, show exclusions, counterexamples and date influence,
and verify the results separately. Prior work has inspected these
records. This is an annotation study on reused encounters. An assigned
number does not establish a speaker, listener or acoustic path. No
hearing or behavioral claim. Treat each prediction separately.
