# A close rival erased the apparent advantage of a two-name list

**The extra precision from distributing 16 clicks did not make naming safer.**
In a two-name test with a random competitor the correct name won 79.1% of the
time. Putting the closest acoustic rival in the same slot cut that to 35.4%.
We also hid the correct name. The model then named a rival in 11.1% of random
two-name tests and 61.1% of the hardest ones. These are averages over **three
returning wearers**, with equal weight per animal. The lists are artificial.

@artkruglov with OpenAI Codex · exploratory · [primary plan](../../experiments/shortlist-plan.md)
at `bbcb06a5` · [post-score plan](../../experiments/shortlist-history-plan.md)
at `f85ea4c2` · [replay and all misses](../../experiments/README.md#shortlist).

## What the exercise measures

We know which series go together on the same tag. We ask about the tag's
recorded name after hearing an entire sample, sometimes spanning several
clips. The focal labels may themselves depend on the sound.
[Voice marker](../current/voice-marker.md) found intervals can overlap
between animals. [#609](https://github.com/DenisSergeevitch/whales2human/pull/609)
examined spread in a long profile. [#1050](https://github.com/DenisSergeevitch/whales2human/pull/1050)
tested five-series blocks with spectra. [#773](https://github.com/DenisSergeevitch/whales2human/pull/773)
tested coverage on a different workbook. Here we vary the competing names and
remove the right one on the **same test sample**, inspired by the human
speaker benchmark [VoxWatch](../../SOURCES.md#svw-varying-speaker-lists).

The [Dominica annotations, S19A](../../SOURCES.md#s19a-retagged-deployment)
contain 3,933 series. We kept 1,423 focal role-1 rows for screening. We
excluded one unrepresentable count, 109 cross-tag disputes (same date and
count, every gap within 2 ms), one nonpositive-gap row, 53 failed joins and
69 missing or inconsistent names or focal labels against
[S58B](../../SOURCES.md#s58b-spectral-labels). The 1,190 remaining series
contain 6,233 clicks. Twelve interpulse intervals (IPIs) failed the 1–7 ms
filter. These intervals describe pulses *inside* a click.

Use the first 128 valid measurements per tag. Twelve deployments on nine
dates contribute 1,536 positions in 295 series across 43 tag/clip combinations.
Six deployments on six dates carry a name seen on a different day. Six more
have no such reference. Hold out each date in turn. Use each remaining tag
with at least 16 IPIs to form a median, then take the median across tags per
name. A query supplies the median of 16 IPIs. Choose a unique nearest reference
within 0.05 ms, otherwise refuse. All dates had been used before.

## Measuring the sample and choosing its name

Across all eligible animals the mean absolute error of 19 quantiles against
the whole 128 was 0.05505 ms for 16 consecutive clicks, 0.02204 for every
eighth and 0.02459 for random selection within each eighth of the track.
This 60.0% reduction for regular spacing concerns a reference containing
the sample. The classifier uses only its median.

For each query, use all eight starts of each fixed schedule. Average every
possible list of the stated size, either containing the target name or
excluding it. Average over deployments within name, then names equally.
When testing close rivals, rank them by distance to the true name's
**training** prototype. Pair the target with the closest one, then hide
the target and use the two closest rivals. This deliberately difficult
selection requires knowing the answer. It is a stress test.

| Every eighth click | Correct with target | Wrong with target | Refused with target | False name with target removed | False name on six naturally unseen animals |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 random | 79.09% | 4.42% | 16.49% | 11.06% | 9.03% |
| 4 random | 70.60% | 13.26% | 16.15% | 22.12% | 18.06% |
| 8 random | 53.61% | 30.93% | 15.45% | 44.24% | 36.11% |
| All available | 35.42% | 50.00% | 14.58% | 61.11% | 54.17% |
| 2 closest | 35.42% | 50.00% | 14.58% | 61.11% | No reference for the target |

The planned score averages correct naming with target present and correct
refusal with it absent. Always refusing scores 50%. With every eighth click,
shortening the full list to two random names raised the score from 37.15%
to 84.01% (+46.86 points). Changing from a block to every eighth click in
the full list moved 38.89% to 37.15% (−1.74 points). The difference of
these changes was +48.60 points, +23.46 to +71.44 omitting each returning
name and +23.46 to +65.35 dropping each test date from averaging. These
are sensitivity ranges on reused data. List membership creates much of
the advantage by construction. The size contrast cleared its planned bar.
The hard-list score of 37.15% and false-name rates above 5% rule out using
this method to assign callers.

### Which mistakes matter?

| Tag | Label | Full list, correct of eight starts | Name chosen after removing target |
| --- | --- | ---: | --- |
| 078a | FORK | 8 | SOPH 8 |
| 085a | FORK | 8 | Refused 8 |
| 090b | FORK | 8 | Refused 8 |
| 091a | TBB | 0 | TWEAK 8 |
| 114b | JOCASTA | 0 | PINCHY 8 |
| 133a | JOCASTA | 1 | Refused 8 |

On 091a, even **with TBB listed**, TWEAK won every regular start. On
unseen tags ATWOOD and SAM each took the other's name eight times. The
eight starts reuse a single deployment. In the shorter, overlapping
64-click check, four returning names on ten dates gave 72.25% for
random pairs, 28.65% for the full gallery and 27.08% for the hardest
pairs. The difference of changes was +46.21 points.

## Can much older rhythms break the ties?

After scoring, we froze one more comparison. We separated the 4,930
2005–2012 rows of the [historic catalogue](../../SOURCES.md#s01-dominica-dialogues)
from 3,789 later rows in that same file. Of the early rows, 3,307 were
anonymous or ambiguous. Requiring at least ten qualifying calls over two
dates left 1,537 calls from 15 codes. We compared complete 3–10 click
series by count, duration and normalized gaps. Training dates were equally
weighted. Each pair got equal weight, then each direction and deployment.
See the [precise distance](../../experiments/shortlist-history-plan.md).

Only two of three hard pairs qualified. TBB and TWEAK lacked earlier
histories. The full rule always chose SOPH over FORK and PINCHY over
JOCASTA, even when FORK or JOCASTA supplied the test series. That is
50% with directions balanced. Count and duration alone scored 62.5%, as
did sorting the gaps. Substituting other members of their respective units
gave 37.5%. Among three qualifying same-unit pairs, all from unit J, the
three individual methods each scored 83.3%. Five other same-unit pairs
lacked support. The timing check was underpowered and supplied no evidence
for an advantage of gap order.

This is an audit of attributed groups, with possible shared annotation
bias, age differences and recorder effects. No recipient is identified.
The next test needs a roster established before scoring by observers blind
to these IPIs, plus known missed sightings and recordings of confusing
pairs on new days. Keep unfamiliar animals in the test.
