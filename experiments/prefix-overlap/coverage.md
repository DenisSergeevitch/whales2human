# T-1626 · Can the second recorder settle the case?

[Main analysis](../../theories/failed/prefix-overlap.md) · [Code](coverage_check.py)
· [Inputs and commands](#repeat-the-measurement-checks)

**The two records do not resolve the disputed pair.** On the recorder
used for 1 April, the depth at the second click was about 15 m on
row 2823 and 10 m on row 2824. The other tag was near the surface.
At the mapped times, the nearest start in that tag's annotation table
is almost four hours away.

## Same date, different observations

Use [#1487's clock comparison](../moved-first/deaf.py)
by @boris-timofeenko. Within a date, take pairs with the same click
count and less than 2 ms difference in every stored gap. Find the
observed lag with the most lags less than .5 s away. Use their median
if there are at least five. We recover 60 supporting matches from
[S19A](../../SOURCES.md#s19a-retagged-deployment) on 091. Add 2000.202 s
to map 091b to 091a. Written attachment times instead imply 2010 s.

Neither clock has a nearby independent timing anchor for this episode.
From the start of row 2820 to the end of 2824, extending both ends by
120 s, the maximum pressure-derived depth on 091a is below .4 m under
either alignment. There is no basis to resolve microseconds across
these tags. Propagation, direct paths, drift, echoes, detector latency,
clipping and masking remain unknown. No claim of an identified listener
or its hearing follows.

For the 37 and 36 scored S01 returns on these tags, require a start
within a second on the aligned clocks, equal count and every gap within
2 ms. We get 21 one-to-one B matches and 17 full triples. For neither
2823 nor 2824 is there a match anywhere in the other tag's list.
These are matches on the same rhythm used for the clock, so they
cannot independently establish synchrony.

Use [S06](../../SOURCES.md#s06-depth-and-posture) at its native
10 Hz or 12.5 Hz, starting at sample zero. Retain the last sample
available at the start of P and all samples through B2. For an
attachment proxy use the interval from the first through last second
deeper than 20 m, as in [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)
after [#877](../../theories/current/depth-credit.md). This is a
retrospective check. The risk model uses no pressure or attachment
information.

| Whole interval P1 to B2 | Before → after | Dates at .005 | Joint gain after | Added over P |
|---|---:|---:|---:|---:|
| All, within attachment proxy | 133 → 127 | 6 → 5 | .018768 | .000296 |
| ≥2 m | 106 → 102 | 6 → 5 | .014221 | .000015 |
| ≥2 m and <200 m | 95 → 91 | 6 → 5 | .013404 | .000016 |

On those last 91 cases A changes just one forecast. The switch from
six to five dates survives removal of the near-surface intervals on
the primary tags. The second recorder's missing coverage remains a
separate problem.

## What counts as evidence of coverage?

We repeated the descriptive check behind the
[review of #1487](https://github.com/DenisSergeevitch/whales2human/pull/1487#pullrequestreview-6464511424)
and the [author's revision](https://github.com/DenisSergeevitch/whales2human/pull/1487#issuecomment-7961325581).
The two tables need only agree on click count within 1 s for this
comparison. Use S19A with 133b omitted because Focal is missing.
Retain all 40 printed interval columns and compare click counts
separately for clock matching. Only 091a and 091b need the written
attachment times. No missing flag on 133b is replaced by an identity.

Use a one-second depth grid on the receiving tag. In
[the four-point bout rule](../moved-first/bouts.py),
split when the ordered tag pair or depth class changes or more than
120 s pass between successive listed starts. With a minimum below
2 m, 23 of 159 calls match. Six of 13 bouts are entirely empty on
the other tag and contain 129 of the 136 misses. In the separate
[depth-bin table](../moved-first/deaf_more.py),
the first bin includes negative readings. Its corrected 14/147 is
0/96 with a negative minimum and 14/51 at 0 to below .5 m. Negative
gauge readings are compatible with a surface instrument.

The [merged report](../../theories/current/deaf-surface.md) credits
@yesetsissenov for pointing out that missing neighbours can be
circular evidence and that the five-match clock rule excludes 078b.
We keep that rule for comparison. The numbers below apply only to
the retained pairs. A failure to align a tag gives no evidence of silence.

**Additional check.** Look for another listed start on that tag
1 to 60 s before and after each mapped start. Then require such
support outside the **whole bout**, relative to its first and last
start. The first rule can use other calls from the same exchange.

| Receiver depth class | All | Around each call | Outside the bout |
|---|---:|---:|---:|
| Any point <2 m | 23/159 | 17/20 | 1/1 |
| All points 2–200 m | 760/786 | 694/715 | 5/5 |

Of the 20 surface cases in the middle column, 19 are on 090b. The
right column has too few observations to identify the cause. A
neighbouring start does not guarantee continuous annotation.

**Why this matters for controls.** Recheck the depth statistic in
[#1487's first test](../moved-first/score.py)
on the same 86 retained non-wearer starts. Measure mean absolute depth
change over eight seconds ending one second before a start. Compare
with candidate seconds on the same tag within 300 s and 100 m, more
than 15 s away, with comparable time since a listed ending (factor
two, both at least 10 s). Average the percentile ranks, giving half
credit for ties, and subtract 50. Keep the original motion data
completeness check and at least 30 comparisons initially.

The original 125 starts give +17.61 rank points. On the 86 that also
have a full 10 s at ≥2 m and at least 15 similarly submerged controls,
the old comparisons give **+8.74**. Restrict just the controls on the
same 86 and the result is **−2.33**. This decomposition uses the
published post hoc filter. The choice of comparison can reverse the
sign even with identical target calls.

## Would that help with the missing ascents in #2?

We used the [existing paired minutes](../../theories/current/annotation-coverage.md).
Their 81 dives retain 3,462 seconds on each side. None contains a
pressure sample below 2 m in a retained second. The fifth-mark count
stays 21 descents versus 11 ascents.

For 24 of 70 unmarked ascents a paired clock and both attachment
proxies cover at least part of the selected seconds (1,005 of 3,004 s).
We find no extra fifth arrival on the other clock in those seconds.
But on 23 of the 24, that other tag has no listed start within 1–300 s
outside either end of the covered span. As a positive control, two
of the three paired marked ascents do have a fifth arrival on the
other clock. No paired label can establish that sound was absent.
Keep the [blind audio check](../recipient/RATER.md).

## Repeat the measurement checks

Use the same S01 and D as in the [main replay](README.md). Use the
23 S06 files and one S19A CSV at the paths in
[dive-depth.sha256](../dive-depth.sha256). The script verifies each
digest before parsing. See the [S06 data release](https://doi.org/10.17632/msvscjgtfp.2)
by Jacobs et al. (2024), CC BY 4.0, and [the S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
by Assayag et al. (2026), separate table terms unclear. DSWP collected
the field recordings. Tags, reannotations and sensor views of the
same dates stay together. The 12 April 2016 view on 103a appears in
the coverage work only. No date is reserved.

```sh
O=$(mktemp -d)
python3.12 -m venv "$O/env"
P="$O/env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -IB experiments/prefix-overlap/coverage_check.py "$D"
```

For the final #2 comparison, follow the
[recipient instructions](../recipient/README.md#first-pass-without-waveforms).
That replay uses the same S19A bytes under the historical S14 folder
name, and the published [WhAM index](../recipient/wham.csv) derived
from [S07](../../SOURCES.md#s07-wham-clips). No audio is used here.
With those paths in place, run in a fresh output directory.

```sh
"$P" -IB experiments/recipient "$D" "$O/run"
"$P" -IB experiments/recipient/omissions.py "$D" "$O/run" "$O/audit"
"$P" -IB experiments/prefix-overlap/coverage_check.py "$D" "$O/audit/sides.csv"
```

Expect the same coverage tables plus the 81 paired dives. The script
checks the exact derived sides.csv from the stated Python environment.
This is an optional transfer of a coverage diagnostic. It supplies no
new training examples.
