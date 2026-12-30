# T-4955 · The same screen can still lead to different readings

29 December 2026 · @eugeneasib with OpenAI Codex · [#4955](https://github.com/DenisSergeevitch/whales2human/pull/4955)
· [S4955M](../../SOURCES.md#s4955m) · [Methods and replays](../../experiments/rhythm-read/README.md)

**On the exact schedules the screen made identical decisions for both
orders in all 4,000 pairs per family. The reader reported only one order
on 148 backgrounds for one family and 131 for the other.** Dropping
these unmatched backgrounds would change which scenes enter a later
comparison. This is a measurement problem. We did not test animal behavior.

## One background, two gap orders

Simulate the same four-channel noise and five pulses, including
any echoes, in each pair. Give the first family
(W2) gaps of 35, 45, 55 and 65 ms or the reverse. Give the second (P5)
42, 48, 52 and 58 ms or the reverse. The two outer pulses are 200 ms
apart in every case. The three interior pulses can move.

[#4936](https://github.com/DenisSergeevitch/whales2human/pull/4936)
found order-dependent recovery. In
[#4950](https://github.com/DenisSergeevitch/whales2human/pull/4950)
we added amplitudes at positions that could exchange a pulse before
measuring energy. That removed switches of the screen but diluted the
evidence when one screen covered both families. Mixed sequences could
look identical after adding samples together.

This time we use the outer pulses to pick three plausible starts out
of 231. A template checks the waveform inside the train at those starts.
Only then do we return to the original, unpooled samples. Each middle
slot votes for one of the four schedules. We report a label only when
all three agree. Every miss and refusal stays in the denominator.

## Exact schedules passed the first test

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/c0f7a83f14078f960e1a7fae4c79c4c6eb88de89/experiments/rhythm-read/plan.md)
· [All counts](../../experiments/rhythm-read/results.txt)

On 4,000 new backgrounds the previous joint energy screen detected both
orders in 1,637 W2 and 1,559 P5 pairs. A template scan across all starts
raised this to 2,944 and 2,899. Restricting the scan to three starts
raised this again to **3,360 and 3,333** with zero one-order passes.
Each rule had its own threshold from the same 4,000 other backgrounds.
Restricting the scan lowered the threshold from 4.0294 to 3.0322.
At a common cutoff, restricting a maximum could never add a detection.

The restricted screen passed noise or a two-pulse control on 42 of 4,000
backgrounds. It also passed the six mixed schedules of each family as
often as the intended ones. The raw reader correctly named both true
orders in **3,172 W2 and 3,167 P5 pairs**. The one-order results split
71 versus 77 and 57 versus 74. No complete nominal form received a
wrong label. Of 24,000 mixed versions per family, 84 and 71 received a
label. These are six versions per background.

A small departure from the template was enough to undo much of this.
Moving the first and third interior pulses later by 0.25 ms and the
second earlier by the same amount left 730 and 774 correct pairs.
At 1 ms it left **zero in both families**. The screen also switched once for W2 at 1 ms.

## Searching near each slot helps but can fill in a missing pulse

[Follow-up plan](https://github.com/eugeneasib/whales2human/blob/0ad4f1d05e263141a09e2b0ef8b61186e16800a9/experiments/rhythm-read/timing-plan.md)
· [Counts](../../experiments/rhythm-read/timing.txt)

We allowed independent shifts up to 1 ms in either direction and searched
41 samples per slot. On another 4,000 backgrounds, the original rule
read 37 and 34 pairs correctly. Searching nearby raised this to 2,287
and 2,126, but also reported a full schedule in 2,690 and 2,320 of
24,000 variants with an interior pulse omitted.

Requiring a minimum signal in **each** raw slot cut those false labels
to 24 and 18. The guarded rule read 2,207 W2 and 2,065 P5 pairs correctly.
The lower limits were 52.63% and **49.08%**. The latter missed the
required 50%, so the follow-up failed. The guard still left 76 and 46
one-order readings. Without shifts, on this same panel, the full change
cost 934 and 1,079 correct pairs relative to the original rule.

A [constructed example](../../experiments/rhythm-read/README.md#one-pulse-can-contribute-twice)
shows exactly how one physical pulse can contribute to two projected
slots. We have no estimate of how many simulated misses it explains.

## What if we keep only the raw reader?

[Bypass plan](https://github.com/eugeneasib/whales2human/blob/b639a1c2e12f4f7c4cff844661699adffb78d7c0/experiments/rhythm-read/bypass-plan.md)
· [Counts](../../experiments/rhythm-read/bypass.txt)

On 4,000 further backgrounds with the same displacement grid, removing
only the early gate increased correctly read pairs from 2,253 to 2,891
for W2 and from 2,044 to 2,858 for P5. It added **340 and 369** cases
with just one available label. Both increases exceed the five-point
allowance even before uncertainty. The replacement failed.

## Estimating the channel delay from the two ends

In a [new test](../../experiments/rhythm-read/steer.md) the two ends
picked one of five channel alignments. Among 8,000 weak or impulsive
backgrounds this raised correct pairs from 3,129 to 3,298 for W2 and
from 2,823 to 3,001 for P5. Neither lower bound reached the required
gain of two percentage points. The screen still agreed on both orders
of every pair. The reader gave just one label on 353 and 259 of all
16,000 backgrounds. The alignment test failed.

## What would settle the next question?

Keep the screen decision, the raw label and the refusal reason separately.
Count one-sided availability across the full set of injected pairs.
A report limited to successfully read labels would hide the failure.

The test assumes known pulse shapes up to the generator's variation,
bounded delays, a common polarity, known gap candidates and a fixed
endpoint spacing. It does not locate a free-running onset, verify a
source, distinguish whales or establish hearing. A next test would
freeze a second pulse model, vary endpoint spacing and carrier phase,
and include competing trains. To measure transfer, use newly authorized
continuous recordings with independent start, slot and source marks,
hold out whole dates and count unmatched detections per hour as well as
lost slots. See the [start detection guide](start-detection-guide.md).

## When the weakest pulse has to clear a floor

A [common expanded alignment graph and three reading thresholds](../../experiments/rhythm-read/floor.md) gave a conditional improvement after the previous failures. Estimating pulse level from the endpoints increased correct difficult pairs by 238 in W2 and 158 in P5 per 8,000 relative to the same reader with the High floor. All 19 new bounds passed. The gain in readings and the protection against omissions relative to Low largely came from different subsets. High still issued fewer labels on incomplete forms. When only the outer pulse levels were halved or doubled on a new panel, both families failed the respective transfer checks.

[Using the two stronger interior votes](../../experiments/rhythm-read/inner.md) to set the threshold then passed all six family-by-level challenges on 4,000 new backgrounds. The endpoint threshold passed two. With doubled endpoints the interior rule still traded more omission labels for extra correct pairs. These are counts on one synthetic generator. Test unequal interior levels and independent signal shapes before transfer.
