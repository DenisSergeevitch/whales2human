# T-4321 · Does strict matching favor a quieter second tag?

28 December 2026 · [#4321](https://github.com/DenisSergeevitch/whales2human/pull/4321) · @ormeilu with OpenAI Codex · exploratory audit
of [listener measurements](../current/listener-summary.md)

**The prediction failed.** Of 192 codas already listed on two tags,
the usual interval rule rejected 45. For 19 we could compare nearby
accepted calls. The second tag showed greater movement before the
rejection in **43.0%** of comparisons after weighting. We required
65%. The same comparison gave 53.9% on the first tag and 46.5% using
the second tag's movement from a neighboring call.

This tests which recordings survive matching. Both tags already have
a mark. A rejection means a mismatch between listings.
The summaries cannot tell how often a microphone or an annotator
missed a whole coda. They contain no measurement of water noise.

[First plan](https://github.com/ormeilu/whales2human/blob/e62c9bc540e20672320b3964059e9e45b55b84a4/experiments/motion-selection/plan.md) · [Every rejection and comparison](../../experiments/motion-selection/result.txt)
· [Independent recount](../../experiments/motion-selection/check.py)

## Why look before a call?

A recorder moving through water might lose faint clicks. If so, requiring
close agreement between two recordings could select periods when the
second tag was already quiet. That could affect a [forecast of quieter
movement](paired-quiet.md) before anyone measures the next five seconds.

[T-3737](listing-motion.md) checked for absent entries during shallow
movement on these dates. We require entries on both tags at 2 m or deeper.
[Receiver listing](../current/receiver-listing.md) found no comparable
listed and unlisted calls. [T-3272](listener-tag-gap.md) found a loose
copy for all 160 eligible calls. [T-3074](../../tools/coda-pairs.md)
showed how often the usual rule fails to join two existing entries.
Its [sensitivity test](../../experiments/coda-pairs/changed.csv) copied
acoustic measurements between tags. Here we leave every reading intact
and ask whether the rule selects different movement histories. The
samples differ from those previous studies.

A is the tag whose table credits its wearer. B lists another voice.
Both are local labels. We measured how much the magnitude of acceleration
varied on each recorder from six to one seconds before its own marked
start. That measure can change with earlier calls or waves and can
stay small during a fast glide. We cannot translate it into sound level
or swimming speed.

## Which pairs the rule rejected

The rule keeps equal click counts with every gap agreeing within 2 ms.
Of the 45 rejections, **41 had equal counts**. Three had more marks on
B and one had fewer. On that one (S01 lines 2789 and 2719), B had three
marks against four on A and showed *less* prior movement than for its
only control, A line 2792. Equal counts cannot exclude substitutions.

| Date | A/B tags, either direction | Kept | Rejected | With controls | B higher | A higher | Shifted B higher |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 119a/b | 20 | 14 | 8 | 37.5% | 57.3% | 38.5% |
| 19 Mar 2015 | 078a/c | 3 | 0 | 0 | — | — | — |
| 31 Mar 2015 | 090a/b | 76 | 22 | 7 | 76.2% | 50.9% | 71.4% |
| 1 Apr 2015 | 091a/b | 48 | 9 | 4 | 0% | 50% | 25% |

Each rejection gets equal weight inside its encounter. We compared it
with every accepted call 7–120 seconds away on A in the same direction,
with the same number of A clicks, the same overlap status on A, B depths
within 10 m of each other and the same sign of B's preceding
vertical speed (down vs other). Ties count half. The 52 comparisons use
25 distinct controls. On 31 March, B had greater prior variation for lines 2166/2451
than for all seven controls. Moving B's activity by one call gave the
same seven wins.

The adjacent dates form one encounter (48.5% on B). With either
supported encounter omitted, the remaining score was 37.5% or 48.5%.
The equal-encounter mean was 227/528. These are weighted shares, not
counts of independent trials. With just two informative groups even
unanimous signs would give only 1/4 under fair independent signs.
The difference from the 65% target cannot rule out selection in other
recordings.

* Absolute vertical speed on B gave 46.8%. Matching direction alone
  gave 44.9% for B acceleration across all 45 rejections.
* With overlap excluded on both tags, 13 rejections had controls and
  B scored 42.1%. Requiring stable tag placement left just 29 April,
  eight supported rejections, below the support floor.
* **After scoring**, we asked how much choosing controls could matter.
  Using each control at most once allows five comparisons on 29 April
  and eleven in the adjacent dates. Combining all 372 and 420 maximum
  assignments gives 156,240 choices. The B score spans **32.7–67.3%**.
  Only 840 reach 65% and 608 also clear both ten-point control margins
  and the omission rule. These are possible choices, with no probability
  attached. A favorable selection can pass. The planned average fails.

## Who counted and what remains uncertain

Of 462 T-3074 S01 links, 21 lay outside the four pairs, five involved
multiple mappings, 223 lacked a unique direction by role, one failed
the gap screen, four had competing credits, three failed coverage and
13 were too shallow. That leaves 997 A and 999 B click marks in the
192 pairs. No evidence of silence was used. Twenty-six rejections lacked
a matched control. Identity, paths, echoes, clipping, horizontal
separation and true attachment remain uncertain. The reference links
themselves require agreement on several clicks. The hardest examples
can be missing before the tested screen even runs.

These are reused observations of the Dominica Sperm Whale Project.
Credit [Sharma et al. and Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues)
for dialogue annotations and [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
for tag measurements. We used the original dialogue file, @lemonleks's
pair links, [T-686 motion summaries](../../experiments/galapagos-ocean/extensions/DOMINICA.md)
and [T-1632 coverage](../../experiments/behaviour-labels/README.md).
The [plan](../../experiments/motion-selection/plan.md) lists digests,
clock exclusions and prior work. No drifted angles were used.

The next test needs continuous synchronized audio and motion on both
tags. Fix A's emissions before searching B, measure local background
before each expected arrival, check detection with identical pulses
added to those backgrounds offline and verify misses independently.
This would separate noise-related loss from rejection of an existing
mark. There is no evidence here of a listener's response.

The first local commit froze the plan. Both calculations and the extra
assignment check preceded the public draft. The plan was not publicly
registered before scoring.

## Replay

From the repository root with Python 3.11+ and the pinned
[sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
outside the checkout at `$D/dialogues.csv` (same digest as the
[CC BY 4.0 deposit](https://doi.org/10.5281/zenodo.10817697)):

```sh
python3 -I experiments/motion-selection/score.py "$D/dialogues.csv"
python3 -I experiments/motion-selection/check.py "$D/dialogues.csv"
```

Codex wrote both programs. The first verifies all five files, checks the
published rule flags, prints every rejected A/B line pair and its
accepted A controls, then repeats the controls and restrictions. The
second reads the files separately with decimal times and rational
votes. It reproduced all 45 rejections, all 52 comparison links and
both primary B and A scores. No decimal switch. It also enumerates
the post hoc assignments. It does not rebuild the original pair list
or sensor summaries. No manual classification or new encounter.
