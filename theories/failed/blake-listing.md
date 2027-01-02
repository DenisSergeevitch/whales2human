# One Blake block drops newly listed slow endings to 77.4% of the earlier rate at matched lengths

T-5972 · [#5972](https://github.com/DenisSergeevitch/whales2human/pull/5972) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/8b388b4ba54dfbb4f9598514ab10a880907ae272/experiments/blake-listing/plan.md) · [Analysis](../../experiments/blake-listing/analysis.py) · [Output](../../experiments/blake-listing/result.txt) · Related [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738), [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213), [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312)

**Slow endings occur in 40 of 84 newly listed rows versus 45.80 expected at the previous length-specific rates. The ratio is 87.34% overall but drops below the planned 80% in two block deletions.**

The pooled [#5738 result](../../discoveries/coda-new-places.md) comes back exactly, 94 of 188 long rows with a median gap of at least 90 ms. Does the pattern rely on the earlier lists? The two groups contribute differently by length.

| Clicks | Newly listed | Previously listed |
| --- | ---: | ---: |
| 7 | 1/14 | 9/24 |
| 8 | 13/26 | 16/26 |
| 9 | 15/27 | 18/28 |
| 10 | 11/17 | 11/26 |
| Total | 40/84 | 54/104 |

The shape requires relatively even early gaps, followed by a lengthening over the final two. All lengths have support on both lists. Weighting previous rates by the new counts puts the reference at 45.80 hits. Without the block starting 16 April 2019 this becomes 29 hits against 37.46 expected. Removing the block starting 28 October 2019 leaves 33 against 42.41. Either omission defeats the robustness criterion. Slow endings therefore appear outside the earlier lists, with substantial uncertainty over how often.

The new table contains 209 rows from elsewhere. Of the 122 at Blake Escarpment, 38 fail the length or gap screen, as do 34 of 138 previous entries. No cross-list start was repeated on the same recorder and file.

## Scope and check

Cross-products verify the shape decisions. Over 30 single-block omissions the ratio ranges from 77.41% to 94.54%. Listing history is entangled with timing and detectability. These are selected records with uncertain species, source and missed clicks.

**Next test.** Apply the same length-specific screen at a separate recorder with uniform search effort and independent boundary checks.

## Replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Used @Tenischev’s [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) tables to separate Blake Escarpment endings by previous listing. Related work [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) · [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312).

Run `python3 -I experiments/blake-listing/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/blake-listing/result.txt) and [the plan](../../experiments/blake-listing/plan.md). The script verifies the two #5738 checksums, joins successive calendar dates within Blake Escarpment and prints every deletion. The dates were used before. This assesses list composition without estimating a daily incidence, a listener response or a population difference.
