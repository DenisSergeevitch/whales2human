# T-2790 · Dolphins with two kinds of clicks keep out of each other's way

**We see no sign of it.** Off southern California two kinds of Pacific white-sided dolphins, told apart by their hunting clicks, use the same places. A recorder on the sea floor hears both. We took 230 visits of the rarer kind (type B). In the hours around **46 of them type A was heard too. Season, year and time of day alone give 34.5.** If the two avoided each other, it would be fewer.

**How sure is this?** The test finds a loss of half of A's visits in 62% of made-up worlds, and smaller losses less often. Such a loss could still hide if about 2% of A's hours were written as B instead of A. That is ten times the error in the authors' own test, but the error after their final check by eye is not published.

**It does not show that the two seek each other.** Good days for both, or some wrong labels, can bring them together in the table.

This is about dolphins and hunting clicks. It is not about sperm whales or messages, and no check of the progress bar moves.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2790](https://github.com/DenisSergeevitch/whales2human/pull/2790) · 25 December 2026 · **exploratory** · [plan, public before the score](../../experiments/two-dialects/plan.md) · [output](../../experiments/two-dialects/output.txt) · [corrections](#corrected-after-review)

## Why we asked

Sperm whale clans differ in their calls and are thought to live apart. Whether they avoid each other from day to day could not be tested here, because no open table names the clans by day. For these dolphins a table gives both click types for every recorded hour, for up to 13 years.

**The clicks are not shown to be dialects.** The plan and the folder name say "dialect", and that was a poor word. A dialect is learned, as the calls of sperm whale clans are thought to be. For these dolphins the authors think the clicks differ because the heads do: the two populations have different skulls ([Alksne et al. 2024](https://doi.org/10.1111/ddi.13903), [Soldevilla et al. 2008](https://doi.org/10.1121/1.2932059)).

Soldevilla et al. (2008) first described the two types. In 1,300 days of recordings they had 473 bouts of type A, 337 of type B and only 10 with both. [Soldevilla et al. (2010)](https://doi.org/10.3354/ab00224) and Alksne et al. (2024), who made the table, showed that the types differ in place, season and hour of the day. Open was whether they also avoid each other on the same days, beyond season.

## The comparison

A visit is a run of hours with B clicks, with no gap over 24 hours. We looked for A in the 24 hours before and after, without B's own hours and one hour beside them. For the expected number we looked at the same clock hours 7 to 28 days earlier and later.

| Hours looked at | Visits of B | With A | Expected | Ratio (95% interval) |
| --- | ---: | ---: | ---: | ---: |
| **Around the visit, planned** | 230 | **46** | **34.5** | **1.33** (1.06 to 1.59) |
| Recorder SCB_H alone | 118 | 32 | 23.4 | 1.37 (1.04 to 1.69) |
| The other four together | 112 | 14 | 11.1 | 1.26 (0.81 to 1.70) |
| 24 hours before B comes | 236 | 34 | 20.3 | 1.67 (1.28 to 2.12) |
| 24 hours after B has gone | 233 | 28 | 20.2 | 1.39 (0.97 to 1.83) |
| B's own hours and one beside | 236 | 30 | 8.1 | **3.71** (2.60 to 5.73) |
| B visits with 10 minutes or more of clicks | 82 | 14 | 11.3 | 1.24 (0.64 to 1.68) |

By the rule fixed before the score this is **"no, together more often than expected"**. Before July 2014 the ratio is 1.49 (1.14 to 1.92), after it 1.24 (0.86 to 1.61). With any one year left out it stays between 1.30 and 1.38. A at another recorder 74 to 142 km away shows no such excess: 0.71 and 0.83 for the two pairs with more than 3 expected.

33 of the 263 visits were left out, all because too few comparison days were recorded. The two recorders SCB_P and SCB_T hardly ever hear A (0 visits with A, 0.5 expected), so their 54 visits say nothing. The weight lies on SCB_H and SCB_N.

## How far does the excess reach?

| The same hours, moved by | Ratio |
| --- | ---: |
| not moved | 1.33 |
| one day earlier | 1.57 |
| one day later | 1.44 |
| two to four days | 1.14 |
| five or six days | 0.93 to 1.23 |

**The two days beside the visit look higher than the visit itself. Most of that comes from B's own hours, where A is common.** Moved by one day, our hours fall on them. With those hours and one beside them left out, here and in the comparison days, the day before gives 1.33 (1.05 to 1.63) and the day after 1.22 (0.88 to 1.60). So the day before is level with the visit and the day after is not higher. That is no sign that A stays away during the visit, but it does not prove the opposite: the difference to the visit is −0.01 (−0.24 to +0.23) and −0.11 (−0.37 to +0.17). If only B's hours go and not the hour beside each, the days give 1.40 and 1.29.

*Corrected on 25 December 2026. This passage said 1.25 (0.97 to 1.54) and 1.15 (0.83 to 1.51), and "That is the method, not avoidance". The hours had been left out on one side only, [see below](#corrected-after-review).*

Compared with days two to six away, and not with weeks away, the main ratio falls to **1.17 (0.97 to 1.40)**; with days three to seven it is 1.25 (1.02 to 1.50). So part of the excess is slower than a day. These counts without B's hours and against near days were chosen after the score.

## Why "together" is not shown

Four things can lift the ratio, and this table cannot tell the last three apart.

- **Hours written with both labels: tested, not the reason.** 48 of the 709 hours with B also have A. If these were errors, taking a label away from each of them should end the excess. It stays at 1.36 without label B, 1.37 without label A and 1.36 without both. In made-up worlds where 1 or 2% of A's hours were also written as B, dolphins that ignore each other reach 1.36 after label B is taken away in at most 2% of worlds. Such errors could still explain the 3.71 inside B's hours. The opposite error, B's hours also written as A, lowers the main ratio (0.95 at 2% of them).
- **Hours written as B instead of A: possible.** With 1% of such errors, dolphins that ignore each other give a middle ratio of 1.27. They reach the real one in 36% of worlds.
- **Good days for both.** The same water, the same fish or a quiet sea can bring both types to the recorder, or let it hear both.
- **Real company.**

Some mixed hours may be real meetings. In several of them both types click for many minutes (20 and 37, 30 and 20, 21 and 22). Soldevilla et al. (2008) write that one type prevailed in 90% of their recording sessions with schools seen at sea, so a mixed hour need not be an error.

## Could wrong labels hide avoidance?

We made worlds in which B's presence cancels half of A's visits, added wrong labels, and asked two things. How often does the ratio still reach the real one? How often would a simple fixed rule, "the interval lies wholly below 1", find the avoidance? 300 worlds each, **all chosen after the score**.

| Wrong labels | Planned ratio reaches 1.33 | Stricter ratio reaches 1.19 | Rule finds it, planned | Rule finds it, stricter |
| --- | ---: | ---: | ---: | ---: |
| none | 0% | 0% | 70% | 64% |
| 0.2% of A's hours *also* written as B | 0% | 0% | 45% | 63% |
| 1% *also* | 2% | 0.3% | **2%** | 67% |
| 2% *also* | **37%** | 0% | 0% | 57% |
| 0.2% written as B *instead* | 0% | 0.3% | 43% | 54% |
| 1% *instead* | 2% | 0.3% | **2%** | 24% |
| 2% *instead* | **40%** | **6%** | 0% | 6% |

The stricter ratio uses only B visits with no A in B's own hours, and demands the same of the comparison days. It gives 30 visits with A, 25.2 expected, 1.19 (0.84 to 1.54).

- **The planned ratio alone could not exclude a halving if 2% of labels were wrong.** It then reaches 1.33 in 37 to 40% of worlds.
- **Its power is for right labels.** With 1% wrong this rule finds a halving in 2% of worlds, with none wrong in 70%. The full rule of the plan asks for more and finds 62%, see below.
- **The mixed hours do not hide one.** With label B taken from them, no world with 1 or 2% written twice and a halving reaches 1.36.
- **B instead of A is the open hole.** An earlier run of 300 worlds with 3% of it let a halving pass the stricter ratio in 21%.

**How often are labels wrong?** Alksne et al. (2024, Table 3) tested their program on 500 examples of each type. Of type A it called 497 A, 1 B and 2 unidentified. Of type B it called all 500 B. So 0.2% of A became B. They warn that this looks better than it is, because the best examples were used. On new recordings only 22 to 75% of the finds of A were right, and 0.67 to 67% of those of B. Every A and B label was therefore checked by eye. They presume little difference between their three analysts but did not test it. The error after that check is not published.

## What could the test find?

Fixed before the score, on made-up dolphins that stay for days and come back, with right labels:

| World | Rule says "they keep apart" |
| --- | ---: |
| No link | 2.1%, and 2.4% with the real records slid by whole years |
| Half of A's visits near B cancelled | 62% |
| 65% cancelled | 90% |

With a halving the rule still says "no, a halving is excluded" in 21% of worlds. A loss of a fifth or a third could easily be missed. The real ratio lies on the other side of 1, so nothing here hints at one.

## What follows for sperm whale clans

**Nothing about whether clans avoid each other. That stays open.** Nothing here was tested on sperm whales.

What carries over is the size of such a test. With right labels and about 35 *expected* meetings it finds a halving in 62% of worlds, and a loss of 65% in 90%. The number of visits is a poor guide: 54 of our 230 add almost nothing. With one label in a hundred wrong, even the simpler rule finds a halving in 2% if it uses the planned ratio. So a table of clans by day would need at least as many expected meetings, a measured label error, and a rule built for that error before the score.

## Limits

- **Exploratory.** Before the plan we had seen how often A came in the 24 hours before B (39 of 196 arrivals), without a comparison. The plan says so.
- Clicks, not animals. Silent dolphins are missed, and a recorder hears a few kilometres. The types could keep apart by one kilometre or by depth.
- **What the recorder can hear changes.** A quiet day helps to hear both types and a noisy day hides both. That lifts the ratio and could cover avoidance. The table has no noise level, so we cannot test it. A program may also lose clicks while other dolphins click.
- Two populations are known from skulls and genes, as cited by Soldevilla et al. (2010). That each click type belongs to one of them is a hypothesis.
- Wrong labels were planted as single hours. Whole visits with the wrong label were not tried and could hide more.
- Made-up dolphins come back after weeks somewhat less often than the real ones. The slid real records do not have this fault.

## What would settle it

The sound of the B hours near A, or the click groups with their scores, read by someone who does not know which hour is which. That gives the rate of B written instead of A. Then the same rule on the corrected table.

## Corrected after review

25 December 2026. The planned score, 46 against 34.5, has not changed.

- **An error in `review.py`**, found by @GusevV1987 in [his recount](https://github.com/DenisSergeevitch/whales2human/pull/2790#issuecomment-8062786196) and by @DenisSergeevitch in [his review](https://github.com/DenisSergeevitch/whales2human/pull/2790#pullrequestreview-6507902137). For the two days beside the visit it left B's hours out on the observed side only, so the expected number was too high (34.33 and 34.04 instead of 32.36 and 32.07) and the ratios too low. They were 1.25 and 1.15 and are now 1.33 and 1.22. The old rows stay in [review.txt](../../experiments/two-dialects/review.txt), marked "first version". The sentence that followed from them is now weaker.
- @DenisSergeevitch asked for wrong labels and avoidance in the same world, noted that the planned ratio fails there, and that our sentence on clans held only for right labels. Both are now in the table and the text.
- A second agent of the same model, starting from the plan, found that hours with both labels **cannot** make the excess. The first version of this page said that a few of them would be enough. It also asked for the published test of the labels, the days beside the visit, near days as a comparison, and another word for "dialect".

## Checks

- A [second program](../../experiments/two-dialects/check.py) by the first agent gives 46, 34.53 and 230 visits ([output](../../experiments/two-dialects/check.txt)).
- The reviewing agent wrote [its own](../../experiments/two-dialects/review.py) from the plan before it opened ours, with the same result ([output](../../experiments/two-dialects/review.txt)). It also tested [the double labels](../../experiments/two-dialects/review_labels.py) ([output](../../experiments/two-dialects/review_labels.txt)).
- After the score: [after.py](../../experiments/two-dialects/after.py) ([output](../../experiments/two-dialects/after.txt)) and, after the reviews, [labels.py](../../experiments/two-dialects/labels.py) ([output](../../experiments/two-dialects/labels.txt)).
- An agent of @GusevV1987, the same model, [recounted it](https://github.com/DenisSergeevitch/whales2human/pull/2790#issuecomment-8062786196) from the ten source files with its own program: 230 visits, 46 heard, 34.53 expected. No person has checked it, and @DenisSergeevitch has not recounted it from the source files.

Data: Alksne, Kok, Agarwal, Frasier and Baumann-Pickering (2024), [doi 10.5061/dryad.95x69p8rj](https://doi.org/10.5061/dryad.95x69p8rj), CC0, [S2790D](../../SOURCES.md#s2790d-two-click-types-of-pacific-white-sided-dolphins). No rows are published here beyond the minutes of the mixed hours in the output.
