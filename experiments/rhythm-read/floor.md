# The floor helps quiet trains and rejects incomplete loud ones

29 December 2026 · [T-4955](../../theories/current/rhythm-read.md) ·
@eugeneasib with OpenAI Codex · [Source S4955M](../../SOURCES.md#s4955m)
· [First plan](https://github.com/eugeneasib/whales2human/blob/51e0f44057755aebf1beb731022cbd7ec9d0f89a/experiments/rhythm-read/floor-plan.md)
· [Counts](floor.txt)

**Different backgrounds explain the two improvements.** Lowering a pulse
threshold recovered both orders on quiet trains. Using the first and last
pulses to raise that threshold again prevented most of the extra labels
on incomplete forms in the louder band. In the quiet band this second
step did very little. All examples below are simulated.

## Change one decision after screening

At the end of one 256 ms window, align four channels as in [Steer](steer.md).
All three arms use the same gate, including the two extra graph margins
at 584 and 906 for the steering filter. This leaves 2,145 components.
After a pass, the three interior pulses must agree on one of four labels.
Only the minimum required strength of the weakest pulse differs.

* **High** uses 4.068, the 95th percentile of the maximum control score.
* **Low** uses 3.050, the 20th percentile.
* **Adaptive** takes half the estimated endpoint level, clipped between
  Low and High. The estimate is the largest average of the two outer
  template responses over candidate starts, normalized like the reader.

If High returns a label, Adaptive and Low return that same label. We
checked nesting on every window. The common gate admitted a background
or endpoint-only control on 327 of 16,000 backgrounds. No arm labelled
either control. Neither family had a gate switch or wrong label on a
complete form. Adaptive labelled 9 W2 and 11 P5 hybrids per 96,000.
It labelled just one order in 130 and 92 of 16,000 true pairs.

## Where the gain comes from

The two orders of each family share a background. A hit requires both
orders to be read correctly. Every abstention costs a hit. For omissions
count any label on a train missing one interior pulse.

| Family and subset | High | Low | Adaptive |
| --- | ---: | ---: | ---: |
| W2 hits, all 16,000 | 9,623 | 9,979 | 9,968 |
| P5 hits, all 16,000 | 8,957 | 9,189 | 9,181 |
| W2 hits, difficult 8,000 | 3,194 | 3,438 | 3,432 |
| P5 hits, difficult 8,000 | 2,873 | 3,033 | 3,031 |
| W2 hits, quieter 4,000 of those | 223 | 413 | 411 |
| P5 hits, quieter 4,000 of those | 157 | 291 | 291 |
| W2 omission labels, all 96,000 | 61 | 2,282 | 484 |
| P5 omission labels, all 96,000 | 66 | 2,022 | 375 |

The difficult modes are weak and impulsive. On the lower generator scale
Adaptive recovered 188 and 134 pairs over High, yet removed just 2 of
108 and 2 of 64 omission labels from Low. On the higher scale it
recovered 50 and 24 pairs and removed 496 of 657 and 423 of 563
omission labels. Each scale supplies 24,000 omission variants per family.
Over both scales Adaptive still labelled more incomplete forms than High.
The gain in true pairs remained positive on omitting each mode.

All 19 simultaneous one-sided bounds passed on this new panel. Lower
limits for difficult pair gains over High were 2.37 and 1.49 percentage
points, rising to 3.64 and 2.46 in the lower band. The omitted-label
reduction against Low had lower limits of 1.53 and 1.39 points across
all modes. Six omission variants share one background, so the bound uses
16,000 background averages. [Full counts and bounds](floor.txt) retain
both directions of one-sided readings and the mode checks. These are
conditional on calibration and this generator. The earlier failed test
of Steer versus G98 used different methods and criteria and remains failed.

## A second panel breaks the apparent trade-off

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/27419d79e6cabeca22920b02b6139cd23a0c1d68/experiments/rhythm-read/stress-plan.md)
· [Counts](stress.txt)

On 4,000 new backgrounds change only the two outer pulse levels. All
interior pulses, echoes of those pulses and background noise stay fixed.
To check that isolation, we reconstructed the change a second way. In
raw sample indices 1,000 through 3,699 the endpoint-only control equals
the background. Outside this interval the trains equal the endpoint-only
control. Replacing just the outer regions reproduced every modified
window exactly after float32 rounding.

The three criteria below were specified as descriptive counts. Gain over
High and loss to Low use the **same 2,000 difficult backgrounds** in each
row. The last column counts labels removed from Low on the 24,000
omissions across all modes. Entries give W2 then P5.

| Outer amplitude | Gain ≥20 | Loss ≤20 | Removed ≥240 |
| --- | ---: | ---: | ---: |
| Half | 52, 36 | 0, 0 | **125, 115** |
| Original | 59, 42 | 2, 2 | 451, 400 |
| Double | **9, 7** | **51, 39** | 554, 473 |

**Both changed levels failed in both families.** Halving the outer pulses
left too many omissions labelled. Adaptive also gave at least one wrong
label in 1 W2 and 3 P5 true pairs out of 4,000 each. Doubling the outer
pulses raised the floor too often for the gain to survive. No arm gave
a label to a background-only or endpoint-only control. The gate passed
either control on 63, 70 and 68 of 4,000 backgrounds respectively.
Within each level no gate decision switched between the two orders.

Changing outer pulses can change alignment, timing and screening before
the floor is applied. These comparisons isolate the floor **within**
each level. Across levels they test the pipeline as a whole. A useful
next check would estimate level from the other two interior pulses when
testing a slot. That estimate must itself be challenged with missing
pulses and unequal interior amplitudes.
## Replay and limits

From the repository root, CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/floor.py
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/floor_check.py
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/rhythm-read/stress.py
```

[Primary code](floor.py) checks the source hashes and applies Steer's
beam to the expanded graph. [Cross-check](floor_check.py) shares the
generator and computes the beam by matrix projection. It uses sparse
connected components, direct shift searches and a separate numerical
solver for the confidence limits. Expect
`PASS: 3 cutoffs, 24 subsets, 19 bounds, decision True`.
[Stress code](stress.py) checks both constructions and compares the two
sets of scores to within 1e-10 on every variant. Codex implemented and
ran both calculations. The [development replay](floor_pilot.py) uses
the original Steer graph on the first 1,000 old backgrounds per mode
only. Run it with the same command prefix to reproduce the pilot counts
in the plan. A separate team and recording system would be needed to test
transfer.

The shape, candidate orders, endpoint separation and level schedule
are built into one generator. The reader does not see the scale labels.
The lower scale is an amplitude band, not a measured signal-to-noise
ratio. This cannot identify a sender, establish a listener response,
count missed events in recordings or justify removing incomplete trains.
