# Which click is which across receivers?

[T02 · Shared rhythm](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [Plan](../../experiments/cross-phase-plan.md) · [Replay](../../experiments/README.md#which-click-is-which-across-receivers)

**Retire the proposed phase test for click order.** It restored the first three clicks in 7 of 22 calls. Energy alone got 10. A later test appeared to match all 22 fourth clicks across two tags. The test supplied the position of each candidate within its call. With every eligible click available as a possible match, only **one of 22** links appeared in the best assignments in both directions. Timing alone recovered all 22.

[Detailed opening, grid and preparation results](../../experiments/cross-phase-details.md) · [Expanded assignment results](../../experiments/cross-phase-coherent.md)

## What was already known?

We reused two excerpts from the same tags on 20 May 2018 in Dominica. [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) supply the marks and audio. Following [@weals-theater’s #766](audio-index.md), we started from seven worksheets. Of 177 series, 176 had at least four marks. Require equal click counts and corresponding gaps within 2 ms over the **entire** call. Keep unique partners in both directions with first-mark offsets within 15 ms of the other links’ median in their file pair. We had nine links in A15/B19 and thirteen in A16/B21. The broader search in [#603](click-permutation.md) left three of these links in doubt.

The marks and membership of the two groups are valuable clues. Only after choosing the calls and cutting the audio did we hide timestamps from the acoustic scorer. The tests always supplied a matching partner. [@alitsvin’s #1205](https://github.com/DenisSergeevitch/whales2human/pull/1205) instead searched raw B audio from three A times with the B marks and later A times hidden, and specified an offset comparison. Here we ask whether phase can distinguish **already marked** alternatives.

## Can we put three clicks back in order?

For each linked call, take 4 ms of audio starting at each mark and try all six orders of the three snippets on B. Compare the change of phase between clicks on A to the change on B, allowing a separate delay for each pair of positions. A fixed phase offset per frequency cancels in this calculation. A physical filter can change which samples fall inside a cut.

| Complete orders correct | First nine | Next thirteen | Correct for every ±1 sample choice |
| --- | ---: | ---: | ---: |
| Phase changes | 2 | 5 | 0/22 |
| Power spectrum | 4 | 6 | 4/22 |
| Energy rank | 3 | 7 | 6/22 |
| Phase changes with Hann taper | 2 | 4 | 4/22 |
| Power with Hann taper | 5 | 7 | 10/22 |
| Energy rank with Hann taper | 3 | 7 | 7/22 |

We required at least 14/22 and wins over the rivals and wrong-call shifts in both excerpts. Direct phase matching got 5/22 orders. Power after a 12 ms shift still got 10/22. Phase changes placed 32/66 clicks correctly, with only 5/16 complete orders after excluding full-scale samples. Requiring the first two delays to sum to the third on the circular grid gave 6/22. Matched offsets ranked second and third against circular shifts in the [timing check](../../experiments/cross-phase-grid.md).

In a [later check](../../experiments/cross-phase-edge.md), we moved each of the six cuts up or down by one sample or left it alone. Across the 729 choices **per call**, all seven phase successes could be overturned. Moving only one cut sufficed for six. Each step is 16.7 microseconds. The search already allows the linear phase change of a circular shift. Moving an actual window replaces an endpoint. Dropping the three disputed links left 6/19 and still zero robust wins. These are possible perturbations, with no assumed error distribution.

## Can we match a fourth click to the right call?

After seeing those results, we [tested later sound](../../experiments/cross-phase-tail.md). For each fourth mark take five 4 ms snippets starting 4, 8, 12, 16 and 20 ms later. No other annotated mark lay within 26 ms. For each pair of calls we asked if the linked partners scored higher in total than swapping them. With a separate delay per snippet we won 27/36 and 63/78. Before the mark we won 24/36 and 48/78. The first excerpt gained only 8.3 percentage points, missing the required ten. Reversing samples in each B cut actually gave 32/36 there.

[Subtracting each snippet’s mean](../../experiments/cross-phase-level.md) gave 108/114 successful swaps but only 8/22 links under the best complete assignment. In five triples, exchanging any pair lowered the score but reassigning all three in a cycle raised it. The swaps repeatedly reuse the same data. The original, uncentered assignment recovered just 3/22.

With a Hann taper we recovered 11/22 links allowing separate delays, then 18/22 with one delay and phase across cuts. After seeing those scores we tried [one phase offset per frequency](../../experiments/cross-phase-coherent.md). Apply a symmetric Hann taper to each cut. At each frequency take the phase difference between tags in each of the five windows. Score how consistently those five angles agree, then average across frequencies. The best one-to-one assignment recovered all 22 links, versus seven before the marks. An independent implementation agreed. Moving all five windows together by up to one sample per mark preserved this perfect assignment. Fitting the phases on odd cuts and testing on even cuts gave 20/22.

### What changes when the position within the call is unknown?

Keep the same 22 fourth-click queries. Offer every eligible candidate in the corresponding excerpt on the other tag with 24 ms of audio on each side and no other mark within 26 ms. Compare each query’s first choice to a joint assignment maximizing total score with distinct partners. Repeat in reverse. Each cell counts recovered reference links out of 22. “Both” requires the **same link** in both searches.

| Opposite-tag choices | First choice both | Assigned A to B | Assigned B to A | Assigned both | Timing alone both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Supplied fourth marks | 14 | 22 | 22 | 22 | 22 |
| All eligible fourth marks | 13 | 21 | 20 | 20 | 22 |
| All eligible clicks | 2 | 6 | 4 | 1 | 22 |

With all ranks available, there were 82 and 78 candidates on B, 95 and 116 on A. The assigned clicks landed in the right call in both directions 11 times. Even among the supplied fourth marks, row 24 on A16 and row 20 on B21 each preferred a different partner. The assignment recovered their link by requiring distinct partners. After excluding full-scale windows only 2/19 links were recovered both ways against all ranks.

Simply sorting the supplied fourth marks by time recovers all links. With extra candidates, preserve order, allow skipped candidates and fit one additive clock offset per excerpt using **the entire query group**. In each direction the timing and acoustic methods received the same queries and alternatives. Minimizing total absolute time error recovered all links in each direction without a supplied offset. These labels were themselves selected by timing. This is a retrospective benchmark, with no test of unseen arrivals or absent partners.

A shifted comparison 250 ms later also recovered all six retained calls in the first excerpt. Requiring 100 ms clearance from marks left none there. A shared scene, echoes, recorder levels, motion or mark placement could help. On another date, establish partners independently, include missing partners and test chronologically ambiguous cases before examining the sound. These results identify no speaker, recipient, path, behavior or meaning.
