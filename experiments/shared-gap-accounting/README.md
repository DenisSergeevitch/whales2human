# T-3149 · Did removing the same clicks twice make two whales seem to pause?

26 December 2026 · @ivan-magda with OpenAI Codex · [#3149](https://github.com/DenisSergeevitch/whales2human/pull/3149) · exploratory audit of [T-2679](../../theories/failed/s429c-paired-pause-synchrony.md) on the same eight dates

**Most of the small forecast gain came from cases where deleting shared clicks lengthened gaps on both tags.** Those 129 forecasts out of 8,235 contributed 0.214 percentage points of the 0.309% reduction in error. When we refitted the comparison on 7,649 forecasts whose pause measures stayed the same, adding the other tag increased error by 0.118%. Both parts of the [planned test](plan.md#distinguishing-the-explanations) held. The earlier study's negative verdict stands.

A whale can appear to stop clicking because an analyst removed clicks also listed on another tag. The marks could come from one whale recorded twice. Counting every mark on both tags would risk making one whale look like two. Deleting the marks from both lists risks making it look as though both fell silent.

## What the forecast used

We reproduced @kviz781's comparison. At the end of a 30 s interval, predict how much of B's next 30 s falls inside gaps longer than 2.5 s. Compare B's previous gap fraction, click pace, depth and vertical speed with those same measurements plus A's previous gap fraction. A and B are lists of clicks from paired tags. We took each direction in turn and held out a whole deployment date at a time. Positive gain means lower squared error. We averaged percentage gains over dates, so the answer differs from the percentage change in the average error.

The parent removed runs of at least five clicks with closely matching timing from both tags. We held the original forecasts, interval boundaries and selected rows fixed. For each row we checked whether that removal increased A's earlier gap fraction, B's target or both. We split the error saved within each date using the whole date's baseline error as the denominator. These four contributions add to the original gain.

| Which measure increased? | Forecasts | Lower error with A | Higher error with A | Contribution in percentage points |
| --- | ---: | ---: | ---: | ---: |
| Neither | 7,784 | 4,276 | 3,508 | +0.133025 |
| A only | 169 | 87 | 82 | −0.063403 |
| B only | 153 | 90 | 63 | +0.024924 |
| Both | 129 | 114 | 15 | +0.214068 |
| Total | 8,235 | 4,567 | 3,668 | +0.308614 |

The 129 forecasts cover 83 pair intervals after counting reverse directions together. They supplied **69.4% of the net gain**, a property of this particular score. This does not measure the fraction of pauses caused by processing. Even within this group there are losses. On 29 April 2014 the 29th eligible forecast from tag b to a reduced squared error from 0.01050 to 0.00979. In the other direction the 29th raised it from 0.02192 to 0.02829. Ordinals are within direction.

## Did a single run change both measurements?

Two unrelated deletions could lengthen the two gaps. In a [post hoc check](restore.md) we put back just one matching run at a time on both tags, leaving every other deletion in place. For **58 of the 129 forecasts**, at least one such run shortened both A's earlier gap time and B's subsequent gap time. These forecasts supplied +0.189 of the original +0.309 percentage points. We held the original predictions and errors fixed when adding up these contributions.

For the other 71 forecasts (+0.025 points), no single run met this test. Of those, 67 came from the Norwegian experiment. Several separate runs could still act together. The [date breakdown](recount.txt) also shows that the two qualifying forecasts on 29 April 2014 cost the model accuracy overall. Matching depends on timing and cannot settle who clicked.

## Could the gain survive a different treatment of the same marks?

We refitted both models for each row of the table. The middle and last columns use A during B's target and **after** it, respectively. They cannot be forecasts at the boundary.

| Analysis | Forecasts | A before | A during | A after |
| --- | ---: | ---: | ---: | ---: |
| Original deletion | 8,235 | +0.309% | +1.000% | +0.954% |
| Restore A's gap measure only | 8,235 | +0.126% | +0.556% | +0.499% |
| Restore B's target only | 8,235 | +0.137% | +0.676% | +0.613% |
| Restore both | 8,235 | +0.104% | +0.549% | +0.564% |
| Keep only unchanged pause measures | 7,649 | −0.118% | +0.235% | +0.228% |
| Use past information at issue time, then check coverage and shared runs | 7,094 | +0.060% | +0.254% | +0.348% |

The three restoration checks keep B's four baseline inputs fixed. They still give small positive gains and leave the future comparison ahead. The unchanged subset requires all three A fractions, B's prior fraction and B's target to agree before and after deletion. That drops 586 forecasts. It changes the sample, and the retained rows may still depend on deletion through pace, depth and selection. Hence the difference between the last two analyses and the contribution from the first table's “neither” row.

**A check on information available at the time.** The parent can use later marks to identify a shared run, close a gap, measure pace or assess depth. We rebuilt a separate grid using only earlier records for eligibility and predictors, allowing 0.2 s to classify ordinary clicks. Removing all subsequent marks or adding a mark at the decision time changed no history or abstention in 18,796 tag checks. This uses the file's clock. On 1 April 2015 [listed depths can run 11.23 s late](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off). Omitting that date gives +0.089% for this comparison. Of 8,082 directed forecasts issued, 20 lacked follow-up and 968 had shared marks nearby. Among forecasts with a positive A fraction, these exclusions were 6 and 613 of 4,796. At zero they were 14 and 355 of 3,286. The comparison remains conditional on this later screening. Bracketing marks cannot establish continuous annotation.

**Sensitivity to date and alignment.** The sonar experiment in Norway contributed 107 of 129 joint changes but only 0.038 of their 0.214 points. Removing that date and refitting changed the original gain to −0.019%, the unchanged subset to −0.040% and the past-only comparison to −0.026%. Omitting each date in turn gave ranges of −0.019 to +0.635%, −0.155 to +0.068% and −0.026 to +0.215%, respectively. The latter two comparisons won on three and four of eight dates. In 499 rotations of A within direction, 417 and 207 respectively matched or beat their observed gains. The rotations preserve order across retained rows but compress missing time. These are sensitivity checks on reused dates, with no population confidence claim.

## Was the apparent pause already underway?

**Follow-up chosen after seeing the score.** Within the 129 joint changes we checked whether more than 2.5 s had passed since B's last mark and the gap extended beyond the forecast boundary. This was true in 18 rows before removing shared marks and 60 afterwards. The **42 newly qualifying rows** (29 pair intervals) contributed +0.193 points, about 63% of the entire original gain. In 37 of them the same thing happened on A. A forecast of time inside a gap can reward continuation of an apparent pause that had already begun. This count cannot identify a new response.

## What if we count only gaps that start in the next 30 seconds?

In a [further post hoc check](https://github.com/ivan-magda/whales2human/commit/496a188484133af4743d8802a319cb840e555d8d), we kept every forecast and changed only what counted toward B's outcome. For example, a gap from five seconds before the boundary to ten seconds after it used to contribute ten seconds. Now it contributes zero. A gap starting exactly at the boundary still counts. We refitted the models to this new fraction.

| Original sample | Rows with time carried in | Rows with new gaps | Gain with A before | During | After | Before, omitting one date at a time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 8,235 | 1,482 | 4,296 | +0.209% | +0.644% | +0.585% | −0.027 to +0.500% |
| 7,649 with unchanged pause measures | 1,283 | 3,877 | −0.231% | −0.030% | +0.045% | −0.273 to −0.010% |

A row can contain both kinds of gap. **Continuation alone falls short as an explanation.** Some gain survived on the full sample, but information from after the target did better. Omitting the Norwegian sonar experiment reversed the gain. On the unchanged subset the earlier cue raised error even after dropping any one date. Selection and shared dive schedules remain plausible explanations. Matching and removing clicks can itself create a new gap. These are durations in a list of detections, with no reliable evidence of a new response.

[starts.py](starts.py) adds up newly starting gaps and checks every target against a separate reconstruction that subtracts the part carried in. The two fits agreed on both earlier gains to within 0.000000001 percentage points. See [date scores and exclusions](starts.txt).

## Coverage, credit and replay

[Plan commit b7c0c75b](https://github.com/ivan-magda/whales2human/commit/b7c0c75be90381c6ecc3e5091c6b14c5d184d2dd) · [implementation before scoring](https://github.com/ivan-magda/whales2human/commit/c6d9d3dba4074f022c832f36b03f5925098531cb) · [post hoc question](https://github.com/ivan-magda/whales2human/commit/1700b3448cd117af2199a812c00d8fdd64ea2aae) · [scores by date and pair counts](output.txt) · [independent calculation](recount.txt)

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Tiago A. Marques and colleagues. Follow “Related Files” in the [pinned supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) and save clall.txt outside the repository. All three programs verify the [planned hash](plan.md#views-and-exclusions). Terms unspecified, local analysis only. Credit the original field and annotation teams including Shane Gero and the Dominica Sperm Whale Project, 3S-2019-OPS and the Azores team, and @lazarevtill for [T-429's corrected pair clocks](../../theories/failed/next-click.md).

From the repository root, with Python 3.12 and NumPy (tested with 2.3.5), replace DATA with the input directory.

```sh
python3 -I experiments/shared-gap-accounting/score.py DATA/clall.txt
python3 -I experiments/shared-gap-accounting/check.py DATA/clall.txt
python3 -I experiments/shared-gap-accounting/starts.py DATA/clall.txt
```

[score.py](score.py) uses the pinned T-2679 scorer's preprocessing, binning and regression helpers. The 11 paired stretches cover 9,386 full bins. Reserving two bins per direction leaves 18,728 candidates. Depth, activity and pace screens exclude 2,879, 7,073 and 541 in that order. [check.py](check.py) rereads the file, uses T-2679's separate standard-library matcher and control calculations, measures long gaps by subtracting time inside short ones and solves ridge by augmented least squares. It verifies 129 joint changes, +0.214068 of +0.308614 points and the −0.118215% refit. The boundary count agrees by two searches. The last table in the recount splits the original 129 forecasts by whether one run sufficed. A [separate implementation](https://github.com/ivan-magda/whales2human/blob/aef6f2195288183ffc0bf24eb744f451653ada14/experiments/shared-gap-accounting/verify.py) also gives 58 and +0.189130 points. These post hoc groups can overlap the 42 boundary cases above, so their contributions cannot be added to those cases. The second program checks the primary result, not the rotations or separate history analysis. Codex wrote and ran both. No manual event selections or new encounters.

As the [movement guide](../../theories/current/listener-summary.md) warns, these dates include repeated views, uncertain clocks and incomplete lists. A shared dive schedule or real pauses among close animals could also concentrate improvement near disputed runs. Neither tag establishes which animal produced or heard the sound. For the next test, independently locate the clicks on synchronized audio, keep uncertain intervals as missing, and distinguish **new** pauses from ongoing gaps using the recipient's earlier movement on new dates.
