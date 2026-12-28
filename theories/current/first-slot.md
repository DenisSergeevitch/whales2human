# If neither side has started, can both forecasts still be right?

T-3476 · [#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**The timing of the losing side distinguishes two accounts that
the winner alone could not separate.** At a quarter-second resolution,
after a joint start, the fitted clocks require at least **139.98**
expected appearances of the other role in the first occupied interval.
There were **120**, or **126** if every uncertain recording edge
favors that role. The gap survives removing each date. It disappears
at half a second and on a stricter screen at decision time.

[Plan](../../experiments/first-slot/plan.md) ·
[Proof, replay and credits](../../experiments/first-slot/README.md) ·
[All results](../../experiments/first-slot/forecast.txt)

## The extra observation

Following [@venglov’s T-1806](after-overlap.md), start a clock one
second after a series marked as coming from the whale carrying
the tag (W). Sometimes another role (C) has already joined within
that second. C pools all non-wearer roles for scoring. Divide the
next 15 seconds into 60 quarter-second intervals. Stop at the first
interval with a marked start. Count C if it appears **anywhere in
that interval**, even just after W.

| What was marked | Joined | No join |
| --- | ---: | ---: |
| Eligible starts | 270 | 576 |
| With a scored next start | 262 | 544 |
| C first | 98 | 323 |
| W first and C also in that interval | 22 | 19 |
| C present, either order | 120 | 342 |
| W present, either order | 182 | 245 |
| Both present | 40 | 43 |
| C count giving uncertain edges to C | 126 | 357 |
| C expected under independence | 146.56 | 355.78 |
| **Smallest possible C expectation with refreshed clocks** | **139.98** | **349.66** |

The last two rows condition on a start within the 15 seconds.
Giving uncertain edges to C means the last mark of the recording
falls short of the slot end or a role in the slot is unknown.
This allowance removes the shortfall without joining. After a
join, even adding all eight unscored cases to 126 gives **134**
against a lower expectation of **143.19** evaluated unconditionally
over all 270 anchors. The corresponding comparison without joining
is 389 against 365.67. These are checks of the annotation model,
not assurances of continuous recording coverage.

## Why an unchanged waiting distribution is not enough

[#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
paired the two waits at the start of each race. One pairing could
reproduce both winner totals with the original distributions.
Learning that **neither** side has started can nevertheless change
each side's chances of starting soon. Here we require each side
to keep its forecast for the next quarter second whenever we get
that far without a start. Both clocks age as in T-1806.

Allow the two starts to depend on each other **in any way** inside
each interval, differently at every checkpoint. To minimize C
presence, arrange both starts in the same interval as rarely as
possible. This maximizes the chance that *someone* starts now and
minimizes the chance of reaching another opportunity for C. The
[bound](../../experiments/first-slot/README.md#why-the-endpoints-are-sharp)
allows every order within the interval. The two studies put
different conditions on the waits. Neither establishes the clocks
are correctly calibrated.

## When the discrepancy survives

* The [planned test](../../experiments/first-slot/plan.md) required
  a gap above ten expected cases and a positive gap after removing
  each date and refitting the clocks. It passed. The gap ranged
  from 6.22 to 14.81 across 13 deletions. Without 2 March 2015,
  which supplied 103 of 262 cases, it was 10.82. Giving each date
  equal weight gave 6.45 percentage points. On 19 March alone
  C was present in nine of 13, ten with the edge allowance, above
  the lower expectation of 8.16.
* Changing the first interval to half length and shifting the
  remaining boundaries gave a gap of 14.66. Treating every C as
  one voice even in training gave 11.91. With 10 ms intervals
  the gap was 35.57. At **500 ms** it was **−8.32**. The wider
  intervals include more second arrivals.
* Require three clicks of the first qualifying joiner already by
  decision time, as motivated by [T-2611](../../experiments/forecast-peeks/README.md).
  Only 150 joined cases remain. The lower expectation is 85.04
  against 82 recorded, or **86** after the edge allowance. The
  shortfall therefore does **not** survive this screen.
* Let the two integrated rates move in whichever directions help
  most at each step. A factor of **1.13339** suffices to bring
  the lower bound down to 126 by dividing C's rate and multiplying
  W's rate by that factor. Across date deletions the crossing
  factors span 1.07571–1.16821. These are sensitivity values,
  without a claim that such adjustments describe the animals.

## Limits and a discriminating next observation

An expected count is not a minimum realized count. Fluctuation
alone can put one realization below the bound. We make no
significance claim. The same 13 dates from the Dominica Sperm
Whale Project and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
are reused and overlap S01 and S06. Multiple windows can share
starts. This per-window model need not supply one coherent call
sequence across windows, as [T-2720](reply-witness.md) illustrates.

Rates learned outside overlaps, joint activity, missed starts,
echoes and uncertain roles can all matter. See the [joining
guide](joining-summary.md). No recipient, hearing, turn-taking
rule or response is established. On new continuous recordings
with localized callers, establish the join from the available
prefix, keep **both** first times and test each next-interval
forecast after successive quiet intervals before using it to
explain a difference in who goes first.
