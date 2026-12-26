# Plan · One scale for "a call foretells the next act", and what our whale tests could have seen on it

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before any score · a synthesis of finished pages, no new whale data

## Question

Many pages here ask if a call of one sperm whale foretells the next act of another, and most end with "not shown". **Does that mean a weak link, or too few cases?** Pages on animals whose callers are known now give links to compare with, but each on its own scale. We put them on one, and then ask how large a link each whale test could have seen.

## The closest results, and what is new

| Page | What it did | What is new here |
| --- | --- | --- |
| [T-2763](https://github.com/DenisSergeevitch/whales2human/pull/2763) | Drew baboon approaches in the numbers of 60 whale tests, **each case counted by itself**. A link of odds x4.5 would be seen in most | Whole **dates** as the unit, with the cases of each date as the pages give them. Several species. Tests outside `theories/failed/`. Only cues that are calls |
| [T-970](../listener-power.md) | Power of 12 tests, cases independent, and a warning that this is optimistic | The same warning made into numbers |
| [T-2103](../../theories/current/reply-power.md) | 20 reply tests could mostly see a link of .3 for a cue that varies in strength | Yes-or-no cues, links of real animals |
| [T-2642](https://github.com/DenisSergeevitch/whales2human/pull/2642) | Upper limits for four acts after a coda | All tests side by side |

T-1847 and T-2563 counted chance yeses and kept promises. We do not repeat them.

## Two explanations that predict different numbers

- **Weak link:** most tests had enough dates to see a link like those of other animals, and did not see it.
- **Too few dates:** most tests could not have seen it, so their "not shown" is silent about it.

## Which pages count

A page counts if (1) the caller is known, or for sperm whales is at least labelled as another whale, (2) the next act of a listener, or of the caller itself, is timed and is a yes or no, and (3) it gives the counts with and without the call, or the number due by chance. [pages.csv](pages.csv) lists every page on other animals with the reason it is in or out. For sperm whales the list comes from a [written search](search.py) ([output](search.txt)): the 60 tests of T-2763, of which 32 have a call as cue, and the same words applied to `theories/current/` and `discoveries/`, 191 pages, 13 more tests. **45 tests**, with their cases by date copied from their pages into [whales.csv](whales.csv). Whether a page said yes or no played no part.

The whale authors own their counts. Caller labels in these tables are roles, often not sure identities.

**Lapwings** ([T-2758](https://github.com/DenisSergeevitch/whales2human/pull/2758)) are pending and left out, because the people who made that table ask to be contacted before substantial use.

## A difference that must stay visible

In the geese and penguins **the animal that calls is the animal that then moves**. It answers and goes. In the others **one animal calls and another acts**. Our whale tests are of the second kind. We mark each line "its own" or "another's" and never average the two.

## Measures

1. **Of 100 listeners of whom 30 would act anyway, how many act after the call?** It comes from the odds ratio, taken inside dates (Mantel-Haenszel), or against the animal's own silent moments where the page did that. 95% range: whole dates drawn again.
2. **Squared error taken off.** (a) At best: what perfect knowledge of the link would give at the same 30 of 100, with a call in half of the cases. This follows from measure 1 and is no new evidence. (b) On dates left out, by the plainest forecast: the share that acted after a call and after silence on the other dates. Only for tables with silent cases.

**Four sizes of link**, fixed now:

| | Odds | Of 100, 30 without |
| --- | ---: | ---: |
| As strong as the geese (17 of 23 against 5 of 32, corrected count) | x15.3 | 87 |
| Half of it (half the logarithm) | x3.91 | 63 |
| As between two olive baboons, published ([Silk et al. 2018](https://doi.org/10.1371/journal.pone.0204601)) | x1.59 | 41 |
| A tenth of the geese's | x1.31 | 36 |

## The plain test and "enough"

Acts beyond those due, summed for each date. Four one-sided tests at 5%: signs of whole dates turned, or excess against the scatter between dates (t, each date's leverage allowed for), each with every case alike and with every date alike. **We take the best of the four for each test.** That is generous, since a real study must choose one beforehand. A test **had enough** if it finds a planted link in 80% of 4,000 made-up studies. Made-up studies keep the number of cases with and without the call on every date, and the usual share of acts. That share moves from date to date by .5 in log odds. The link is the same on all dates and the cases of a date are independent. Both are generous too.

Cases by date: full for 33 tests, cases only for 6, sums for 3, nothing for 3. For the last 6 we deal the cases out by the sums, by what the page says, or by the typical shares ([counts.txt](counts.txt)). As the friendliest case we also spread all cases **evenly** over the dates.

**Dates needed by each animal:** we draw 3 to 1,000 of its real dates, with putting back, 1,000 times each, and report the smallest number from which the link is always found in 80%. The chacma table has no dates. There the unit is the pair of females.

## Predictions, each can fail

| | Prediction | HELD | FAILED | UNDECIDED |
| --- | --- | --- | --- | --- |
| **1, the main one** | Fewer than half of the 45 whale tests had enough to see a link **half as strong as the geese's** | below 50% with dates as on the pages **and** with an even spread | 50% or more in both | one of each |
| **2** | At most one in ten had enough for a link like the **olive baboons'** (x1.59) | 10% or less in both | more in both | one of each |
| **3** | Where the caller itself acts, 20 dates or fewer are needed (geese and penguins, both). Where another acts, more than 20 (bonobos, meerkats twice, humpbacks, goats, all five) | all seven | any one is wrong | |

If prediction 1 fails, "not shown" for whales mostly speaks against a link of that size, and we will write that.

## What we have seen

- Every animal page and its link, and so the likely order of measure 1. **It has no vote.** T-2755 gives 86% for 15 dates with its own test, T-2765 80% for 8 dates. Prediction 3 is open mainly for the meerkats, whose link was clear in one test (x1.5, 23 dates).
- T-2763's powers with every case by itself: x4.5 is found by 49 of its 60 tests, and by 22 of the 60 that also have five units or more. No power by dates was computed by anybody.
- The numbers of cases by date. In **15 of the 45** tests fewer than five dates hold both kinds of case, and the largest date holds 54% of the cases in the middle test. With four dates no turning of signs can reach 5%. So we expect prediction 1 to hold, by a margin we do not know.
- The totals of the 45 tests, while copying them. We computed no odds, range or power from them.

## Is the rule fooled?

[Made-up studies](trial.txt) with the real numbers of cases and **no link**:

| 1,000 studies a test | Best of the four date tests says "found" | Every case by itself |
| --- | ---: | ---: |
| Cases independent | 3.6% (highest test 11.9%) | 5.0% |
| Cases come in runs of four | 3.4% | **20.4%** (highest 32.9%) |
| **Artefact: lively minutes with more calls and more acts, no answer** | **18.5%** (highest 78%) | 28.9% |

So the date tests are honest and the plain count of cases is not. **None of them can tell an answer from a lively minute.** On made-up lists the rule can fail: 45 tests with 7 dates and 400 cases give "enough" in 80%, prediction 1 FAILED. With 60 cases, 0%. The scale gives back planted links (x15.6, x4.2, x1.5 and x1.0 for x15.3, x3.9, x1.6 and x1). With lively minutes and no link it shows x1.6, as much as the olive baboons.

The number of dates needed is rough when the link is weak: ten made-up tables gave 5 or 6 dates for x15.3, 10 to 25 for x3.91 and 40 to 200 for x1.59. With no link at all, four of ten still gave a number, 200 to 1,000. So a large number of dates is no sign that a link exists.

## Rows without a vote, all reported

- Every case counted by itself, beside each date test. All four sizes. Tests whose next act is a movement, apart from those where it is a call.
- What each whale test itself says of a link half as strong as the geese's: its odds with a 95% range (the wider of the formula and whole dates drawn again; for tests without outcomes by date the pooled counts). **Weak at most**: the range holds neither x3.91 nor its inverse, and holds 1. **Too few**: it holds one of them. **A raw link**: it does not hold 1; then the page's own reason for retiring it counts.
- Telephone calls, humpback, minke and Bryde's whale calls: counts from their pages, no dates.
- Dates needed for a whale study, by cases a date and by how common the act is.

## What it cannot show

- **Cause.** A call that goes with an act is not shown to bring it about in any of these animals.
- That whales have or lack such a link. It measures the tests.
- A fair average over species. They were chosen by who shares data and by what we took up. Time windows run from 5 seconds to 10 minutes.
- Whether a sperm whale test looked at the right call, at the right whale, or heard what the listener heard.

## Data

| Table | Source | SHA-256 |
| --- | --- | --- |
| Geese | Mostafa, Adreani and Briefer, [Zenodo 17691992](https://doi.org/10.5281/zenodo.17691992), CC BY-ND 4.0 | `b8349ffca7a9…` |
| Penguins | Thiebault and others, [Zenodo 21376649](https://doi.org/10.5281/zenodo.21376649), CC BY 4.0 | `1480671419ac…` |
| Chacma baboons | Silk, Seyfarth and Cheney, [Dryad 3mc1v](https://doi.org/10.5061/dryad.3mc1v), CC0 | `cd0194439e3a…` |
| Bonobos | Berthet, Surbeck and Townsend, [figshare 26217803](https://doi.org/10.6084/m9.figshare.26217803.v1) | `84ad7b48bb41…` |
| Meerkats | Demartsev and others, [Mendeley f6y7pcvz9p](https://doi.org/10.17632/f6y7pcvz9p.1) | checked by the program of T-2406 |
| Goats | O'Bryan and others | `d2b82d4000db…` |
| Humpbacks | Dunlop and others, [Dryad gd0qc](https://doi.org/10.5061/dryad.gd0qc), CC0, read through the output of T-2746 | |

Tables are read by the programs of their own pages, at fixed commits: T-2755 `c82c30935`, T-2765 `1ea831193`, T-2745 `e4de40b04`, T-2763 `198a33051`, T-2741 `9008284fd`, T-2746 `861499e1a`, T-2406 and T-2629 from main `f474e4808`. A test run printed only the numbers of dates, calls and cases, and they are those of the pages. Nothing downloaded is copied here.

## Note after the score, 25 December 2026

The rules above are unchanged. T-420 is counted here among the 45 tests although it has no cue of a call and so fails criterion 3. @DenisSergeevitch found it in review. Without it the predictions read 9 and 22 of 44 (UNDECIDED) and 1 and 2 of 44 (HELD), see [without_420.txt](without_420.txt). The plan also never said that a test must compare a call with silence. 31 of the 44 compare kinds or numbers of calls ([kinds.csv](kinds.csv)).

## Replay

    python3 -I scale.py count            # counts.txt
    python3 -I scale.py trial 1000       # trial.txt
    python3 -I scale.py score INPUTS CODE T2629-output.txt T2746-output.txt
