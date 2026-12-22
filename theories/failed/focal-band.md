# T-787 · Can one click tell us whose rhythm to follow?

**Repeating the tag wearer's last opening gap beat moving toward a
presumed partner's gap on all three dates.** Across 81 marked returns, the two
forecasts missed by **25.54 and 37.65 ms** respectively, weighting dates
equally. Frequency balance in the first click added little to loudness
in predicting the caller label. Even choosing when to follow the partner
by setting a different probability cutoff on each date **after seeing
the answers** could save at most 0.10 ms over repeating, against a
target of 5 ms.

[@Waland2](https://github.com/Waland2) with OpenAI Codex · [#787](https://github.com/DenisSergeevitch/whales2human/pull/787)
· [plan and decision history](../../experiments/focal-band-plan.md)
· [replay and independent recount](../../experiments/README.md#t-787-first-click-frequency-balance)

## What the tag hears

A tag records clicks credited to its wearer B (focal) and to other
whales A (nonfocal). A can be a different animal each time. The
credits could themselves depend on loudness, so recovering them
cannot independently verify identity.
[Marques et al.](../../SOURCES.md#s787m-foraging-click-method) used
low-frequency sound and direction to help separate **foraging** clicks.
We tested an extension to social click sequences, or codas. At 4 ms
after the marked first arrival, does a higher ratio of low to high
frequency energy favor B even among similarly loud clicks? We used
0.5 to <2.5 kHz over 3 to <18 kHz. A uniform change in gain cancels
in this ratio, but background noise and clipping can still affect it.

This is an exploratory reanalysis of [S07 audio](../../SOURCES.md#s07-wham-clips)
linked to [S19A](../../SOURCES.md#s19a-retagged-deployment) for 2 March 2015
and [S04](../../SOURCES.md#s04-may-recordings) for 20 and 23 May 2018.
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
had already found strong agreement with level on these recordings.
[#589](https://github.com/DenisSergeevitch/whales2human/pull/589)
compared first clicks with recent examples. Here the model learns only
from **other dates**. The four tags provide just three date groups.
The separate microphone test below does not use the credits to form
pairs or to score them.

## Does frequency balance help?

Of 976 rows with 5,742 marks, we excluded 116 rows on two disputed sheets,
243 without binary flags and seven with another mark within 8 ms.
The [screen](../../experiments/focal-band-plan.md) assumes supplied
onsets. It looks 4 ms beyond the feature window for competing marks
and uses clip length for offline linkage only. All remaining windows
were measurable. We compared a logistic model using peak, root mean
square (RMS) level, background and clipping with the same model adding
the energy ratio. Lower log loss in bits is better. A confident mistake
can cost much more than one bit.

| Held-out date | Onsets (focal) | Level | + ratio | Ratio alone | + earlier ratio | Errors at .5, level → combined |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 2 | 212 (107) | 1.0919 | 1.0464 | .6864 | 1.2298 | 83 → 83 |
| May 20 | 258 (131) | .9815 | 1.0054 | 1.2001 | .9793 | 51 → 51 |
| May 23 | 140 (97) | .2612 | .2686 | .9296 | .2599 | 7 → 4 |
| Equal dates | 610 (335) | .7782 | .7734 | .9387 | .8230 | 141 → 138 total |

The ratio beat a control taken 30 ms earlier but saved **.00477 bits**
against the required .02 and lost on both May dates. With 137 clipped
onsets set aside the saving was .01231. Omitting each test date gave
−.01560 to +.01909. Removing the largest recording (78 decisions,
`sw140b_Coda_25`) and refitting gave **−.01657**. These are sensitivity
ranges on three reused dates. Calls, files and overlapping training sets
cannot supply independent trials.

In disjoint opposite-label pairs within 3 dB RMS in
the same recording, the higher ratio picked B in **19/66** (2/35,
15/27, 2/4), below 65%. Louder picked B in **47/66** and the earlier
ratio in 35/66. March rows 3 and 19 of S19A differ by just 0.02 dB RMS.
The ratio favors row 19, while row 3 carries the focal credit. Both
were called nonfocal by the combined model. In March it missed 83 of
107 focal labels and none of 105 nonfocal labels.

Removing pairs with clipping after scoring left 13/56 ratio
wins. In all same-recording opposite-label comparisons, RMS ranked B
higher in 1,804/1,848, 2,369/2,569 and 918/932. These comparisons
reuse calls. Good local ordering can coexist with poor transfer of
absolute probabilities. Ranking the original 66 pairs by fitted
probability gave 49 correct with the ratio versus 47 without it.
The fitted model can learn the reverse of the proposed direction.

## Does the direction stay steady?

On March stereo clips, a source fixed
to the tag's wearer might give a steadier delay between microphones.
Of 212 onsets, 56 lacked five clicks, 20 had competing marks and five
failed the two-channel window or clipping check. Pairing by level alone
gave 59 disjoint pairs from 131 qualifying sequences. The higher first
ratio predicted a steadier delay on clicks 2–5 in **28/59**, versus
33/59 for louder and 31/59 for the earlier ratio. It needed 65% and a
win over level. Requiring opposite labels and rematching after the fact,
the focal label favored steadier delay in 10/15 pairs. A steady external source,
noise, tag motion or a reflection can mislead this check. It cannot
establish identity.

## The next opening

On annotated B–A–B triples, at A's second click, predict the gap between
the first two clicks of B's next marked coda. Keep B's last gap unless
the combined model calls A nonfocal. Then move one quarter of the way
toward A's opening. The model cannot see A's label. We use the labels
to define the test sample. This differs from the [earlier five-click
forecast](recipient-pace.md).

Of 281 nonfocal starts outside the disputed sheets, 103 lacked an immediately
preceding B, four ended the list and 49 had another next role. Of 125
triples, four lacked a usable cue, two exceeded 10 s between starts, four
had an unfinished prior gap and 34 returns started by 100 ms after A2.
The 81 scored triples came from 19 recording segments and used 205
distinct annotation rows. Some returns also served as the next triple's history.
No missing mark counts as silence.

| Date | Returns | Repeat B | Combined | Always move | Level only | Rotate A gaps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 2 | 25 | 26.13 | 36.06 | 36.06 | 36.06 | 38.54 |
| May 20 | 32 | 25.68 | 37.07 | 39.62 | 41.04 | 36.68 |
| May 23 | 24 | 24.83 | 39.82 | 36.06 | 38.44 | 39.67 |
| Mean absolute error (ms), equal dates | 81 | **25.54** | 37.65 | 37.24 | 38.51 | 38.30 |

The combined rule improved 21, worsened 46 and held 14. In
`sw143a_Coda_7`, rows 21 → 23 → 24, A's much shorter gap took the miss
from 3.97 to 109.90 ms. Rotating to the preceding eligible A gap in each
recording kept the decision fixed (two singletons). Dropping any test
date still cost 10.66–13.19 ms versus repeating. Removing the largest
recording and refitting cost 13.65 ms. Even requiring the earlier B coda
to finish before A started cost 12.45 ms on 64 returns.

## Could a better decision save this rule?

Two bounds computed **after scoring** apply only to these fixed triples
and the quarter step.

- Sort by the combined model's wearer probability on each date. Any
  cutoff takes a prefix. The best prefixes, including none and all,
  saved 0, 0.299 and 0 ms respectively, **0.100 ms** on average.
- Let each return choose the better action with the answer visible.
  Only 28/81 favor moving. The largest possible saving is **5.056 ms**
  (4.709, 4.708, 5.749). One example, `sw143a_Coda_4` rows 3 → 5 → 4,
  contributes an 88.975 ms improvement that the model skipped. Deleting
  one recording at a time puts the bound at 3.882–6.464 ms.

## Stricter March linkage after scoring

In the full archive, 29 clip lengths matched more than one row. Three
rows had interior zero gaps, including one of the 29. Excluding all
31 links left 579 onsets and a .00056 bit saving. The ratio won 19/59 label pairs and 24/51 delay pairs.
March alone now improved by 0.67 ms on 13 returns. Over all 69 returns
the combined rule still lost, 39.33 vs 30.11 ms.

## Can the same coda vote twice?

[Review by @RenatBogdanov](https://github.com/DenisSergeevitch/whales2human/pull/787#discussion_r5001387846)
prompted a post hoc check. The unit is a **marked onset on a tag**.
The original [manifest](../../experiments/inputs.sha256) excludes
sw140b 19, 21 and 26. Reading those sheets for timing only recovers
the [T-202](sensor-shape.md) and [#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
links. Nine connect 140a 15 with 140b 19 and 13 connect 140a 16 with
140b 21. Three of those 140a rows also match an unlabelled or disputed
row in the primary inventory. We counted even these possible coincidences.
Of **22 groups, all had one scored view and none had two**.

- Delete one group at a time and refit. The saving ranges from .00204 to
  .00607 bits. Each deletion leaves 19/66 ratio wins and the same pace
  errors. Drop all groups together and the saving becomes −.01960 bits
  on 588 views. Rematching gives 19/65. The same 81 returns remain.
- To cover missed links, drop all of sw140a. The gain rises to **+.30864**
  bits, positive on each date. Most comes from May 23, where both models
  now predict very poorly (9.089 to 8.364 bits, versus 1 for equal odds).
  Only 18/63 pairs favor the proposed ratio. Moving still loses on 72
  returns, 34.87 vs 27.94 ms.
- After seeing that gain, drop sw140b instead. The gain flips to **−.06705**
  bits. Moving loses 31.60 vs 19.41 ms on 58 returns, with only nine on
  May 20. Receiver selection matters. The timing screen cannot guarantee
  unique emissions when the tags have different or missing marks.

## Next test

Retire this rule. The next test needs new paired tags and an independent
array to establish direct arrivals and caller positions without loudness.
Measure both animals' prior movement and rhythm before predicting a
return. These data cannot distinguish shared activity from a response,
show what either animal heard or establish a translation.
