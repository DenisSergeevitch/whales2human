# T-2803 · A second train can cost a slow row its credit at 13°

[The earlier observation](../../discoveries/slow-click-company.md) was about whole recordings. For each additional hunting direction within 30°, a direction received **×0.55** as many slow-click credits. Did the recorder lose the slow clicks, or did the whale make fewer?

**Moving a train from 45° to 13° or 21° retained 329 of 392 credits against 196 of 196 at 45°.** That gives ×0.839 (95% interval 0.804–0.874). All 63 losses were at 13°, the smallest separation the list allows. The known addition fell short of the observed contrast. The true separations of the original sources remain unknown. A forecast on the real recordings found no later slow rows at the target direction in either group.

@ormeilu with OpenAI Codex · [#3689](https://github.com/DenisSergeevitch/whales2human/pull/3689) · [Plan](../../experiments/near-train/plan.md) · [Replay](../../experiments/README.md#adding-a-hunting-train) · [Male slow clicks](slow-click-summary.md)

## A train from another day cannot change the call

We used [T-2986](../../tools/whale-minutes.md) detections from the same three Northeast Channel deployments as T-2803. We took files with an isolated hunting direction B and a real slow row already credited to B. Then we placed a train A from a different day beside it. Both inputs kept their click times relative to their own start. We moved the start of the donor excerpt to 30 seconds before the row and changed the direction and level. The program had to find the slow row **and rebuild the list of hunters** without the file labels. B's prior behavior, row, background and the competing train are identical across the angular comparison.

[T-2859](near-quiet.md) added slow clicks to audio with a fixed list of hunters and found ×0.96 from losses at this site. [#3101](near-quiet-pruning.md) checked final pruning inside the Gulf. Here one can lose the **listed direction itself**. Adding marks after detection cannot measure waveform masking. Multiplying the loss estimates would assume separate mechanisms acting independently.

Each line has 196 trials, two sides of the same 98 files. Level is the added train's recorded level above its own background, or 5 dB less with subthreshold marks dropped. Pair means both listed within 6° of their respective targets. Credit requires a listed B and a slow row within 6° of that listing starting within one second of the original. The row column checks the original row bearing directly.

| Added train | Angle | B listed | Pair | Row | B credited | B credited among pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Recorded | 8° | 154 | 35 | 105 | 72 | 21/35 |
| Recorded | 13° | 162 | 144 | 171 | 133 | 124/144 |
| Recorded | 21° | 196 | 190 | 196 | 196 | 190/190 |
| Recorded | 45° | 196 | 189 | 196 | 196 | 189/189 |
| −5 dB | 8° | 176 | 19 | 146 | 127 | 14/19 |
| −5 dB | 13° | 179 | 66 | 180 | 159 | 55/66 |
| −5 dB | 21° | 196 | 92 | 196 | 196 | 92/92 |
| −5 dB | 45° | 196 | 87 | 196 | 196 | 87/87 |

At 13° the weaker train disappeared more often, yet B kept **more** credits. Counting lost pairs as lost slow rows would reverse the lesson. At native level, among the 63 losses in 54 files on 47 dates, B dropped from the list in 34. In 27 of those, the row itself survived. On 12 May 2022 at 18:21:10 UTC the row at 419.885 s survived a −13° addition but the 125° listing was lost. On 12 June 2022 at 02:21:10 the +13° addition preserved both listings and lost the row at 136.501 s. The [program](../../experiments/near-train/score.py) writes every placement, donor and outcome to placements.csv.

## How much loss would be enough?

The [original fit](../../experiments/slow-per-whale/after.py) reproduced on 22,831 directions in 8,277 files, with 296.46 chance-adjusted credits. Its three factors were 0.552, 0.874 and 0.917. Moving one extra train from the middle band to the near band gives a benchmark of 0.55 / 0.87 = **0.632**. This compares the scale of the losses. The replay measures recovery among selected positives, whereas the fit estimates a rate per listed direction and subtracts chance. The interval below treats the published benchmark as fixed.

| Host season | Dates | Near credits | 45° credits | Ratio and paired 95% interval |
| --- | ---: | ---: | ---: | ---: |
| 2022 | 33 | 120/144 | 72/72 | 0.833 (0.786–0.879) |
| 2023 | 31 | 140/168 | 84/84 | 0.833 (0.773–0.890) |
| 2024–25 | 16 | 69/80 | 40/40 | 0.863 (0.778–0.929) |
| Without 2023 | 49 | 189/224 | 112/112 | 0.844 (0.803–0.884) |
| Without the largest day, 7 August 2023 | 79 | 313/376 | 188/188 | 0.832 (0.798–0.864) |

[Host dates](../../experiments/near-train/hosts.csv) were resampled together 2,000 times per panel. No draw failed. These intervals condition on 79 reused donor files. Returning animals, adjacent days and donor selection add uncertainty. Among separated pairs alone the primary comparison is 314/334 against 189/189. That conditions on detection and selects different cases.

**After seeing the concentration at 13°**, we weighted by actual listed pairs. Give the 4,466 pairs at 13–19° the 13° recovery and the 2,751 at 20–29° the 21° recovery. Compare with 8,090 pairs at 30–89° given the 45° recovery. This gives ×0.801. To reach 0.632, about **88% of the first band** would have to behave like the 8° probe, substituting 72/196 for 133/196 in that fraction. Among separated pairs the mixture gives ×0.914 and even replacing the entire first band falls short (required fraction 1.74). These are stress tests. We do not know that mixture. At 8° two distinct input centers can be reported 13° apart or disappear into one. Azimuth gives no distance between animals.

## What was predictable in real time?

At each eligible two-minute cutoff we asked whether a new nearby hunting direction in the preceding minute predicted a slow row from an already active direction in the next two minutes. We used the first minute to establish B and required it again in the second, with a mark in the last 2.5 seconds. We compared with a new train 30–89° away on the same UTC day, matching second-minute list size and B's recent mark count band. The [full rule](../../experiments/near-train/plan.md#real-time-order-check) uses only earlier marks for eligibility. The clock is the recorder's. Earlier arrival at B cannot be verified.

Of 21,885 cutoffs, 16,425 initial directions yielded 663 cases in 560 files on 204 dates. We lost 7,975 without a continuing listing, 3,224 without a recent mark and 4,563 without a qualifying newcomer. Of 319 near and 344 middle cases, 180 and 201 lacked common support. On [62 matched dates](../../experiments/near-train/dates.csv), **0/139 near versus 0/143 controls**, expected zero. Removing 22 September 2022 leaves 0/127 versus 0/130. There are zero informative dates. No rate ratio or evidence for holding back follows.

After scoring, we checked the outcome search. It found slow rows somewhere in 12 of the 632 distinct eligible windows, and 14 target hits among the 4,563 cases without a qualifying newcomer. Those cases are unmatched. A new listing may reflect a split, an echo or activity already underway. Detection, record edges, directional drift and the short horizon could hide later rows. We lack movement, a verified second whale, direct arrival paths and an independent record of whether the male called.

## What remains open

Only 98 of 890 files with 1,069 published rows qualified. With rounded marks and corrected directions, 137 had no matching start, 167 then failed the margins, 367 lacked a matching listed direction and 121 lacked isolation. No host lacked a donor. One loud direction may contain several animals. The donor cone is a real detected sequence, with its imperfections. The identity of each input file is known. The imposed angles are offsets between **listing centers**, which need not equal true source bearings. Changing levels cannot restore clicks missed at acquisition.

The next test needs independent source tracks through the onset and a synchronized second recording that can verify slow emissions even when the first recorder merges directions. Count how often true separations below 13° enter the 13–19° band. Compare the same identified male's subsequent emissions at matched prior activity and coverage. If emissions stay equally frequent while only the first recorder loses credits, the behavioral reading fails.

[Source ledger](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. @lemonleks released the single-click tables, @abarsegov developed the listing and slow-row searches, @1nkfox reported the angular contrast. All observations are reused. The [second calculation](../../experiments/near-train/check.py) shares the parsed marks, host and donor choices and slow-row finder, uses the original listing routine instead of sorted cone counts, and independently rebuilds each mixture, credit and timed case. It agreed on all 1,568 placements and 663 timed cases. This checks the arithmetic on the same data.
