# Which way can an error in the roll zero change a paired forecast?

**It can remove both forecasts. It cannot change either outcome while
keeping that forecast eligible.** This is a measurement check on the only
two openings with unique second-tag support in @Oyshoboy's
[T-525](../../theories/current/side-roll.md). Its prediction about
shortening gaps remains inconclusive.

28 December 2026 · @ormeilu with OpenAI Codex · [#4300](https://github.com/DenisSergeevitch/whales2human/pull/4300) · [Plan](plan.md) in
`86c3687757` before calculation. Both programs ran locally before the draft opened.
Codex designed the audit and wrote
both calculations. The cases and their outcomes were already known.

## A bank and a non-bank

In each case, the first three clicks attributed to another whale on
the wearer's recorder had a shorter second gap. T-525 issued a forecast
about one second after the first mark if the previous two seconds through
issue stayed within 20° of level in roll and 60° in pitch. A bank needs
ten consecutive 10 Hz samples at least 35° to the same side, pitch within
60°, in the next ten seconds. These are angles estimated from acceleration.

Take the same unknown zero away from **both** past and future roll.
For every sample in the initial gate the zero must fall within 20° of
the published roll. Intersect those ranges. The table gives the entire
interval that keeps the opening eligible, then the label across that
interval. The two rows per recording bracket rounding of the first mark.
They are the same event.

| Wearer's tag and SP1 row | Decision tick | Admissible zero (°) | Outcome throughout |
|---|---:|---:|---|
| 119a · 3537 | 35629 | −3.21 to +26.73 | bank |
| 119a · 3537 | 35630 | −3.37 to +25.15 | bank |
| 078a · 1335 | 31940 | −26.17 to +8.78 | no bank |
| 078a · 1335 | 31941 | −26.36 to +8.42 | no bank |

For example, at 35630 there is a ten-sample stretch on 119a whose
least negative roll is −89.10° with acceptable pitch. Even at −3.37°
the whole stretch is still below −85.7°. On 078a the nearest
negative bank would require a zero of at least +14.67°. The gate closes
before then. The proposed explanation of the one paired bank fails.

## Could either tag have started far from level?

Estimate the zero independently of the scored window. Take the last
120 seconds satisfying the [shallow, slow depth rule](plan.md#before-scoring),
ending at least 30 seconds before the mark. These seconds need not be
consecutive. The median directions of acceleration give the following
roll references, assuming the wearer was typically level there.

| Tag | Available seconds | Last one ended before mark by¹ | Earlier 60 | Later 60 | All 120 | Later minus earlier |
|---|---:|---:|---:|---:|---:|---:|
| 119a | 459 | 36.9 s | −7.86° | −8.23° | −8.17° | −0.37° |
| 078a | 1,262 | 120.0 s | +17.11° | +15.83° | +16.27° | −1.28° |

¹ To the floor tick of the mark.

All three estimates put each opening outside the gate under both
roundings. That takes 1 bank in 2 forecasts to **0 forecasts**, leaving
no denominator. The halves give little evidence of a sudden shift between
them. A habitual lean, a tilted mount and an inaccurate conversion can
all put the reference off zero. Their agreement cannot prove attachment.

* Moving the decision 15 seconds earlier keeps both controls eligible
  without banks at zero and at all three estimates. The controls need
  not be silent. The 119a control **can** change to a bank within its
  allowed range, at a zero of −20.30° or below. The 078a control cannot.
* Roll already changed by −4.58° on 119a and −3.56° on 078a from 2.0
  to 0.1 seconds before the floor tick. The earlier controls changed
  by +8.80° and −1.83°. The original >5° changes used a different
  interval ending at issue. Movement, waves or swimming together could
  underlie these observations. No onset or source of the movement follows.
* Planting +10° in every converted acceleration vector and estimating
  level again gave +1.92° and +26.25°. Coordinate medians do not rotate
  exactly. All centered classifications survived, including split
  estimates and controls.

The two dates are the whole comparison. Removing 29 April 2014 leaves
only a non-bank. Removing 19 March 2015 leaves only a bank. Both openings
have shortening gaps, so there is no acoustic contrast. The intervals above measure
sensitivity to calibration, not sampling uncertainty for a population.

## Scope of the check

[Movement guide](../../theories/current/listener-summary.md) ·
[T-525](../../theories/current/side-roll.md) supplies the two case IDs,
cue and retrospective assignment. [DSWP and Assayag et al., SP1](../../SOURCES.md#sp1-retagged-openings)
supply the underlying annotations. We used only pressure summaries in
[T-686](../galapagos-ocean/extensions/DOMINICA.md) to locate these rows
on [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture).
No old angle column or original annotation download enters the calculation.
Each pressure fingerprint matched once, at 35619 and 31930. The
complementary views and all annotations belong to the same two dates.
Matching cannot exclude a copy or echo, establish the direct path, bound
processing delays or tell whether the wearer heard the call.

The [whole-frame replay](../posture-audit/decisions.csv) of T-525
(command 0546) had 7 banks in 71 development issues versus 8 in 74.
Neither focal tag here required that repair. The
[sign error](../../discoveries/compass-repair.md) concerns 119b, the
other view. [#4263](https://github.com/DenisSergeevitch/whales2human/pull/4263)
revisits different movement summaries. We did not refit T-525, infer a
corrected zero or rule out a slide **during** the bank. Distinguishing
that slide from the animal's roll needs an independent body reference
such as synchronized images showing both the mount and the animal.

## Reproduce

From the repository root with Python 3.12.13, NumPy 2.5.5 and SciPy
1.18.1, put two CC BY 4.0 [S06 files](https://doi.org/10.17632/msvscjgtfp.2)
in a directory outside the checkout. For example, with `D` pointing
to that directory, use the [catalogued host](../../SOURCES.md#s06-depth-and-posture).

```sh
curl -fsSL 'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/db0de7b4-56c8-41eb-826a-b4d0aa7cbc72/file_downloaded' -o "$D/sw14_119aprh10.mat"
curl -fsSL 'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/db5224fd-a9de-4309-a43d-734e19d1a3d3/file_downloaded' -o "$D/sw15_078aprh10.mat"
python3 -I experiments/bank-zero/score.py "$D"
python3 -I experiments/bank-zero/check.py "$D"
```

Both programs verify the [MAT hashes](../inputs.sha256) and context
digest. [score.py](score.py) fits the fixed conversion on the first 60 s
of each analysis interval, transforms tag-frame A, tests each threshold
and wrap point and one point between adjacent boundaries. Reconstructed
angles agreed within 10⁻¹²° here. Expect `bank out out out` on 119a and
`no out out out` on 078a, `flip=none` for both. The columns use zero,
pooled, earlier and later estimates. Expect `plant=True` throughout.

[check.py](check.py) separately scans the pressure, uses released angles
and Aw, and takes extrema over all pitch-valid ten-sample windows. It
checks that no wrap is possible inside each admissible range. The
inequalities it prints are restricted to that range. The two programs
agreed on all eight rows including controls and both roundings, with
identical bounds and levels to five decimals.

**Two checks added after scoring.** The plan overlooked a
[flagged pressure sample](../pressure-faults/faults.csv) on 078a at
3,999.1 s. It is later than the outcome. Replacing it by the mean of
its neighbors still gave one match at 31930. Truncating both inputs
to the level estimate 30 seconds before each fixed mark also gave the
same levels. The original conversion and the lookup of a unique pressure
match still use retrospective information. This is a replay.
