# T-338 · S01/S19A segmentation check

23 December 2026 · [Draft #1960](https://github.com/DenisSergeevitch/whales2human/pull/1960) · @SeiOkami with OpenAI Codex

The [frozen plan](plan.md) tests whether coda-row boundaries change the
T-338 within-rhythm shape forecast on shared Dominica annotations. This is
an exploratory reanalysis of the seven T-338 development date groups. It
does not add biological observations.

## Inputs and replay

Inputs were checked against [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues (`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`),
S01 historical codas (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`),
and [S19A](../../SOURCES.md#s19a-retagged-deployment)
(`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
Only `106a`, `114b`, `119b`, `061b`, `078a`, `085a`, and `090b` supply
forecast cases. Same-date annotations on other tags enter only the frozen
credit checks. The historical center uses S01 exact-five split codas on 71
dates: `31.961858, 63.245397, 82.674628` percent.

Run from the repository root with the source files outside the checkout:
Python 3.11+ standard library only.

```sh
python3 -I experiments/within_rhythm_boundary_s25.py "$D" --details
python3 -I experiments/within_rhythm_boundary_s25_check.py "$D"
```

`$D/S01/sperm-whale-dialogues.csv`, `$D/S01/DominicaCodas.csv`, and
`$D/dswp-2014-2016-retagged-maor-2025.csv` are required. The first script
uses nanosecond-rounded decimal gaps; the independent checker parses the
decimal strings separately and rounds with decimal half-even. Both fail on
any source hash mismatch.

## Result

The original T-338 S01 development sample had 138 split-history cases.
Applying its greedy non-overlap rule leaves 97 S01 opportunities on six
dates, reproducing the earlier no-reuse counts and losses. Under the same
rule, S19A has 99 opportunities. Lower loss is better; the losses average
the three normalized click positions, then calls within date, then dates
equally.

| View | Cases / dates | Repeat | Local | Copy | Copy wins vs repeat / local |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 97 / 6 | 5.684847 | 8.833541 | 5.667738 | 29 / 62 |
| S19A | 99 / 6 | 5.973833 | 8.816259 | 5.740786 | 32 / 63 |
| Same mapped eligible triads | 64 / 6 | 9.543187 | 12.674921 | 8.794503 | 20 / 45 |

Across 1,386 uniquely aligned S01 first-five windows and 1,382 S19A
windows, every mapped window assigned the five matched clicks to one row
in both tables, whose start matched the shared first-click anchor within
1 ms. Rows starting before that anchor were separately counted as fused.
**No mapped first-five window split across rows in one view or fused in the
other.** Of the native eligible triads, 64 map
uniquely in both directions. Their repeat, local, and copy scores are
identical, including each date. There are 32 ambiguous or missing triads
on each side; one additional S01 and three S19A triads have no eligible
counterpart despite mapped calls. No paired triad is known to have changed
boundary membership.

| Date | Paired cases | Repeat | Local | Copy |
| --- | ---: | ---: | ---: | ---: |
| 2015-03-02 | 15 | 45.356789 | 47.266713 | 34.267805 |
| 2015-03-19 | 10 | 7.929872 | 14.714544 | 5.262792 |
| 2015-03-26 | 30 | 2.156083 | 6.620925 | 5.369561 |
| 2015-03-31 | 1 | 0.592239 | 0.361487 | 3.130828 |
| 2014-04-24 | 7 | 0.494616 | 4.595194 | 0.972286 |
| 2014-04-29 | 1 | 0.729524 | 2.490659 | 3.763748 |

This does not show that the original 138-case result is independent of all
annotation choices. It shows no boundary-driven score change among the 64
shared, uniquely mapped triads, and no observed split/fuse event among the
mapped five-click windows. The boundary effect on the remaining ambiguous
and unmatched opportunities is unresolved. The original overall T-338
sample remains exploratory and sensitive to individual cases and dates.

## Independent recount and audit trail

The separate Decimal implementation recovered the 71-date center, 97/99
native disjoint cases, 64 paired triads, zero split-across-row event maps,
and the same six-date paired losses to six decimals. The original T-338
replay also gives 97 no-reuse cases on S01, matching this denominator.

Two preliminary implementation mistakes were corrected before the final
recount: the first pass included regular-history trials; another pass
limited retrospective credit screens to the seven primary tags. The
[plan's dated audit note](plan.md#23-december-2026--post-score-implementation-audit)
records those intermediate counts. The final implementation applies
split-only histories, checks credit using all annotations from the seven
dates, and selects opportunities only from the seven planned primary tags.

The S01 table is link-only because the dataset has no identified separate
license from the CC BY 4.0 article. S19A repository terms name Apache 2.0
and MIT, but dataset terms are unclear. This report contains only derived
aggregate results. No identity, hearing, causal, or translation claim is
made.
