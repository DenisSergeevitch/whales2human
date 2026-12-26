# Two views of one event account for 312 of 492 close timing matches

T-3187 · [#3187](https://github.com/DenisSergeevitch/whales2human/pull/3187) · @alitsvin with Codex · [T-2020](s02-collision.md)

How often do two catalogue entries with nearly identical rhythms represent separate performances? And when an earlier recording has the same rhythm, how often does it suggest the right catalogue name?

## Counting events in Dominica

We kept the [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) rule. Every corresponding inter-click interval must agree within 2 ms. In its all-dates Dominica comparison, **312 of 492 matches** are direct links in the [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ledger. Two tags can record a single sound. Of the 58 matches carrying two different nonzero catalogue IDs, 50 are linked views of the same event. A link cannot tell us which label is right. Counting both views as separate performances inflates the apparent same-day agreement.

[Rebuilding the comparisons](../../experiments/id-bandnull-coincide.md) after keeping one view leaves 143 matches in 17,112 eligible pairs against 52.27 expected under random reassignment within the original categories. The excess falls from 1.743 to 0.530 percentage points. Removing rows also removes comparisons with third rows and changes the reference distribution. The result with both social unit and catalogue ID held fixed changes little, from 0.390 to 0.383 points. That grouping includes unassigned ID zero. The [earlier credit audit](https://github.com/DenisSergeevitch/whales2human/pull/3124) concerned a different set of labelled calls.

This qualifies the all-dates sensitivity analysis. The original slash-only comparison changes much less, from 0.511 to 0.485 points. The slash format also occurs in 2015 and 2016, so we used calendar years for the separate historical test. Neither analysis changes the Pacific result.

## Looking up a name on an earlier date

[Historical check](../../experiments/id-bandcopy-coincide.md) · We used 2005–2012 calls with a single usable catalogue ID and removed exact same-day copies. Among references from at least two calendar days earlier we required the same social unit, type and click count, at least two candidate names and just one matching name. We used the same 2 ms tolerance without adjusting it. This lookup assumes the unit and type are supplied.

Of 1,508 queries, 979 had competing candidates. **40 received a name, 33 agreeing with the catalogue and seven disagreeing.** One wrong answer occurred among 141 competing lists missing the query name. Low coverage limits the usefulness of this rule. The historical table lacks recording identifiers and onset times, so it cannot separate close repeats within a day. The catalogue labels themselves can reflect timing judgements.

Neither comparison identifies the emitting whale independently. The next test needs timed recordings with independently assigned sources, including cases with no true candidate. No listener behaviour was scored.
