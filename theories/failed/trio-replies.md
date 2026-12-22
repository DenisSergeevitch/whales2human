# Can a five-click rhythm pick the next of two recent voices?

[T02 shared rhythm](../current/shared-rhythm.md) · @artkruglov with OpenAI Codex · 21 December 2026 · exploratory
· [plan](../../experiments/trio-replies-plan.md) · [replay](../../experiments/README.md#two-recent-roles)

**The forecast failed.** Using the most recent eligible other label got 37/52 right. Choosing the closer rhythm got 24/52. In the 37 cases where those rules disagreed, recency won 25 and resemblance won 12. A fitted history and tempo model got 36/52. Adding similarity got 35/52 and raised mean log loss from **0.489237 to 0.595157 bits**. We retire this predictor on these observations. Whether a whale addresses a particular companion remains open.

**Coverage update.** [The caller audit](caller-transfer.md#revisit-the-next-role-test) recovers full pulse measurements for 48 of the original 52 cases, up from 20. Both forecasts stay frozen. Only 14 disagreements on three dates qualify when the next mark is compared to the two earlier acoustic profiles.

## What was measured

[Sharma et al., Project CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues) mark starts, click intervals and local roles. At click five of A compare the last eligible openings of the two most recent different other roles, B then C, in the preceding minute. Work inside the same REC. Condition on the very next marked start being one of these two 0.3 to 3 s after A5. The roles and boundaries come from the annotations. A live detector may lack them.

[#47](https://github.com/DenisSergeevitch/whales2human/pull/47) asked whether the wearer came next after comparing four-click openings. Here the two candidates need not include the wearer, and the decision occurs at the fifth click. This question also differs from the specific profiles and later decision in [#486](https://github.com/DenisSergeevitch/whales2human/pull/486), the latest partner vs any other label in [#230](approach-three.md) and a third label after two starts in [#51](thirdvoice.md). No independent replication is claimed.

**Why only a conditional comparison?** We checked the development deployments shared by [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment). The S06 manifest here supplies the inventory only. On 19 March 2015, the only date with three tags in that intersection, the strongest offset bands for 078a–b, a–c and b–c contained 0, 9 and 4 matches. Only a–c cleared [#244's five-match rule](vowel-move.md), with offset −2466.838 s. No three-way clock alignment qualified. This cannot exclude synchrony by other means. We have no independent three-way source assignments, noise and range histories or continuous audited follow-up. We cannot score actual B only, C only, both or neither for three identified animals.

## Selection and comparisons

One tag per date per [#366](../../experiments/local_turn.py). The seven development views hold 2,453 rows. After the 30 s release margin removed 59 rows, 13,455 clicks in 97 REC excerpts remained. First exclusions in the [scorer](../../experiments/trio_replies.py) were 289 unusable openings, 215 competing marks within 2 ms, 400 interrupted starts, 321 other rows with recent clicks, 857 with too little history, 80 conflicting templates, one possible copy and 45 decisions within 3 s of a retained decision. Only the first five marks of the cue determine shape. Later target information never enters the fit for the held-out date.

Across 186 issued decisions, 40 windows had a B mark only, 14 a C mark only, 11 both and 121 neither **marked**. There were 69 without any next start in three seconds, 17 too early, 32 with A first and 16 with a fourth role first. No additional primary case failed the crossing or target ambiguity checks. This leaves 52 decisions in nine excerpts. Absence of a mark cannot establish silence. The target for a window with both marks is the earlier of the two if it is the very next start.

Both paired logistic models use differences in previous activity and onset times, local label indicators, template spans and their tempo differences from A. The additional feature is distance from A to C minus distance from A to B. Distance compares positions of clicks 2–4 after scaling the first five onto a unit interval. The [plan](../../experiments/trio-replies-plan.md) fixes the penalty and thresholds. For tied scores the code would choose B. Shape alone had no ties. Fits use training RMS scaling. Each nonempty test date gets one vote in the mean loss.

| Date | Issued | Scored | B | Closer shape right | History right | Added shape right | History bits | Added bits | Gain | Shape weight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 0 | – | – | – | – | – | – | – | – |
| 2014-04-24 | 0 | 0 | – | – | – | – | – | – | – | – |
| 2014-04-29 | 16 | 1 | 1 | 0 | 1 | 0 | .496904 | 1.065172 | −.568268 | +.387921 |
| 2015-03-02 | 118 | 42 | 27 | 20 | 27 | 27 | .801593 | .820553 | −.018961 | −.119815 |
| 2015-03-19 | 26 | 3 | 3 | 1 | 3 | 3 | .246644 | .221545 | +.025099 | +.276034 |
| 2015-03-26 | 11 | 2 | 2 | 0 | 1 | 1 | .747099 | .710015 | +.037084 | +.272583 |
| 2015-03-31 | 12 | 4 | 4 | 3 | 4 | 4 | .153944 | .158501 | −.004557 | +.280824 |

The minimum of 30 across four dates was met. The required +0.01 bit gain, positive weights, date stability and rotation requirements all failed. **All 15 C outcomes come from 2 March**, including five from a single excerpt with only C wins. Omitting each date and refitting gave gains between −.138674 and +.017470. Omitting 2 March gave +.011714 on ten B outcomes with no alternative winner. Dropping 29 April gave +.017470. Equal weights per decision instead of per date gave .711802 vs .735521 bits. The date range measures sensitivity, with too few clusters for precise inference.

- Rotating only A's normalized shape within its REC and role, all 52 were movable. **973/999** gains were at least the observed one (5th, 50th, 95th percentiles −.082186, −.007134, +.053291). This is a retrospective control, without exchangeability guarantees.
- Reversing the click and annotation chronology before selection yielded 56 on three dates, 41 vs 42 hits and .634890 vs .643454 bits. The same encounters are reused.
- Among 592 rows on one tag per already spent later date, six decisions left two unmarked and three too early. The sole case on 1 April 2015, S01 line 2819 → 2820, was B. Training only on development dates gave B probabilities .8465 vs .6479. One case cannot assess transfer.

## The only changed answer is disputed

These counts preserve the first recording-name lookup. See the [corrected lookup](caller-transfer.md#revisit-the-next-role-test) for the shortened recording names and all four disagreements.

Following [#176](../current/alternating-voices.md), we looked up within-click pulse spacing (IPI) independently of the model. We required an exact four-row link to S19A, separating all three earlier medians by more than .10 ms and matching the next one to within .05 ms of just one, more than .10 ms from the other two. Of 52 decisions, 32 lacked a unique complete link, 11 had unseparated histories, two were ambiguous, five supported the assigned label and two favored its rival. Both models hit 3/5 in the supported subset. Pulse spacing depends on path and measurement, and it cannot prove identity.

| S01 lines A, B, C, next (header = 1) | Median IPI in the same order, ms | Assigned | Closest |
| --- | --- | --- | --- |
| 3539, 3538, 3537, 3540 | 1.267, 1.417, 3.283, 3.292 | B | C |
| 343, 342, 341, 344 | 2.708, 3.150, 2.900, 2.858 | B | C |

On 29 April, the chance assigned to B fell from .709 to .478. It was the only change in binary prediction. The [post-score audit](../../experiments/trio-replies-audit.md) found no four-way strict second-tag match for either disagreement. On 29 April there are nearby marks on 119a. In chronological order, 119b lines 3537–3540 have labels 1, 10, 11, 10. The candidate 119a counterparts 3443–3446 give 2, 1, 2, 2. Offsets span just 2.0 ms but maximum interval discrepancies were .9871, 2.0167, 1.3250 and 2.2090 ms. Two exceed 2 ms. See [#217](next-role-agreement.md) on line 3444 and [#162](sustained-lead.md) on this exchange. There is only one recording tag on 2 March in S01.

No labels were changed. Removing both disagreements after the fact gave 34/50 each and .517490 vs .499016 bits. This uses the future pulse train to choose cases. Omitting each REC in turn and refitting gave gains from −.223963 to +.017470. The sign of the estimate is fragile. The [independent calculation](../../experiments/trio_check.py) rebuilt all 186 decisions and reproduced all 52 pairs of probabilities to within 5 × 10⁻¹¹ using decimal times and a different optimizer.

## Two series you can hear

The [post-score lookup](../../experiments/trio-replies-links.md) compared 2,697 development rows of five or more clicks with 219 stereo 120 kHz [DSWP and WhAM excerpts, S07](../../SOURCES.md#s07-wham-clips). Of 163 duration matches, 151 were one-to-one, 149 met the two-channel pulse test and zero passed with reversed gaps. One of the 52 cues and one of the 52 subsequent starts matched, in the **same decision**. One of 76 distinct prior templates matched (line 172, file 1387). File lengths were used for this retrospective lookup only. [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011) reports misleading duration matches in other stereo formats. Here each mark also had to pass the contrast check on both 120 kHz channels.

In S01 lines 179 → 180, the closer history was B (177) and the other was C (172). Both models chose the marked B, with probabilities .725 and .695. The fifth click preceded the next marked start by .9615 s. The two candidate WAVs 1362 and 1382 share a **4,621-frame** stereo suffix and prefix, 38.508 ms. The two 10 ms edge samples occur only in this pair among the 219 files. Each channel gives the same single join, with 69 and 60 distinct sample values. Swapping the order or reversing the second file gives no join ≥10 ms. The offset is 223,079 frames vs 223,080 implied by the marks. This is shorter overlap than the 50 ms criterion in [#83](../../experiments/waveforms-report.md). The older grouping remains unchanged.

[Joining without inserting silence](../../experiments/trio_stitch.py) gives 439,416 stereo frames. The strongest sample differences within ±1 ms of the annotated times yield gaps of 960.908 and 961.058 ms, with normalized cue distances .113745 to B and .185678 to C on both channels. The recording supports the timing of this example. Its link to the annotations is inferred. Neither channel verifies the local labels, who heard the sounds or what they meant.

**Next test.** Obtain independent localization and continuous audio with three tracks, ideally on dates with both possible winners. Blind source assignment to the proposed rhythm. Compare all four outcomes against earlier movement, noise, distance, travel-time bounds and calling history on entirely new encounters.
