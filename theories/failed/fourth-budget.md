# W04 · Does scaling the third gap buy more correct alarms?

**The proposed ten-point gain failed.** With 56 alarms per
method, [W04](../../discoveries/fourth-click.md) found 26 calls reaching
seven clicks. Selecting the shortest third gaps found 28. Only one
date separated their scores. This challenges an extra claim about
scaling, leaving the original sharp versus mild comparison intact.

2026-12-21 · @apodgaiko with Codex · PR [#557](https://github.com/DenisSergeevitch/whales2human/pull/557) ·
[Plan](../../experiments/fourth-budget-plan.md) at `19422ecf` ·
[Replay](../../experiments/README.md#w04-equal-alarm-counts)

## Where the rules part company

At click four take calls starting with two gaps of at least 220 ms
and a third in [15, 160) ms. W04 selects a third gap shorter than
one third of the opening pair's mean. Within each recording segment
and local role, let K be how many it selects. Keep K but take the
shortest third gaps instead, earlier CSV line first on ties.
This retrospective test gives the rival the group's alarm count.
It asks which calls to select given that count. It cannot establish
a usable real-time cutoff or remove information in the count itself.
Both rules still use the first two gaps to qualify calls.

Of 362 eligible calls, 42 reached seven annotated clicks. The two
rules shared 47 selections with 25 hits. Of nine unique selections
each, W04 got one right and the rival three. Thus W04 missed 16
sevens and made 30 false alarms, against 14 and 28. Even the most
favorable possible relabeling could gain only 9/56 if membership
stayed fixed. Actual gain was −2/56 (−3.57 percentage points),
below the planned +10 points even with ties resolved against the
rival. Both tie extremes gave 28 hits.

| Date | Tag | Eligible | Sevens | K | Sharp hits | Short hits | Shift mean | Swaps |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 9 | 2 | 2 | 1 | 1 | 1.000 | 0 |
| 2014-04-24 | sw114b | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2014-04-29 | sw119b | 7 | 0 | 1 | 0 | 0 | 0 | 0 |
| 2015-03-02 | sw061b | 245 | 23 | 41 | 16 | 18 | 9.247 | 8 |
| 2015-03-19 | sw078a | 21 | 6 | 2 | 2 | 2 | 0.533 | 0 |
| 2015-03-26 | sw085a | 72 | 6 | 6 | 3 | 3 | 2.500 | 1 |
| 2015-03-31 | sw090a | 8 | 5 | 4 | 4 | 4 | 4.000 | 0 |

The 56 alarms span six dates, clearing the 30-alarm, three-date
floor. Omitting one date at a time gives −2/50 to 0/15. Removing
March 2 leaves only one swap, with both calls stopping at five.
Pooling segments and roles within each date gives 26 against 26
with 17 swaps. On these reused dates we cannot rank the methods
in a population. The result refutes only the specified sample gain.

Under cyclic shifts of the flags within each of 63 groups the mean
is 17.280 hits. Each outcome sees each flag once across all offsets,
including zero. Groups with all or no alarms cannot contribute to
a difference. Beating this weaker control does not show that scaling
helps. Compare [#25](https://github.com/DenisSergeevitch/whales2human/pull/25)
on continuous rankings and [#494](https://github.com/DenisSergeevitch/whales2human/pull/494)
on overlap.

## Audit from the dialogue table

Use [Sharma et al., Project CETI and the Dominica Sperm Whale Project
(S01)](../../SOURCES.md#s01-dominica-dialogues). Count the header as
line 1. In sw061b003 role 2, line 850 passed the sharp rule but
ended at six. Line 851 had a shorter third gap and reached seven
yet missed the sharp cutoff. The other short-only hits were 773
and 853. The reverse happened in sw061b002_14375 role 3, where
sharp-only 389 reached seven and short-only 343 stopped at five.
Run with `--details` for every error or disagreement.

The [seven development dates](../../experiments/README.md#which-recordings-count)
contribute one tag each. No training or later dates. Of 2,490 rows,
41 lacked a complete prefix or role, 2,042 failed the gap gate and
45 had another row's mark within 2 ms of a prefix click by click
four. All 362 remaining counts were available. No manual changes.
Line 110 clears seven under both the raw count and W04's reconstruction.
This sample differs from the launch pairing. A single view prevents
cross-tag repeats but can miss overlaps and echoes. Local roles need
not track individuals. Partial annotation gives no silence, hearing
or response evidence.

A separate rational-arithmetic pass scanned competing marks directly,
counted smaller gaps to assign ranks and explicitly rotated flags.
All eligible, positive and selected line sets agreed, with shift mean
21047/1218. This checks computation on the same calls. No threshold
or analysis change followed scoring.

Next freeze an absolute cutoff on training dates at W04's alarm rate.
On new encounters, have blinded annotators resolve boundaries and
sources independently. Compare both fixed rules at click four, reporting
false alarms and misses by date, especially when the rules disagree.
