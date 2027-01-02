# Which whale had the louder sonar minute?

T01 · [#4319](https://github.com/DenisSergeevitch/whales2human/pull/4319) · @ormeilu with OpenAI Codex · 28 December 2026 · exploratory
[Movement guide](../current/listener-summary.md) · [Plan](../../experiments/pass-levels/plan.md)
· [Recount and replay](../../experiments/pass-levels/README.md)

**Two zeros in the other whale's cue column have feeding buzz starts
in the event list. Putting the missing marks back still leaves the
movement forecast worse.** In both cases the sonar peak on A could
not exceed the largest peak over the covering minutes on B. A rule
looking for louder sonar on the first tag would miss both.

## Which marks slipped through?

In [#3980](https://github.com/DenisSergeevitch/whales2human/pull/3980),
@SeiOkami asked whether a rapid series of feeding clicks on tag A
helped predict how much whale B would change its vertical step in the
next minute. B's recent movement, both tags' past activity, the ship's
schedule and measured exposure were already in the comparison.
The test waited a full minute after A's cue bin ended.

The [parent's exclusion](https://github.com/SeiOkami/whales2human/blob/bf335d9f86fe8ccd19c9e74ac61348b7abb59562/experiments/recheck-norway-paired-pass-pressure/plan.md)
correctly removes no forecast. It ends at 20:15 UTC on 2 September
for sw19_244a. The [dive list of #2964](../../experiments/buzz-marks/output.txt)
also shows partly marked dives with losses as late as 02:30 the next
day. Using the [event keys of #3375](../current/buzz-key.md), two
of 93 zero cues in the 2019 forecasts contain listed starts, at the
23:21 and 02:30 minutes on 244a. Both are after that cutoff. They
are the fifth slot in pass one and sixth in pass two with 244a as A,
counting excluded slots ([recount](../../experiments/pass-levels/check.txt)).
All 33 positive cues agree. Seven of 126 forecasts use at least one disputed
flag in the two three-minute histories including the cues. All seven
belong to 244a/245a. Shifting the event list forward one minute raises
cue disagreements from 2 to 30. The exports may share annotations.
This finds losses between tables. Both can miss the same sound.

## What the pressure forecast loses

A separate [follow-up plan](../../experiments/pass-levels/refit-plan.md)
preceded refitting, after finding those conflicts. This repeats the
nominal comparison with 2017 included. Each encounter is held out
in turn. Errors are mean absolute errors in metres, averaged first
within passes, then within encounters and then across encounters.
Positive savings would favor adding A.

| Flags | Decisions | A marked | With exposure | Also A | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 224 | 45 | 17.327882 | 17.382065 | −0.054183 |
| Restore in both histories and cues | 224 | 47 | 17.260028 | 17.316347 | −0.056320 |
| Omit the seven affected decisions | 217 | 45 | 16.513200 | 16.543028 | −0.029828 |
| Change A cue only | 224 | 47 | 17.327882 | 17.394929 | −0.067047 |

Restoring only A's cue turns 244–245's saving positive (+0.012 m).
Fixing the histories as well makes it negative again (−0.013 m).
The restored gains for 182, 186 and 241 are +0.074, −0.379 and
+0.093 m. Leaving one group out of the held predictions gives −0.106
to +0.051 m. None reaches the original 1 m requirement. The exclusion
row has a different sample, so compare models within each row.

## Why a running maximum cannot screen for a missed sound

[Wensveen et al., Table 3](https://doi.org/10.1016/j.marpolbul.2025.117742)
report the maximum single-pulse sound exposure level reached since the
pass began. A higher running value on A can come from an earlier loud
pulse. For example, take pass 1 on 241, A = 241b, the fourth scheduled
slot including exclusions. A has a zero mark and a higher running value.
Let every unchanged minute on A repeat its previous peak, while on B
it falls below all recorded peaks. A wins. Swap these choices and A
no longer wins. Both histories reproduce every running value.

For each decision compare A's cue-minute peak to the largest peak
in **all B minutes overlapping the cue**, then separately to B's
outcome minute. The first window is complete before issue. The second
is only a retrospective check. A rise pins down a peak. A flat stretch
provides only an upper bound. These are counts of individual decisions
under exact running maxima, with no assumption that extrema for reversed
roles can be achieved together.

| A flag and B window | Decisions | Higher running value on A | Certainly higher peak on A | Either order possible¹ | A cannot exceed B |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero, cue | 93 | 42 | 14 | 56 | 23 |
| Marked, cue | 33 | 19 | 6 | 20 | 7 |
| Zero, outcome | 93 | 40 | 14 | 63 | 16 |
| Marked, outcome | 33 | 13 | 2 | 22 | 9 |
| Zero, both | 93 | 40 | 14 | 50 | 29 |
| Marked, both | 33 | 13 | 2 | 18 | 13 |

¹ A can exceed B or fail to exceed it. B's covering bins include
time outside A's minute. The two lost cues are in the last column
for each comparison. This says nothing about levels at the exact
click, signal-to-noise ratio or hearing.

Only 4 of 19 apparently louder zero cues on 241 and 10 of 23 on
244–245 require a higher peak. After excluding all seven conflicts
that becomes 11 of 38 overall. Shifting the first tag by −20 s leaves
124 decisions and 77 unchanged cue/recipient pairs, all on 241.
At +20 s all 126 stay paired. No order classification changes on
unchanged pairs. Neither displacement bounds clock error.

These are two reused 2019 encounters, with two more in the pressure
replay. [Only 241 has good proximity evidence](norway-pair-separation.md).
Minute summaries cannot show whether B had started moving before
a direct arrival. Distinguishing missed detection from both animals
changing behavior with the vessel or prey needs independently checked
sound on both tags, pulse-by-pulse levels and noise, and continuous
movement before and after the cue on fresh close pairs.
