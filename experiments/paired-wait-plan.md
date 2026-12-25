# T02 · Do two recordings give a return forecast extra weight?

@ZabelinK with OpenAI Codex. Exploratory sensitivity analysis of
[vezmenov’s #469](https://github.com/DenisSergeevitch/whales2human/pull/469).
We have already seen all four dates and the primary weight comparisons.
This plan records that work before branch replay and specifies new controls.

Use the same [S19A annotations and S06 pressure series](../SOURCES.md)
and [#244 clock alignment](https://github.com/DenisSergeevitch/whales2human/pull/244).
A and B refer to the other and focal recorder’s wearer labels. A timing
match cannot resolve conflicting caller credits or establish a listener.
At quarter seconds 1 through 20 after a B call ends, predict a marked B
start in the next quarter second. Require both annotation spans, no B
restart yet and a later B start in the same recording within 60 s.
Abstain otherwise. This selects on eventual return. Compare B’s own pace,
activity and pressure history against the model adding A’s older activity
and pressure plus the original 0.781 odds multiplier when A’s newest
eligible mark is 0.25 to under 2 s old. Also compare the warning with
each model without it. Fit on three dates, keeping both views together.
Average summed log loss per wait within date, then equally across dates.
Positive gain favors the forecast with warning.

We expect that reducing the influence of matching origins in training
alone will erase the full forecast’s small advantage over B alone. Keep
the same histories and outcomes. Give two views of a linked opening
credited to both wearers half weight each in training, scoring or both.
Determine links from the origins without testing the targets. Then audit
targets and elapsed bins. Keep the 259 other waits at unit weight. Check
ridge scaling, dropping both directions and retaining one physical
direction per affected date. Failure means the advantage survives
half-weight training on unchanged tests. Do not select a winning regime.

Prior calculations found 39 pairs among 337 waits, all 39 next calls
linked in the same elapsed bin. Gain fell from +0.000323 to −0.007849
nats per wait with training changes alone and −0.008179 with both.
The warning still helped within model. The removal check in #469
already shows sensitivity to exclusions. This study isolates training
weight while retaining every test prediction.

**New controls.** Four reused dates, one with 32 of 39 pairs, could give
fragile rankings for many weight changes. Report each date, signs after
omitting one date from the mean and sensitivity to deleting one group
of waits at a time from fitting and scoring. Start a group after a gap
of at least 30 s between successive eligible origins on aligned clocks
within a date. Repeat with 10 and 60 s. Resample whole groups within
each date with replacement, keeping the group count fixed, sharing draws
across original and half-weight training with identical test weights.
Show the middle 95% of the paired change and how often the ranking
reverses in 4,999 refits per gap. Treat these as sensitivity to the
recorded mix, without claiming independent encounters.

Separately, in 4,999 draws per control, halve training weights for the
same number of directed waits per tag and date sampled without replacement.
Then also match on number of scored decisions and whether a start was
scored. Keep all test waits unchanged. Report the fraction of these
shifts at least as negative as the targeted change and the number of
movable weights. Frequent comparable shifts or little freedom to shuffle
would weaken a specific attribution to double credit. These retrospective
controls are descriptive. No null of exchangeable whales is assumed.
