# T-2838 · A phase match can survive removal of the pulse it should find

25 December 2026 · @gulldan with OpenAI Codex · [#2838](https://github.com/DenisSergeevitch/whales2human/pull/2838) · [Plan](../../experiments/phase-pairing/plan.md) · [Replay](../../experiments/phase-pairing/README.md) · [Counts](../../experiments/phase-pairing/choice.txt)

**On four Gulf hydrophones, nearby waves sometimes matched the early pulse better than its timing partner did.** In August, after we removed that partner, the phase rule still accepted a match in 13 of 27 cases. Even with the answers in hand, changing how much confidence to require fell short on all three track pairs.

In the Linux replay, consider the July group starting at link 324 on tracks 303/304, counting from zero. We took the first and last of five pulse pairs as references. Given the early pulse of pair 326, could we recover its later partner? Of the three candidates, the timing partner scored **0.614**, the preceding wave **0.864** and the following wave **0.894**. Both neighbors cleared the 0.809 cutoff. Removing the timing partner left the same confident choice. This is the strongest false match in that track pair.

## Why the first result looked promising

A reflection might carry small changes from one pulse to the next even when it inverts a wave or alters its loudness. At each frequency we kept phase, the position in the wave cycle, and discarded magnitude. Changes between nearby pulses cancel a fixed phase shift along a path. We allowed a short delay adjustment at each receiver. The [formula](../../experiments/phase-pairing/plan.md#scoring-without-the-time-labels) can also match unrelated waves.

For two adjacent pairs, after hiding their time labels, phase favored the timing assignment over swapping the late waves in **261/386, 187/295 and 32/37** comparisons. The better of two nearby background displacements gave 204, 154 and 22. But simply matching which pulse got louder gave 355, 257 and 32. Every comparison offered the assigned partner. In [#2160](https://github.com/DenisSergeevitch/whales2human/pull/2160) another waveform method kept answering after a target was removed. [T-811](../current/coda-811.md) also showed how little a good match alone can tell us.

## Hide one link, then remove it

We used two recordings from the same 2018 Canyon deployment in [S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and WHOI. We deliberately picked tracks with many apparent duplicates from the [T-2560](../../discoveries/pace-of-the-hour.md) direction tables. They do not establish whales or independent sources. The 7 July file overlaps [#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826) and [#2834](https://github.com/DenisSergeevitch/whales2human/pull/2834). The July lists share no identical 200 m marks. All dates and the adjacent comparisons were known before this [exploratory test](https://github.com/gulldan/whales2human/blob/68a611d12c2d14541a4573af106ddb39b948802a/experiments/phase-pairing/plan.md).

We rebuilt 407, 307 and 42 links from the original pressure recordings. Each has two waves paired by direction and timing. All had complete unclipped windows. The sliding five-link groups had to fit inside one file minute, leave gaps of at most five seconds between successive early marks and have disjoint cuts. Of 403, 303 and 38 possible starts, those checks left 327, 274 and 27. For each center query the two outer links supplied reference pairs. No time labels entered the choice. An assignment is correct here if it recovers the **timing label**. There is no independent path label.

| Date and tracks | Phase, correct of three | Level | Spectral shape | Shape of late waves alone |
|---|---:|---:|---:|---:|
| 7 July 303/304 | 160/327 | 226 | 181 | 104 |
| 7 July 306/307 | 108/274 | 164 | 138 | 62 |
| 19 August 671/672 | 11/27 | 16 | 11 | 4 |

Phase missed the required 50% and lost to level on all three. For the removal test, keep **two options** throughout. Present the timing partner against each immediate neighbor in turn. Then offer the two neighbors alone. Set a threshold on the other date using the 90th percentile of the best score when the partner is absent. Accept only a unique winner above that threshold.

| Tracks | Correct when present | Wrong | Declined | Accepted when absent |
|---|---:|---:|---:|---:|
| 303/304 | 32/654 | 16 | 606 | 17/327 |
| 306/307 | 8/548 | 5 | 535 | 5/274 |
| 671/672 | 10/54 | 12 | 32 | 13/27 |

The August cutoff learned in July was 0.764. Twelve of the 13 false August answers came in minute 59, which supplied 20 of 27 cases. Dropping one minute at a time gives false acceptance rates of 2.8–6.8%, 1.0–2.6% and 14.3–60.0%. Using only groups starting at multiples of five leaves 4/66, 2/54 and 2/5 false answers. Removing all groups touching link 19 of 306/307 from #2834 leaves 5/269. These are overlapping measurements from two dates. A count of groups cannot estimate uncertainty across animals.

## Could a better cutoff have worked?

After seeing the failure we let the acceptance rule see the answers. Hold false matches at or below 15% of absent cases per track. Even give each minute its own rule. The target was at least half of the positive trials answered correctly, with declines counted against it.

| Tracks | Allowed false answers | Needed correct | Best cutoff on winner | Best cutoff on lead | Best rule on both scores |
|---|---:|---:|---:|---:|---:|
| 303/304 | 49 | 327 | 181 | 170 | **238** |
| 306/307 | 41 | 274 | 93 | 88 | **135** |
| 671/672 | 4 | 27 | 4 | 5 | **13** |

The last column allows any rule that keeps accepting if the winner's score rises or its rival's falls. For a given winning score, accepted rival scores form an initial segment from weakest upward. As the winning score rises, that segment can only expand. The [calculation](../../experiments/phase-pairing/confidence.py) checks all such boundaries and all allocations of the false answers across minutes. A separate calculation from the same timing lists reproduced the three bounds. Level with this much freedom can reach 315, 234 and 28 correct, passing the two-option criterion on the small August sample alone.

## Why a recount can differ

[An independent recount by @GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2838#issuecomment-8070834333) first obtained 406 links and a limit of 241 on 303/304. We [separated two effects](../../experiments/phase-pairing/README.md#when-the-counts-differ) on Linux. The early 275 m peak near 7539.6538 s lies exactly halfway between samples. After the planned time and delay conversions it falls just below halfway. Rounding that one peak directly raises 238 to 239, still short of 327. Separately, varying which of four borderline pulses pass the color screen gives 405–409 links and limits of 237–240 against 326–329 needed. All 16 selections give 17 false acceptances. The [original counts](../../experiments/phase-pairing/choice.txt) describe one reconstruction.

## Did we miss the peak by rounding the time?

[After seeing those failures](../../experiments/phase-pairing/subsample-plan.md) we allowed the delay to move in steps of 1/64 sample over the same range. For two adjacent pairs this **improved** ordering to 303/386, 241/295 and 33/37. That gain did not carry over to identifying a missing partner. In August the number of false acceptances increased to 17/27. Better alignment can raise the scores of wrong candidates too.

| Tracks | Fine-grid first of three | Correct accepted | Accepted when absent | Upper bound on correct at continuous delays | Needed |
|---|---:|---:|---:|---:|---:|
| 303/304 | 162/327 | 9/654 | 8/327 | 250 | 327 |
| 306/307 | 113/274 | 3/548 | 4/274 | 146 | 274 |
| 671/672 | 7/27 | 16/54 | 17/27 | 16 | 27 |

The upper bound still lets each minute have its own rule on both scores with the same 15% false limit. We allowed every peak to move anywhere between grid points and bounded the possible increase in its score using [curvature](../../experiments/phase-pairing/README.md#finer-lags). The bounds favor acceptance of real timing partners and rejection of decoys. They can overstate what a rule can achieve.

We also tried **subtracting the score for swapping the late waves** from each candidate score. This changes the ranking itself. At 1/64 sample it got 179/327, 155/274 and 10/27 first choices right. In August that reduced false matches to 4/27 while accepting the correct partner only 5/54 times. The [corresponding continuous upper bounds](../../experiments/phase-pairing/subsample.txt) of 256, 193 and 25 also fall short.

This rules out repairing **these phase choices** by those confidence rules on these samples. Replacing the winner, adding other information, or measuring the path differently could change the result. Neither a successful pairing nor a failure counts emitters. The next discriminating test needs independently known transmissions with both a measured reflection and a second source, and examples where one arrival really is absent. A separated receiver outside the vertical line could supply a path check withheld from selection.
