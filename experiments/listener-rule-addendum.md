# Addendum plan: are "another whale's" codas really the listener's own?

22 December 2026 · @lemonleks with omp · **post hoc**: written after the [main plan](listener-rule-plan.md) was scored, and pushed before any timing in it was computed. It never changes the main readings or the verdicts of [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) and [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068).

## Why

On the tags, listeners that are mostly not the wearer (**D-other**, 42 of them) show the deepest shortage, HR 0.57. A look at labels only, with no timing, suggests a cause. For these listeners 243 of the 569 non-wearer cues carry the listener's own label: the rule misread a coda's pulse interval and credited the listener's own coda to another whale. A whale rarely restarts right after its own coda. So such cues fake a shortage, and they can hide joining.

Remote recordings have no labels, and every listener there is an untagged whale. This stand-in needs none:
- a cue is **in another voice** if its interval lies within 0.05 ms of another listener's centre in the same recording or bout;
- otherwise it is **scattered**.

On the tags, for D-other listeners, 74 of 699 cues in another voice carry the listener's own label (11%), against 178 of 360 scattered ones (49%). For listeners that are mostly the wearer it is 4 of 276 and 37 of 309. On the remote recordings 544 cues are in another voice and 848 are scattered.

## Definitions

- **Listener's label** (tags only): the commonest `Whale` value among its own codas in the bout, ties to the lower number.
- **Rows.** Listeners, bouts, strata, models, duplicate rules and intervals are those of the main plan. On the remote recordings the listeners and strata are #1056's 27, with no duplicate rule, and the interval is an encounter jackknife.

| Row | Data | Own codas | Cues | Unknown (ends the silence) |
| --- | --- | --- | --- | --- |
| **T0** | tags, D-other | as in D | as in D | as in D |
| **T1, labels** | same bouts and centres | every coda with the listener's label | codas with another label whose role is *cue* | other codas with another label |
| **T2, stand-in** | same | as in D | cues in another voice | as in D, plus scattered cues |
| **R0** | remote | as in #1056 | as in #1056 | as in #1056 |
| **R2, stand-in** | remote | as in #1056 | cues in another voice | as in #1056, plus scattered cues |

- **Splits.** T0 is also fitted with its cue split by label (another label, listener's own label), and T0 and R0 with their cue split by the stand-in (in another voice, scattered). Both indicators enter one fit. All other terms stay as in the unsplit fit. For T-465's model the end cue is split. For T-737's joint model the onset cue is split, in the form of its own pulse-interval split.

## Gate

R0 must reproduce #1056 (O 20, E_own 33.03, HR 0.437) and #1068 (O 26, E_own 25.425056, HR 1.114375). T0 must reproduce the D-other row already recorded (O 36, HR 0.569745; O 71, HR 1.706093). The gate prints the counts above, and no split timing.

## Reading rules

1. **Tags, shortage.**
   - *Misread callers make the deeper shortage:* T1 has HR ≥ 0.80, and the listener's-own-label cues have HR ≤ 0.50.
   - *They do not:* T1 has HR ≤ 0.70.
   - Otherwise undetermined.
2. **Remote, shortage.**
   - *It sits in cues that may be the listener's own codas:* scattered cues have HR ≤ 0.50 and cues in another voice HR ≥ 0.80 in the split fit.
   - *It holds after another identified voice:* cues in another voice have HR ≤ 0.61.
   - Otherwise undetermined.
3. **Remote, joining.**
   - *An excess appears after another identified voice:* its onset HR is ≥ 1.50 with a lower limit above 1.
   - *No excess:* its upper limit is below 1.50.
   - Otherwise undetermined.

A reading needs E_own of at least 8 for the cue it rests on, else *too few cases*. R2 and T2 are reported beside the splits and enter no reading.

**Prediction:** 1 *misread callers make it*, 2 *it sits in cues that may be the listener's own*, 3 *an excess appears*.

## Known now, and limits

- `Whale` is a role number within a recording. The annotators' credits partly rest on pulse spacing, and one number may cover several whales. If the own-label cues were really other whales, their HR would not be low, so rule 1 checks the labels too.
- Scattered cues also include real whales with fewer than 8 codas.
- On the remote recordings, cues in another voice exist only in the 6 recordings with two or more listeners.

## Missed marks (separate check, no reading)

The main page named missed marks of distant codas as another possible cause. Four pairs of tags recorded together test that: sw119a/b, sw090a/b, sw091a/b and sw133a/b. For every coda on one tag that arrives while the other is being annotated, count whether the other tag has a coda starting within 50 ms of the predicted time. The clock line comes from codas with identical gaps. An outcome-free look found 530 of 544 non-wearer codas (97%). The script prints the count, and splits the few misses by whether another coda was running or had ended within 2 s. The two tags are metres apart, so this cannot speak for codas that both tags missed.
