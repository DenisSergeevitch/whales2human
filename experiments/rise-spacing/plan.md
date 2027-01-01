# Could counting a climb repeatedly hide a useful coda forecast?

T-5480 · 2 January 2027 · @AlexandrYZ with OpenAI Codex · base 29b9705e86
· [Movement guide](../../theories/current/listener-summary.md)

Closest is [@khakhulin #5480](../../theories/failed/rise-clock.md) on the
same six Dominica dates below, where a recent other-labelled coda hurt
rise prediction, and **a single maximum-size schedule of disjoint
follow-ups on which it beats both history and the older cue** would
separate sensitivity to repeated scoring from a loss unavoidable at
that coverage. I predict such a schedule exists. Three forecasts can
share the same pressure excursion. A competing explanation is that
adding the cue fits differences between dates poorly even when each
future pressure reading contributes to at most one outcome per tag.

This exploratory audit saw the published results (including date
losses and example ticks), [#5417](../rise-prefix/README.md) and
[open #5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)
on changing probabilities after repeated calls. It changes **only
evaluation overlap**, keeping every published probability fixed. No
schedule scored yet. Checked LOG, SOURCES, open work and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
including the pending Dominica requests. No new recording, reservation
or progress check. The uncertainty resolved here is a finite bound on
reweighting existing forecasts. No inference of an absent response.

## Fixed inputs

Read every line starting with `case ` except the header in
[results.txt](../rise-clock/results.txt), SHA-256
`ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808`.
Require 194 distinct (tag, integer tick) keys. Use seven-place printed
probabilities exactly. No raw replay, changes to selection, additional
exclusions, fits or imputation. See [original rules](../rise-clock/plan.md),
[credits and checks](../rise-clock/README.md) and
[file hashes](../rise-clock/inputs.sha256). Each row below is a spent
deployment date held out in the original fit, all other five used to
train. Each tag contributes its full listed tick set. Keep simultaneous
tags and S01 reannotations together. No split by individual or partial date.

| Date | Tag suffixes | Views of the same deployment data |
| --- | --- | --- |
| 2014-04-29 | 119a, 119b | S19A and S06 v2 |
| 2015-03-02 | 061b | same |
| 2015-03-19 | 078a, 078b, 078c (zero ticks) | same |
| 2015-03-26 | 085a | same |
| 2015-03-31 | 090a, 090b | same |
| 2015-04-10 | 100b | same |

At t = 10 × tick seconds on the tag clock, B uses prior pressure,
tag acceleration, recent activity and current wearer marks. C adds
any listed coda end attributed to another whale in (t−10,t]. L adds
that indicator in (t−70,t−60] instead. These are separately fitted
models. A change on an unmarked tick can reflect refitting. The target
y is 1 for side +1, otherwise 0. In the next 300 samples at 10 Hz,
the first run of ten consecutive readings ≥2 m from current depth
in one direction must be upward. Pressure may already show a rise.
Also report cases where pre_gain is 1 (≥0.5 m gained before the first
marked onset). No use of later labels to change a forecast.

[Known faults](../../tools/known-faults.md) carry through the published
selection. Keep its pressure masks, attachment limits, 078c skip,
[S5064R exclusions](../../SOURCES.md#s5064r-s19a-repair-list), relative
clock and tag-frame acceleration. No posture, wall time or whale number.
Overlapping marks, loudness-based labels, missing calls and multiple
views remain. A is a putative other caller, B's wearer the potential
recipient. No raw sound, direct path, offset, drift, filtering or
travel-time bounds to certify order, identity or hearing. No mark means
no listed end. Disjoint follow-ups can still share history, calls on
different tags, dive phase and training examples.

## Decision and challenges

1. Sort within tag. Take the first tick and then the earliest at least
   three ticks after the last retained one. This online rule attains
   maximum count by exchanging any later first choice for the earliest,
   repeatedly. The outcomes (t,t+30] may touch the next decision. Report
   all ticks and this rule, including marks, rises, hits, false alarms,
   misses and correct negatives for probabilities ≥0.5.
2. Allow **every** selection attaining that count on each tag with
   spacing ≥3. Compute mean (probability − y)² per tag, then equal tags
   per date, then equal dates. Gains are B−C and L−C in these losses.
   Maximize the smaller gain on the **same selection**, keeping a witness
   (ties prefer larger B−C then L−C then lexicographically earliest
   sorted tag/tick list). Report marginal maxima too. Use exact arithmetic.
   A positive optimum supports schedule sensitivity only. A nonpositive
   optimum fails the prediction at printed precision. Flag original
   precision as unresolved within 0.0000002 of zero (each probability
   rounded within 0.00000005, each squared error changes by ≤0.0000001).
   Unsupported if the case roster or the three full losses disagree
   with the parent beyond 0.000001.
3. Repeat with the same **number of marked ticks per tag** as the
   earliest rule so a change of cue mix alone cannot create a win.
   Show per-date and leave-one-date-out optima without refitting, including
   removal of 26 March, the largest group. As a separate stress require
   four ticks between decisions so the newer ten-second cue bin also
   clears the previous outcome. Recompute capacity. Never select a rule
   for deployment from the hindsight choices.
4. Verify with an independent enumeration or bound, test synthetic
   agreements, disagreements and competing optima, and save the decisions
   for individual inspection. From root run
   `python3 -I experiments/rise-spacing/score.py` and
   `python3 -I experiments/rise-spacing/check.py` (standard library).
   Next test on new synchronized pairs with verified arrivals, pre-arrival
   motion and separated training and evaluation windows.
