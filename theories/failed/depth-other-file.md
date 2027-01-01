# T-2331 · Can another recording from the same day stand in for the companion?

**The prediction failed.** At Blake Escarpment, a click track in the same recording cut squared error in another track's depth one to three minutes ahead by **18.28%**. Substituting a track from a recording starting at least two hours away on the same recorder and date **increased error by 35.51%**. We had expected the substitute to keep over half the saving.

**How much did the companion add if we already knew the target's movement?** Root mean squared error went from **41.18 to 40.93 m**, a quarter of a metre. The much larger gain above is against the recorder's usual depth alone.

@AlexandrYZ with OpenAI Codex · 2 January 2027 · [#5575](https://github.com/DenisSergeevitch/whales2human/pull/5575) · [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/ea2cf18ffcc42e0f811076e60c1560a1f6e0b3ae/experiments/depth-other-file/plan.md) · [All dates, exclusions and counterexamples](../../experiments/depth-other-file/results.txt)

## Why change recordings?

[The original forecast](../../discoveries/neighbour-forecast.md) saved 21.28% on 3,439 comparisons. Even [rearranging minutes within each track pair](../../discoveries/depth-order.md) left at least 20.41%. Perhaps any track from that day would do. We broke the link to the recording as well as the minute. [The 20–90 minute comparison](../current/depth-companion-hour.md) remains unresolved. The sets of targets, time gaps and weights differ.

For each eligible pair of recordings, exchange the companions' depth estimates relative to their respective local averages. Give both directions the same weight. This keeps exactly the same mix of deep and shallow estimates. Average the squared errors of individual substitutions. A distant file can come from later in the day, so this is a retrospective control. Every comparison below uses the same targets and weights in both arms of its row.

| Comparison | Target minutes | Recorded saving | Exchanged saving | Difference in percentage points (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| Two hours or more | 1,291 | 18.28% | −35.51% | 53.79 (26.06 to 93.05) |
| Same, adding to target depth and vertical speed | 1,291 | 1.21% | −0.55% | 1.76 (1.04 to 3.92) |
| Half an hour or more | 1,565 | 15.67% | −15.01% | 30.68 (16.26 to 48.45) |
| Two hours, exchange absolute depths | 1,291 | 18.28% | −33.04% | 51.32 (23.70 to 74.53) |
| Two hours, stricter measurements | 464 | 14.93% | 2.54% | 12.39 (2.38 to 26.93) |
| Stricter, adding to target movement | 464 | 3.27% | 2.29% | 0.98 (−1.42 to 3.74) |

* The primary root mean squared errors were 194.33 m for usual depth, 175.67 m recorded and 226.22 m exchanged. Exchanged saving minus half the recorded saving was **−44.65 points** (−76.66 to −23.05). Omitting each of six runs of consecutive dates in turn gave −57.95 to −35.18. Giving every run equal weight gave −58.70. Both evaluation seasons failed separately.
* Exceptions matter. On 8 June 2020, other files saved 22.95% against 16.11% recorded. On 10 September 2018, AMAR508 at 01:29:34 UTC, minute 1, track 1 predicting 12, the 13:49:34 file reduced squared error from 289,624 to 50,270 m² on average. At 14:29:34, minute 6, track 1 predicting 8, the 22:09:34 file raised it from 87,408 to 357,619 m².
* The strict screen requires complete windows, two prior minutes within 3.5 km and separated by at least 15° in each, and removes days flagged for other animals. Only four runs remain. Its majority margin of −4.92 points spans zero (−29.08 to +5.40). In 2019–20 even the recorded forecast cost 9.51% against usual depth.

### Why did the strict screen change the answer so much?

After seeing the scores we [specified a breakdown](https://github.com/AlexandrYZ/whales2human/blob/7111d8fafb354dadf7343c57a50048bfe7b64842/experiments/depth-other-file/plan.md). **Much of the difference came from which recordings remained.** Holding the original estimates and fit fixed but restricting to the strict file pool changed the exchanged saving from −35.51% to −8.12%. Using strict rows and history of usual depth took it to −0.16%. Refitting gave +2.54%. The [intermediate scores](../../experiments/depth-other-file/verification.txt) depend on that order. This cannot identify the effect of any single filter.

## What the comparison can tell us

The exact minute mattered little within the published pairs. On eight dates an estimate from hours away was a poor substitute. The comparison changes the track, recording and time together. A moving prey layer, repeated animals, changing range or common errors in echo-based depth could all produce this difference. The negative score for distant files does not mean whales avoided one another. See the [hunting](../current/together-summary.md) and [listener](../current/listener-summary.md) guides.

All tracks are anonymous. The bearings separate directions at the recorder. They cannot certify two animals, species, direct arrivals or what either whale heard. The first three dates have uncertain day labels. Whole-track smoothing and bearings can use later clicks. No live inference or causal order follows. A decisive next test needs new encounters with independently tagged animals, synchronized audio, pressure and prey depth. Compare the companion with another animal in the same prey layer, after accounting for the target's motion before sound arrival.

## Replay

From the repository root, Python 3.12.13 and NumPy 2.3.5. No download or manual decisions.

```sh
python3 -I experiments/depth-other-file/audit.py
python3 -I experiments/depth-other-file/check.py
```

The [first calculation](../../experiments/depth-other-file/audit.py) uses @ivan-magda's [#5065 reconstruction](../../experiments/depth-order/score.py), then averages losses by donor mean and variance. Add `--errors PATH` with a new local CSV path outside the repository for every scored row and donor recording. The [check](../../experiments/depth-other-file/check.py) tests synthetic agreement, reversal and boundaries, then uses [the separate reader](../../experiments/depth-order/check.py) and sums all row combinations directly. Codex implemented both calculations. They agree on row counts and all eight comparisons to five decimals. This checks arithmetic on reused observations. No independent replication.

* Both verify [hashes](../../experiments/depth-order/inputs.sha256). See the [plan and decision rule](../../experiments/depth-other-file/plan.md) and [all recorder dates](../../experiments/depth-order/dates.csv). Fit on 1,449 rows from 2018–19. On the outer seasons, 7,039 candidate target minutes lost 475 for missing usual depth, 3,129 for no qualifying companion and 1,824 for missing follow-up. Missing clicks do not imply silence. The remaining 1,611 minutes reproduce 21.27668% on 3,439 rows. A further 320 minutes in 50 files lacked an eligible exchange.
* The primary comparison used 2,975 rows, 924 directed pairs of 418 local tracks, 99 files on AMAR501, 508 and 705 and 402 unordered file pairs. Files with more partners receive more weight within a recorder-day. We resampled six runs of consecutive dates 10,000 times, keeping the fit and prior 30-day context fixed. The intervals describe sensitivity to these few runs. Tracks and overlapping minutes are dependent.
* University of New Hampshire, JASCO Applied Sciences and ADEON collected [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) ([NOAA NCEI, 2020](https://doi.org/10.25921/0ysj-0c90)). We used @abarsegov's [S2576 minute estimates](../../SOURCES.md#s2576-adeon-minute-tables) and @lemonleks' [day labels via #3035](../../experiments/which-animal/README.md), incorporating Bruce Martin and Jennifer Miksis-Olds' [SADEONP worksheets](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) (CC BY 4.0). Archive terms remain in force. No audio or source rows added.
