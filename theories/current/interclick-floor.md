# T-729 · Sound between paired clicks

**Between-click energy changes correlated .772 and .853 across two tag
windows, yet rotating whole rows still gave .750 in the second.** Keep the
alignment question open. The stronger specificity test failed.

[Plan](../../experiments/interclick-floor-plan.md) ·
[Challenge](../../experiments/interclick-floor-checks.md) ·
[Replay](../../experiments/README.md#sound-between-paired-clicks) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings) ·
[#729](https://github.com/DenisSergeevitch/whales2human/pull/729)

## Test

What aligns after we cut out the marked pulses? [#603](https://github.com/DenisSergeevitch/whales2human/pull/603) tested the order of
those pulses and [#655](https://github.com/DenisSergeevitch/whales2human/pull/655) used noise labels. Here we reuse the timing links from
[#603](https://github.com/DenisSergeevitch/whales2human/pull/603). Of 177 rows, 176 have at least four clicks. Require equal count, all
corresponding gaps within 2 ms and a unique partner both ways. In clip pairs
with at least four such links keep first-mark offsets within 15 ms of the
median of the others. All 22 candidates remained.

Inspect the first three gaps retrospectively. Cut 30 ms from both ends.
Align whole 2 ms bins to each preceding mark and compare common prefixes of
at least 30 bins with no mark within 20 ms. In each bin take the log of one
plus mean squared first differences of the samples. This downweights slow
fluctuations. Correlate the sequences and compare circular shifts of 10 and
20 ms in both directions. Average within row pair then equally across pairs.
Require three pairs per window, correlation at least .10 and a lead of .05
in each.

## Time shifts and row swaps

Only 50 of 66 gaps remained. In sw140a clip 15 and sw140b clip 19, rows 7/7
and 13/10 lost all gaps. In clips 16 and 21 all 13 row pairs contributed.
Entries give means at zero shift and across shifts.

| Cuts | 15/19 | 16/21 |
| --- | ---: | ---: |
| Main | .772 / .231 | .853 / .195 |
| Raw energy | .015 / −.001 | .157 / .012 |
| Drop loudest tenth on both sides | .569 / .245 | .764 / .281 |
| Start at 50 ms | .720 / .171 | .687 / .100 |
| Rotate whole rows, one step | .226 / .064 | .750 / .123 |

The planned comparison passed, but raw energy lost the advantage in the
first window and the second showed high correlation even after pairing the
wrong rows. The rotation used 18 and 27 gaps versus 21 and 29 originally. A
repeating pattern after each click could align unrelated cuts.

## Same length challenge

After seeing that warning we fixed a second check, keeping exactly the first
30 bins per gap and applying the proximity veto to that length. Within each
gap number subtract each tag's median log profile across rows. Compare mean
residual correlation with every nonidentity cyclic rotation in A-onset
order, preserving length and support.

| Window | Pairs by gap | Lead over best rotation by gap |
| --- | --- | --- |
| 15/19 | 8, 8, 8 | .641, .675, .631 |
| 16/21 | 13, 13, 3 | .005, −.150, −.134 |

We required a .05 lead in two gaps per window. The second passed none. In
gap two the matched score was .154 and a rotation reached .304. Shorter cuts
restore a row in the first window. Timing links use both tags and can select
similar post-click patterns. Unmarked clicks or delayed paths can also
remain. A high correlation relative to time shifts alone does not establish
a unique link.

## Limits and check

The two windows use the same two tags on a single previously studied date.
No training or independent replication. First-sheet rows can reflect
annotation practice or multiple paths from one source. No reliable caller
identities, assigned listeners or behavioral outcome. Test unique matches on
new synchronized records after removing the typical post-click profile.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile rebuilt all 22 links,
used direct bin differences and scalar correlations to reproduce retained
counts, row means and all six sets of residual rotation scores to five
decimals. The public script uses ffmpeg and gave byte-identical output on
rerun.
