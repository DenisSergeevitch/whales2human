# T-1182 · When two tagged whales start codas close together, who started first at the source?

[PR #1182](https://github.com/DenisSergeevitch/whales2human/pull/1182) · @maxoon-netizen · 2026-12-22 · exploratory reanalysis · [frozen plan](../../experiments/two-way-timing-plan.md) · [reproduce](../../experiments/README.md#two-way-timing-on-two-tag-dates)

**Inconclusive: too few pairs.** Only 15 pairs of codas, one credited to each of two tagged whales and recorded on both tags, exist in S19A, and only 3 of them start within 0.5 s of each other. The frozen rule needed 8. In all 15 pairs, though, the two tags agree on the lag between the codas to within 5.2 ms. None of the 15 was a "blind" start, where neither whale could have heard the other's onset before starting.

## The idea, for someone new to whales

A tag on whale A records A's own codas and those of nearby whale B. A tag on B does the same. When one coda from each whale is heard on **both** tags, the two lags measured on the two tags give two things at once, without synchronising the tags' clocks:

- **Travel time** τ = (lag on A's tag − lag on B's tag) / 2. It is positive if each tag hears its own whale first.
- **Emission lag** L = (lag on A's tag + lag on B's tag) / 2: how long after A's coda began at the source B's coda began.

If |L| ≤ τ, neither whale could have received the other's first click before starting. Such a start cannot be a reply to the other's onset. [T-902](../failed/arrival-order.md) left this explanation open: nearly simultaneous emission, with arrival order on each tag set by travel time.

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
- **Travel time is milliseconds.** τ ≤ 2.6 ms means the other whale was about as far from each tag as the tag's own wearer, within a few metres. On these pairs the order of onsets on either tag equals the emission order to within a few milliseconds.
- **No blind starts.** All 15 pairs were sequential. The three close pairs had emission lags of 27.5, 62.6 and 172.9 ms (S19A rows 2675/2676, 2684/2685 and 2615/2614, all 2015-04-01). sw091a started first in 2 of them and sw091b in 1.
- **Agreement with #81:** #81's example pair on 2015-04-01 (S01 rows 2720/2721 and 2790/2791; lags 64.7 and 60.4 ms) is our pair at S19A rows 2684/2685, with the same lags of +64.7 and +60.4 ms.
- **Frozen verdict: inconclusive (too few close pairs).**

## What this adds, and what it does not

- **Adds (descriptive, one encounter):** for the only tagged pair with enough cross-credited codas, the whales exchanging codas were within a few metres. The lags between their starts (27–1,956 ms) were far longer than the travel time. So for this pair, the T-902 reading of "simultaneous emission plus travel time" cannot produce lags of tens to hundreds of milliseconds. One whale really started later at the source. That later start is compatible with following, a reply or a shared trigger with jitter, and the test does not separate them.
- **Does not test** T-902 as a whole. T-902 pooled every untagged voice, and some of those may be distant.
- **Data limit found:** on 2014-04-29, 35 of 63 codas recorded on both tags are credited `Focal = 1` on both. On four of the seven two-tag dates, no coda could be matched at all under this rule. The decisive version of this test needs more two-tag encounters with independent caller credits.

## Limits

This reuses annotations already studied, including #81's matching on the same recordings. τ assumes each tag sits near its wearer's sound source. A tag several metres behind the head changes τ and L by at most a few milliseconds when the whales are this close, but would matter more for distant pairs. Matching by gaps within 1 ms can pair different codas of the same rhythm. The single-offset and single-match rules reduce this risk, but no waveform was checked.

## Next decisive test

The design needs new two-tag encounters, or the S01 dialogue roles with an independent pulse-based caller check as in #81. Register the **blind** / **sequential** classification and a minimum of 30 close pairs from at least three encounters before counting. If most close pairs are sequential with lags over 50 ms, test whether the follower's lag shortens when it has just been the leader (turn-taking) or stays fixed (a shared trigger).

[Experiment log](../../LOG.md) · [Sources](../../SOURCES.md) · [Current theories](README.md)
