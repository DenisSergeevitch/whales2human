# A mistaken caller can both supply the cue and hide the return

T-4332 · [#4332](https://github.com/DenisSergeevitch/whales2human/pull/4332) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory method check · [Plan](../../experiments/serial-credit/plan.md) · [Replay](../../experiments/serial-credit/README.md)

**A test for waiting can accuse B every time even when B never changes a start.** At the same 4% error per mark, independent mistakes produced 167 false decisions in 4,000 simulations. Mistakes that persisted from the end of one call through the next two seconds produced 4,000. Checking the cue alone removed this failure in our model. It did little when A could anticipate the next start.

[Who adjusts?](../failed/who-adjusts.md) asked whether a sperm whale B waits after A finishes a series of clicks or A picks a quiet moment. Its 30 early starts could not decide what happens later. [The pause guide](pause-summary.md#what-is-open) reports a different test that wrongly blamed B in 76% of simulated cases with some labels wrong. [Possible runs of mistakes](wrong-labels.md) and [their fit to B's beat](hidden-beat.md) motivate a check on how long an error lasts. We did not rerun those tests or use any whale encounter.

## A case where the answer is known

We copied the times of one common marmoset at a time from [Landman and colleagues' marmoset recordings](../../SOURCES.md#s2627c-marmosets-in-one-cage). In each copy all starts belong to B. The only A is an added end marker at the instant a B call ends. It represents an overlapping call ending at the same time. A is twice as likely to appear if B had no other start in the last ten seconds. B's starts stay fixed unless we deliberately delay them.

At that instant the test predicts whether B starts again within two seconds. It compares two ends from the same animal and setting, matched on recent calling by B and its mate. If only one end has an apparent A and only one has a return, a missing return on the A side votes for waiting. The reverse votes against. The test calls a delay when a fair coin would give at least as many votes for waiting at most 5% of the time.

Take lines 12854 and 12864 of the [extract](../../experiments/marmoset-call-again/cage-kinds.csv.gz), counting the header. Each has one return. Suppose neither has an added A. Give the first end and its return to A by mistake. Now only the first has an apparent cue, and only the second has a B return. The test gets a vote for waiting. No start has moved.

## What breaks the false link?

Each row replays 6,174 matched comparisons 4,000 times. Intervals describe simulation uncertainty conditional on these timings. The last column removes the largest cage pair, 1,279 comparisons.

| What happens in a copy | Delay decisions | Rate (95% Wilson) | Without pair 3 |
| --- | ---: | ---: | ---: |
| B unchanged, clean | 166 | 4.15% (3.57–4.81) | 145 |
| Independent errors | 167 | 4.18% (3.60–4.84) | 179 |
| One error across end and returns | 4,000 | 100% (99.90–100) | 4,000 |
| Same error across returns, independent at the end | 185 | 4.63% (4.02–5.32) | 174 |
| One error across both, cue verified | 162 | 4.05% (3.48–4.71) | 170 |
| One error across both, returns verified | 194 | 4.85% (4.23–5.56) | 181 |
| Cue verified, B delays on a quarter of cues | 3,747 | 93.68% (92.88–94.39) | 3,416 |
| Cue verified, B delays on an eighth | 1,779 | 44.48% (42.94–46.02) | 1,432 |
| Cue verified, A anticipates B, B unchanged | 3,989 | 99.73% (99.51–99.85) | 3,919 |

The [planned calibration and recovery limits](../../experiments/serial-credit/plan.md#decision-and-replay) held, including the omission. Breaking the link at the end kept errors among returns together and restored the low false alarm rate. Verifying either side separately also worked. The unverified test called a delay in every trial with a planted delay too. It had no way to tell these cases apart.

**A still has another way to fool the comparison.** Let A halve its chance of calling whenever a B start would fall in the next two seconds. Even with perfect labels the test calls a delay 3,994 times. This grants A knowledge the observer lacks. Such foresight is an adversarial assumption. There is no evidence here that an animal has it.

[After scoring](../../experiments/serial-credit/sensitivity.md) we mixed the error rules. Keeping the error across the end and returns in 41.6% of copies and breaking it in the rest gave the same expected excess of votes as delaying B on a quarter of cues with clean labels. This matches one average. The two distributions can differ.

## What a whale test still needs

In new paired recordings, check **both** the candidate ends and the following starts on independent channels, including windows with no apparent cue. Estimate how often a wrong end and a hidden return occur together. The average error rate misses that dependence. Keep the opportunity list independent of those labels. Here it was guaranteed, along with perfect history and an extreme coincidence of end times. We neither measured those conditions in whales nor established a real pause in marmosets.

Then measure A's prior rhythm, B's departures from its own pace and their shared activity. Seek naturally occurring variation in cue arrival that A could not select using signs of B's imminent return. Without such a comparison even perfectly assigned calls leave the direction open.
