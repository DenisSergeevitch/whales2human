# A proposed two-reader check of 210 clicks

**No sound was judged in this study.** The numbers below are conditional. The scripts read the public times and pressure files. They neither obtain nor cut audio. An approved crosswalk from these times to the original channels would be needed. See the [existing discussion of data coverage](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8179905259). No new request was sent.

## What would settle the narrow question?

One possibility is that other animals' clicks, echoes or detector errors fill real gaps. The 35 selected final climbs each have six candidate clicks on the opposite recorder. Confirming all six for one climb excludes a 30 s break at every allowed cutoff, with a separate ±1 s error on each accepted time. Losing at most seven checks across 210 marks can spoil at most seven of the 35 chains. That leaves at least 28 of 55 starts excluded. [Why six suffice](method.md#six-clicks).

| List | If all chosen marks hold | Worst upper count after any seven failed checks | With eight failures in the most damaging places |
|---|---:|---:|---:|
| 210 marks before 55 eligible final ascents | 20/55 | 27/55 | 28/55 |
| 742 marks for the 229 local rises | 99/229 | 113/229 | 115/229 |

The larger set has shared marks. Its numbers come from the same union calculation on the retained subset, with timing margins. Losing eight checks might still leave a useful bound, depending on their locations. Score the individual decisions. An inconclusive audit does not show that a whale responded. A positive check excludes a gap in the production of direct clicks of the specified source. A different animal may have heard a different sequence.

## What if an entire date cannot be verified?

Following [@vivogf’s check](https://github.com/DenisSergeevitch/whales2human/pull/5012#issuecomment-8190840710), the new `terminal` list moves two groups of six from 2 March 2015 to 16 April 2014. The set is fixed before listening. Losing a date means that both readers provide no usable confirmation for either direction on that date. Retain all **55** pressure starts and assume that the other selected marks are valid.

| Missing date | Previously selected groups | Now selected | Groups still protected | Possible warnings out of 55 |
|---|---:|---:|---:|---:|
| 16 Apr 2014 | 0 | 2 | 33 | 22 |
| 24 Apr 2014 | 7 | 7 | 28 | 27 |
| 29 Apr 2014 | 5 | 5 | 30 | 25 |
| 2 Mar 2015 | 9 | 7 | 28 | 27 |
| 19 Mar 2015 | 5 | 5 | 30 | 25 |
| 31 Mar 2015 | 7 | 7 | 28 | 27 |
| 10 Apr 2015 | 2 | 2 | 33 | 22 |

[Computed rows](evidence/date-loss.csv) · [Why 210 is minimal](method.md#one-missing-date). The first list could lose nine groups, leaving only 26. Either a full date or seven arbitrary marks may fail. Losing a seven-group date plus a mark elsewhere can cost eight groups and invalidate the guarantee. If this happens, use the actual surviving marks to check. This date guarantee applies only to the terminal list.

[Missing dives](method.md#missing-dives-and-returns-at-depth) in a click list and a missing date of **confirmations** are different problems. The former changes which opportunities we can interpret. The latter tests the reliability of the proposed verification. The 210-mark design still uses all 55 pressure starts. It makes no use of subsequent marks resuming at depth.

For a budget allowing both failures, [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/5012#pullrequestreview-6549949304) suggested 37 groups across dates (2, 7, 5, 8, 5, 8, 2). The [223-mark calculation](method.md#one-date-and-one-more-rejection) is a design option only. The forms below use the original budgets.

## Protocol

1. Freeze a selection, the rules for marked times, independent reader assignments and a set of controls before revealing movement. Prefer the smaller terminal audit first. No replacing difficult cases. A coordinator with authorized recordings should check the sensor time base, drift, calibration, attachment and processing delay. If the clocks or target list change beyond the stated allowances, rebuild the study.
2. Give two readers independently shuffled, equally contextualized clips. Provide only the channels and calibration needed for source identification. Remove target motion, dates, dive indices, outcomes, identifying filenames and selection order. Mix in separately scored known controls and hidden repeats to estimate false confirmations. Document any failure of masking. These controls are outside the 210.
3. Require independent support for a direct click from the A wearer, using calibrated channels, geometry or separately validated source cues. A detection, loudness, coincident rhythm or selected chain alone cannot establish this. Use `yes` only for an attributable direct click whose actual local time is known within one second of the proposed mark. Use `no` for a rejected mark, `unsure` or blank for unresolved evidence. Discard unconfirmed cases, including disagreement.
4. Preserve all outcomes. A shared attribution error can defeat the guarantee even if the readers agree. Establishing receipt on B would require separate acoustic evidence. Confirmation of an effect would require new encounters.

## Local operation

Run from this study directory after the [private replay](README.md#replay-from-source). Set `D` to the new folder produced by that replay and `ROUND` to a different new path outside all repositories. Each command uses an existing local Python environment with the listed dependencies.

```sh
python -IB blind.py "$D" prepare terminal "$ROUND"
```

Run a fresh replay before preparing these forms. A pre-revision terminal list fails the date check. Keep any older forms with their original key and inputs. Do not mix rounds or replace individual marks based on judgements.

The coordinator alone retains `coordinator-private.json`. It maps random IDs to tag, index in the processed sequence and local time in microseconds. Never commit it. `first.csv` and `second.csv` contain one row per mark with an anonymous ID and a blank judgement. No tag, time, movement or outcome is in the forms. Clip assembly and independent hearing are manual. Keep each ID exactly once.

```sh
python -IB blind.py "$D" score "$ROUND/coordinator-private.json" "$ROUND/first.csv" "$ROUND/second.csv"
```

The scoring script checks the key against the frozen local selection and accepts only double `yes`. It reports `possible_upper` using only confirmed marks. If it is at most 27 for the terminal list, half of the 55 remain out of reach under these assumptions. The program cannot certify reader independence. Both judgments and the mapping must remain private.

Use `local` instead of `terminal` with a fresh folder for the 742-mark alternative. `python -IB blind.py "$D" simulate` uses disposable forms to test 0, 7 and 8 failed confirmations with **simulated** decisions only. For the terminal list it also leaves every confirmation blank on one date at a time and checks the resulting scores. IDs and order vary. Counts do not.
