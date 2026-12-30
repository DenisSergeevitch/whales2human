# T-4280 · Does one moving stereo path per triple resolve the disputed clicks?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short explanation](../../theories/failed/moving-clicks.md) ·
[First plan](plan.md) · [Solver and coverage](solver-plan.md) ·
[Proof and checks](geometry.md) · [Primary results](score.txt) ·
[One unreliable pulse](repair-plan.md) · [Held-block check](block-plan.md)

**Leave the disputed assignment open.** The joint test recovered
19 of 33 constructed pairings uniquely and reversed none. It
needed 22. Neither second-click assignment fits on the disputed
opening. If just one observed pulse can have an unreliable spectrum,
both assignments fit by ignoring the **same** pulse.

## Why this opening matters

One assignment among stereo-tested pairs changes the timing
verdict in [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246).
The rule there requires B to close half the gap toward a longer
first interval of A if still waiting to emit its second click.
Leave other rows as listed, use the restricted selection, permit
±1 ms per stamp and a delay between 0 and 50 ms per deployment.
Two openings are necessary for the constant-delay conflict.
Allowing a change of 10 ms per 100 ms of initial lag in
[#4278](https://github.com/DenisSergeevitch/whales2human/pull/4278)
makes three openings necessary.

[Rebuilding those conditions](inputs.txt) found **only one** of
the three with both stereo crops. It is the same pivotal choice
under both timing rules. Even perfect assignment on the available
crops could not verify the other two. Our acoustic fit uses none
of the timing verdicts or the actual gap lengths as predictors.

## What is new

* [#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249)
  tested the first and second clicks. Our subsequent local
  motion calculation bounded how fast one path would need to
  change to explain four unassigned cuts together.
* [@abarsegov's later-anchors comparison](https://github.com/abarsegov/whales2human/blob/c03fee4621d2b1c8733a895cb9a423165d4f960c/experiments/later-anchors.md)
  already tested third clicks, comparing each proposed first
  and second separately with the third. Of 33 control pairs,
  11 were uniquely correct. Among 15 openings, five uniquely
  supported the listing, four allowed both and six neither,
  including the disputed one.
* Here one common corrected **middle** spectrum has to accommodate
  both neighboring pulses. We optimize both steps simultaneously
  while allowing the channel relation to change. The
  [sphere construction](geometry.md) proves the convex relaxation
  exact for three observed stereo lines per frequency. There are
  artificial triples for which every pair fits but the whole
  triple fails.

The step allowance h permits an angular turn of up to π f h on
each frequency, independently. h = 2.5 µs per step is a diagnostic
scale. The model includes a change of that size in relative delay
and more general, possibly nonphysical changes. Fit the largest
of the three relative projection errors as small as possible.
The two triples in an opening must each pass the training tolerance.
Try both orders of the seconds and both orders of the thirds.
Third clicks are available only in retrospect.

## Controls first

We checked 219 clips, the 218 mappings by @egbred and 71 exact
crop alignments. From 22 original openings five had interleaved
thirds, one clipped and one had overlapping windows. Fifteen
remained in four blocks, including the pivotal opening. Of 98
isolated references, 97 gave eligible triples in five blocks.
Within each held-out block, zip the two role lists of isolated
triples in start order without replacement. This gives 33
constructed pairings with known answers by construction. They lack
simultaneous interference. Use the nearest-rank 90th percentile
of isolated triple errors in the other blocks, recalculated for
each motion allowance.

| Panel | h (µs) | Listed only | Exchanged only | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| Controls, 33 | **2.5** | **19** | **0** | **10** | **4** |
| Controls | 0 | 14 | 0 | 15 | 4 |
| Controls | 5 | 18 | 0 | 10 | 5 |
| Openings, 15 | **2.5** | **6** | **1** | **1** | **7** |
| Openings | 0 | 5 | 1 | 3 | 6 |
| Openings | 5 | 6 | 0 | 1 | 8 |

**Control forecast failed.** At least 22 uniquely correct and at
most one uniquely wrong were required. At h = 2.5, 16 of the 19
control successes survive every single additional calibration
block omission. On the actual openings, five of six unique listed
choices and none of the one exchanged choice survive all omissions.
Neither assignment at the pivot passes in any of the three settings,
including all four calibration deletions per setting. The actual
listings are unverified. No threshold decision in this table was
numerically unresolved. The [full scores](score.txt) give calibration
ranges and counts of wider numerical brackets.

At the **same** primary triple tolerance, using three separate
optimal edge fits instead changes no final decision. Requiring a
joint trajectory eliminates two more individual path proposals
in controls, zero in the openings. The difference from the earlier
11 of 33 involves calibration, allowed motion and an additional
edge. It cannot be credited to a shared middle correction alone.

## What if one spectrum is wrong?

In a [planned follow-up after the primary counts](repair-plan.md),
keep six event slots but let one measured spectrum be arbitrary.
This models one unreliable registration, without changing event
counts, times or order. The other five pulses must be mutually
compatible. A missing middle line can interpolate on a shortest
arc. See [the derivation](geometry.md) and [full results](repair.txt).

| With one wildcard | Listed only | Exchanged only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| Controls | 21 | 0 | 11 | 1 |
| Openings | 9 | 1 | 4 | 1 |

The pivotal case goes from neither to both. The
[additional check](blocks.txt) asks which pulse could be ignored.
There is just one possible position for each assignment, and
the two positions coincide. This survives each extra training
block omission. Even knowing which spectrum might be unreliable
would leave the assignment unresolved here. The result does
not prove a bad recording.

### Can a new threshold settle the question?

As a deliberate hindsight check, multiply all held-out thresholds
by one common nonnegative factor. Allow at most one uniquely wrong
control. The [sweep](repair.txt) covers every such factor, including
the decision boundaries.

* With all six spectra trusted the largest unique correct count
  is **20/33**. No eligible factor gives one stable unique answer
  at the pivot across the calibration deletions.
* With one wildcard, a factor chosen on these same examples can
  yield **23/33** together with stable support for the listing.
  No eligible factor does that for the exchange. This apparent
  success depends on choosing a threshold after looking.
* In the [next check](block-plan.md), remove all cuts from a
  test block before choosing a multiplier. Within training,
  exclude each control's own block from its calibration too.
  Keep all factors maximizing guaranteed correct controls with
  zero possible reversals on training. Repeat for five held-out
  blocks. Over all maximizing choices the total held-out unique
  correct count ranges from **15 to 21 of 33**, with zero uniquely
  wrong. At the pivot some optimizing choices give only listed,
  others allow both or fall into the numerical guard. Dropping
  one further block leaves only one of four runs with unanimous
  support for the listing. [Full outcome](blocks.txt).

The entire exercise uses **one previously examined deployment**.
This last check diagnoses sensitivity to selection and supplies
no independent biological validation. Unknown paths, motion,
windowing, saturation, other sources and missed pulses can
all affect these fits. See [overlaps](../../theories/current/second-voice.md)
and [caller audio](../../theories/current/caller-audio.md).
An independent synchronized registration of the contested events
would be much more informative than another choice of threshold.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.2, Clarabel 0.11.1.
Use one BLAS thread. Install these packages in an isolated
environment. Run from this checkout.

* Set `data` to a local directory with the S07 and S19A files
  specified in [the manifest](../stereo-caller-label.sha256).
  Credit Dominica Sperm Whale Project via Project CETI,
  Paradise et al. [WhAM](https://arxiv.org/abs/2512.02206),
  [S07 revision](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
  CC BY 4.0, and Assayag, Gero, Paradise and Diamant
  ([2026](https://doi.org/10.1080/09524622.2026.2684665),
  [S19A revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  separate terms unclear). No audio, rows, identifiers or recorded
  times redistributed.
* Set `stereo` to [the pinned #4249 experiment directory](https://github.com/weals-theater/whales2human/tree/6a65d9d37f75b9c8085c027fc826e24744d0fae4/experiments/second-pairing)
  and `timing` to [the pinned #4246 directory](https://github.com/weals-theater/whales2human/tree/becc6494f8da663c361373fee51e6730f5f7fca1/experiments/pending-copy).
  Their readers and data inputs are digest checked. Use `root`
  for a checkout with the deployment limits and @lemonleks's pair
  register and `map` for one with the stereo manifest and mapping.
  These can be the same full project checkout.

```sh
python -I -B experiments/moving-clicks/controls.py
python -I -B experiments/moving-clicks/inputs.py "$data" "$stereo" "$timing" --root "$root" --stereo-root "$map"
python -I -B experiments/moving-clicks/score.py "$data" "$stereo" "$timing" --root "$root" --stereo-root "$map"
python -I -B experiments/moving-clicks/verify.py "$data" "$stereo" "$timing" --root "$root" --stereo-root "$map"
python -I -B experiments/moving-clicks/repair.py "$data" "$stereo" "$timing" --root "$root" --stereo-root "$map"
python -I -B experiments/moving-clicks/blocks.py "$data" "$stereo" "$timing" --root "$root" --stereo-root "$map"
```

[controls.py](controls.py) checks known optima, transformations
and pair reductions. [inputs.py](inputs.py) verifies the join and
selection. [fit.py](fit.py) and [score.py](score.py) implement
the primary comparison. [verify.py](verify.py) reconstructs all
381 spectral cuts by integer peak detection and direct Fourier
sums and solves the dual separately, sharing selected windows and
the numerical backend. It [reproduces](verify.txt) all primary
counts and the pivotal verdict. [repair.py](repair.py) enumerates
erasure masks and threshold bands. [blocks.py](blocks.py) checks
the pulse position and recalibration without the held-out block.
