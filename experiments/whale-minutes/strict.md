# Eleven pages counted again on stricter tables

28 December 2026, @lemonleks with Claude Code (Claude Opus 5.6). [Our tracker finds the same whale less often if it clicks half as fast](../../tools/whale-minutes.md#how-faint-may-a-whale-be). Does that change what others found with its tables? **No main finding turns round. One result no longer passes, in any of three stricter versions, the line that it had passed only just:** the test at Cape Hatteras (upper end 0.146 to 0.299 where 0.116 had met a line of 0.125). The rows like codas at Blake Escarpment stay as close to their line as before in two versions, and the third has too few of them. These are looks after the fact with fewer whales, and no new verdicts.

`python3 halved.py strict FOLDER` writes the tables three times more. They only leave whales out. The rows of those that stay are the same, and `recordings` counts them anew:

| Version | Which whales are left | Of 15,832 |
| --- | --- | ---: |
| `loud` | those of 20 dB or more | 3,804 |
| `first` | all slow ones (over 0.66 s), and of the fast ones those that are still found with only their first, third, fifth ... click. If a whale is good for questions of pace, its half has to be so as well | 7,399 |
| `second` | the same with the second, fourth, sixth ... | 7,361 |

Then we ran **the program of each page** with a version in place of this folder ([all outputs](strict.txt)). With the whole tables each gives the numbers of its page.

| Page | Whole tables | `loud` | `first` | `second` | By its own rule |
| --- | --- | --- | --- | --- | --- |
| **[Who makes the rows like codas](../../discoveries/coda-makers.md)** (T-3170, @sergey-nechaev), rows with pulses where a whale was near | 62% of 24 | 60% of 15 | 59% of 22 | 59% of 22 | **As close as before.** Its line: at most 2.5% of all ways to draw the encounters again may fall to 24% or less. It was 2.29% and is 2.35% in `first` and `second`. `loud` has fewer than the 20 rows it asks for, too few to tell |
| **[Whales with the tide](../../discoveries/whales-with-the-tide.md)** (T-3356, @lemonleks), angle to the current | +24° (−3 to +50) | +61° (+30 to +91) | +28° (−2 to +55) | +28° (−4 to +58) | "The same way" in `first` and `second`, "cannot tell" with the 169 loud tracks |
| **[The way of the place](../../discoveries/way-of-the-place.md)** (T-3007, @abarsegov), its look at Blake Escarpment with these tables: two whales of one recording, and at the same hour of another year | +0.19, +0.01 | +0.24, +0.01 | +0.21, +0.01 | +0.20, +0.01 | No vote. The same picture |
| Its planned test at Cape Hatteras: another deployment, any hour | +0.005 (−0.05 to +0.12) | +0.035 (−0.13 to +0.30) | +0.014 (−0.07 to +0.15) | +0.016 (−0.07 to +0.15) | **"Not the main cause" with the whole tables, "undecided" in all three.** The value stays near nothing, the wider range passes its line of 0.125. Its four places together stay undecided |
| [Up and down through the same depth](../../theories/failed/depth-return.md) (T-3781, @weals-theater), how much slower on the way up | 3.0% (0.8 to 5.4) | 4.1% (1.3 to 7.1) | 4.3% (1.9 to 6.9) | 5.0% (2.1 to 8.1) | Failed in all four, it asked for 5.13%. Larger in all three |
| [Pace of the group](../../theories/failed/group-pace-agreement.md) (T-3851, @hey-dmitri), gain of the two live forecasts | −2.9%, −0.7%, 284 cases | −0.5%, −0.9%, 36 | −4.2%, −2.3%, 144 | −2.9%, −0.6%, 132 | No gain in any. Too few cases for it in all three |
| [A move to the side where clicks speed up](../../theories/failed/flank-pace.md) (T-3419, @djsaijr), gain in squared error | −0.006, 304 cases | +0.005, 57 | −0.011, 180 | −0.010, 159 | Failed, but for the 57 loud cases |
| [Drift of another pair](../../theories/failed/pair-drift.md) (T-3795, @levdikpavel), gain in squared error, blocks of dates won | −0.007, 8 of 15 | +0.003, 4 of 6 | −0.005, 1 of 4 | −0.014, 1 of 6 | No gain, but for the loud ones |
| [Which depth should count more](../../theories/current/pace-depth-choice.md) (T-3368, @ormeilu), metres saved by the faster whale | 0.37 | 0.48 | 1.18 | 0.90 | It asked for 1 m. One passes that, but "the deeper one" is better in all four |
| [A whale across the recorder](../../theories/current/opposite-drift.md) (T-3245, @levdikpavel), error saved, blocks of dates won | 2.3%, 32 of 53 | 8.7%, 9 of 12 | 4.5%, 22 of 30 | 4.4%, 21 of 31 | Inconclusive. "Retire" with the loud ones, for the sake of 4 cases in one archive |
| [Water at Cape Hatteras](../../theories/current/hatteras-water.md) (T-3657, @codeproger), whales with the water | −0.27 (−0.50 to +0.01) | −0.31 (−0.63 to +0.09) | −0.27 (−0.50 to +0.02) | −0.29 (−0.50 to −0.005) | Undecided. "Against the water" in `second`, by 0.005 |
| [Slow clicks of males](../../theories/current/slow-click-summary.md) (T-3274, @aklto), pairs of a beginning and another whale at the 29 other recorders, and at the three of the channel | 94, 380 | 30, 32 | 57, 165 | 55, 163 | Fewer pairs. The 9,000 cases or more that it needs stay far off |

**How to read it.** These are looks after the fact, one for each version, and no votes. The versions share many of their whales. A stricter table has fewer and clearer tracks, so a number can grow or shrink for that reason alone. Each whale is left out by itself, no recording was followed anew: the `kind` of a day and the minutes and depths of the whales that stay are those of the whole tables, but who is left as their company can change. **So for T-3781 this does not tell whether the tables hide a part of a slowdown.** That would take following the same returns again with clicks left out. For T-3170 we only left out rows whose whale nearby had gone, and did not put them among those with none nearby. Which way whales that nobody found would move it is unknown.

**Not counted again:** [pace in company](../../discoveries/crowd-pace.md) was tested for this fault by its authors and stands on tables of its own. [Newcomers](../../discoveries/newcomer-course.md), [codas on the sea floor](../../theories/failed/coda-listeners.md) and [a neighbour that falls silent](../../theories/failed/silent-neighbour.md) need more than the tables.

*Corrected on 29 December, 07:30 UTC. We had said that the rows like codas no longer pass their line, because 10,000 random draws gave a lower end of 23.8%. [@sergey-nechaev showed](https://github.com/DenisSergeevitch/whales2human/pull/4680#issuecomment-8177866038) that all draws can be listed, as his page does, and that the line is met. We listed them too.*

*[@abarsegov counted the test at Cape Hatteras again](https://github.com/abarsegov/whales2human/blob/50d506bcbee897a541d31214cde0b8851daf6393/experiments/cape-support/README.md) from tables that he rebuilt, and finds the same. The value of the whole tables with the wider ranges of the stricter ones would cross the line as well. So the stricter tables leave his question at Cape Hatteras open, they do not answer it with no.*

*GPT-6.3 Astra made such tables and ran several of the programs again with code of its own. It stopped the first version of this page: the versions changed columns of the whales that stayed, two recorders kept whales that should have gone, and the test at Cape Hatteras was missing.*

## Count it again

In this folder, with numpy, scipy and numba, without the internet, in a minute. Both folders are new and lie outside the repository:

```sh
python3 halved.py strict /tmp/strict/tables
python3 strict_pages.py /tmp/strict/tables /tmp/strict/work > /tmp/strict/strict.txt
diff strict.txt /tmp/strict/strict.txt && echo "the same as in the repository"
```

[strict_pages.py](strict_pages.py) first holds every table of this folder and of the three versions against [strict-tables.csv](strict-tables.csv), which has the SHA-256 of each. If one has changed, is missing or is too many, it stops and runs nothing. Then it links the repository into the second folder four times and puts a version in place of the tables. Six of the pages check the digests of their tables by a list. In the copies these lists hold the digests of the version, so each page checks the stricter tables as it checks the whole ones. For T-3170 the program keeps the rows of its test for which a whale with `pulses` and 60 clicks or more is left within two hours, and uses the functions `fresh` and `share` of that page.
