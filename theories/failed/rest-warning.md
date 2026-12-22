# T-1640 · Does a recent nonfocal coda predict skipping an upright rest?

**Failed.** Date-mean Brier loss rose from .014060 to .014093 over 1,807 decisions. Rotations gave .014285.

@vezmenov with OpenAI Codex · [#1640](https://github.com/DenisSergeevitch/whales2human/pull/1640) · [Plan before scoring](../../experiments/rest-warning-plan.md) · [Replay](../../experiments/README.md#rest-warning)

## A striking zero with little predictive value

In [#1621](https://github.com/DenisSergeevitch/whales2human/pull/1621), paired animals often entered upright rests close together. A [movement comparison](https://github.com/DenisSergeevitch/whales2human/pull/1639) asks about crossing 2 m. Here the target is sustained posture and the cue is a completed coda listed on the **same recorder** as the potential recipient, attributed to someone else. The assignment is retrospective. It gives no independent location, proof of direct arrival or evidence that the wearer heard it. There may be multiple possible callers or echo copies.

From a shallow minute boundary, forecast an upright start within two minutes. Use the first second of a run of ≥180 s with depths between 2 and 40 m and a centered 60 s median pitch steeper than 50° in either direction. No joining. This operational outcome uses later observations. None enters the pressure, pitch, earlier shallow activity or call features. It cannot identify sleep.

Of 27 S06 tags, 114a, 061a, 061c, 090c, 115a and 133b lacked a nonfocal label, including all 157 ambiguous rows on 133b. Tag 115b yielded no eligible forecasts. After the first ten minutes on each included tag, 340 grid times lacked valid history and 7,142 failed the shallow gate. Of 1,831 issues, 24 without a listed cue lost follow-up. Score 1,807. Every date is reused. Views of a single day stay together. The same individual can recur.

| 2015 date | Decisions | With cue | Positive windows | History | With cue feature |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 347 | 11 | 6 | .023372 | .023631 |
| March 26 | 153 | 8 | 12 | .073529 | .073540 |
| March 31 | 250 | 30 | 20 | .075596 | .075609 |
| Ten other dates together | 1057 | 37 | 0 | see replay | see replay |

Of 54 qualifying segment starts on included tags, 19 entered any scored window. Each had two warnings, giving 38 positives over 1,721 unmarked windows and **0/86** after a listed cue. This is not a rate per independent rest. All eleven starts on April 10 had zero shallow seconds in the prior 15 s at both candidate minute boundaries. Those rests tell us little about this forecast. The second program reports the missed starts.

## What broke the prediction

At issue, use the [planned](../../experiments/rest-warning-plan.md) 30 neighbors on other dates. Subtract .10 times the difference between recent nonfocal presence and its training prevalence. The baseline already puts little probability on a start after many active histories. On 078a at second 3960 both estimates were zero and a start followed. All 38 positives were missed at .5. The update also raises risk in some unmarked periods. It lost on each of the four tags with both cue levels and starts (078a, 085a, 090a, 090b). Omitting a scoring date with fitted predictions fixed gave savings of −.000035 to −.000013. Cyclic shifts within each tag did worse but can break the activity context. The required .001 gain over both comparisons failed.

Missing marks do not imply silence. History coverage, annotation selection and ongoing rest cycles remain plausible. The threshold is for a posture segment, and this result leaves the paired-rest count and published discoveries unchanged.

## Sources and coverage

[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture), 10 Hz or higher recordings sampled here at the nearest whole second. Use the [#1398 manifest](../../experiments/called-off-dives.sha256) for names and hashes. The main script also verifies the [attachment table](../../SOURCES.md#s1640b-wear-intervals-for-rest-forecasts) from @yesetsissenov. On and off limits are retrospective exclusions and partly judgment calls. The sensor is a proxy for the wearer between them. No posture labels from the PR enter the predictors.

Place the original inputs in a directory called data alongside the checkout. Use data/S06 for MAT files and data/deployments.csv for attachment bounds. Supply all 27 MAT files and the one [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV in data/S19A. No raw tracks, calls or labels are redistributed.

## What remains open

Only three dates supplied positive windows. Unmarked periods have unknown acoustic coverage. Repeat with continuous audio on new dates and compare calls within the same surface activity.

## Check

A separate rolling-median and connected-component reader reproduced 1,807 decisions, 86 cues and 38 positive windows with zero overlap. This checks the calculation on the same recordings.

Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2. From the repository root, with the original inputs outside the checkout, run

```sh
curl -fL https://raw.githubusercontent.com/yesetsissenov/whales2human/e33605985a5ebffab84a531f1ef7bdd573ea38a1/experiments/behaviour-labels/deployments.csv -o ../data/deployments.csv
python -I experiments/rest_warning.py ../data --rows
python -I experiments/rest_warning_check.py ../data
```
