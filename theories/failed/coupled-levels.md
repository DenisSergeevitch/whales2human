# T-757 · Levels across tracks

**A quarter step toward an intervening click raised level error from 3.60 to
4.88 dB on 20 May and from .88 to 3.53 dB on 23 May.** Retire H1–H3. The
second date lacks support for H1 and H2.

[Plan](../../experiments/coupled-levels-plan.md) ·
[Challenge](../../experiments/coupled-levels-checks.md) ·
[Replay](../../experiments/README.md#levels-across-tracks) · [Gubnitsky et
al., S04](../../SOURCES.md#s04-may-recordings) ·
[#757](https://github.com/DenisSergeevitch/whales2human/pull/757)

## Test

[#587](https://github.com/DenisSergeevitch/whales2human/pull/587) grouped overlapping pulses. [#589](https://github.com/DenisSergeevitch/whales2human/pull/589) tested role changes, [#708](https://github.com/DenisSergeevitch/whales2human/pull/708) shared tempo and [#751](https://github.com/DenisSergeevitch/whales2human/pull/751) relative arrival delay. Here we ask whether two interleaved worksheet tracks share level or spectral changes and whether one moves toward the other. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) cautions about loudness in Focal assignments. We use those labels only for a sensitivity check.

Take consecutive intervals up to 600 ms in distinct rows of at least four
clicks, alternating A1 B1 A2 B2 or the reverse. Exclude marks within 6 ms of
another mark or without a usable pulse. Of 758 rows, 752 met the length
minimum. Of 4,421 marks, 4,401 had usable isolated windows. There were 2,843
and 777 eligible intervals before joining. Center on the largest absolute
deviation from the local mean within ±2 ms. Record its dB level. Sum squared
adjacent differences in the normalized, demeaned ±1 ms waveform as
roughness.

Each row pair has equal weight after averaging its joins. Require 20 pairs
across three files per hypothesis on 20 May, with the same test on 23 May
where supported. H1 and H2 give half credit for a tied change. Control for
row pair and orientation by substituting each other eligible B interval in
turn. A and B follow temporal order within a join.

## Three predictions

| Test | Date | Files / row pairs / joins | Measured | Control |
| --- | --- | ---: | ---: | ---: |
| H1. Level sign agreement | 20 May | 12 / 84 / 342 | .487 | .474 |
| H1 | 23 May | 3 / 17 / 65 | .587 | .395 |
| H2. Roughness sign agreement | 20 May | 12 / 55 / 118 | .451 | .464 |
| H2 | 23 May | 3 / 11 / 19 | .691 | .618 |
| H3. Mean absolute dB error | 20 May | 14 / 122 / 422 | 4.879 | 3.601 / 5.060 |
| H3 | 23 May | 5 / 25 / 81 | 3.527 | .879 / 3.475 |

**H1 failed.** Common gain should align level changes at least 60% of the
time and by .05 over substitutions. On 20 May both conditions failed.
Dropping sw140b clip 36 gave .465 vs .462. Opposite binary Focal labels gave
.421 vs .446. The second date fell three pairs short of support.

**H2 failed.** A shared spectral change could persist even with opposite
level shifts. Keep only strictly opposing changes and rival B intervals also
opposing A. Apply the same agreement margins to roughness. Both failed on 20
May. Removing sw140b clip 11 gave .430 vs .443. Opposite labels gave .455 vs
.532. The apparent 23 May advantage rested on 11 pairs and reversed to .517
vs .550 without clip 7.

**H3 failed.** At A2 +3 ms, predict B2 by moving a quarter from B1 toward A2
in dB. Require a 5% error reduction over both holding B1 and moving a
quarter toward A1. The interval and quality filters use B2, so this
conditions on a later usable mark. Holding won on both dates. Removing the
largest file for each date gave 4.505 vs 3.059 and 3.183 vs 1.433. Opposite
labels on 20 May gave 6.378 vs 4.950. Every 23 May pair had opposite labels.

In sw140a clip 15 rows 12/13, roughness lost all three eligible joins
against .833 under substitution and the step cost 3.168 vs .573 dB over
seven joins. Rows 16/17 favored the step, 15.761 vs 16.046.

## Best possible step after seeing the answers

After the losses we bounded the benefit of retuning H3. For a common
fraction in [0,1], weighted absolute error is piecewise linear. Evaluate
endpoints and every in-range fraction giving a perfect prediction on one
join. On 20 May the best was .003693 of the gap, saving .0669%. On 23 May
staying put was optimal. Even allowing a separate hindsight choice for every
file saved just 1.7614% and .0578%. No such file-level tuning could reach 5%
against holding alone. The bound does not cover event-specific weights or
nonlinear forecasts.

Overlaps share rows. Changing geometry or delayed paths can move both
measurements, and received level does not measure source output directly.

## Limits and check

Both dates were already studied. Keep each day together and exclude
alternate views as in the launch inventory. No independent replication.
First-sheet rows can reflect annotation practice or multiple paths from one
source. No reliable caller identities, assigned listeners or behavioral
outcome. Test common gain and convergence on new localized tracks with
independently measured source levels.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile reconstructed joins by
sorting all four endpoints, reproduced all primary pair scores to five
decimals and recovered both hindsight bounds by weighted medians. The public
script uses ffmpeg and gave byte-identical output on rerun.
