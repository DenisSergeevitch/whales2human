# Replay the signed tilt support study

[Finding](pitch-order.md) · [original plan](pitch-order-plan.md) at
`dce84fc8` · [offset and time checks](pitch-order-checks.md) at
`5c91c44a` · [one-minute check](pitch-order-local-plan.md) at `c0066851`

@ZabelinK with OpenAI Codex. Codex proposed the contrast, implemented
the count and independent numerical checks and wrote the report.
The checks share data and a reader. They are computational checks of
the same encounters. We have no biological replication.

## Inputs and commands

Use CPython 3.13 with its standard library and assertions enabled.
Keep source files outside the checkout. The [input reader](pitch_order_source.py)
lists all 11 SHA-256 digests and verifies each before parsing. It
derives from our reader for [#995](https://github.com/DenisSergeevitch/whales2human/pull/995)
and now keeps pressure samples. Only finite-value flags survive pitch
decoding. There is no pitch-response calculation.

Use the original files from the following teams. The Dominica Sperm
Whale Project collected the recordings. Site links and terms are in
the ledger. No source tables or traces accompany this study.

| Relative to the data folder | Source and use |
| --- | --- |
| `S01/DominicaCodas.csv` | [Sharma et al. 2024](../SOURCES.md#s01-dominica-dialogues), Project CETI revision `7228c8e`. Calendar via coda number. Link only. |
| `S19A/retagged.csv` | [Assayag et al. 2026](../SOURCES.md#s19a-retagged-deployment), revision `aab40e2`. Rename the retagged CSV without changing bytes. Starts, clicks, credits, wearer IDs and timing type. Link only. |
| `S58B/codamd.csv` | [Beguš et al. 2026](../SOURCES.md#s58b-spectral-labels), OSF deposit. Focal coda number, hand category and duration. Link only. |
| `S06/sw14_119aprh10.mat`, same pattern for 119b, and `sw15_` for 078a, 078c, 090a, 090b, 091a, 091b | [Jacobs et al. 2024](../SOURCES.md#s06-depth-and-posture), Mendeley v2, CC BY 4.0. Pressure in metres and sensor coverage at 10 Hz. |

Set D to the data folder. From the checkout root run

```sh
python3.13 -I -B experiments/pitch_order.py --test
python3.13 -I -B experiments/pitch_order.py "$D"
python3.13 -I -B experiments/pitch_order_check.py "$D"
python3.13 -I -B experiments/pitch_order_local.py "$D"
```

All four commands print JSON lines. Expect 3, 54, 30 and 17 lines
respectively. The first command checks 625 cell designs by projection
and tests spacing and tie boundaries. Before any real calculation,
30,000 simulated Gaussian experiments for each of b = 0, 0.5 and 1
with group counts (2,4,8,7) gave 1,537, 7,770 and 18,766 rejections.
These are within five simulation standard errors of .0500, .2567
and .6321. The tables below use analytic power.

## Reconstruct the links

Use [#244](https://github.com/DenisSergeevitch/whales2human/pull/244)
by Takexito and [#620](https://github.com/DenisSergeevitch/whales2human/pull/620)
by TeaOwl, including the reciprocal timing rule of
[#616](https://github.com/DenisSergeevitch/whales2human/pull/616)
by weals-theater. For each tag pair on the same day require equal count
and gap differences ≤2 ms. Exclude credits disputed across tags even
without a clock match. For series with at least three clicks use the
median offset in the densest three-second span with at least five
candidate links. Take its earliest start on a tie. Use A's focal
wearer records, reject a disputed ending in the preceding 30 seconds
on either clock, require a unique focal category row with duration
within 1 ms, and require the mapped ending inside B's annotated
wearer span. This span is only a coverage proxy.

Of 832 directed candidates, 304 lacked a clock, 129 failed the
history screen, 47 lacked a usable category or duration match and 146
were outside the span. Of 206 remaining, 90 failed local matching.
The 116 reciprocal calls have aligned starts within 1.5 s, the same
click count, B nonfocal with role above one, local rechecks and finite
coverage from 20 s before to 10 s after the local endings. They use
232 distinct rows on eight tags with six distinct wearer IDs. All
pairs passed the distinct-ID requirement. The exclusion counts are
sequential. The acoustic link is retrospective and can include echoes.

Decimal and binary floating point agree on membership. The
[rational check](pitch_order_check.py) starts from the same 206
candidates, recomputes clock modes using a sliding window, rematches
all 116 and checks all four combinations of pressure windows.
Compare `cells` and `kept` against `all` and `spaced` in the
[main calculation](pitch_order.py). The cell order is A below B with
*a*, *i*, then A above B with *a*, *i*. Absent groups have four zeros.
The two implementations agree on every cell. Each B decision uses its
local ending. No travel time or real-time end detection is inferred.

## Power and selection sensitivities

In a group with four positive counts n, let D be half the difference
between the *i* versus *a* mean contrasts in the two orders, above
minus below. For independent Gaussian errors of variance one, D has
mean b and variance Σ(1/n)/4 in the [planned model](pitch-order-plan.md).
Its information is I = 4/Σ(1/n). If any cell is absent, any three
means fit an additive category and order model and I = 0. Group
information adds. This is the squared length of the interaction after
projection off all group-specific nuisance columns. For each alternative
there is an allowed null with identical projected nuisance means. The
likelihood ratio against that null uses only the residual direction,
so a size .05 test valid for every nuisance mean cannot beat
Φ(b√I − 1.644854), using the unrounded quantile in code. The projected
test attains it. At I = 0 a random .05 rejection attains size.

For an unrestricted general category slope c, the *i* minus *a*
differences are c+b and c−b. A positive interaction can appear
with both pointing up. Detecting it is a weaker requirement than
establishing the proposed reversal. This benchmark only addresses
the interaction.

These numbers assume fixed design, known variance and independent
residuals. There is no general power bound for correlated errors.
Pooling category effects across dates or rhythms changes the question.

| Match and clearance | Spaced / all calls | Spaced power b=.5 / 1 | All power b=.5 / 1 | Best offset power b=1, all |
| --- | ---: | ---: | ---: | ---: |
| Rhythm, 1 m, window shifts | 48 / 77 | .2595 / .6388 | .3419 / .7969 | .8044 |
| Rhythm, 1 m, fixed windows | 48 / 77 | .2595 / .6388 | .3419 / .7969 | .8097 |
| Rhythm, 0 m, fixed windows | 73 / 116 | .3135 / .7496 | .3996 / .8721 | .9586 |
| Direction only, 1 m, window shifts | 48 / 77 | .2969 / .7184 | .4013 / .8739 | .8817 |
| Direction only, 1 m, fixed windows | 48 / 77 | .2969 / .7184 | .4013 / .8739 | .8873 |
| Direction only, 0 m, fixed windows | 73 / 116 | .3901 / .8614 | .5022 / .9511 | .9844 |

The first row is primary. Each row keeps direction and date.
Every native-clock design gets information from 31 March alone.
Removing that date reduces benchmark power to .05 in all six rows.
Omitting any other one has no effect. Removing the ID requirement
changes no count. The `best` search stores every reachable vector
of counts after skipping a decision or taking it with a compatible
prefix. Only one complete group occurs per informative device in
these data, so it is exact. It ties earliest-first throughout.
For fixed order assignments removing calls cannot increase I.
The `bias` search over all calls assigns a constant offset per
direction and checks every boundary and intervening interval.
These fitted offsets illustrate sensitivity only. At one metre even
these corrections cannot supply a second date.

## What was checked after the stop

For each call get the smallest and largest B minus A depth difference
over the window choices. Within each label take the largest lower
endpoint and smallest upper endpoint. Let H be the smaller of those
two label-specific maxima and L the larger of the two minima. A
common additive correction d works at clearance m exactly when
m−H < d < −m−L. Thus the clearance must be below (H−L)/2. Nonpositive
values rule out even strict ordering at zero. With the window shifts
the ceiling reaches 1.7531 m for the full March group, 0.1932 m
on 29 April. Without clearance or sample shifts, a correction between
about +0.887 and +1.300 m can create an April 2014 comparison.

[#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
favors native coda times. The older 1 April 2015 alternatives shift
091a forward or 091b back 11.27 s. Each changes the order or
ambiguity status of 19 calls. Each yields 55 spaced and 89 unspaced
eligible decisions across dates with unchanged information. Sweeping
091a +x and 091b +(x−11.27 s) gives 6,989 test points including
endpoints and all floor changes. The maximum within-rhythm April
clearance ceiling across splits is 0.5794 m with independent window
shifts, 0.6800 m without, allowing arbitrary constant pressure
correction. The 33 April calls all clear 1 m under the split clocks
at zero pressure offset but no group covers both orders with both
labels. A positive clock shift can use later pressure on the native
timeline. These are sensitivity checks, never prospective inputs.

Finally compare `span0` and `span50` in the rational check, listing
the number of possible selections, minimum span in tenths of a second
and number within 60 s. At 1 m both give (1728,146735,0). With no
buffer or displacement the counts are 6,528 and 6,464 with the
same minimum of 2,133 ticks. The [contiguous-window check](pitch_order_local.py)
independently finds both minima using all intervals and the extrema
criterion. Requiring common REC on each device gives no full set
on native depth, even pooling rhythms at zero clearance. REC is an
annotation section, not necessarily a dive boundary. At zero clearance
with freely chosen offsets and no window displacements the minimum
within a common REC pair can be 53.0 s on 31 March or 11.2 s on
29 April. None of these alternatives changes the stopping decision.
