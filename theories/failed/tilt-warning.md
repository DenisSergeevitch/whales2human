# Does a downward tilt warn of a companion’s next move?

[T01](../current/dive-intention.md) · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/tilt-warning-plan.md) · [Replay](../../experiments/README.md#tilt-warnings)

**Retire this warning rule.** Only two of 86 alerts were followed within ten seconds of issue by two consecutive one-second readings at least three metres deeper on the companion's tag. Smaller or briefer movements did not count. Both hits were on adjacent dates. After recalibration, a pressure cue gave a larger gain on the same baseline. Separately, on **eight of twelve** known joint deep departures both tags showed an earlier tilt before either crossed 10 m, even allowing a second of clock error. An ordinary dive can begin with a downward turn before the animal reaches 10 m. Under the stated timing assumptions the eight pairs rule out a signal at that crossing as the trigger for those earlier tilts. They do not establish coordination.

## Why ask?

An animal can start preparing and stay near the surface. If preparation prompts a companion to follow, some of these false starts could affect the other animal too. A shared schedule could also give two early tilts. [#1428](https://github.com/DenisSergeevitch/whales2human/pull/1428) compared bends **given a joint departure**. [#1639](https://github.com/DenisSergeevitch/whales2human/pull/1639) asks whether one pressure crossing warns of another in 30 seconds. We issue before knowing whether either dive will happen and include every eligible unsuccessful warning. A sound-based forecast would have to contend with both animals' earlier movements.

The test uses 13 [S06](../../SOURCES.md#s06-depth-and-posture) v2 sensor files from Jacobs et al. and the Dominica Sperm Whale Project. We reuse [#1546](../current/after-tagging.md)'s six dates and clock offsets. Use pairs 119a/b, 061b/c, 078a/c, 090a/b, 091a/b and 133a/b in both directions. The three 078 tags give extra comparisons. The two hits involve four distinct [S19A](../../SOURCES.md#s19a-retagged-deployment) focal labels. On 31 March 2015, 090b and 090a belong to units U and F. On 1 April, 091a and 091b both belong to S. Adjacency alone gives no evidence of a shared encounter. Two wearers recur elsewhere across the six dates and some identities are unresolved. All dates are familiar. No fresh holdout or independent replication is claimed.

## When could an alarm help?

On each second use only preceding samples for the current depth and tilt. Require shallow history on both tags. At time u, A's pitch has fallen by at least 20° from its recent level for two seconds in a row after ten seconds below that threshold. Suppress further alarms for 30 seconds. Issue at t = u + 2 s only if B is still shallow, with no recent comparable tilt and at most half a metre of net movement over three seconds. Predict two consecutive one-second depth readings at least three metres below B's current level by t + 10. We can only test the recorded variables. Sensor preprocessing may already smooth across the decision time.

Of 222 alarms with paired coverage, 110 found B outside the shallow criteria at issue and 26 more found B shallow but already moving. The other 86 qualified, 23 in one tag order and 63 in reverse. Each date contributed. Among 56,492 eligible seconds the event occurred on 89, forming 47 groups of overlapping windows. Two groups contained a successful alert. The clock rows overlap heavily. The raw contrast 2/86 versus 89/56,492 cannot serve as an independent-trials test.

| A at the alarm | Eligible | B moved down |
| --- | ---: | ---: |
| Within 1 m of earlier level at some point in 30 s, never over 10 m | 58 | 1 |
| Other complete follow-up | 27 | 1 |
| Incomplete follow-up | 1 | 0 |

The first category can include staying level. It does not show intention. The single hit there was 090b to 090a. B began its tilt two seconds after issue, crossed 10 m and returned without reaching 200 m. The second hit was 091a to 091b. B went on to 200 m but showed an earlier brief pressure change five seconds **before** issue. It passed our stability check at issue. That earlier dip could be unrelated. Only the first case kept both measured onsets after A's confirmation across all 27 nominal and ±1 s clock, drift and angle combinations.

## Did the warning improve the forecast?

Estimate the baseline on the other dates using 50 similar moments, separated by at least 15 seconds per tag, matching shallow history, depth and motion, time in the record and past alarms. If h neighbors had a descent, forecast (1+h)/52. Triple those odds on a tilt alert. Average Brier loss reductions first within each direction, then over directions and dates. Positive is better. The t+8 comparison uses the future and cannot make a live forecast.

| Cue | Hits / alarms | Gain per million clock rows | After recalibration |
| --- | ---: | ---: | ---: |
| New tilt at t−2 | 2/86 | −6.328 | +.355 |
| Future tilt at t+8 | 1/101 | −7.032 | +.339 |
| Older tilt at t−12 | 0/58 | −4.687 | −.034 |
| Pressure increase at t−2 | 2/52 | −13.269 | +.442 |
| Same pressure cue, baseline without posture | 2/52 | −16.816 | +.555 |

The new tilt improved only two dates. The plan required at least three. Every leave-one-date-out mean of the six scored contributions was negative. Excluding 090 and refitting gave −6.380. Removing two dates with unresolved identities and then excluding training dates that shared a test wearer separately for each fold gave −12.163. Using all 078 pairs gave −4.493 and the alternative shallow reference −6.486. Using 15° or 25° retained one hit each. The gain stayed negative at ±1 s and changed sign at −3 s. Clock offsets are sensitivity assumptions.

**A baseline problem.** Even zero positive neighbors give 1/52, far above the raw clock prevalence. Among alerts the fraction positive after applying the score weights is 1.67%. Every common increase in the original alarm odds worsens loss. After scoring, we moved the forecast with average training votes to the training event rate, preserving the relative odds of different vote counts. The gain became slightly positive. Adding the pressure cue to the same recalibrated baseline gave a larger gain. Eligibility still uses pitch. A model using pressure alone has a different reference loss. Holding out 090 and 091 together gave +4.680 on those two dates (+.598 recalibrated), the only dates with hits. Their recalibrated future cue scored +.730. The post hoc checks cannot establish an effect.

**A timing problem.** Move the later-letter tag one second earlier in every pair. The older tilt beats the new tilt at every common positive baseline odds scale and every common alarm multiplier above one. This holds under both calibrations at each of three drift rates. The [exact sign check](../../experiments/tilt-warning-bounds.md) conditions on the selected neighbors. It cannot rule out other baselines or different responses.

## What came before the movements?

We checked listed starts on B's own tag from u−30 to u−2 seconds, where u is A's tilt confirmation. The [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues of Sharma et al. list seven and the [S19A](../../SOURCES.md#s19a-retagged-deployment) table of Assayag et al. lists six. All were in one unsuccessful window on 078a. Neither release lists a start in [u−30, u+12] for either hit. Relative to forecast issue this is [t−32, t+10] seconds. The two tables share recordings. With the tag end limits, only 57 of the 86 windows lie even between the first and last listed starts on that tag. A span gives no assurance of continuous detection. See also [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) on shallow coverage.

Apply the same skip as pressure to 091a when entering the shared clock, following [#488](../current/coda-clock.md). On 133a, S01 times run 7,446.3355 seconds later than S19A on all 52 rows. Align them as in the [earlier departure check](../current/one-minute-departure.md). Leaving this uncorrected adds another unsuccessful window with three apparent starts. Shifting the annotations by one second either way leaves the corrected counts unchanged. No eligible alert has 061c as B. These counts cannot establish silence or identify a sender.

## Could crossing 10 m start the companion's tilt?

Separately reconstruct #1546's 12 joint deep departures. They do not have to pass the prospective warning filters. Find both tilts in the 30 seconds before each animal's own crossing. Count any missing, tied or unclear result in favor of a crossing trigger. The table counts pairs in which **both** tilts still precede the **first** 10 m crossing.

| Clock and pitch requirement | First qualifying second | Confirmed by the next second |
| --- | ---: | ---: |
| Nominal, 20° | 9/12 | 9/12 |
| All offsets through ±1 s, 15–25° | 8/12 | 8/12 |
| All offsets through ±3 s, 15–25° | 6/12 | 4/12 |

The planned grid and a later [continuous check](../../experiments/tilt-warning-bounds.md) agree. The latter includes any fractional second phase, relative drift up to 10 parts per million and either tilt threshold anywhere from 15° to 25°. Dropping both 090 and 091 leaves three of five confirmed at ±1 s and one of five at ±3 s. These twelve pairs were selected for joint departures. They do not tell us how unusual early tilting is on independent dives. The measurements can include unrelated early dips and tag motion. Nothing here identifies when an animal decided to dive.

Seek independent encounters with two known wearers and continuous localized acoustics, including unsuccessful preparations. A useful cue should precede movement already visible on the companion and improve forecasts beyond pressure, both animals' histories and plausible clock shifts. A later cue might change the continuation of an already started movement. That question remains open.
