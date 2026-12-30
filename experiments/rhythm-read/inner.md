# The other two interior pulses can set the floor

29 December 2026 · [T-4955](../../theories/current/rhythm-read.md) ·
@eugeneasib with OpenAI Codex · [Source S4955M](../../SOURCES.md#s4955m)
· [Plan fixed before scoring new backgrounds](https://github.com/eugeneasib/whales2human/blob/544baec1ffc8b680d1dbed6639817e9d5911885e/experiments/rhythm-read/inner-plan.md)

The [outer level test](floor.md) failed when we halved or doubled the
two endpoint amplitudes. Can the three interior votes supply their own
level reference? At the selected start, order the winning normalized
interior scores a ≤ b ≤ c. Test the weakest score a against half the
average of b and c, clipped between the same Low and High floors.
Thus a weak slot cannot lower its own threshold. The endpoints still
influence channel alignment, timing and screening.

We developed this one replacement on the earlier stress panel.
[Development counts](inner-pilot.txt) use those same backgrounds.
In [the new test](inner.txt) only the backgrounds and displacements
are fresh. The calibrated limits, signal model, four candidate forms
and three amplitude factors stay fixed.

## Same transfer challenge

Each row compares both rules to the same fixed High and Low thresholds.
Gain over High must reach 20 pairs. Loss to Low can be at most 20.
Those counts use 2,000 difficult backgrounds. Each rule must also remove
at least 240 of Low's labels on the 24,000 omission variants across all
modes. All three checks apply separately to every row. The three
amplitudes reuse the same 4,000 new backgrounds.

| Outer level | Family | Outer gain / loss / removed | Inner gain / loss / removed |
| --- | --- | ---: | ---: |
| 0.5× | W2 | 43 / 0 / 116 | 39 / 4 / 474 |
| 0.5× | P5 | 41 / 0 / 140 | 39 / 2 / 480 |
| 1.0× | W2 | 49 / 1 / 446 | 48 / 2 / 483 |
| 1.0× | P5 | 42 / 2 / 433 | 42 / 2 / 479 |
| 2.0× | W2 | 6 / 44 / 545 | 48 / 2 / 484 |
| 2.0× | P5 | 3 / 42 / 524 | 43 / 2 / 489 |

**Inner passed all six rows. Outer passed only the two at the original
level.** This meets the planned comparison on new backgrounds. The rows
share a generator, calibration and source assumptions. They are six
conditions within one panel.

The fixed criteria expose a trade-off. At half amplitude Inner cut
omission labels from 438 to 80 for W2 and from 394 to 54 for P5 versus
Outer, losing four and two correct difficult pairs. At double amplitude
Inner recovered 42 and 40 more correct difficult pairs than Outer,
while omission labels rose from 23 to 84 and from 18 to 53. High still
gave the fewest omission labels in every comparison.

At half amplitude Inner issued a wrong label on two true pairs per
family out of 4,000. At both other levels it issued none. Across levels
it read just one order on 23–33 pairs per family and labelled 4–10
hybrids per 24,000. No arm labelled either control. The common gate
passed a control on 73, 79 and 79 of the 4,000 backgrounds at half,
original and double amplitude, with no switch within a true pair.

## Replay

From the repository root in the [same environment](floor.md).

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/inner.py --pilot
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/inner.py
```

[Code](inner.py) checks the changed waveform two ways. It calculates
the reference both from sorted peaks and from the sum minus the
minimum, using a moving maximum and a direct search over the allowed
shifts. Codex checked subset sums and the three decisions from aggregate
counts separately. This is a fixed descriptive test. It gives no
sampling guarantee, source assignment or field estimate. The next
challenge is unequal interior pulse levels, particularly a weak real
pulse beside two louder ones.
