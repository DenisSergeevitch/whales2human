# T-1182 · When two tagged whales start codas close together, who started first at the source?

[PR #1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) · @maxoon-netizen (Max Solomonenko) · 2026-12-22 · exploratory reanalysis · [frozen plan](../../experiments/two-way-timing-plan.md) · [reproduce](../../experiments/README.md#two-way-timing-on-two-tag-dates)

**Inconclusive: too few pairs.** Only 15 pairs of codas, one credited to each of two tagged whales and recorded on both tags, exist in S19A, and only 3 of them start within 0.5 s of each other. The frozen rule needed 8. In all 15 pairs, though, the two tags agree on the lag between the codas to within 5.2 ms. None of the 15 was a "blind" start, where neither whale could have heard the other's onset before starting. **All of this assumes the `Focal` credits are right.** If one whale made both codas of a pair, the two lags would also agree and 2τ would be near zero, so the timing alone cannot tell two close whales from one source credited to both tags. A post hoc pulse-interval check (below) supports two voices in the 3 close pairs, but not in 4 of the other pairs. *(Made conditional 2026-12-22 after review.)*

## The idea, for someone new to whales

A tag on whale A records A's own codas and those of nearby whale B. A tag on B does the same. When one coda from each whale is heard on **both** tags, the two lags measured on the two tags give two things at once, without synchronising the tags' clocks:

- **Travel time** τ = (lag on A's tag − lag on B's tag) / 2. It is positive if each tag hears its own whale first.
- **Emission lag** L = (lag on A's tag + lag on B's tag) / 2: how long after A's coda began at the source B's coda began.

If |L| ≤ τ, neither whale could have received the other's first click before starting. Such a start cannot be a reply to the other's onset. [T-902](../failed/arrival-order.md) left this explanation open: nearly simultaneous emission, with arrival order on each tag set by travel time.

## Earlier work on the same tags

This page reuses ground covered before. It does not repeat these results as new:

- [#81](two-tag-order.md) matched calls across tags with the rule used here. It reported 13 close pairs on 1 April 2015, and lags agreeing within 5.2 ms in all 37 of its pairs.
- [#297](pair-range.md) found two-way path differences of 0.4–2.7 m between codas credited to opposite wearers. It noted that timing alone cannot separate a close, symmetric arrangement from one source credited to both tags.
- [#979](own-tag-reply.md) built two-way timing on sw091a/b (23 anchors, median distance 1.35 m, under the same caveat). It also found that 37 of 69 shared calls on sw119a/b are credited to the wearer on both tags.
- [#747](pair-voice.md) compared pulse intervals (IPI) and found two voices behind the opposite credits on 1 April 2015, coda by coda. On 31 March it found them bout by bout. 29 April 2014 was inconclusive.

**What T-1182 adds:** a frozen classification of close cross-wearer pairs by **emission lag against travel time**, blind or sequential, which none of these did, and a pulse-interval check of the specific pairs in that classification. The small travel time and the 2014-04-29 double credits were already known. Our counts (35 of 63 under the stricter gap rule) agree with #979's 37 of 69.

## Data and method (frozen before computing L)

- [S19A](../../SOURCES.md#s19a-retagged-deployment) Dominica retagged table with the authors' `Focal` flag, on every date with two tagged whales that have `Focal` values (7 dates, development and reused pooled, so exploratory).
- A coda is matched across tags with [#81](two-tag-order.md)'s rule: ≥ 4 clicks, equal length, every gap within 1 ms, a modal whole-second offset with ≥ 5 matches per pair of recordings, within 1.5 s of it, matched once only.
- A **cross-wearer pair** is a matched coda credited to A (`Focal` 1 on A's tag, 0 on B's) and one credited to B, with lags within 2 s on both tags. A pair is **blind** if |L| ≤ τ + 2 ms and **sequential** otherwise. It is **close** if both lags are within 0.5 s.
- **Seen before the plan:** the pair count (15) and δ_a − δ_b for those pairs. L was not computed. #81 had published lags for close pairs under the S01 roles on the same recordings.

## Results

| Date | Matched codas | Credited to first tag / second tag | Credited to **both** (disputed) | Cross-wearer pairs |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 (sw119a/b) | 63 | 2 / 15 | **35** | 2 |
| 2015-03-31 (sw090a/b) | 156 | 55 / 12 | 8 | 0 |
| 2015-04-01 (sw091a/b) | 55 | 25 / 24 | 6 | 13 |
| Other four dates | 0 | | | 0 |

- **Validity checks passed.** No pair had 2τ below −2 ms, and τ never jumped by more than 10 ms within 10 s. 2τ was positive in 15/15, from 0.2 to 5.2 ms. Only 6 values exceed 2 ms, and those all come from one stretch on 2015-04-01 (S19A rows 2684–2699). The rest are within the annotations' precision, so the sign check is weak evidence for the credits.
- **Travel time is milliseconds, if the credits are right.** τ ≤ 2.6 ms would mean the other whale was about as far from each tag as the tag's own wearer, within a few metres. This agrees with #297 and #979. On these pairs, the order of onsets on either tag would then equal the emission order to within a few milliseconds.
- **No blind starts.** All 15 pairs were sequential. The three close pairs had emission lags |L| of 27.50, 62.55 and 172.85 ms (S19A rows 2675/2676, 2684/2685 and 2615/2614, all 2015-04-01; exact half-steps, so earlier text rounded them to 62.6 and 172.9). sw091a started first in 2 of them and sw091b in 1.
- **Agreement with #81:** #81's example pair on 2015-04-01 (S01 rows 2720/2721 and 2790/2791; lags 64.7 and 60.4 ms) is our pair at S19A rows 2684/2685, with the same lags of +64.7 and +60.4 ms.
- **Frozen verdict: inconclusive (too few close pairs).**

### Post hoc, after review: do the paired codas carry the credited whales' voices?

For each coda in each pair, we took the median IPI of its clicks on each tag (at least three valid values) and averaged the two views. We then asked whether that value sits nearer the credited wearer's signature or the other wearer's. Signatures are #747's: TBB (sw091a) 2.917 ms, SAM (sw091b) 3.108 ms, SALLY (sw119a) 3.150 ms, TBB (sw119b) 2.933 ms. The last is based on a single coda. Run with `--ipi`.

| Pairs | Coda credited to A | Coda credited to B |
| --- | --- | --- |
| **3 close pairs**, 2015-04-01 | 2.883, 2.979, 2.888 ms: all nearer TBB | 3.100, 3.033, 3.104 ms: all nearer SAM |
| 5 other pairs, 2015-04-01 (rows 2612–2673) | all nearer TBB | all nearer SAM |
| 5 pairs, 2015-04-01 (rows 2689–2699) | all nearer TBB | **2.27–2.33 ms in four, 2.98 ms in one: none nearer SAM** |
| 2 pairs, 2014-04-29 | 5.20 ms, far from both signatures | 2.93 ms, nearer TBB (one-coda signature) |

In the three close pairs, every coda's pulse interval fits the credited whale, so the "one source credited to both tags" reading is not supported for them. For those pairs, the statement that one whale started later at the source holds as far as IPI can show. Four of the five codas credited to SAM in rows 2689–2699 have an IPI of about 2.3 ms, unlike either tagged whale. They may come from a third, smaller whale. Those are the pairs with the largest 2τ (4.6–5.2 ms). In 2014 the check is uninformative. This check was chosen after review, uses signatures from another PR, and covers 15 pairs from one encounter.

## What this adds, and what it does not

- **Adds (descriptive, one encounter, conditional on the credits):** if the `Focal` credits are right, the whales exchanging these codas were within a few metres. The lags between their starts were far longer than the travel time: 27.5–1,327 ms for sw091a/b and 1,575–1,956 ms for the two sw119a/b pairs. *(Corrected after review from a single range of 27–1,956 ms attributed to one pair.)* For the three close sw091a/b pairs, the post hoc IPI check supports two voices. For those pairs, the T-902 reading of "simultaneous emission plus travel time" cannot produce lags of 27–173 ms, and one whale started later at the source. That later start is compatible with following, a reply or a shared trigger with jitter, and the test does not separate them.
- **Does not test** T-902 as a whole. T-902 pooled every untagged voice, and some of those may be distant.
- **Data limit (already known from #979):** on 2014-04-29, 35 of 63 codas recorded on both tags are credited `Focal = 1` on both. On four of the seven two-tag dates, no coda could be matched at all under this rule. **New:** five codas credited to SAM on 2015-04-01 have pulse intervals unlike either tagged whale. The decisive version of this test needs more two-tag encounters with independent caller credits.

## Limits

This reuses annotations already studied, including #81's matching on the same recordings. τ assumes each tag sits near its wearer's sound source. A tag several metres behind the head changes τ and L by at most a few milliseconds when the whales are this close, but would matter more for distant pairs. Matching by gaps within 1 ms can pair different codas of the same rhythm. The single-offset and single-match rules reduce this risk, but no waveform was checked.

## Next decisive test

The design needs new two-tag encounters with caller credits checked independently of timing, for example by pulse interval as in #747, before the emission lag is computed. Register the **blind** / **sequential** classification and a minimum of 30 close pairs from at least three encounters before counting. If most close pairs are sequential with lags over 50 ms, test whether the follower's lag shortens when it has just been the leader (turn-taking) or stays fixed (a shared trigger).

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Current theories](README.md)
